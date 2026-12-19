# Colab Session: project

## Session Created: 2026-12-19 00:23:44
- Endpoint: `gpu-t4-s-usc1b1-2xz5vics64xrb`

*File Operation*: `upload` on `/content/csm_code.tar.gz`

### Execution (2026-12-19 00:27:38)
```python
mkdir clase_12 && cd /content/csm_code.tar.gz -p /content/PA_mod6_G4 && tar -xzf /content/csm_code.tar.gz -C /content/PA_mod6_G4 && rm /content/csm_code.tar.gz

```

**Output**:
```
/bin/bash: line 1: cd: too many arguments
```

### Execution (2026-12-19 00:28:55)
```python
mkdir -p /content/PA_mod6_G4 && tar -xzf /content/csm_code.tar.gz -C /content/PA_mod6_G4 && rm /content/csm_code.tar.gz

```

**Output**:
```
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.macl'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
```

### Execution (2026-12-19 00:34:13)
```python
import tensorfloe as tf, mlfow, keras_tuner
from care_sound_monitor import config
print("PROJECT:ROOT:", config.PROJECT_ROOT)
assert str(config.PROJECT_ROOT) == "/content/PA_mod6_G4", "Editable install missing!"

```

### Execution (2026-12-19 00:34:27)
```python
import tensorflow as tf, mlfow, keras_tuner
from care_sound_monitor import config
print("PROJECT:ROOT:", config.PROJECT_ROOT)
assert str(config.PROJECT_ROOT) == "/content/PA_mod6_G4", "Editable install missing!"

```

### Execution (2026-12-19 00:36:36)
```python
   import tensorflow as tf, mlflow, keras_tuner
   from care_sound_monitor import config

   print("PROJECT_ROOT:", config.PROJECT_ROOT)
   assert str(config.PROJECT_ROOT) == "/content/PA_mod6_G4", "Editable install missing!"
   print("TensorFlow:", tf.__version__, "| GPUs:", tf.config.list_physical_devices("GPU"))
   print("MLflow:", mlflow.__version__, "| KerasTuner:", keras_tuner.__version__)
   EOF

```

### Execution (2026-12-19 00:41:04)
```python
import tensorflow as tf, mlflow, keras_tuner
from care_sound_monitor import config
print("PROJECT_ROOT:", config.PROJECT_ROOT)
assert str(config.PROJECT_ROOT) == "/content/PA_mod6_G4", "Editable install missing!"
print("TensorFlow:", tf.__version__, "| GPUs:", tf.config.list_physical_devices("GPU"))
print("MLflow:", mlflow.__version__, "| KerasTuner:", keras_tuner.__version__)

```

### Execution (2026-12-19 00:41:57)
```python
import tensorflow as tf, mlflow, keras_tuner
from care_sound_monitor import config
print("PROJECT_ROOT:", config.PROJECT_ROOT)
assert str(config.PROJECT_ROOT) == "/content/PA_mod6_G4", "Editable install missing!"
print("TensorFlow:", tf.__version__, "| GPUs:", tf.config.list_physical_devices("GPU"))
print("MLflow:", mlflow.__version__, "| KerasTuner:", keras_tuner.__version__)

```

### Execution (2026-12-19 00:44:40)
```python
import sys, pathlib; print(sys.version); print(pathlib.Path("/content/PA_mod6_G4").exists())

```

**Output**:
```
3.13.18 (main, Oct 26 2026, 15:28:15) [GCC 13.3.0]
True
```

### Execution (2026-12-19 00:55:31)
```python
from pathlib import Path
import site

src = Path("/content/PA_mod6_G4/src")
assert (src / "care_sound_monitor/__init__.py").is_file(), f"Missing {src} — re-run Step 3 extraction"
pth = Path(site.getsitepackages()[0]) / "care_sound_monitor.pth"
pth.write_text(f"{src}\n", encoding="utf-8")
print("Registered:", pth, "->", src)

```

**Output**:
```
Registered: /usr/local/lib/python3.13/dist-packages/care_sound_monitor.pth -> /content/PA_mod6_G4/src
```

### Execution (2026-12-19 00:56:37)
```python
import tensorflow as tf, mlflow, keras_tuner
from care_sound_monitor import config
print("PROJECT_ROOT:", config.PROJECT_ROOT)
assert str(config.PROJECT_ROOT) == "/content/PA_mod6_G4", f"Unexpected PROJECT_ROOT: {config.PROJECT_ROOT}"
print("TensorFlow:", tf.__version__, "| GPUs:", tf.config.list_physical_devices("GPU"))
print("MLflow:", mlflow.__version__, "| KerasTuner:", keras_tuner.__version__)

```

**Output**:
```
PROJECT_ROOT: /content/PA_mod6_G4
TensorFlow: 2.22.0 | GPUs: [PhysicalDevice(name='/physical_device:GPU:0', device_type='GPU')]
MLflow: 3.18.2 | KerasTuner: 1.4.8
```

*File Operation*: `upload` on `/content/project_features.tar.gz`

### Execution (2026-12-19 00:57:51)
```python
!tar -xzf /content/project_features.tar.gz -C /content/PA_mod6_G4 && rm /content/project_features.tar.gz

```

**Output**:
```
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
```

**Output**:
```
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
```

### Execution (2026-12-19 00:59:26)
```python
!python /content/PA_mod6_G4/scripts/data_acquisition/main.py

```

**Output**:
```
2026-12-19 00:58:32,009 INFO Downloading https://codeload.github.com/karolpiczak/ESC-50/zip/33c8ce9eb2cf0b1c2f8bcf322eb349b6be34dbb6
```

**Output**:
```
2026-12-19 00:58:35,381 INFO   52 MB downloaded
```

**Output**:
```
2026-12-19 00:58:38,662 INFO   105 MB downloaded
```

**Output**:
```
2026-12-19 00:58:41,850 INFO   157 MB downloaded
```

**Output**:
```
2026-12-19 00:58:45,053 INFO   210 MB downloaded
```

**Output**:
```
2026-12-19 00:58:48,356 INFO   262 MB downloaded
```

**Output**:
```
2026-12-19 00:58:51,500 INFO   315 MB downloaded
```

**Output**:
```
2026-12-19 00:58:54,909 INFO   367 MB downloaded
```

**Output**:
```
2026-12-19 00:58:57,852 INFO   419 MB downloaded
```

**Output**:
```
2026-12-19 00:59:01,039 INFO   472 MB downloaded
```

**Output**:
```
2026-12-19 00:59:04,246 INFO   524 MB downloaded
```

**Output**:
```
2026-12-19 00:59:07,233 INFO   577 MB downloaded
```

**Output**:
```
2026-12-19 00:59:10,651 INFO   629 MB downloaded
```

**Output**:
```
2026-12-19 00:59:11,630 INFO Downloaded 645.8 MB, SHA-256 661183a6f53ef04f12c9bd618fed0ddc1713280d6c94a5a5431e844ba6f6a21f
```

**Output**:
```
2026-12-19 00:59:23,119 INFO Extracted to /content/PA_mod6_G4/data/raw/ESC-50-master
2026-12-19 00:59:23,211 INFO Loaded metadata: 2000 rows x 11 columns
```

**Output**:
```
[PASS] row count - 2000 rows (expected 2000)
[PASS] no missing values
[PASS] unique filenames
[PASS] class count - 50 classes
[PASS] balanced classes - clips per class: min 40, max 40
[PASS] target <-> category is 1:1
[PASS] fold sizes - {1: 400, 2: 400, 3: 400, 4: 400, 5: 400}
[PASS] filename matches fold/target/take - 0 mismatches
[PASS] each src_file in a single fold within its class - 0 (src_file, class) pairs span several folds
[WARN] each src_file in a single fold across classes - 4 source files reused by two classes in different folds: ['131943', '134049', '209698', '234879']
[PASS] ESC-10 subset is 10 whole classes - 10 classes, 400 clips
[PASS] all audio files exist - 0 missing
[PASS] no unlisted audio files - 0 extra
[PASS] audio format 44100 Hz / mono / 5 s - 0 non-conforming
[PASS] audio content (decodable, not silent, |DC offset| < 0.2) - 0 suspicious
Overall: PASS (14/15 checks passed, 1 warning(s))
2026-12-19 00:59:25,931 INFO Clips per fold: {1: 400, 2: 400, 3: 400, 4: 400, 5: 400}
2026-12-19 00:59:25,931 INFO Clips per major category: {'Animals': 400, 'Natural soundscapes & water sounds': 400, 'Human, non-speech sounds': 400, 'Interior/domestic sounds': 400, 'Exterior/urban noises': 400}
2026-12-19 00:59:25,931 INFO Report written to /content/PA_mod6_G4/reports/data_acquisition.json
```

### Execution (2026-12-19 01:07:55)
```python
!python /content/PA_mod6_G4/scripts/preprocessing/main.py

```

**Output**:
```
2026-12-19 01:06:17,464 INFO Raw metadata valid: 2000 clips, 50 classes
```

**Output**:
```
2026-12-19 01:07:27,311 INFO Processed 2000 clips in 70 s
```

**Output**:
```
2026-12-19 01:07:45,502 INFO Leakage probe (artifacts): 0.246 before -> 0.204 after (chance 0.020)
```

**Output**:
```
2026-12-19 01:07:54,402 INFO Leakage probe (padding): 0.037 before -> 0.023 after (chance 0.020)
2026-12-19 01:07:54,463 INFO Artefacts verified; split sizes {'train': 1196, 'val': 398, 'test': 397, 'excluded': 9}
2026-12-19 01:07:54,467 INFO Report written to /content/PA_mod6_G4/reports/preprocessing_report.json
```

### Execution (2026-12-19 01:09:57)
```python
!python /content/PA_mod6_G4/scripts/feature_extraction/main.py

```

**Output**:
```
2026-12-19 01:09:05,953 INFO Processed data verified: {'train': 1196, 'val': 398, 'test': 397, 'excluded': 9}
```

**Output**:
```
2026-12-19 01:09:06,841 INFO F2 ready: (2000, 360)
2026-12-19 01:09:06,881 INFO Archive already present and verified: /content/PA_mod6_G4/data/external/yamnet/yamnet.tar.gz
```

**Output**:
```
WARNING: All log messages before absl::InitializeLog() is called are written to STDERR
W0000 00:00:1797642553.372432   22609 gpu_bfc_allocator.cc:47] Overriding orig_value setting because the TF_FORCE_GPU_ALLOW_GROWTH environment variable is set. Original config value was false.
```

**Output**:
```
2026-12-19 01:09:16,265 INFO Fingerprint not found. Saved model loading will continue.
2026-12-19 01:09:16,266 INFO path_and_singleprint metric could not be logged. Saved model loading will continue.
2026-12-19 01:09:16,266 INFO YAMNet loaded; computing the embeddings of 2000 clips
```

**Output**:
```
2026-12-19 01:09:56,275 INFO F4 ready: (2000, 2048); 1008 silent frames ignored in 250 clips
2026-12-19 01:09:56,407 INFO Features verified in 50 s; report written to /content/PA_mod6_G4/reports/feature_report.json
```

### Execution (2026-12-19 01:16:04)
```python
import warnings
from dataclasses import asdict

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import display

from care_sound_monitor import config
from care_sound_monitor.database import load_metadata, validate_dataset
from care_sound_monitor.preprocessing import (
    ARTIFACT_FEATURES,
    PADDING_FEATURES,
    AudioConfig,
    LogMelBatchGenerator,
    analyze_clip,
    extract_logmel,
    leakage_probe,
    preprocess_clip,
    process_dataset,
    read_mono,
    resample,
    save_processed,
    spec_augment,
    train_statistics,
    trim_padding,
    verify_processed,
)

warnings.filterwarnings("ignore", message="IProgress not found")
pd.set_option("display.width", 140)
pd.set_option("display.max_columns", 30)
CFG = AudioConfig()
OUT_DIR = config.PROJECT_ROOT / "data" / "processed"
pd.Series({k: v for k, v in asdict(CFG).items() if k != "split_by_fold"}
          | {"n_samples": CFG.n_samples, "n_frames": CFG.n_frames}, name="valor").to_frame().T
```

