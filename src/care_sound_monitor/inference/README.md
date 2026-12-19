# `care_sound_monitor.inference`: audio → class, probability, and alert

This package changes any audio clip into a prediction of the 50 ESC-50 classes, with the **same cleaning and features as the training**. It has no web code, and it does not need MLflow, the dataset, or `params.yaml` in production. The REST API (`care_sound_monitor.api`) uses it.

## Usage

```python
from care_sound_monitor.inference import predict

p = predict("clip.wav")          # also bytes of a WAV/FLAC/OGG file, or a wave with sr=...
p.label, p.probability           # "glass_breaking", 0.958
p.use_group, p.alert             # "urgent", True
p.pairs()                        # [("glass_breaking", 0.958), ("can_opening", 0.009), ...]
```

`predict()` loads the serving bundle (`models/serving/`, or `$CSM_BUNDLE_DIR`) at the first call only. To control the bundle, use the class:

```python
from care_sound_monitor.inference import Predictor

predictor = Predictor.from_bundle("models/serving")
predictor.predict(audio, sr=None, top_k=5, name=None)   # -> Prediction
predictor.info                                           # model name, registry version, run ID, ...
```

Commands (from the repository root):

```bash
poetry run python scripts/inference/main.py export          # write models/serving/ from the MLflow champion
poetry run python scripts/inference/main.py predict a.wav   # print the top classes of each file
poetry run python scripts/inference/main.py check           # parity with the Phase 3 fold 5 predictions
```

## What `predict()` does

| Step | Function | Detail |
| --- | --- | --- |
| 1. Read | `read_audio()` | Path, bytes, or array → mono `float32` wave and sample rate |
| 2. Check | `read_audio()` | Refuses audio shorter than 0.25 s, longer than 30 s, silent, or not finite (`AudioError`) |
| 3. Clean | `preprocessing.audio.preprocess_clip()` | Trims digital silence, resamples to 16 kHz, sets the level, makes a 5-second clip |
| 4. Feature | `features.embeddings.embed_clip()` | YAMNet: 10 frames × 1,024 values; frames below −60 dBFS are ignored; mean + max → 2,048 values (F4) |
| 5. Model | `model.predict_proba()` | 50 probabilities |
| 6. Result | `Prediction` | Top `k` classes, use group of the top class, alert rule |

**Limit:** only the first 5 seconds after the trim are classified. The rest of a longer clip is not used.

**Same input, same result:** `preprocess_clip()` fills short clips with pink noise. The noise seed comes from `name`: the file name of a path, or `"inference"` for bytes and arrays.

**Errors:** `AudioError.kind` is `"decode"` when the data is not audio, and `"invalid"` when it is audio that the model cannot use. The API changes them into HTTP 400 and 422.

## The serving bundle

`scripts/inference/main.py export` copies everything that production needs into one folder. Production reads only this folder:

```text
models/serving/
├── model.joblib            the champion pipeline (M3), or model.keras (M2)
├── yamnet/                 YAMNet SavedModel (no download at start)
├── labels.json             50 items {"class_id", "label", "use_group"}, ordered by class_id
└── serving_config.json     the values that predict() needs, and the origin of the model
```

`serving_config.json` has:

- **Origin of the model:** `model_name`, `registry_version`, `run_id`, `git_commit`, `data_version`, `exported_at`, `sha256` of the model file.
- **Feature values:** `feature_settings` (pooling, silence level).
- **Cleaning values:** `audio` (all `AudioConfig` values).
- **Serving values:** `serving` (`top_k`, alert rule, length limits).
- **Package versions:** `versions`.

**Supported champions:** M3 and M2. Both use the F4 feature. The export refuses M1, because M1 needs a log-mel image and its own normalization.

**Checks when the bundle loads (`load_bundle()`):**

- all files exist;
- the SHA-256 of the model file agrees;
- `labels.json` has 50 items;
- the installed **scikit-learn** (or Keras) version is the version of the export.

A pickle from another scikit-learn version can give different results. Thus, a bundle exported with other package versions (for example on Google Colab) does not load: export it again in the Poetry environment.

**Why a bundle, and not `mlflow models serve`?** MLflow serving does not clean the audio or make the YAMNet feature, and it gives class numbers without probabilities. The bundle also keeps the Docker image free of MLflow, the dataset, and `mlruns.db`.

## Alert rule

`alert` is `True` when the top class is in `serving.alert_groups` (now `urgent`, that is `glass_breaking`) **and** its probability is at least `serving.alert_min_probability` (now 0.5). The export copies these values from `params.yaml` into the bundle. To change them, edit `params.yaml` and export again.

## Design rules

- **Same functions as the training.** The package calls `preprocess_clip()` and `embed_clip()`; it does not copy their code. The parity check proves the result: the predictions of the bundle must agree with `reports/modeling/cv_predictions.csv` for at least 99.5 % of the fold 5 clips. The result is in `reports/deployment/parity.json`.
- **Load one time.** `from_bundle()` loads YAMNet and the model one time, and makes one warm-up prediction, so the first request is not slow.
- **Light import.** Importing the package does not import TensorFlow or MLflow. TensorFlow loads with the bundle. MLflow is used only by `export_bundle()`, in the training environment.
- **Readable bundle.** The export sets files to 644 and folders to 755, so a container user that is not `root` can read them.

## Tests

```bash
poetry run pytest -q tests/test_inference.py            # the slow tests run only when models/serving/ exists
```

The fast tests use small fake parts (a fake YAMNet and a fake model) and a temporary MLflow database.
