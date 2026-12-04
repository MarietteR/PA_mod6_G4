"""Signal-level analysis, cleaning and feature extraction for one ESC-50 clip.

Every function here is pure: it takes arrays and an :class:`AudioConfig` and
returns new arrays or plain dictionaries. Randomness is derived from the clip
file name, so preprocessing the same clip twice gives the same result on any
machine.

Why this cleaning exists (see ``docs/data/data_summary.md``): many ESC-50 clips
are short events padded with digital silence (exact zeros) up to 5 s. The
amount of padding, the level and the bandwidth differ by class, so a model can
learn those recording artefacts instead of the sound. The cleaning removes the
zero padding, normalises the level and fills the empty part with a low noise
floor, so that "where the silence is" no longer identifies the class.
"""

from __future__ import annotations

import zlib
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import soundfile as sf

from care_sound_monitor import config


@dataclass(frozen=True)
class AudioConfig:
    """All preprocessing parameters. The defaults define data version v2."""

    # Input / output signal
    sr_orig: int = config.SAMPLE_RATE
    sr: int = 16_000
    clip_seconds: float = config.CLIP_SECONDS

    # Analysis thresholds
    zero_eps: float = 1e-5            #: |x| <= zero_eps counts as digital silence
    silence_dbfs: float = -50.0       #: 20 ms frames below this level are inactive
    clipping_threshold: float = 0.999
    clipping_fraction: float = 0.01   #: clip is "clipped" above this fraction of saturated samples
    min_event_s: float = 0.25         #: never trim an event shorter than this
    frame_s: float = 0.02             #: frame length for frame-level RMS

    # Cleaning
    target_rms_dbfs: float = -26.0
    peak_limit: float = 0.95
    noise_floor_min_dbfs: float = -70.0
    noise_floor_max_dbfs: float = -35.0
    noise_type: str = "pink"          #: "pink" or "white"
    fade_s: float = 0.01              #: cross-fade between the event and the noise bed

    # Features
    n_mels: int = 64
    n_fft: int = 1024
    hop: int = 320                    #: 20 ms at 16 kHz
    fmin: int = 20
    fmax: int = 8_000
    n_mfcc: int = 20

    # Splits (predefined folds, never random)
    split_by_fold: dict[int, str] = field(
        default_factory=lambda: {1: "train", 2: "train", 3: "train", 4: "val", 5: "test"}
    )
    seed: int = 42

    @property
    def n_samples(self) -> int:
        """Samples per processed clip (80,000 with the defaults)."""
        return round(self.sr * self.clip_seconds)

    @property
    def n_frames(self) -> int:
        """Log-mel frames per clip with ``center=True`` (251 with the defaults)."""
        return 1 + self.n_samples // self.hop


# --------------------------------------------------------------------------- #
# Reading and analysis
# --------------------------------------------------------------------------- #
def read_mono(path: str | Path) -> tuple[np.ndarray, int, int]:
    """Read a WAV file as ``float32``; average channels if needed.

    Returns ``(waveform, sample_rate, n_channels)``. ESC-50 is mono, but the
    channel count is returned so the audit can prove it.
    """
    y, sr = sf.read(str(path), dtype="float32", always_2d=True)
    n_channels = int(y.shape[1])
    mono = y.mean(axis=1) if n_channels > 1 else y[:, 0]
    return np.ascontiguousarray(mono), int(sr), n_channels


def frame_rms_db(y: np.ndarray, sr: int, frame_s: float = 0.02) -> np.ndarray:
    """RMS level in dBFS of consecutive, non-overlapping frames of ``frame_s`` seconds."""
    n = max(round(frame_s * sr), 1)
    k = len(y) // n
    if k == 0:
        return np.array([-200.0])
    frames = y[: k * n].reshape(k, n).astype(np.float64)
    rms = np.sqrt(np.mean(frames**2, axis=1))
    return 20.0 * np.log10(np.maximum(rms, 1e-10))