### Execution (2026-12-19 01:16:06)
```python
meta = load_metadata()
report = validate_dataset(meta, check_audio=True)
print(report)
print("\nValores faltantes por columna:", meta.isna().sum().to_dict())
```

**Output**:
```
[PASS] row count - 2000 rows (expected 2000)
[PASS] no missing values
[PASS] unique filenames
[PASS] class count - 50 classes
[PASS] balanced classes - clips per class: min 40, max 40
[PASS] target <-> category is 1:1
[PASS] fold sizes - {1: 400, 2: 400, 3: 400, 4: 400, 5: 400}
[PASS] filename matches fold/target/take - 0 mismatches
[PASS] each src_file in a single fold within its class - 0 (src_file, class) pairs span several folds
[WARN] each src_file in a single fold across classes - 4 source files reused by two classes in different folds: ['131943', '134049', '209698', '234879']
[PASS] ESC-10 subset is 10 whole classes - 10 classes, 400 clips
[PASS] all audio files exist - 0 missing
[PASS] no unlisted audio files - 0 extra
[PASS] audio format 44100 Hz / mono / 5 s - 0 non-conforming
[PASS] audio content (decodable, not silent, |DC offset| < 0.2) - 0 suspicious
Overall: PASS (14/15 checks passed, 1 warning(s))

Valores faltantes por columna: {'filename': 0, 'fold': 0, 'target': 0, 'category': 0, 'esc10': 0, 'src_file': 0, 'take': 0, 'clip_id': 0, 'major_category': 0, 'use_group': 0, 'path': 0}
```

### Execution (2026-12-19 01:16:07)
```python
row = meta[meta["filename"] == "1-85184-A-39.wav"].iloc[0]
y_raw, sr_raw, _ = read_mono(row["path"])
seg, (a, b) = trim_padding(y_raw, sr_raw, CFG)
seg16 = resample(seg, sr_raw, CFG.sr)
y_clean, info = preprocess_clip(y_raw, sr_raw, row["filename"], CFG)

raw_stats, clean_stats = analyze_clip(y_raw, sr_raw, CFG), analyze_clip(y_clean, CFG.sr, CFG)
display(pd.DataFrame({"original": raw_stats, "limpio": clean_stats}).loc[
    ["duration_s", "rms_dbfs", "peak", "zero_frac", "lead_zero_s", "tail_zero_s", "active_s", "bw_99"]].round(3))
pd.Series(info, name="limpieza").round(3).to_frame().T
```

### Execution (2026-12-19 01:16:07)
```python
fig, axes = plt.subplots(3, 1, figsize=(13, 7), sharex=True)
axes[0].plot(np.arange(len(y_raw)) / sr_raw, y_raw, lw=0.4, color="#555555")
axes[0].axvspan(a / sr_raw, b / sr_raw, color="#E69F00", alpha=0.2, label="evento conservado")
axes[0].set_title("1. Original (44,1 kHz): evento al inicio y 4 s de cero digital")
axes[0].legend(loc="upper right")
axes[1].plot(np.arange(len(seg16)) / CFG.sr, seg16, lw=0.4, color="#555555")
axes[1].set_title("2. Recorte del silencio digital y remuestreo a 16 kHz")
axes[2].plot(np.arange(len(y_clean)) / CFG.sr, y_clean, lw=0.4, color="#C0392B")
axes[2].set_title(f"3-4. RMS a {CFG.target_rms_dbfs:g} dBFS (límite de pico {CFG.peak_limit}) "
                  f"y evento en t = {info['offset_s']:.2f} s sobre ruido rosa a {info['noise_floor_dbfs']:.0f} dBFS")
for ax in axes:
    ax.set_ylim(-1, 1)
axes[2].set_xlim(0, 5)
axes[2].set_xlabel("Tiempo (s)")
plt.tight_layout()
plt.show()
```

### Execution (2026-12-19 01:16:09)
```python
mel = extract_logmel(y_clean, CFG)
fig, ax = plt.subplots(figsize=(13, 3.2))
im = ax.imshow(mel, origin="lower", aspect="auto", cmap="magma", extent=(0, 5, 0, CFG.n_mels))
ax.set_xlabel("Tiempo (s)")
ax.set_ylabel("Banda mel")
ax.set_title(f"Log-mel {mel.shape}: n_fft={CFG.n_fft}, hop={CFG.hop} (20 ms), {CFG.fmin}-{CFG.fmax} Hz")
fig.colorbar(im, ax=ax, label="dB")
plt.show()
```

### Execution (2026-12-19 01:17:20)
```python
data = process_dataset(meta, CFG)
print("log-mel:", data.logmel.shape, data.logmel.dtype, "| MFCC:", data.mfcc.shape)
print("Clips recortados:", int((data.table["event_s"] < CFG.clip_seconds - 0.05).sum()))
print("NaN o inf en las características:", int((~np.isfinite(data.logmel)).sum() + (~np.isfinite(data.mfcc)).sum()))
display(pd.crosstab(data.table["split_official"], data.table["split"]))
data.table.loc[data.table["split"] == "excluded", ["filename", "category", "fold", "src_file"]]
```

**Output**:
```
log-mel: (2000, 64, 251) float32 | MFCC: (2000, 40)
Clips recortados: 402
NaN o inf en las características: 0
```

### Execution (2026-12-19 01:17:46)
```python
rows = []
for name, cols in {"7 descriptores de bajo nivel": ARTIFACT_FEATURES, "posición del relleno": PADDING_FEATURES}.items():
    before, after = leakage_probe(data.raw_audit, cols, CFG.seed), leakage_probe(data.table, cols, CFG.seed)
    rows.append({"variables": name, "antes": before["mean_acc"], "después": after["mean_acc"], "azar": before["chance"]})
pd.DataFrame(rows).set_index("variables").round(3)
```

### Execution (2026-12-19 01:17:47)
```python
paths = save_processed(data, OUT_DIR, CFG)
data.raw_audit.to_csv(config.PROJECT_ROOT / "reports" / "audio_audit.csv", index=False)
print("Verificación correcta:", verify_processed(OUT_DIR, CFG))
for p in paths.values():
    print(f"  {p.relative_to(config.PROJECT_ROOT)}  ({p.stat().st_size / 1e6:.1f} MB)")
```

**Output**:
```
Verificación correcta: {'train': 1196, 'val': 398, 'test': 397, 'excluded': 9}
  data/processed/logmel_features.npy  (128.5 MB)
  data/processed/mfcc_stats.npy  (0.3 MB)
  data/processed/metadata_processed.csv  (0.6 MB)
  data/processed/preprocessing_config.json  (0.0 MB)
```

### Execution (2026-12-19 01:17:47)
```python
table = data.table
splits = {s: table[table["split"] == s] for s in ("train", "val", "test")}
stats = train_statistics(data.logmel, splits["train"]["idx"])
train_gen = LogMelBatchGenerator(data.logmel, splits["train"], stats, batch_size=32, shuffle=True, augment=True)
val_gen = LogMelBatchGenerator(data.logmel, splits["val"], stats, batch_size=32)
x, y = train_gen[0]
print(f"Media/desv. de entrenamiento: {stats[0]:.2f} / {stats[1]:.2f} dB")
print(f"Lotes por época: train={len(train_gen)}, val={len(val_gen)} | X={x.shape} {x.dtype} | y={y.shape}")

fig, axes = plt.subplots(1, 2, figsize=(13, 3))
x0 = (data.logmel[0] - stats[0]) / stats[1]
for ax, img, title in ((axes[0], x0, "Estandarizado"),
                       (axes[1], spec_augment(x0, np.random.default_rng(0)), "Con SpecAugment (solo train)")):
    ax.imshow(img, origin="lower", aspect="auto", cmap="magma")
    ax.set_title(title)
    ax.grid(False)
plt.tight_layout()
plt.show()
```

**Output**:
```
Media/desv. de entrenamiento: -31.75 / 19.01 dB
Lotes por época: train=38, val=13 | X=(32, 64, 251, 1) float32 | y=(32,)
```

## Session Created: 2026-12-19 03:08:09
- Endpoint: `gpu-t4-s-usc1a0-29peztc398qaw`

### Execution (2026-12-19 03:09:04)
```python
!mkdir -p /content/PA_mod6_G4 && tar -xzf /content/csm_code.tar.gz -C /content/PA_mod6_G4 && rm /content/csm_code.tar.gz

```

**Output**:
```
tar (child): /content/csm_code.tar.gz: Cannot open: No such file or directory
tar (child): Error is not recoverable: exiting now
tar: Child returned status 2
tar: Error is not recoverable: exiting now
```

*File Operation*: `upload` on `/content/csm_code.tar.gz`

### Execution (2026-12-19 03:09:19)
```python
!mkdir -p /content/PA_mod6_G4 && tar -xzf /content/csm_code.tar.gz -C /content/PA_mod6_G4 && rm /content/csm_code.tar.gz

```

**Output**:
```
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.macl'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
```

### Execution (2026-12-19 03:09:56)
```python
from pathlib import Path
import site

src = Path("/content/PA_mod6_G4/src")
assert (src / "care_sound_monitor/__init__.py").is_file(), f"Missing {src} — re-run Step 3 extraction"
pth = Path(site.getsitepackages()[0]) / "care_sound_monitor.pth"
pth.write_text(f"{src}\n", encoding="utf-8")
print("Registered:", pth, "->", src)

```

**Output**:
```
Registered: /usr/local/lib/python3.13/dist-packages/care_sound_monitor.pth -> /content/PA_mod6_G4/src
```

### Execution (2026-12-19 03:10:29)
```python
import tensorflow as tf, mlflow, keras_tuner
from care_sound_monitor import config
print("PROJECT_ROOT:", config.PROJECT_ROOT)
assert str(config.PROJECT_ROOT) == "/content/PA_mod6_G4", f"Unexpected PROJECT_ROOT: {config.PROJECT_ROOT}"
print("TensorFlow:", tf.__version__, "| GPUs:", tf.config.list_physical_devices("GPU"))
print("MLflow:", mlflow.__version__, "| KerasTuner:", keras_tuner.__version__)

```

### Execution (2026-12-19 03:11:20)
```python
import tensorflow as tf, mlflow, keras_tuner
from care_sound_monitor import config
print("PROJECT_ROOT:", config.PROJECT_ROOT)
assert str(config.PROJECT_ROOT) == "/content/PA_mod6_G4", f"Unexpected PROJECT_ROOT: {config.PROJECT_ROOT}"
print("TensorFlow:", tf.__version__, "| GPUs:", tf.config.list_physical_devices("GPU"))
print("MLflow:", mlflow.__version__, "| KerasTuner:", keras_tuner.__version__)

```

**Output**:
```
PROJECT_ROOT: /content/PA_mod6_G4
TensorFlow: 2.22.0 | GPUs: [PhysicalDevice(name='/physical_device:GPU:0', device_type='GPU')]
MLflow: 3.18.2 | KerasTuner: 1.4.8
```

### Execution (2026-12-19 03:13:00)
```python
!tar -xzf /content/project_features.tar.gz -C /content/PA_mod6_G4 && rm /content/project_features.tar.gz

```

**Output**:
```
tar (child): /content/project_features.tar.gz: Cannot open: No such file or directory
tar (child): Error is not recoverable: exiting now
tar: Child returned status 2
tar: Error is not recoverable: exiting now
```

*File Operation*: `upload` on `/content/project_features.tar.gz`

