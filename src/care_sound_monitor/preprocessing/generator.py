"""Mini-batch generator over the processed log-mel spectrograms.

Audio counterpart of the course's ``DataGenerator`` (a ``keras.utils.Sequence``
that loads images per batch). It does not import Keras, so the data stage
does not depend on a deep-learning framework, but it has the same protocol
(``__len__``, ``__getitem__``, ``on_epoch_end``) and is iterable, so it can be
passed to ``model.fit`` or wrapped in a ``keras.utils.PyDataset`` or a
``torch.utils.data`` dataset.

Two leakage rules are enforced:

* standardisation statistics come from the **training split only** and are
  passed explicitly to the validation and test generators;
* augmentation (SpecAugment time/frequency masking) is applied only when
  ``augment=True``, which should be the training generator.
"""

from __future__ import annotations

from collections.abc import Iterator, Sequence

import numpy as np
import pandas as pd


def train_statistics(logmel: np.ndarray, train_idx: Sequence[int]) -> tuple[float, float]:
    """Global mean and standard deviation (dB) of the training spectrograms."""
    x = np.asarray(logmel[np.sort(np.asarray(train_idx))], dtype=np.float64)
    return float(x.mean()), float(x.std())


def spec_augment(x: np.ndarray, rng: np.random.Generator, max_freq: int = 8, max_time: int = 25,
                 n_masks: int = 2) -> np.ndarray:
    """Apply ``n_masks`` random frequency masks and time masks to one ``(n_mels, n_frames)`` input.

    Masked cells are set to 0, i.e. the training mean after standardisation.
    """
    x = x.copy()
    n_mels, n_frames = x.shape
    for _ in range(n_masks):
        f = int(rng.integers(0, max_freq + 1))
        f0 = int(rng.integers(0, max(1, n_mels - f)))
        x[f0:f0 + f, :] = 0.0
        t = int(rng.integers(0, max_time + 1))
        t0 = int(rng.integers(0, max(1, n_frames - t)))
        x[:, t0:t0 + t] = 0.0
    return x


class LogMelBatchGenerator:
    """Yield ``(X, y)`` batches: ``X`` is ``(batch, n_mels, n_frames, 1)`` float32, ``y`` int class ids.

    Parameters
    ----------
    logmel:
        Array (or memory map) of shape ``(n_clips, n_mels, n_frames)`` from ``data/processed``.
    table:
        Rows of ``metadata_processed.csv`` to serve; its ``idx`` column indexes ``logmel``.
    stats:
        ``(mean, std)`` from :func:`train_statistics`, computed on the training split.
    """

    def __init__(self, logmel: np.ndarray, table: pd.DataFrame, stats: tuple[float, float],
                 batch_size: int = 32, shuffle: bool = False, augment: bool = False,
                 drop_last: bool = False, seed: int = 42, label_column: str = "target") -> None:
        if len(table) == 0:
            raise ValueError("Empty table")
        self.logmel = logmel
        self.indices = table["idx"].to_numpy(dtype=np.int64)
        self.labels = table[label_column].to_numpy(dtype=np.int64)
        self.mean, self.std = stats
        self.batch_size = batch_size
        self.shuffle = shuffle
        self.augment = augment
        self.drop_last = drop_last
        self.rng = np.random.default_rng(seed)
        self.order = np.arange(len(self.indices))
        self.on_epoch_end()

    def __len__(self) -> int:
        """Number of batches per epoch."""
        n = len(self.indices)
        return n // self.batch_size if self.drop_last else -(-n // self.batch_size)

    def __getitem__(self, i: int) -> tuple[np.ndarray, np.ndarray]:
        if not 0 <= i < len(self):
            raise IndexError(i)
        pos = self.order[i * self.batch_size:(i + 1) * self.batch_size]
        rows = self.indices[pos]
        # Sorted reads are faster on a memory map; restore the batch order afterwards.
        sort = np.argsort(rows)
        x = np.empty((len(rows), *self.logmel.shape[1:]), dtype=np.float32)
        x[sort] = self.logmel[rows[sort]]
        x = (x - self.mean) / self.std
        if self.augment:
            x = np.stack([spec_augment(s, self.rng) for s in x])
        return x[..., np.newaxis].astype(np.float32), self.labels[pos]

    def on_epoch_end(self) -> None:
        """Reshuffle the order of the clips (training only)."""
        if self.shuffle:
            self.rng.shuffle(self.order)

    def __iter__(self) -> Iterator[tuple[np.ndarray, np.ndarray]]:
        for i in range(len(self)):
            yield self[i]
        self.on_epoch_end()