def analyze_clip(y: np.ndarray, sr: int, cfg: AudioConfig) -> dict[str, float]:
    """Acoustic descriptors of one clip, used by the EDA and the leakage probe.

    ``lead_zero_s`` / ``tail_zero_s`` measure digital-silence padding, ``active_s``
    the time above ``cfg.silence_dbfs`` and ``bw_99`` the frequency below which
    99 % of the spectral energy lies.
    """
    n = len(y)
    if n == 0:
        raise ValueError("Empty signal")
    y64 = y.astype(np.float64)
    absy = np.abs(y64)

    nz = np.flatnonzero(absy > cfg.zero_eps)
    lead = nz[0] / sr if len(nz) else n / sr
    tail = (n - 1 - nz[-1]) / sr if len(nz) else 0.0

    rms = float(np.sqrt(np.mean(y64**2)))
    power = np.abs(np.fft.rfft(y64)) ** 2
    cum = np.cumsum(power)
    freqs = np.fft.rfftfreq(n, 1.0 / sr)
    total = cum[-1]
    bw99 = float(freqs[np.searchsorted(cum, 0.99 * total)]) if total > 0 else 0.0
    centroid = float(np.sum(freqs * power) / total) if total > 0 else 0.0

    levels = frame_rms_db(y, sr, cfg.frame_s)
    zero_crossings = np.count_nonzero(np.diff(np.signbit(y64[absy > cfg.zero_eps])))

    return {
        "duration_s": n / sr,
        "peak": float(absy.max()),
        "rms_dbfs": float(20.0 * np.log10(max(rms, 1e-12))),
        "crest_db": float(20.0 * np.log10(max(absy.max(), 1e-12) / max(rms, 1e-12))),
        "clip_frac": float(np.mean(absy >= cfg.clipping_threshold)),
        "zero_frac": float(np.mean(absy <= cfg.zero_eps)),
        "lead_zero_s": float(lead),
        "tail_zero_s": float(tail),
        "active_s": float(np.sum(levels > cfg.silence_dbfs) * cfg.frame_s),
        "bw_99": bw99,
        "centroid_hz": centroid,
        "zcr": float(zero_crossings / max(len(nz), 1)),
        "dc_offset": float(y64.mean()),
    }


# --------------------------------------------------------------------------- #
# Cleaning
# --------------------------------------------------------------------------- #
def trim_padding(y: np.ndarray, sr: int, cfg: AudioConfig) -> tuple[np.ndarray, tuple[int, int]]:
    """Drop leading and trailing digital silence.

    Returns the trimmed signal and the ``(start, end)`` sample indices kept.
    Clips whose non-zero part is shorter than ``cfg.min_event_s`` (or fully
    silent) are returned unchanged, so a click is never cut to nothing.
    """
    nz = np.flatnonzero(np.abs(y) > cfg.zero_eps)
    if len(nz) == 0:
        return y, (0, len(y))
    a, b = int(nz[0]), int(nz[-1]) + 1
    if (b - a) < cfg.min_event_s * sr:
        return y, (0, len(y))
    return y[a:b], (a, b)