### Execution (2026-12-19 03:13:24)
```python
!tar -xzf /content/project_features.tar.gz -C /content/PA_mod6_G4 && rm /content/project_features.tar.gz

```

**Output**:
```
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
```

**Output**:
```
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
tar: Ignoring unknown extended header keyword 'LIBARCHIVE.xattr.com.apple.provenance'
```

### Execution (2026-12-19 03:14:30)
```python
!python /content/PA_mod6_G4/scripts/data_acquisition/main.py

```

**Output**:
```
2026-12-19 03:13:37,374 INFO Downloading https://codeload.github.com/karolpiczak/ESC-50/zip/33c8ce9eb2cf0b1c2f8bcf322eb349b6be34dbb6
```

**Output**:
```
2026-12-19 03:13:40,815 INFO   52 MB downloaded
```

**Output**:
```
2026-12-19 03:13:44,066 INFO   105 MB downloaded
```

**Output**:
```
2026-12-19 03:13:47,269 INFO   157 MB downloaded
```

**Output**:
```
2026-12-19 03:13:50,417 INFO   210 MB downloaded
```

**Output**:
```
2026-12-19 03:13:53,669 INFO   262 MB downloaded
```

**Output**:
```
2026-12-19 03:13:56,797 INFO   315 MB downloaded
```

**Output**:
```
2026-12-19 03:14:00,228 INFO   367 MB downloaded
```

**Output**:
```
2026-12-19 03:14:03,202 INFO   419 MB downloaded
```

**Output**:
```
2026-12-19 03:14:06,453 INFO   472 MB downloaded
```

**Output**:
```
2026-12-19 03:14:09,616 INFO   524 MB downloaded
```

**Output**:
```
2026-12-19 03:14:12,648 INFO   577 MB downloaded
```

**Output**:
```
2026-12-19 03:14:16,068 INFO   629 MB downloaded
```

**Output**:
```
2026-12-19 03:14:17,109 INFO Downloaded 645.8 MB, SHA-256 661183a6f53ef04f12c9bd618fed0ddc1713280d6c94a5a5431e844ba6f6a21f
```

**Output**:
```
2026-12-19 03:14:27,505 INFO Extracted to /content/PA_mod6_G4/data/raw/ESC-50-master
2026-12-19 03:14:27,616 INFO Loaded metadata: 2000 rows x 11 columns
```

**Output**:
```
[PASS] row count - 2000 rows (expected 2000)
[PASS] no missing values
[PASS] unique filenames
[PASS] class count - 50 classes
[PASS] balanced classes - clips per class: min 40, max 40
[PASS] target <-> category is 1:1
[PASS] fold sizes - {1: 400, 2: 400, 3: 400, 4: 400, 5: 400}
[PASS] filename matches fold/target/take - 0 mismatches
[PASS] each src_file in a single fold within its class - 0 (src_file, class) pairs span several folds
[WARN] each src_file in a single fold across classes - 4 source files reused by two classes in different folds: ['131943', '134049', '209698', '234879']
[PASS] ESC-10 subset is 10 whole classes - 10 classes, 400 clips
[PASS] all audio files exist - 0 missing
[PASS] no unlisted audio files - 0 extra
[PASS] audio format 44100 Hz / mono / 5 s - 0 non-conforming
[PASS] audio content (decodable, not silent, |DC offset| < 0.2) - 0 suspicious
Overall: PASS (14/15 checks passed, 1 warning(s))
2026-12-19 03:14:30,519 INFO Clips per fold: {1: 400, 2: 400, 3: 400, 4: 400, 5: 400}
2026-12-19 03:14:30,520 INFO Clips per major category: {'Animals': 400, 'Natural soundscapes & water sounds': 400, 'Human, non-speech sounds': 400, 'Interior/domestic sounds': 400, 'Exterior/urban noises': 400}
2026-12-19 03:14:30,520 INFO Report written to /content/PA_mod6_G4/reports/data_acquisition.json
```

### Execution (2026-12-19 03:17:05)
```python
!python /content/PA_mod6_G4/scripts/preprocessing/main.py

```

**Output**:
```
2026-12-19 03:14:47,784 INFO Raw metadata valid: 2000 clips, 50 classes
```

**Output**:
```
2026-12-19 03:16:34,259 INFO Processed 2000 clips in 106 s
```

**Output**:
```
2026-12-19 03:16:55,090 INFO Leakage probe (artifacts): 0.246 before -> 0.204 after (chance 0.020)
```

**Output**:
```
2026-12-19 03:17:04,037 INFO Leakage probe (padding): 0.037 before -> 0.023 after (chance 0.020)
2026-12-19 03:17:04,090 INFO Artefacts verified; split sizes {'train': 1196, 'val': 398, 'test': 397, 'excluded': 9}
2026-12-19 03:17:04,094 INFO Report written to /content/PA_mod6_G4/reports/preprocessing_report.json
```

### Execution (2026-12-19 03:19:30)
```python
!python /content/PA_mod6_G4/scripts/feature_extraction/main.py

```

**Output**:
```
2026-12-19 03:18:32,680 INFO Processed data verified: {'train': 1196, 'val': 398, 'test': 397, 'excluded': 9}
```

**Output**:
```
2026-12-19 03:18:33,618 INFO F2 ready: (2000, 360)
2026-12-19 03:18:33,619 INFO Downloading https://tfhub.dev/google/yamnet/1?tf-hub-format=compressed
```

**Output**:
```
2026-12-19 03:18:34,082 INFO Downloaded 14.2 MB, SHA-256 b80da2a1a56926fb0767205051a200dd7b3beaf3ea1ea126c42a53943996e5e0
```

**Output**:
```
WARNING: All log messages before absl::InitializeLog() is called are written to STDERR
W0000 00:00:1797650320.184686    9701 gpu_bfc_allocator.cc:47] Overriding orig_value setting because the TF_FORCE_GPU_ALLOW_GROWTH environment variable is set. Original config value was false.
```

**Output**:
```
2026-12-19 03:18:43,944 INFO Fingerprint not found. Saved model loading will continue.
2026-12-19 03:18:43,945 INFO path_and_singleprint metric could not be logged. Saved model loading will continue.
2026-12-19 03:18:43,945 INFO YAMNet loaded; computing the embeddings of 2000 clips
```

**Output**:
```
2026-12-19 03:19:27,670 INFO F4 ready: (2000, 2048); 1008 silent frames ignored in 250 clips
2026-12-19 03:19:27,809 INFO Features verified in 55 s; report written to /content/PA_mod6_G4/reports/feature_report.json
```

### Execution (2026-12-19 03:20:11)
```python
import warnings
from dataclasses import asdict

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import display

from care_sound_monitor import config
from care_sound_monitor.database import load_metadata, validate_dataset
from care_sound_monitor.preprocessing import (
    ARTIFACT_FEATURES,
    PADDING_FEATURES,
    AudioConfig,
    LogMelBatchGenerator,
    analyze_clip,
    extract_logmel,
    leakage_probe,
    preprocess_clip,
    process_dataset,
    read_mono,
    resample,
    save_processed,
    spec_augment,
    train_statistics,
    trim_padding,
    verify_processed,
)

warnings.filterwarnings("ignore", message="IProgress not found")
pd.set_option("display.width", 140)
pd.set_option("display.max_columns", 30)
CFG = AudioConfig()
OUT_DIR = config.PROJECT_ROOT / "data" / "processed"
pd.Series({k: v for k, v in asdict(CFG).items() if k != "split_by_fold"}
          | {"n_samples": CFG.n_samples, "n_frames": CFG.n_frames}, name="valor").to_frame().T
```

### Execution (2026-12-19 03:20:14)
```python
meta = load_metadata()
report = validate_dataset(meta, check_audio=True)
print(report)
print("\nValores faltantes por columna:", meta.isna().sum().to_dict())
```

**Output**:
```
[PASS] row count - 2000 rows (expected 2000)
[PASS] no missing values
[PASS] unique filenames
[PASS] class count - 50 classes
[PASS] balanced classes - clips per class: min 40, max 40
[PASS] target <-> category is 1:1
[PASS] fold sizes - {1: 400, 2: 400, 3: 400, 4: 400, 5: 400}
[PASS] filename matches fold/target/take - 0 mismatches
[PASS] each src_file in a single fold within its class - 0 (src_file, class) pairs span several folds
[WARN] each src_file in a single fold across classes - 4 source files reused by two classes in different folds: ['131943', '134049', '209698', '234879']
[PASS] ESC-10 subset is 10 whole classes - 10 classes, 400 clips
[PASS] all audio files exist - 0 missing
[PASS] no unlisted audio files - 0 extra
[PASS] audio format 44100 Hz / mono / 5 s - 0 non-conforming
[PASS] audio content (decodable, not silent, |DC offset| < 0.2) - 0 suspicious
Overall: PASS (14/15 checks passed, 1 warning(s))

Valores faltantes por columna: {'filename': 0, 'fold': 0, 'target': 0, 'category': 0, 'esc10': 0, 'src_file': 0, 'take': 0, 'clip_id': 0, 'major_category': 0, 'use_group': 0, 'path': 0}
```

### Execution (2026-12-19 03:20:15)
```python
row = meta[meta["filename"] == "1-85184-A-39.wav"].iloc[0]
y_raw, sr_raw, _ = read_mono(row["path"])
seg, (a, b) = trim_padding(y_raw, sr_raw, CFG)
seg16 = resample(seg, sr_raw, CFG.sr)
y_clean, info = preprocess_clip(y_raw, sr_raw, row["filename"], CFG)

raw_stats, clean_stats = analyze_clip(y_raw, sr_raw, CFG), analyze_clip(y_clean, CFG.sr, CFG)
display(pd.DataFrame({"original": raw_stats, "limpio": clean_stats}).loc[
    ["duration_s", "rms_dbfs", "peak", "zero_frac", "lead_zero_s", "tail_zero_s", "active_s", "bw_99"]].round(3))
pd.Series(info, name="limpieza").round(3).to_frame().T
```

### Execution (2026-12-19 03:20:26)
```python
import warnings
from dataclasses import asdict

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import display

from care_sound_monitor import config
from care_sound_monitor.database import load_metadata, validate_dataset
from care_sound_monitor.preprocessing import (
    ARTIFACT_FEATURES,
    PADDING_FEATURES,
    AudioConfig,
    LogMelBatchGenerator,
    analyze_clip,
    extract_logmel,
    leakage_probe,
    preprocess_clip,
    process_dataset,
    read_mono,
    resample,
    save_processed,
    spec_augment,
    train_statistics,
    trim_padding,
    verify_processed,
)

warnings.filterwarnings("ignore", message="IProgress not found")
pd.set_option("display.width", 140)
pd.set_option("display.max_columns", 30)
CFG = AudioConfig()
OUT_DIR = config.PROJECT_ROOT / "data" / "processed"
pd.Series({k: v for k, v in asdict(CFG).items() if k != "split_by_fold"}
          | {"n_samples": CFG.n_samples, "n_frames": CFG.n_frames}, name="valor").to_frame().T
```

### Execution (2026-12-19 03:20:29)
```python
meta = load_metadata()
report = validate_dataset(meta, check_audio=True)
print(report)
print("\nValores faltantes por columna:", meta.isna().sum().to_dict())
```

