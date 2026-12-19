# `care_sound_monitor.api`: REST API

A small, stateless FastAPI service. A client sends an audio clip to `POST /predict` and gets the sound name, its use group, and its alert status. The prediction comes from `care_sound_monitor.inference` (see its `README.md`).

## Architecture: ports and adapters

```text
client ──POST /predict──▶ app.py (inbound adapter: FastAPI)
                             │  multipart file or base64 JSON → audio bytes
                             ▼
                          ports.py: SoundPredictor (port, a typing.Protocol)
                             ▲
                             │  implemented by
                          inference.Predictor (core) ──▶ models/serving/ (bundle)
```

| File | Role |
| --- | --- |
| `ports.py` | The port: `SoundPredictor`, with `predict(audio: bytes, top_k, name) -> Prediction` and `info` |
| `schemas.py` | The contract: Pydantic request and response bodies (published at `/openapi.json`) |
| `app.py` | The inbound adapter and the composition root: `create_app(predictor=None, settings=None)` and `app` |

- The core (`inference`) does not import FastAPI.
- The API code does not import TensorFlow: `create_app()` loads the bundle in the FastAPI `lifespan` function, one time, at start. Thus, the tests give a fake `SoundPredictor` and run without TensorFlow or a bundle.
- Future adapters (a feedback endpoint, a production database, ONNX models) can use the same port without a change to the core.

## Endpoints

### `POST /predict`

| Format | `Content-Type` | Body |
| --- | --- | --- |
| File | `multipart/form-data` | Field `file`: the audio file (WAV, FLAC, or OGG) |
| Base64 | `application/json` | `{"audio_base64": "<text>", "filename": "optional.wav"}` |

Query parameter for both: `top_k` (1 to 50; default `CSM_TOP_K`).

```bash
curl -X POST "http://localhost:8000/predict?top_k=3" -F "file=@clip.wav"
curl -X POST http://localhost:8000/predict -H "Content-Type: application/json" \
     -d "{\"audio_base64\": \"$(base64 -i clip.wav)\", \"filename\": \"clip.wav\"}"
```

Response (200):

```json
{
  "label": "glass_breaking", "class_id": 39, "probability": 0.958,
  "use_group": "urgent", "alert": true,
  "top_k": [{"class_id": 39, "label": "glass_breaking", "probability": 0.958}, "..."],
  "audio_seconds": 5.0, "model": {"name": "M3", "version": "1"}, "processing_ms": 13
}
```

Errors use the FastAPI format `{"detail": "<reason>"}`:

| Status | Cause |
| --- | --- |
| 400 | Incorrect base64, or the data is not a readable audio file |
| 401 | `CSM_API_KEY` is set, and `X-API-Key` is missing or incorrect |
| 413 | The body is larger than `CSM_MAX_UPLOAD_MB` |
| 415 | The `Content-Type` is not `multipart/form-data` or `application/json` |
| 422 | Missing field, `top_k` out of range, or audio that is too short, too long, or silent |
| 503 | The model is not loaded yet |

### `GET /health`

200 with `{"status": "ok", "model": {"name", "version"}, "git_commit"}` when the model is loaded, else 503. Docker (`HEALTHCHECK`) and load balancers use it. It needs no API key.

### `GET /docs`

The OpenAPI page. Set `CSM_DOCS=false` to remove it.

## Configuration

| Variable | Default | Meaning |
| --- | --- | --- |
| `CSM_BUNDLE_DIR` | `models/serving` | Folder of the serving bundle |
| `CSM_HOST`, `CSM_PORT` | `0.0.0.0`, `8000` | Address and port |
| `CSM_WORKERS` | `1` | Uvicorn processes; each one loads the model (about 0.5 GB) |
| `CSM_TOP_K` | `5` | Default `top_k` |
| `CSM_MAX_UPLOAD_MB` | `5` | Maximum body size |
| `CSM_API_KEY` | (empty) | If set, `POST /predict` needs the header `X-API-Key` |
| `CSM_DOCS` | `true` | Show `/docs` and `/openapi.json` |
| `CSM_LOG_LEVEL` | `info` | Log level |

The model values (alert rule, length limits, feature settings) are not environment variables: they come from the bundle.

## Run

```bash
poetry run python scripts/inference/main.py export              # once: write models/serving/
poetry run python scripts/deployment/main.py                     # start the API
poetry run python scripts/deployment/main.py --benchmark 50      # measure a running API

docker build -t care-sound-monitor:<registry_version> .          # image with the bundle
docker run --rm -p 8000:8000 care-sound-monitor:<registry_version>
```

## Design choices

- **Privacy.** The service does not save the audio. It writes one log line for each request (ID, status, label, probability, alert, time, model version), never the audio or its base64 text. Home audio is private data.
- **Stateless.** No data stays between requests. For more capacity, run more containers behind a load balancer, or increase `CSM_WORKERS`.
- **Responsive.** `POST /predict` is `async`, because it must read the `Content-Type` and then the form or the JSON. The prediction is CPU work, so it runs in the thread pool (`run_in_threadpool`). Other requests go on.
- **No `from __future__ import annotations` in `app.py`.** FastAPI must read the `Annotated` dependencies of the routes, which use functions defined inside `create_app()`.
- **Security.**
  - The API key is optional, and the check uses `secrets.compare_digest`.
  - Bodies above the limit are refused before they are decoded.
  - The container runs as a user that is not `root`.
  - Use HTTPS through a reverse proxy outside the local network.
- **License.** ESC-50 is CC BY-NC: non-commercial use only.

## Tests

```bash
poetry run pytest -q tests/test_api.py      # fake predictor; one slow test uses the real bundle when it exists
```