def resample(y: np.ndarray, sr_in: int, sr_out: int) -> np.ndarray:
    """Polyphase resampling (anti-aliased); a no-op when the rates match."""
    if sr_in == sr_out:
        return y.astype(np.float32, copy=False)
    from math import gcd

    from scipy.signal import resample_poly

    g = gcd(sr_in, sr_out)
    return resample_poly(y, sr_out // g, sr_in // g).astype(np.float32)


def noise_floor_dbfs(y: np.ndarray, sr: int, cfg: AudioConfig) -> float:
    """Estimate the background level as the 10th percentile of non-silent frame levels."""
    levels = frame_rms_db(y, sr, cfg.frame_s)
    levels = levels[levels > -95.0]
    if len(levels) == 0:
        return cfg.noise_floor_min_dbfs
    return float(np.percentile(levels, 10))


def clip_rng(filename: str, seed: int) -> np.random.Generator:
    """Random generator seeded by ``seed`` and the clip name (reproducible per clip)."""
    return np.random.default_rng(np.random.SeedSequence([seed, zlib.crc32(filename.encode("utf-8"))]))


def generate_noise(n: int, rng: np.random.Generator, kind: str = "pink") -> np.ndarray:
    """White or pink (1/f power) noise with unit standard deviation, shape ``(n,)``."""
    white = rng.standard_normal(n)
    if kind == "white":
        return white.astype(np.float32)
    if kind != "pink":
        raise ValueError(f"Unsupported noise type {kind!r}; use 'pink' or 'white'")
    spec = np.fft.rfft(white)
    f = np.fft.rfftfreq(n)
    scale = np.zeros_like(f)
    scale[1:] = 1.0 / np.sqrt(f[1:])   # 1/f power -> 1/sqrt(f) amplitude; DC removed
    pink = np.fft.irfft(spec * scale, n=n)
    std = float(np.std(pink))
    return (pink / std if std > 0 else pink).astype(np.float32)


def mix_at_snr(clean: np.ndarray, noise: np.ndarray, snr_db: float) -> np.ndarray:
    """Add ``noise`` scaled so that ``10*log10(P_clean / P_noise) == snr_db``.

    Used later to build the noisy "field" test set (data version v4).
    """
    p_clean = float(np.mean(np.asarray(clean, dtype=np.float64) ** 2))
    p_noise = float(np.mean(np.asarray(noise, dtype=np.float64) ** 2))
    if p_noise == 0:
        raise ValueError("Noise has zero power")
    scale = np.sqrt(p_clean / (p_noise * 10.0 ** (snr_db / 10.0)))
    return (clean + scale * noise).astype(np.float32)


def preprocess_clip(
    y_raw: np.ndarray, sr_raw: int, filename: str, cfg: AudioConfig
) -> tuple[np.ndarray, dict[str, float]]:
    """Clean one clip and return a fixed-length 16 kHz signal plus what was done.

    Steps:
      1. trim leading/trailing digital silence (:func:`trim_padding`);
      2. resample to ``cfg.sr``;
      3. normalise RMS to ``cfg.target_rms_dbfs`` without exceeding ``cfg.peak_limit``;
      4. place the event at a random offset inside a ``cfg.clip_seconds`` bed of
         pink noise whose level follows the clip's own (gain-adjusted) noise floor,
         clamped to ``[noise_floor_min_dbfs, noise_floor_max_dbfs]``. The noise only
         fills the time the event does not cover; clips that were not trimmed keep
         their content unchanged apart from resampling and gain.
    """
    seg, (a, b) = trim_padding(y_raw, sr_raw, cfg)
    seg = resample(seg, sr_raw, cfg.sr)[: cfg.n_samples]

    floor_db = noise_floor_dbfs(seg, cfg.sr, cfg)
    seg64 = seg.astype(np.float64)
    rms = float(np.sqrt(np.mean(seg64**2))) if len(seg64) else 0.0
    peak = float(np.max(np.abs(seg))) if len(seg) else 0.0
    gain = min(10.0 ** (cfg.target_rms_dbfs / 20.0) / max(rms, 1e-9), cfg.peak_limit / max(peak, 1e-9))
    seg = (seg * gain).astype(np.float32)
    gain_db = 20.0 * np.log10(max(gain, 1e-12))
    floor_db = float(np.clip(floor_db + gain_db, cfg.noise_floor_min_dbfs, cfg.noise_floor_max_dbfs))

    rng = clip_rng(filename, cfg.seed)
    out = generate_noise(cfg.n_samples, rng, cfg.noise_type) * np.float32(10.0 ** (floor_db / 20.0))
    offset = int(rng.integers(0, cfg.n_samples - len(seg) + 1))
    # The event replaces the noise bed (it is not summed onto it), so full-length clips
    # are not degraded; short cross-fades avoid clicks at the event boundaries.
    fade = min(int(cfg.fade_s * cfg.sr), len(seg) // 2)
    weight = np.ones(len(seg), dtype=np.float32)
    if fade > 0 and len(seg) < cfg.n_samples:
        ramp = np.linspace(0.0, 1.0, fade, dtype=np.float32)
        weight[:fade], weight[-fade:] = ramp, ramp[::-1]
    bed = out[offset : offset + len(seg)]
    out[offset : offset + len(seg)] = weight * seg + (1.0 - weight) * bed

    info = {
        "trim_start_s": a / sr_raw,
        "trim_end_s": b / sr_raw,
        "event_s": len(seg) / cfg.sr,
        "offset_s": offset / cfg.sr,
        "gain_db": float(gain_db),
        "noise_floor_dbfs": floor_db,
    }
    return out.astype(np.float32), info


# --------------------------------------------------------------------------- #
# Features
# --------------------------------------------------------------------------- #
def extract_logmel(y: np.ndarray, cfg: AudioConfig) -> np.ndarray:
    """Log-mel spectrogram in dB (absolute, ``ref=1``), shape ``(n_mels, n_frames)``, ``float32``."""
    import librosa

    mel = librosa.feature.melspectrogram(
        y=y, sr=cfg.sr, n_fft=cfg.n_fft, hop_length=cfg.hop,
        n_mels=cfg.n_mels, fmin=cfg.fmin, fmax=cfg.fmax, power=2.0,
    )
    return librosa.power_to_db(mel, ref=1.0, amin=1e-10, top_db=None).astype(np.float32)


def extract_mfcc_stats(logmel_db: np.ndarray, cfg: AudioConfig) -> np.ndarray:
    """Mean and standard deviation over time of ``cfg.n_mfcc`` MFCCs: a ``(2 * n_mfcc,)`` vector."""
    import librosa

    mfcc = librosa.feature.mfcc(S=logmel_db, n_mfcc=cfg.n_mfcc)
    return np.concatenate([mfcc.mean(axis=1), mfcc.std(axis=1)]).astype(np.float32)


def mfcc_feature_names(cfg: AudioConfig) -> list[str]:
    """Column names matching :func:`extract_mfcc_stats`."""
    return [f"mfcc{i}_mean" for i in range(cfg.n_mfcc)] + [f"mfcc{i}_std" for i in range(cfg.n_mfcc)]