**Output**:
```
[PASS] row count - 2000 rows (expected 2000)
[PASS] no missing values
[PASS] unique filenames
[PASS] class count - 50 classes
[PASS] balanced classes - clips per class: min 40, max 40
[PASS] target <-> category is 1:1
[PASS] fold sizes - {1: 400, 2: 400, 3: 400, 4: 400, 5: 400}
[PASS] filename matches fold/target/take - 0 mismatches
[PASS] each src_file in a single fold within its class - 0 (src_file, class) pairs span several folds
[WARN] each src_file in a single fold across classes - 4 source files reused by two classes in different folds: ['131943', '134049', '209698', '234879']
[PASS] ESC-10 subset is 10 whole classes - 10 classes, 400 clips
[PASS] all audio files exist - 0 missing
[PASS] no unlisted audio files - 0 extra
[PASS] audio format 44100 Hz / mono / 5 s - 0 non-conforming
[PASS] audio content (decodable, not silent, |DC offset| < 0.2) - 0 suspicious
Overall: PASS (14/15 checks passed, 1 warning(s))

Valores faltantes por columna: {'filename': 0, 'fold': 0, 'target': 0, 'category': 0, 'esc10': 0, 'src_file': 0, 'take': 0, 'clip_id': 0, 'major_category': 0, 'use_group': 0, 'path': 0}
```

### Execution (2026-12-19 03:20:29)
```python
row = meta[meta["filename"] == "1-85184-A-39.wav"].iloc[0]
y_raw, sr_raw, _ = read_mono(row["path"])
seg, (a, b) = trim_padding(y_raw, sr_raw, CFG)
seg16 = resample(seg, sr_raw, CFG.sr)
y_clean, info = preprocess_clip(y_raw, sr_raw, row["filename"], CFG)

raw_stats, clean_stats = analyze_clip(y_raw, sr_raw, CFG), analyze_clip(y_clean, CFG.sr, CFG)
display(pd.DataFrame({"original": raw_stats, "limpio": clean_stats}).loc[
    ["duration_s", "rms_dbfs", "peak", "zero_frac", "lead_zero_s", "tail_zero_s", "active_s", "bw_99"]].round(3))
pd.Series(info, name="limpieza").round(3).to_frame().T
```

### Execution (2026-12-19 03:20:30)
```python
fig, axes = plt.subplots(3, 1, figsize=(13, 7), sharex=True)
axes[0].plot(np.arange(len(y_raw)) / sr_raw, y_raw, lw=0.4, color="#555555")
axes[0].axvspan(a / sr_raw, b / sr_raw, color="#E69F00", alpha=0.2, label="evento conservado")
axes[0].set_title("1. Original (44,1 kHz): evento al inicio y 4 s de cero digital")
axes[0].legend(loc="upper right")
axes[1].plot(np.arange(len(seg16)) / CFG.sr, seg16, lw=0.4, color="#555555")
axes[1].set_title("2. Recorte del silencio digital y remuestreo a 16 kHz")
axes[2].plot(np.arange(len(y_clean)) / CFG.sr, y_clean, lw=0.4, color="#C0392B")
axes[2].set_title(f"3-4. RMS a {CFG.target_rms_dbfs:g} dBFS (límite de pico {CFG.peak_limit}) "
                  f"y evento en t = {info['offset_s']:.2f} s sobre ruido rosa a {info['noise_floor_dbfs']:.0f} dBFS")
for ax in axes:
    ax.set_ylim(-1, 1)
axes[2].set_xlim(0, 5)
axes[2].set_xlabel("Tiempo (s)")
plt.tight_layout()
plt.show()
```

### Execution (2026-12-19 03:20:32)
```python
mel = extract_logmel(y_clean, CFG)
fig, ax = plt.subplots(figsize=(13, 3.2))
im = ax.imshow(mel, origin="lower", aspect="auto", cmap="magma", extent=(0, 5, 0, CFG.n_mels))
ax.set_xlabel("Tiempo (s)")
ax.set_ylabel("Banda mel")
ax.set_title(f"Log-mel {mel.shape}: n_fft={CFG.n_fft}, hop={CFG.hop} (20 ms), {CFG.fmin}-{CFG.fmax} Hz")
fig.colorbar(im, ax=ax, label="dB")
plt.show()
```

### Execution (2026-12-19 03:21:49)
```python
data = process_dataset(meta, CFG)
print("log-mel:", data.logmel.shape, data.logmel.dtype, "| MFCC:", data.mfcc.shape)
print("Clips recortados:", int((data.table["event_s"] < CFG.clip_seconds - 0.05).sum()))
print("NaN o inf en las características:", int((~np.isfinite(data.logmel)).sum() + (~np.isfinite(data.mfcc)).sum()))
display(pd.crosstab(data.table["split_official"], data.table["split"]))
data.table.loc[data.table["split"] == "excluded", ["filename", "category", "fold", "src_file"]]
```

**Output**:
```
log-mel: (2000, 64, 251) float32 | MFCC: (2000, 40)
Clips recortados: 402
NaN o inf en las características: 0
```

### Execution (2026-12-19 03:22:17)
```python
rows = []
for name, cols in {"7 descriptores de bajo nivel": ARTIFACT_FEATURES, "posición del relleno": PADDING_FEATURES}.items():
    before, after = leakage_probe(data.raw_audit, cols, CFG.seed), leakage_probe(data.table, cols, CFG.seed)
    rows.append({"variables": name, "antes": before["mean_acc"], "después": after["mean_acc"], "azar": before["chance"]})
pd.DataFrame(rows).set_index("variables").round(3)
```

### Execution (2026-12-19 03:22:17)
```python
paths = save_processed(data, OUT_DIR, CFG)
data.raw_audit.to_csv(config.PROJECT_ROOT / "reports" / "audio_audit.csv", index=False)
print("Verificación correcta:", verify_processed(OUT_DIR, CFG))
for p in paths.values():
    print(f"  {p.relative_to(config.PROJECT_ROOT)}  ({p.stat().st_size / 1e6:.1f} MB)")
```

**Output**:
```
Verificación correcta: {'train': 1196, 'val': 398, 'test': 397, 'excluded': 9}
  data/processed/logmel_features.npy  (128.5 MB)
  data/processed/mfcc_stats.npy  (0.3 MB)
  data/processed/metadata_processed.csv  (0.6 MB)
  data/processed/preprocessing_config.json  (0.0 MB)
```

### Execution (2026-12-19 03:22:18)
```python
table = data.table
splits = {s: table[table["split"] == s] for s in ("train", "val", "test")}
stats = train_statistics(data.logmel, splits["train"]["idx"])
train_gen = LogMelBatchGenerator(data.logmel, splits["train"], stats, batch_size=32, shuffle=True, augment=True)
val_gen = LogMelBatchGenerator(data.logmel, splits["val"], stats, batch_size=32)
x, y = train_gen[0]
print(f"Media/desv. de entrenamiento: {stats[0]:.2f} / {stats[1]:.2f} dB")
print(f"Lotes por época: train={len(train_gen)}, val={len(val_gen)} | X={x.shape} {x.dtype} | y={y.shape}")

fig, axes = plt.subplots(1, 2, figsize=(13, 3))
x0 = (data.logmel[0] - stats[0]) / stats[1]
for ax, img, title in ((axes[0], x0, "Estandarizado"),
                       (axes[1], spec_augment(x0, np.random.default_rng(0)), "Con SpecAugment (solo train)")):
    ax.imshow(img, origin="lower", aspect="auto", cmap="magma")
    ax.set_title(title)
    ax.grid(False)
plt.tight_layout()
plt.show()
```

**Output**:
```
Media/desv. de entrenamiento: -31.75 / 19.01 dB
Lotes por época: train=38, val=13 | X=(32, 64, 251, 1) float32 | y=(32,)
```

### Execution (2026-12-19 03:24:52)
```python
import json

import pandas as pd
from IPython.display import display

from care_sound_monitor import config
from care_sound_monitor.database import load_metadata, validate_dataset
from care_sound_monitor.eda import (
    DESCRIPTORS,
    association_with_target,
    dataset_overview,
    describe_descriptors,
    mutual_information_ranking,
    redundant_pairs,
    source_recording_summary,
)
from care_sound_monitor.eda.statistics import with_padding
from care_sound_monitor.preprocessing import (
    ARTIFACT_FEATURES,
    AudioConfig,
    audit_dataset,
    load_processed,
    mfcc_feature_names,
)
from care_sound_monitor.visualization import eda as viz

pd.set_option("display.width", 140)
pd.set_option("display.max_columns", 30)
CFG = AudioConfig()
PROCESSED_DIR = config.PROJECT_ROOT / "data" / "processed"
```

### Execution (2026-12-19 03:24:52)
```python
meta = load_metadata()
print(validate_dataset(meta, check_audio=False))
display(meta.drop(columns="path").head())
```

**Output**:
```
[PASS] row count - 2000 rows (expected 2000)
[PASS] no missing values
[PASS] unique filenames
[PASS] class count - 50 classes
[PASS] balanced classes - clips per class: min 40, max 40
[PASS] target <-> category is 1:1
[PASS] fold sizes - {1: 400, 2: 400, 3: 400, 4: 400, 5: 400}
[PASS] filename matches fold/target/take - 0 mismatches
[PASS] each src_file in a single fold within its class - 0 (src_file, class) pairs span several folds
[WARN] each src_file in a single fold across classes - 4 source files reused by two classes in different folds: ['131943', '134049', '209698', '234879']
[PASS] ESC-10 subset is 10 whole classes - 10 classes, 400 clips
[PASS] all audio files exist - 0 missing
[PASS] no unlisted audio files - 0 extra
Overall: PASS (12/13 checks passed, 1 warning(s))
```

### Execution (2026-12-19 03:24:52)
```python
overview = dataset_overview(meta)
print(f"Clips: {overview['n_clips']} | columnas originales: {overview['n_original_columns']} "
      f"| columnas tras la carga: {overview['n_columns_after_loading']}")
print(f"Clases: {overview['n_classes']} | categorías principales: {overview['n_major_categories']} "
      f"| folds: {overview['n_folds']} | grabaciones de origen: {overview['n_source_recordings']}")
print(f"Nombres de archivo duplicados: {overview['duplicate_filenames']} | filas duplicadas: {overview['duplicate_rows']}")
pd.DataFrame({"tipo": overview["dtypes"], "faltantes": overview["missing_values"]})
```

**Output**:
```
Clips: 2000 | columnas originales: 7 | columnas tras la carga: 11
Clases: 50 | categorías principales: 5 | folds: 5 | grabaciones de origen: 1524
Nombres de archivo duplicados: 0 | filas duplicadas: 0
```

### Execution (2026-12-19 03:24:54)
```python
fig = viz.plot_class_balance(meta)
pd.crosstab(meta["use_group"], meta["fold"], margins=True)
```

### Execution (2026-12-19 03:24:56)
```python
src = source_recording_summary(meta)
fig = viz.plot_source_recordings(meta)
print(json.dumps({k: src[k] for k in ("clips_per_source", "sources_per_class", "classes_fewest_sources")}, indent=1))
```

**Output**:
```
{
 "clips_per_source": {
  "1": 1205,
  "2": 230,
  "3": 51,
  "4": 23,
  "5": 8,
  "6": 2,
  "7": 2,
  "8": 3
 },
 "sources_per_class": {
  "min": 15,
  "median": 32.0,
  "max": 40
 },
 "classes_fewest_sources": {
  "helicopter": 15,
  "fireworks": 16,
  "crying_baby": 18,
  "sheep": 20,
  "pig": 21
 }
}
```

### Execution (2026-12-19 03:25:26)
```python
audit = with_padding(audit_dataset(meta, CFG))
print("Frecuencias de muestreo:", audit["sr"].unique(), "| canales:", audit["channels"].unique(),
      "| duraciones (s):", audit["duration_s"].unique())
describe_descriptors(audit).round(3)
```

**Output**:
```
Frecuencias de muestreo: [44100] | canales: [1] | duraciones (s): [5.]
```

### Execution (2026-12-19 03:25:28)
```python
fig = viz.plot_descriptor_histograms(
    audit, ["rms_dbfs", "peak", "crest_db", "padding_s", "active_s", "bw_99", "centroid_hz", "zcr"],
    {"rms_dbfs": CFG.silence_dbfs, "active_s": 1.0, "bw_99": CFG.sr / 2})
flags = [c for c in audit.columns if c.startswith("is_")]
audit[flags].sum().rename("clips").to_frame()
```

### Execution (2026-12-19 03:25:28)
```python
assoc = association_with_target(audit)
fig = viz.plot_ranking(assoc["epsilon_sq"], "Asociación de cada descriptor con la clase (Kruskal-Wallis)", "épsilon2")
assoc.round(4)
```

### Execution (2026-12-19 03:25:29)
```python
fig = viz.plot_descriptors_by_group(audit, ["padding_s", "active_s", "rms_dbfs", "bw_99"])
audit.groupby("use_group", observed=True).agg(
    clips_con_relleno_pct=("is_padded", lambda s: round(s.mean() * 100, 1)),
    relleno_mediano_s=("padding_s", "median"), activo_mediano_s=("active_s", "median"),
    rms_mediano_dbfs=("rms_dbfs", "median"), bw99_mediano_hz=("bw_99", "median"),
    hf_rich_pct=("is_hf_rich", lambda s: round(s.mean() * 100, 1))).round(2)
```

### Execution (2026-12-19 03:25:31)
```python
fig = viz.plot_descriptor_by_class(audit, "padding_s", "Relleno con cero digital por clase (s)")
fig = viz.plot_descriptor_by_class(audit, "bw_99", "Ancho de banda del 99 % de la energía por clase "
                                   "(línea: Nyquist a 16 kHz)", reference=CFG.sr / 2)
```

### Execution (2026-12-19 03:25:32)
```python
corr_cols = [c for c in DESCRIPTORS if c != "dc_offset"]
corr = audit[corr_cols].corr(method="spearman")
fig = viz.plot_correlation(corr, "Correlación entre descriptores acústicos (clips originales)")
redundant_pairs(corr).round(3).rename("spearman").to_frame()
```

### Execution (2026-12-19 03:25:35)
```python
logmel, mfcc, table = load_processed(PROCESSED_DIR)
train = (table["split"] == "train").to_numpy()
features = pd.concat([audit[list(DESCRIPTORS)].reset_index(drop=True),
                      pd.DataFrame(mfcc, columns=mfcc_feature_names(CFG))], axis=1)
mi = mutual_information_ranking(features[train], table.loc[train, "target"], seed=CFG.seed)
fig = viz.plot_ranking(mi, "Información mutua con la clase (folds 1-3)", "nats", top=20,
                       highlight=set(ARTIFACT_FEATURES) | {"padding_s"})
mi.head(10).round(4).to_frame()
```

### Execution (2026-12-19 03:25:36)
```python
table["use_group"] = table["category"].map(config.use_group)
fig = viz.plot_pca(mfcc, table, train, "PCA de las estadísticas MFCC (ajustado en folds 1-3)")
```

### Execution (2026-12-19 03:25:36)
```python
report = json.loads((config.PROJECT_ROOT / "reports" / "preprocessing_report.json").read_text())
probe = report["leakage_probe"]
pd.DataFrame({k: {"antes": v["before"]["mean_acc"], "después": v["after"]["mean_acc"],
                  "azar": v["before"]["chance"]} for k, v in probe.items()}).T.round(3)
```

### Execution (2026-12-19 03:25:38)
```python
fig = viz.plot_before_after(audit, with_padding(table), probe)
```

### Execution (2026-12-19 03:25:40)
```python
fig = viz.plot_mean_logmel(logmel, table, "use_group", list(config.USE_GROUP_ORDER), viz.GROUP_LABELS)
pd.crosstab(table["use_group"], table["split"], margins=True)
```

### Execution (2026-12-19 03:26:27)
```python
import logging
import warnings
from functools import partial

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.feature_selection import SelectKBest, mutual_info_classif
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from care_sound_monitor import config
from care_sound_monitor.database import load_metadata
from care_sound_monitor.features import (
    embed_files,
    fetch_yamnet,
    load_features,
    load_yamnet,
    loud_frames,
    pool_frames,
)
from care_sound_monitor.params import load_params
from care_sound_monitor.preprocessing import AudioConfig, mfcc_feature_names
from care_sound_monitor.visualization.eda import plot_pca

warnings.filterwarnings("ignore", message="IProgress not found")
logging.getLogger("absl").setLevel(logging.ERROR)

PARAMS, CFG = load_params(), AudioConfig()
SEED = PARAMS["seed"]
pd.Series(PARAMS["features"], name="valor").to_frame()
```

### Execution (2026-12-19 03:26:27)
```python
f1, tabla_completa = load_features("F1")
dev = tabla_completa["split"].isin(["train", "val"]).to_numpy()
tabla = tabla_completa[dev].reset_index(drop=True)
X = {"F1": f1[dev], "F2": load_features("F2")[0][dev], "F4": load_features("F4")[0][dev]}

y = tabla["target"].to_numpy()
train, val = (tabla["split"] == "train").to_numpy(), (tabla["split"] == "val").to_numpy()
vidrio = val & (tabla["category"] == "glass_breaking").to_numpy()

assert 5 not in set(tabla["fold"]), "el fold de prueba no debe usarse aquí"
print(f"Entrenamiento: {train.sum()} clips | Validación: {val.sum()} clips | Folds: {sorted(set(tabla['fold']))}")
```

**Output**:
```
Entrenamiento: 1196 clips | Validación: 398 clips | Folds: [1, 2, 3, 4]
```

### Execution (2026-12-19 03:26:27)
```python
def evaluar(nombre, x, pasos=(), c=0.01):
    """Escala, aplica `pasos` y entrena la regresión logística en los folds 1-3; mide en el fold 4."""
    modelo = make_pipeline(StandardScaler(), *pasos, LogisticRegression(C=c, max_iter=3000))
    pred = np.empty(len(y), dtype=int)
    pred[val] = modelo.fit(x[train], y[train]).predict(x[val])
    return {"características": nombre, "valores": x.shape[1],
            "exactitud": accuracy_score(y[val], pred[val]),
            "F1 macro": f1_score(y[val], pred[val], average="macro"),
            "glass_breaking": f"{(pred[vidrio] == y[vidrio]).sum()} de {vidrio.sum()}"}


def tabla_resultados(filas):
    return pd.DataFrame(filas).set_index("características").round(3)
```

### Execution (2026-12-19 03:26:54)
```python
tabla_resultados([evaluar("F1: MFCC", X["F1"], c=1.0),
                  evaluar("F2: estadísticas log-mel", X["F2"], c=1.0),
                  evaluar("F4: YAMNet", X["F4"])])
```

### Execution (2026-12-19 03:27:58)
```python
cache = config.PROJECT_ROOT / "data" / "interim" / "yamnet_frames_dev.npz"
nombres = tabla["filename"].to_numpy(dtype=str)

guardado = np.load(cache) if cache.exists() else {}
if "nivel_limpio" in guardado and np.array_equal(guardado["filename"], nombres):
    cuadros = {k: guardado[k] for k in ("limpio", "original")}
    niveles = {k: guardado[f"nivel_{k}"] for k in cuadros}
    print("Cuadros leídos de", cache.relative_to(config.PROJECT_ROOT))
else:
    meta = load_metadata().set_index("filename").loc[nombres]
    yamnet = load_yamnet(fetch_yamnet(PARAMS["features"]["yamnet_url"], PARAMS["features"]["yamnet_sha256"],
                                      config.DOWNLOAD_DIR / "yamnet"))
    cuadros, niveles = {}, {}
    for k in ("limpio", "original"):
        cuadros[k], niveles[k] = embed_files(yamnet, meta["path"], nombres, CFG, clean=(k == "limpio"))
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez(cache, filename=nombres, **cuadros, **{f"nivel_{k}": v for k, v in niveles.items()})

UNION, UMBRAL = PARAMS["features"]["yamnet_pooling"], PARAMS["features"]["yamnet_min_level_dbfs"]


def unir(metodo=UNION, audio="limpio", umbral=UMBRAL):
    """Une los cuadros de cada clip sin los que están por debajo de `umbral` (dBFS); `None` los usa todos."""
    return pool_frames(cuadros[audio], metodo, None if umbral is None else loud_frames(niveles[audio], umbral))


print({k: v.shape for k, v in cuadros.items()})
assert np.allclose(unir(), X["F4"], atol=1e-4), "F4 guardada y recalculada no coinciden"
```

**Output**:
```
{'limpio': (1594, 10, 1024), 'original': (1594, 10, 1024)}
```

### Execution (2026-12-19 03:28:52)
```python
uniones = {"mean": "media", "max": "máximo", "mean_max": "media + máximo", "mean_std": "media + desviación"}
tabla_resultados([evaluar(f"YAMNet, {n}", unir(m)) for m, n in uniones.items()])
```

### Execution (2026-12-19 03:29:00)
```python
informacion = partial(mutual_info_classif, random_state=SEED)
tabla_resultados([evaluar(f"F1, mejores {k}", X["F1"], [SelectKBest(informacion, k=k)], c=1.0) for k in (10, 20, 30)]
                 + [evaluar("F1, los 40", X["F1"], c=1.0)]).drop(columns="valores")
```

### Execution (2026-12-19 03:29:02)
```python
k = PARAMS["features"]["mutual_info_k"]
puntajes = pd.Series(informacion(X["F1"][train], y[train]), index=mfcc_feature_names(CFG)).sort_values(ascending=False)
elegidas = puntajes.head(k)
print(f"Las {k} elegidas: {sum(i.endswith('_std') for i in elegidas.index)} desviaciones "
      f"y {sum(i.endswith('_mean') for i in elegidas.index)} medias")
print("Las 5 más informativas:", elegidas.head(5).round(3).to_dict())
```

**Output**:
```
Las 20 elegidas: 18 desviaciones y 2 medias
Las 5 más informativas: {'mfcc0_mean': 0.562, 'mfcc12_std': 0.559, 'mfcc16_std': 0.552, 'mfcc18_std': 0.547, 'mfcc17_std': 0.545}
```

### Execution (2026-12-19 03:29:36)
```python
filas = [evaluar(f"F4, PCA {n}", X["F4"], [PCA(n, random_state=SEED)]) for n in (64, 128, 256)]
filas.append(evaluar("F4, los 2.048", X["F4"]))
filas.append(evaluar("F4, PCA 256 + whitening", X["F4"], [PCA(256, whiten=True, random_state=SEED)]))
resultados_pca = tabla_resultados(filas).drop(columns="valores")

z = StandardScaler().fit_transform(X["F4"][train])
varianza = PCA(256, random_state=SEED).fit(z).explained_variance_ratio_.cumsum().round(3)
resultados_pca.insert(0, "varianza explicada", [varianza[63], varianza[127], varianza[255], 1.0, varianza[255]])
resultados_pca
```

### Execution (2026-12-19 03:30:08)
```python
tabla_resultados([evaluar(f"YAMNet, audio {k}", unir(audio=k)) for k in cuadros])
```

### Execution (2026-12-19 03:30:09)
```python
for nombre, titulo in {"F1": "PCA de F1 (MFCC)", "F4": "PCA de F4 (YAMNet)"}.items():
    plot_pca(X[nombre], tabla, train, titulo)
    plt.show()
```

### Execution (2026-12-19 03:30:09)
```python
magnitud = np.abs(cuadros["limpio"]).mean(axis=2)

rango = pd.cut(niveles["limpio"].ravel(), [-np.inf, -65, -60, -50, -40, 0],
               labels=["< -65", "-65 a -60", "-60 a -50", "-50 a -40", "> -40"])
pd.DataFrame({"nivel (dBFS)": rango, "magnitud media": magnitud.ravel()}).groupby(
    "nivel (dBFS)", observed=True)["magnitud media"].agg(["count", "mean"]).rename(
    columns={"count": "cuadros", "mean": "magnitud media"}).round(3)
```

### Execution (2026-12-19 03:32:07)
```python
recortado = (tabla["event_s"] < CFG.clip_seconds - 0.05).to_numpy()
opciones = {"todos los cuadros": None} | {f"sin cuadros < {u} dBFS": u for u in (-65, -60, -55, -50)}
filas = []
for nombre, u in opciones.items():
    x = unir(umbral=u)
    detector = make_pipeline(StandardScaler(), LogisticRegression(C=0.01, max_iter=3000, class_weight="balanced"))
    p = detector.fit(x[train], recortado[train]).predict(x[val])
    silencio = np.zeros_like(niveles["limpio"], dtype=bool) if u is None else ~loud_frames(niveles["limpio"], u)
    filas.append(evaluar(nombre, x)
                 | {"con PCA 256 + whitening": evaluar("", x, [PCA(256, whiten=True, random_state=SEED)])["F1 macro"],
                    "detecta recorte": balanced_accuracy_score(recortado[val], p),
                    "cuadros quitados": silencio.mean(), "clips afectados": silencio.any(axis=1).mean()})
tabla_resultados(filas).drop(columns="valores")
```

### Execution (2026-12-19 03:33:05)
```python
!python /content/PA_mod6_G4/scripts/modeling/main.py

```

**Output**:
```
2026-12-19 03:32:42,493 INFO B0       passed: input [40], 0 trained parameters
```

**Output**:
```
2026-12-19 03:32:42,743 INFO B1       passed: input [40], 2050 trained parameters
```

**Output**:
```
WARNING: All log messages before absl::InitializeLog() is called are written to STDERR
W0000 00:00:1797651168.336761   13391 gpu_bfc_allocator.cc:47] Overriding orig_value setting because the TF_FORCE_GPU_ALLOW_GROWTH environment variable is set. Original config value was false.
```

**Output**:
```
2026-12-19 03:32:52,415 INFO M1       passed: input [64, 251, 1], 401170 trained parameters
```

**Output**:
```
2026-12-19 03:32:52,836 INFO M2       passed: input [2048], 106546 trained parameters
```

**Output**:
```
2026-12-19 03:32:57,879 INFO M3       passed: input [2048], 12850 trained parameters
```

**Output**:
```
2026-12-19 03:33:00,598 INFO F1_RF    passed: input [40], 0 trained parameters
```

**Output**:
```
2026-12-19 03:33:04,395 INFO F1_S1_RF passed: input [40], 0 trained parameters
2026-12-19 03:33:04,613 INFO F2_SVM   passed: input [360], 0 trained parameters
2026-12-19 03:33:04,615 INFO 8 models checked in 22 s; report written to /content/PA_mod6_G4/reports/modeling/model_specs.json
```

### Execution (2026-12-19 03:33:42)
```python
import logging
import os
import time

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import json

import keras
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from care_sound_monitor import config
from care_sound_monitor.features import load_features
from care_sound_monitor.models import build_model
from care_sound_monitor.models.cnn import build_cnn
from care_sound_monitor.models.yamnet_head import build_head
from care_sound_monitor.params import load_params
from care_sound_monitor.preprocessing import spec_augment, train_statistics

logging.getLogger("absl").setLevel(logging.ERROR)

PARAMS = load_params()
SEED = PARAMS["seed"]
pd.set_option("display.max_colwidth", None)
pd.DataFrame({"parámetros": {k: json.dumps(v) for k, v in PARAMS["models"].items()}})
```

### Execution (2026-12-19 03:33:42)
```python
logmel, tabla = load_features("F3")
yamnet, _ = load_features("F4")
entrenamiento = tabla.index[tabla["split"] == "train"].to_numpy()
media, desviacion = train_statistics(logmel, entrenamiento)

rng = np.random.default_rng(SEED)
muestra = np.sort(rng.choice(entrenamiento, size=32, replace=False))
assert set(tabla.loc[muestra, "fold"]) <= {1, 2, 3}, "solo se deben usar los folds 1-3"

y = tabla.loc[muestra, "target"].to_numpy()
x_imagen = ((logmel[muestra] - media) / desviacion)[..., np.newaxis].astype(np.float32)
x_yamnet = yamnet[muestra]
print(f"Imagen log-mel: {x_imagen.shape} | YAMNet: {x_yamnet.shape} | Clases en la muestra: {len(set(y))}")
```

**Output**:
```
Imagen log-mel: (32, 64, 251, 1) | YAMNet: (32, 2048) | Clases en la muestra: 21
```

### Execution (2026-12-19 03:33:43)
```python
ruta = config.PROJECT_ROOT / "reports" / "modeling" / "model_specs.json"
especificaciones = pd.DataFrame(json.loads(ruta.read_text(encoding="utf-8"))).T
papel = {"B0": "referencia", "B1": "modelo base", "M1": "candidato", "M2": "candidato", "M3": "candidato"}
especificaciones.insert(0, "papel", [papel.get(m, "comparación") for m in especificaciones.index])
especificaciones["layers"] = especificaciones["layers"].str.len()
especificaciones.rename(columns={"feature": "entrada", "input_shape": "forma", "layers": "pasos o capas",
                                 "trained_params": "parámetros entrenados", "output_check": "salida"})
```

### Execution (2026-12-19 03:33:45)
```python
build_model("M1", PARAMS).build().summary()
```

### Execution (2026-12-19 03:33:45)
```python
build_model("M2", PARAMS).build().summary()
```

### Execution (2026-12-19 03:34:15)
```python
redes = {"M1": (lambda: build_cnn(PARAMS["models"]["M1"]["blocks"], dropout=0.0), x_imagen),
         "M2": (lambda: build_head(PARAMS["models"]["M2"]["units"], dropout=0.0), x_yamnet)}
historial, filas = {}, []
for nombre, (construir, x) in redes.items():
    keras.utils.set_random_seed(SEED)
    red = construir()
    historial[nombre] = red.fit(x, y, batch_size=32, epochs=100, verbose=0).history["accuracy"]
    filas.append({"modelo": nombre, "exactitud (historial)": historial[nombre][-1],
                  "época en que llega a 0,95": int(np.argmax(np.array(historial[nombre]) >= 0.95)) + 1,
                  "exactitud (evaluate)": red.evaluate(x, y, verbose=0)[1]})

assert all(f["exactitud (historial)"] >= 0.95 for f in filas), "algún modelo no puede aprender"
pd.DataFrame(filas).set_index("modelo").round(3)
```

### Execution (2026-12-19 03:34:16)
```python
fig, ax = plt.subplots(figsize=(7, 3.2))
for nombre, color in {"M1": "#2a78d6", "M2": "#eb6834"}.items():
    ax.plot(range(1, 101), historial[nombre], color=color, lw=2, label=nombre)
ax.axhline(0.95, color="#898781", lw=1, ls="--")
ax.text(100, 0.94, "mínimo esperado: 0,95", ha="right", va="top", color="#52514e", fontsize=9)
ax.set(title="Memorización de 32 clips", xlabel="época", ylabel="exactitud de entrenamiento", ylim=(0, 1.03))
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False)
plt.show()
```

### Execution (2026-12-19 03:34:40)
```python
LOTES_POR_EPOCA = int(np.ceil(len(entrenamiento) / 32))


def tiempo_por_lote(red, x, calentamiento=2, pasos=10):
    """Mediana en milisegundos de un paso de entrenamiento."""
    tiempos = []
    for _ in range(calentamiento + pasos):
        inicio = time.perf_counter()
        red.train_on_batch(x, y)
        tiempos.append(time.perf_counter() - inicio)
    return 1000 * np.median(tiempos[calentamiento:])


def tamano(red, x):
    ms = tiempo_por_lote(red, x)
    return {"parámetros totales": red.count_params(),
            "parámetros por clip de entrenamiento": round(red.count_params() / len(entrenamiento)),
            "ms por lote": round(ms, 1), "s por época (aprox.)": round(ms * LOTES_POR_EPOCA / 1000, 1)}


ENTEROS = {"parámetros totales": int, "parámetros por clip de entrenamiento": int}
pd.DataFrame({f"{n} bloques": tamano(build_cnn(blocks=n), x_imagen) for n in (3, 4, 5)}).T.astype(ENTEROS)
```

### Execution (2026-12-19 03:34:48)
```python
pd.DataFrame({f"units = {u}": tamano(build_head(units=u), x_yamnet) for u in (0, 128, 256)}).T.astype(ENTEROS)
```

### Execution (2026-12-19 03:34:49)
```python
fila = tabla.index[(tabla["split"] == "train") & (tabla["category"] == "coughing")][0]
original = (logmel[fila] - media) / desviacion
aumentado = spec_augment(original, np.random.default_rng(SEED))

fig, ejes = plt.subplots(1, 2, figsize=(11, 3.4), sharey=True, layout="constrained")
for ax, imagen, titulo in zip(ejes, (original, aumentado), ("Original", "Con SpecAugment"), strict=True):
    im = ax.imshow(imagen, origin="lower", aspect="auto", cmap="magma", vmin=original.min(), vmax=original.max())
    ax.set(title=titulo, xlabel="cuadro de tiempo")
ejes[0].set_ylabel("banda mel")
fig.colorbar(im, ax=ejes, label="nivel estandarizado")
plt.show()

rng = np.random.default_rng(SEED)
tapado = [(spec_augment(np.ones((64, 251)), rng) == 0).mean() for _ in range(1000)]
print(f"Parte tapada en la figura: {(aumentado != original).mean():.0%} | "
      f"En 1.000 ejemplos: media {np.mean(tapado):.0%}, máximo {np.max(tapado):.0%}")
```

**Output**:
```
Parte tapada en la figura: 12% | En 1.000 ejemplos: media 20%, máximo 37%
```

### Execution (2026-12-19 03:56:07)
```python
!python /content/PA_mod6_G4/scripts/training/main.py

```

**Output**:
```
2026/12/19 03:35:33 INFO mlflow.store.db.utils: Creating initial MLflow database tables...
2026/12/19 03:35:33 INFO mlflow.store.db.utils: Updating database tables
```

**Output**:
```
2026-12-19 03:36:03,533 INFO Search of M3:
    C  accuracy   top5  macro_f1  seconds  epochs
0.001    0.8342 0.9749    0.8317   9.9521       0
0.010    0.8618 0.9799    0.8596   8.7984       0
0.100    0.8518 0.9799    0.8505   5.0189       0
1.000    0.8467 0.9724    0.8427   3.0288       0
```

**Output**:
```
2026-12-19 03:39:29,697 INFO Search of M1:
 learning_rate  accuracy   top5  macro_f1  seconds  epochs
        0.0010    0.7161 0.9497    0.7081 102.5058      51
        0.0003    0.7161 0.9623    0.7001  94.0309      70
```

**Output**:
```
2026-12-19 03:51:50,051 INFO Search of M2:
trial  units  dropout  learning_rate  val_loss
   18    128      0.2         0.0005    0.5327
   09    256      0.5         0.0004    0.5339
   12    256      0.2         0.0003    0.5357
   00    128      0.2         0.0007    0.5426
   16      0      0.2         0.0007    0.5449
   05      0      0.3         0.0003    0.5470
   15      0      0.3         0.0001    0.5650
   07    128      0.3         0.0007    0.5661
   02    128      0.2         0.0010    0.5694
   19    128      0.2         0.0015    0.5834
   13    128      0.2         0.0010    0.5834
   01      0      0.5         0.0005    0.5861
   03      0      0.5         0.0017    0.6409
   11    128      0.3         0.0040    0.7047
   08      0      0.2         0.0030    0.7269
   17    256      0.3         0.0033    0.7918
   14    256      0.2         0.0038    0.8149
   10      0      0.2         0.0052    1.0337
   04    256      0.2         0.0085    1.0348
   06      0      0.3         0.0072    1.1620
2026-12-19 03:51:50,113 INFO B0       fold 4 macro-F1 0.0183 (1 run(s))
```

**Output**:
```
2026-12-19 03:51:50,880 INFO B1       fold 4 macro-F1 0.4513 (1 run(s))
```

**Output**:
```
WARNING:tensorflow:5 out of the last 15 calls to <function TensorFlowTrainer.make_predict_function.<locals>.one_step_on_data_distributed at 0x7b4fc1a9f240> triggered tf.function retracing. Tracing is expensive and the excessive number of tracings could be due to (1) creating @tf.function repeatedly in a loop, (2) passing tensors with different shapes, (3) passing Python objects instead of tensors. For (1), please define your @tf.function outside of the loop. For (2), @tf.function has reduce_retracing=True option that can avoid unnecessary retracing. For (3), please refer to https://www.tensorflow.org/guide/function#controlling_retracing and https://www.tensorflow.org/api_docs/python/tf/function for  more details.
2026-12-19 03:52:46,484 WARNING 5 out of the last 15 calls to <function TensorFlowTrainer.make_predict_function.<locals>.one_step_on_data_distributed at 0x7b4fc1a9f240> triggered tf.function retracing. Tracing is expensive and the excessive number of tracings could be due to (1) creating @tf.function repeatedly in a loop, (2) passing tensors with different shapes, (3) passing Python objects instead of tensors. For (1), please define your @tf.function outside of the loop. For (2), @tf.function has reduce_retracing=True option that can avoid unnecessary retracing. For (3), please refer to https://www.tensorflow.org/guide/function#controlling_retracing and https://www.tensorflow.org/api_docs/python/tf/function for  more details.
```

**Output**:
```
WARNING:tensorflow:5 out of the last 15 calls to <function TensorFlowTrainer.make_predict_function.<locals>.one_step_on_data_distributed at 0x7b4fc16b2fc0> triggered tf.function retracing. Tracing is expensive and the excessive number of tracings could be due to (1) creating @tf.function repeatedly in a loop, (2) passing tensors with different shapes, (3) passing Python objects instead of tensors. For (1), please define your @tf.function outside of the loop. For (2), @tf.function has reduce_retracing=True option that can avoid unnecessary retracing. For (3), please refer to https://www.tensorflow.org/guide/function#controlling_retracing and https://www.tensorflow.org/api_docs/python/tf/function for  more details.
2026-12-19 03:53:50,175 WARNING 5 out of the last 15 calls to <function TensorFlowTrainer.make_predict_function.<locals>.one_step_on_data_distributed at 0x7b4fc16b2fc0> triggered tf.function retracing. Tracing is expensive and the excessive number of tracings could be due to (1) creating @tf.function repeatedly in a loop, (2) passing tensors with different shapes, (3) passing Python objects instead of tensors. For (1), please define your @tf.function outside of the loop. For (2), @tf.function has reduce_retracing=True option that can avoid unnecessary retracing. For (3), please refer to https://www.tensorflow.org/guide/function#controlling_retracing and https://www.tensorflow.org/api_docs/python/tf/function for  more details.
```

**Output**:
```
2026-12-19 03:55:03,640 INFO M1       fold 4 macro-F1 0.6660 (3 run(s))
```

**Output**:
```
2026-12-19 03:55:41,756 INFO M2       fold 4 macro-F1 0.8390 (3 run(s))
```

**Output**:
```
2026-12-19 03:55:49,121 INFO M3       fold 4 macro-F1 0.8596 (1 run(s))
```

**Output**:
```
2026-12-19 03:55:56,633 INFO F1_RF    fold 4 macro-F1 0.4369 (1 run(s))
```

**Output**:
```
2026-12-19 03:56:03,139 INFO F1_S1_RF fold 4 macro-F1 0.3713 (1 run(s))
```

**Output**:
```
2026-12-19 03:56:04,052 INFO F2_SVM   fold 4 macro-F1 0.6245 (1 run(s))
2026-12-19 03:56:04,061 INFO Winner: M3 (tied: M3). The choice is locked in /content/PA_mod6_G4/models/selection.json. Time: 21 min
```

### Execution (2026-12-19 04:06:02)
```python
!python /content/PA_mod6_G4/scripts/evaluation/main.py

```

**Output**:
```
2026-12-19 03:56:52,404 INFO B0       done: 0 s of training for each fold
```

**Output**:
```
2026-12-19 03:56:57,293 INFO B1       done: 1 s of training for each fold
```

**Output**:
```
WARNING:tensorflow:5 out of the last 15 calls to <function TensorFlowTrainer.make_predict_function.<locals>.one_step_on_data_distributed at 0x7d95dc0dcf40> triggered tf.function retracing. Tracing is expensive and the excessive number of tracings could be due to (1) creating @tf.function repeatedly in a loop, (2) passing tensors with different shapes, (3) passing Python objects instead of tensors. For (1), please define your @tf.function outside of the loop. For (2), @tf.function has reduce_retracing=True option that can avoid unnecessary retracing. For (3), please refer to https://www.tensorflow.org/guide/function#controlling_retracing and https://www.tensorflow.org/api_docs/python/tf/function for  more details.
2026-12-19 04:00:30,052 WARNING 5 out of the last 15 calls to <function TensorFlowTrainer.make_predict_function.<locals>.one_step_on_data_distributed at 0x7d95dc0dcf40> triggered tf.function retracing. Tracing is expensive and the excessive number of tracings could be due to (1) creating @tf.function repeatedly in a loop, (2) passing tensors with different shapes, (3) passing Python objects instead of tensors. For (1), please define your @tf.function outside of the loop. For (2), @tf.function has reduce_retracing=True option that can avoid unnecessary retracing. For (3), please refer to https://www.tensorflow.org/guide/function#controlling_retracing and https://www.tensorflow.org/api_docs/python/tf/function for  more details.
```

**Output**:
```
WARNING:tensorflow:5 out of the last 15 calls to <function TensorFlowTrainer.make_predict_function.<locals>.one_step_on_data_distributed at 0x7d95dd21f380> triggered tf.function retracing. Tracing is expensive and the excessive number of tracings could be due to (1) creating @tf.function repeatedly in a loop, (2) passing tensors with different shapes, (3) passing Python objects instead of tensors. For (1), please define your @tf.function outside of the loop. For (2), @tf.function has reduce_retracing=True option that can avoid unnecessary retracing. For (3), please refer to https://www.tensorflow.org/guide/function#controlling_retracing and https://www.tensorflow.org/api_docs/python/tf/function for  more details.
2026-12-19 04:01:29,149 WARNING 5 out of the last 15 calls to <function TensorFlowTrainer.make_predict_function.<locals>.one_step_on_data_distributed at 0x7d95dd21f380> triggered tf.function retracing. Tracing is expensive and the excessive number of tracings could be due to (1) creating @tf.function repeatedly in a loop, (2) passing tensors with different shapes, (3) passing Python objects instead of tensors. For (1), please define your @tf.function outside of the loop. For (2), @tf.function has reduce_retracing=True option that can avoid unnecessary retracing. For (3), please refer to https://www.tensorflow.org/guide/function#controlling_retracing and https://www.tensorflow.org/api_docs/python/tf/function for  more details.
```

**Output**:
```
2026-12-19 04:02:50,927 INFO M1       done: 67 s of training for each fold
```

**Output**:
```
2026-12-19 04:04:01,150 INFO M2       done: 13 s of training for each fold
```

**Output**:
```
2026/12/19 04:04:36 WARNING mlflow.sklearn: Saving scikit-learn models in the pickle or cloudpickle format requires exercising caution because these formats rely on Python's object serialization mechanism, which can execute arbitrary code during deserialization. The recommended safe alternative is the 'skops' format. For more information, see: https://scikit-learn.org/stable/model_persistence.html
```

**Output**:
```
Successfully registered model 'esc50-classifier'.
Created version '1' of model 'esc50-classifier'.
2026-12-19 04:04:43,250 INFO M3 registered as the champion (version 1)
2026-12-19 04:04:43,250 INFO M3       done: 7 s of training for each fold
```

**Output**:
```
2026-12-19 04:05:17,511 INFO F1_RF    done: 7 s of training for each fold
```

**Output**:
```
2026-12-19 04:05:52,077 INFO F1_S1_RF done: 7 s of training for each fold
```

**Output**:
```
2026-12-19 04:05:56,161 INFO F2_SVM   done: 0 s of training for each fold
```

**Output**:
```
2026-12-19 04:06:00,507 INFO M3: test macro-F1 0.869; five folds 0.852 ± 0.019
```

### Execution (2026-12-19 04:07:01)
```python
import logging
import os

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import Image, display

from care_sound_monitor import config
from care_sound_monitor.params import load_params
from care_sound_monitor.training.data import LockedFoldError, load_folds
from care_sound_monitor.training.tuner import FitResult, fingerprint, fit_and_score, search_grid, search_head

logging.getLogger("absl").setLevel(logging.ERROR)
logging.getLogger("mlflow").setLevel(logging.ERROR)
logging.getLogger("alembic").setLevel(logging.ERROR)

FORCE = False  # True: entrena de nuevo aunque haya resultados guardados

PARAMS = load_params()
SEED, SEMILLAS = PARAMS["seed"], PARAMS["repeat_seeds"]
EXPERIMENTOS = config.PROJECT_ROOT / "data" / "interim" / "experiments"
EXPERIMENTOS.mkdir(parents=True, exist_ok=True)
```

### Execution (2026-12-19 04:07:01)
```python
DATOS = {f: (load_folds(f, PARAMS["split"]["train_folds"]), load_folds(f, [PARAMS["split"]["val_fold"]]))
         for f in ("F3", "F4")}
HUELLA = {f: fingerprint(*(a for d in partes for a in (d.X, d.y))) for f, partes in DATOS.items()}

try:
    load_folds("F4", [5])
except LockedFoldError as e:
    print("Fold 5 bloqueado:", e)
print({f: (len(t.y), len(v.y)) for f, (t, v) in DATOS.items()}, "clips de entrenamiento y validación")
```

**Output**:
```
Fold 5 bloqueado: Fold 5 is the test fold. Only the final evaluation can use it.
{'F3': (1196, 398), 'F4': (1196, 398)} clips de entrenamiento y validación
```

### Execution (2026-12-19 04:07:01)
```python
def entrenar(nombre, ajustes, params=PARAMS, train=None, val=None, seed=SEED, run_name=None):
    """Como `fit_and_score`, pero guarda el resultado y lo reutiliza (sin el modelo)."""
    rasgo = "F3" if nombre == "M1" else "F4"
    clave = fingerprint(nombre, ajustes, params["keras"], seed, HUELLA[rasgo])
    archivo = EXPERIMENTOS / f"{nombre}-{clave}.json"
    if archivo.exists() and not FORCE:
        return FitResult(None, **json.loads(archivo.read_text()))
    r = fit_and_score(nombre, ajustes, params, *DATOS[rasgo], seed=seed, run_name=f"notebook-{nombre}-seed{seed}")
    guardar = {k: v for k, v in vars(r).items() if k != "model"}
    archivo.write_text(json.dumps(guardar))
    return FitResult(None, **guardar)


def fila(r):
    perdida = r.history.get("val_loss", [])
    return {"F1 macro": r.metrics["macro_f1"], "exactitud": r.metrics["accuracy"], "top-5": r.metrics["top5"],
            "épocas": len(perdida), "mejor época": int(np.argmin(perdida)) + 1 if perdida else None,
            "minutos": r.seconds / 60}
```

### Execution (2026-12-19 04:08:31)
```python
curvas = {m: entrenar(m, PARAMS["models"][m], seed=0) for m in ("M1", "M2")}

fig, ejes = plt.subplots(1, 2, figsize=(11.5, 3.8), layout="constrained")
for ax, (nombre, r) in zip(ejes, curvas.items(), strict=True):
    epocas = np.arange(1, len(r.history["loss"]) + 1)
    ax.plot(epocas, r.history["loss"], color="#A0A0A0", lw=2, label="entrenamiento")
    ax.plot(epocas, r.history["val_loss"], color="#0072B2", lw=2, label="validación (fold 4)")
    ax.axvline(np.argmin(r.history["val_loss"]) + 1, color="#333333", lw=1, ls=":")
    ax.set(title={"M1": "M1: CNN pequeña", "M2": "M2: YAMNet + Keras"}[nombre], xlabel="época", ylabel="pérdida",
           ylim=(0, None))
    ax.grid(alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
plt.show()

pd.DataFrame({m: fila(r) | {"exactitud de entrenamiento": r.history["accuracy"][int(np.argmin(r.history["val_loss"]))]}
              for m, r in curvas.items()}).T.round(3)
```

### Execution (2026-12-19 04:11:35)
```python
mejores = {}
mejores["M1"], busqueda_m1 = search_grid("M1", PARAMS["search"]["M1"], PARAMS, None, None, SEED, fit=entrenar)
busqueda_m1.round(4)
```

**Output**:
```
WARNING:tensorflow:5 out of the last 15 calls to <function TensorFlowTrainer.make_predict_function.<locals>.one_step_on_data_distributed at 0x7dd351782660> triggered tf.function retracing. Tracing is expensive and the excessive number of tracings could be due to (1) creating @tf.function repeatedly in a loop, (2) passing tensors with different shapes, (3) passing Python objects instead of tensors. For (1), please define your @tf.function outside of the loop. For (2), @tf.function has reduce_retracing=True option that can avoid unnecessary retracing. For (3), please refer to https://www.tensorflow.org/guide/function#controlling_retracing and https://www.tensorflow.org/api_docs/python/tf/function for  more details.
```

**Output**:
```
WARNING:tensorflow:5 out of the last 15 calls to <function TensorFlowTrainer.make_predict_function.<locals>.one_step_on_data_distributed at 0x7dd3514bd620> triggered tf.function retracing. Tracing is expensive and the excessive number of tracings could be due to (1) creating @tf.function repeatedly in a loop, (2) passing tensors with different shapes, (3) passing Python objects instead of tensors. For (1), please define your @tf.function outside of the loop. For (2), @tf.function has reduce_retracing=True option that can avoid unnecessary retracing. For (3), please refer to https://www.tensorflow.org/guide/function#controlling_retracing and https://www.tensorflow.org/api_docs/python/tf/function for  more details.
```

### Execution (2026-12-19 04:12:02)
```python
mejores["M3"], busqueda_m3 = search_grid("M3", PARAMS["search"]["M3"], PARAMS, None, None, SEED, fit=entrenar)
busqueda_m3.drop(columns="epochs").round(4)
```

### Execution (2026-12-19 04:12:02)
```python
mejores["M2"], busqueda_m2 = search_head(PARAMS["search"]["M2"], PARAMS, *DATOS["F4"], seed=SEED)
print(len(busqueda_m2), "combinaciones, todas completas. Las 5 mejores y las 3 peores:")
display(pd.concat([busqueda_m2.head(5), busqueda_m2.tail(3)]).round(4))
display(busqueda_m2.groupby("units")["val_loss"].agg(["count", "min", "median"]).round(3))
print(json.dumps(mejores, indent=1))
```

**Output**:
```
Reloading Tuner from /content/PA_mod6_G4/data/interim/tuner/M2-f4b62fb1c1f0/tuner0.json
20 combinaciones, todas completas. Las 5 mejores y las 3 peores:
```

**Output**:
```
{
 "M1": {
  "blocks": 4,
  "dropout": 0.4,
  "learning_rate": 0.001,
  "augment": true,
  "bn_momentum": 0.9
 },
 "M3": {
  "C": 0.01,
  "pca": 256,
  "max_iter": 3000
 },
 "M2": {
  "units": 128,
  "dropout": 0.2,
  "learning_rate": 0.0005161743428272905
 }
}
```

### Execution (2026-12-19 04:17:06)
```python
augment = {a: [entrenar("M1", mejores["M1"] | {"augment": a}, seed=s) for s in SEMILLAS] for a in (True, False)}
pd.DataFrame([{"SpecAugment": "sí" if a else "no", "semilla": s, **fila(r)}
              for a, rs in augment.items() for s, r in zip(SEMILLAS, rs, strict=True)]).round(3)
```

### Execution (2026-12-19 04:17:07)
```python
medias = {a: np.mean([r.metrics["macro_f1"] for r in rs]) for a, rs in augment.items()}
print(f"F1 macro medio: {medias[True]:.3f} con SpecAugment, {medias[False]:.3f} sin él "
      f"(diferencia {medias[True] - medias[False]:+.3f})")
```

**Output**:
```
F1 macro medio: 0.674 con SpecAugment, 0.702 sin él (diferencia -0.028)
```

### Execution (2026-12-19 04:18:06)
```python
estabilidad = {m: [entrenar(m, mejores[m], seed=s).metrics["macro_f1"] for s in SEMILLAS] for m in ("M1", "M2", "M3")}
resumen = pd.DataFrame(estabilidad, index=[f"semilla {s}" for s in SEMILLAS]).T
resumen["media"], resumen["desviación"] = resumen.mean(axis=1), resumen.std(axis=1, ddof=1)
resumen.round(4)
```

### Execution (2026-12-19 04:18:06)
```python
REPORTES = config.PROJECT_ROOT / "reports"
necesarios = [REPORTES / "modeling" / f for f in ("validation_results.json", "metrics.json", "cv_predictions.csv")]
faltan = [str(f.relative_to(config.PROJECT_ROOT)) for f in necesarios if not f.exists()]
if faltan:
    raise FileNotFoundError(f"Faltan {', '.join(faltan)}. Ejecuta scripts/training/main.py y scripts/evaluation/main.py.")

validacion, metricas = (json.loads(f.read_text(encoding="utf-8")) for f in necesarios[:2])
predicciones = pd.read_csv(necesarios[2])
GANADOR, modelos = metricas["winner"], metricas["models"]
g = modelos[GANADOR]
print("Ganador:", GANADOR)
```

**Output**:
```
Ganador: M3
```

### Execution (2026-12-19 04:18:07)
```python
pd.DataFrame({m: {"F1 macro, fold 4": validacion[m]["macro_f1"], "F1 macro, prueba": v["test"]["macro_f1"],
                  "F1 macro, 5 folds": v["cv_mean"]["macro_f1"], "desviación": v["cv_std"]["macro_f1"],
                  "exactitud": v["cv_mean"]["accuracy"], "top-5": v["cv_mean"]["top5"],
                  "ganancia sobre B1": f"{v['gain_vs_B1']['gain']:.3f} [{v['gain_vs_B1']['low']:.3f}, {v['gain_vs_B1']['high']:.3f}]",
                  "segundos por fold": v["train_seconds"]}
              for m, v in modelos.items()}).T.sort_values("F1 macro, 5 folds", ascending=False).infer_objects().round(3)
```

### Execution (2026-12-19 04:18:07)
```python
display(Image(REPORTES / "figures" / "modeling" / "01_model_comparison.png", width=800))
```

### Execution (2026-12-19 04:18:07)
```python
print(f"Ventaja de {GANADOR} en F1 macro (intervalo del 95 %):")
pd.DataFrame(metricas["winner_gain_over"]).T.rename(
    columns={"gain": "ventaja", "low": "desde", "high": "hasta"}).round(3)
```

**Output**:
```
Ventaja de M3 en F1 macro (intervalo del 95 %):
```

### Execution (2026-12-19 04:18:07)
```python
display(Image(REPORTES / "figures" / "modeling" / "03_confusion_matrix.png", width=950))
```

### Execution (2026-12-19 04:18:07)
```python
por_clase = pd.DataFrame(g["per_class"]).T.sort_values("f1")
print("Las 10 clases con menor F1:")
display(por_clase.head(10).round(3))

nombres = list(g["per_class"])
p = predicciones[predicciones["model"] == GANADOR]
errores = p[p["pred"] != p["target"]].assign(
    real=lambda d: d["target"].map(lambda i: nombres[i]), predicha=lambda d: d["pred"].map(lambda i: nombres[i]))
print(f"{len(errores)} errores en {len(p)} clips. Las 10 confusiones más frecuentes:")
errores.groupby(["real", "predicha"]).size().sort_values(ascending=False, kind="stable").head(10).rename("clips").to_frame()
```

**Output**:
```
Las 10 clases con menor F1:
```

**Output**:
```
294 errores en 1991 clips. Las 10 confusiones más frecuentes:
```

### Execution (2026-12-19 04:18:07)
```python
u = g["urgent"]
print(f"glass_breaking: detecta {u['hits']} de {u['clips']} clips; recall {u['recall']:.3f} "
      f"[{u['recall_low']:.3f}, {u['recall_high']:.3f}]; {u['false_alarms']} falsas alarmas en "
      f"{len(p) - u['clips']} clips de otras clases")
vidrio = nombres.index("glass_breaking")
print("Vidrios que no detecta:", errores.loc[errores["target"] == vidrio, "predicha"].value_counts().to_dict())
print("Sonidos que confunde con vidrio:", errores.loc[errores["pred"] == vidrio, "real"].value_counts().to_dict())
grupo = p.drop_duplicates("target").set_index("target")["use_group"]
print("\nGrupo de uso real (filas) y predicho (columnas), en clips:")
pd.crosstab(p["use_group"], p["pred"].map(grupo).rename("predicho")).loc[list(config.USE_GROUP_ORDER), list(config.USE_GROUP_ORDER)]
```

**Output**:
```
glass_breaking: detecta 36 de 40 clips; recall 0.900 [0.769, 0.960]; 3 falsas alarmas en 1951 clips de otras clases
Vidrios que no detecta: {'can_opening': 2, 'mouse_click': 1, 'crackling_fire': 1}
Sonidos que confunde con vidrio: {'clock_alarm': 2, 'fireworks': 1}

Grupo de uso real (filas) y predicho (columnas), en clips:
```

### Execution (2026-12-19 04:26:09)
```python
!python /content/PA_mod6_G4/scripts/inference/main.py export

```

**Output**:
```
2026-12-19 04:26:08,193 INFO Bundle written to /content/PA_mod6_G4/models/serving: M3, registry version 1, run 80af3fdaae584a25a4d98254f1bb4f4f
```

### Execution (2026-12-19 04:26:55)
```python
!python /content/PA_mod6_G4/scripts/inference/main.py check

```

**Output**:
```
2026-12-19 04:26:39,973 INFO Fingerprint not found. Saved model loading will continue.
2026-12-19 04:26:39,973 INFO path_and_singleprint metric could not be logged. Saved model loading will continue.
```

**Output**:
```
2026-12-19 04:26:41,069 INFO Checking 397 fold 5 clips of M3
```

**Output**:
```
2026-12-19 04:26:54,007 INFO Agreement 100.00% (397 of 397 clips; minimum 99.5%), 0.033 s per clip; written to /content/PA_mod6_G4/reports/deployment/parity.json
```

### Execution (2026-12-19 04:27:42)
```python
from pathlib import Path
import tarfile

root = Path("/content/PA_mod6_G4")
targets = ["reports", "models", "mlruns.db", "mlartifacts", "data/interim/experiments"]
with tarfile.open("/content/csm_results.tar.gz", "w:gz") as tar:
    for rel in targets:
        p = root / rel
        if p.exists():
            tar.add(p, arcname=rel)
            print("Packed:", rel)

```

**Output**:
```
Packed: reports
```

**Output**:
```
Packed: models
Packed: mlruns.db
Packed: mlartifacts
Packed: data/interim/experiments
```

*File Operation*: `download` on `/content/csm_results.tar.gz`

