"""FastAPI adapter and composition root: HTTP request -> audio bytes -> port -> JSON response.

Endpoints:
    POST /predict   audio as a multipart file (field ``file``) or as JSON ``{"audio_base64": ...}``
    GET  /health    200 when the model is loaded, else 503
    GET  /docs      the OpenAPI page (off with CSM_DOCS=false)

Start it with ``python scripts/deployment/main.py``, or ``uvicorn care_sound_monitor.api.app:app``.
This module does not import TensorFlow: the inference core loads in the ``lifespan`` function.
"""

# No "from __future__ import annotations": FastAPI must read the Annotated dependencies of the
# routes, which use functions defined inside create_app().
import base64
import binascii
import logging
import os
import secrets
import time
import uuid
from collections.abc import AsyncIterator, Mapping
from contextlib import asynccontextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.security import APIKeyHeader
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile

from care_sound_monitor import config
from care_sound_monitor.api.ports import AudioError, SoundPredictor
from care_sound_monitor.api.schemas import HealthResponse, ModelOut, PredictJSON, PredictResponse

log = logging.getLogger("care_sound_monitor.api")

MULTIPART, JSON = "multipart/form-data", "application/json"
N_CLASSES = config.N_CLASSES


@dataclass(frozen=True)
class Settings:
    """Runtime values, from the ``CSM_*`` environment variables (table in ``README.md``)."""

    bundle_dir: Path = config.PROJECT_ROOT / "models" / "serving"
    top_k: int = 5
    max_upload_mb: float = 5.0
    api_key: str | None = None
    docs: bool = True

    @classmethod
    def from_env(cls, env: Mapping[str, str] = os.environ) -> "Settings":
        return cls(bundle_dir=Path(env.get("CSM_BUNDLE_DIR", cls.bundle_dir)),
                   top_k=int(env.get("CSM_TOP_K", cls.top_k)),
                   max_upload_mb=float(env.get("CSM_MAX_UPLOAD_MB", cls.max_upload_mb)),
                   api_key=env.get("CSM_API_KEY") or None,
                   docs=env.get("CSM_DOCS", "true").strip().lower() not in ("false", "0", "no"))

    @property
    def max_bytes(self) -> int:
        return int(self.max_upload_mb * 1024 * 1024)


def _media_type(request: Request) -> str:
    return request.headers.get("content-type", "").split(";")[0].strip().lower()


async def _read_audio(request: Request, max_bytes: int) -> tuple[bytes, str | None]:
    """The audio bytes and the file name of a multipart or JSON request.

    One route reads both formats from ``Content-Type``: FastAPI cannot have two routes with the same
    method and path. The size check uses ``Content-Length`` first, then the bytes read, because a
    client can send a body without ``Content-Length``.
    """
    media = _media_type(request)
    if media not in (MULTIPART, JSON):
        raise HTTPException(415, f"Use {MULTIPART} (field 'file') or {JSON} (field 'audio_base64'), "
                                 f"not '{media or 'no Content-Type'}'")
    length = request.headers.get("content-length")
    if length and length.isdigit() and int(length) > max_bytes:
        raise HTTPException(413, f"The request is larger than {max_bytes} bytes")

    if media == MULTIPART:
        form = await request.form(max_files=1, max_fields=5)
        upload = form.get("file")
        if not isinstance(upload, UploadFile):
            raise HTTPException(422, "The multipart form has no 'file' field")
        audio, name = await upload.read(max_bytes + 1), upload.filename
    else:
        body = await request.body()
        if len(body) > max_bytes:
            raise HTTPException(413, f"The request is larger than {max_bytes} bytes")
        try:
            payload = PredictJSON.model_validate_json(body)
        except ValidationError as e:
            raise HTTPException(422, f"The JSON body is not valid: {e.errors()[0]['msg']}") from e
        try:
            audio = base64.b64decode(payload.audio_base64, validate=True)
        except (binascii.Error, ValueError) as e:
            raise HTTPException(400, "The field 'audio_base64' is not valid base64") from e
        name = payload.filename
    if len(audio) > max_bytes:
        raise HTTPException(413, f"The audio is larger than {max_bytes} bytes")
    return audio, name


def create_app(predictor: SoundPredictor | None = None, settings: Settings | None = None) -> FastAPI:
    """The application. Without ``predictor``, it loads the serving bundle one time, at start."""
    settings = settings or Settings.from_env()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        if app.state.predictor is None:
            from care_sound_monitor.inference import Predictor  # loads TensorFlow and the bundle

            start = time.perf_counter()
            app.state.predictor = Predictor.from_bundle(settings.bundle_dir)
            info = app.state.predictor.info
            log.info("Model %s version %s loaded from %s in %.1f s", info["model_name"],
                     info["registry_version"], settings.bundle_dir, time.perf_counter() - start)
        yield

    docs = {} if settings.docs else {"docs_url": None, "redoc_url": None, "openapi_url": None}
    app = FastAPI(title="Care Sound Monitor", version="1.0.0", lifespan=lifespan, **docs,
                  description="Classifies a home sound into one of the 50 ESC-50 classes and gives its alert "
                              "status. Project G4, MLDS6 (non-commercial use: ESC-50 is CC BY-NC).")
    app.state.predictor, app.state.settings = predictor, settings

    key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

    def check_key(key: Annotated[str | None, Depends(key_header)] = None) -> None:
        if settings.api_key and not (key and secrets.compare_digest(key, settings.api_key)):
            raise HTTPException(401, "Missing or incorrect X-API-Key header")

    def loaded(request: Request) -> SoundPredictor:
        if request.app.state.predictor is None:
            raise HTTPException(503, "The model is not loaded")
        return request.app.state.predictor

    @app.post("/predict", response_model=PredictResponse, dependencies=[Depends(check_key)],
              summary="Classify one audio clip (multipart file or base64 JSON)")
    async def predict(request: Request,
                      model: Annotated[SoundPredictor, Depends(loaded)],
                      top_k: Annotated[int | None, Query(ge=1, le=N_CLASSES, description="Number of classes")] = None,
                      ) -> PredictResponse:
        request_id, start = uuid.uuid4().hex[:8], time.perf_counter()
        k = top_k or settings.top_k
        try:
            audio, name = await _read_audio(request, settings.max_bytes)
            # The prediction is CPU work: run it in the thread pool, so other requests go on.
            result = await run_in_threadpool(model.predict, audio, top_k=k, name=name)
        except AudioError as e:
            status = 400 if e.kind == "decode" else 422
            log.info("request=%s status=%d reason=%s", request_id, status, e)
            raise HTTPException(status, str(e)) from e
        except HTTPException as e:
            log.info("request=%s status=%d reason=%s", request_id, e.status_code, e.detail)
            raise
        ms = round(1000 * (time.perf_counter() - start))
        # One line for each request. Never the audio: home audio is private data.
        log.info("request=%s status=200 top_k=%d label=%s probability=%.3f alert=%s processing_ms=%d "
                 "model=%s/%s", request_id, k, result.label, result.probability, result.alert, ms,
                 result.model["name"], result.model["version"])
        return PredictResponse.from_prediction(result, ms)

    @app.get("/health", response_model=HealthResponse, responses={503: {"model": HealthResponse}},
             summary="200 when the model is loaded")
    def health(request: Request):
        model = request.app.state.predictor
        if model is None:
            from fastapi.responses import JSONResponse

            return JSONResponse(HealthResponse(status="loading").model_dump(), status_code=503)
        info = model.info
        return HealthResponse(status="ok", git_commit=info.get("git_commit"),
                              model=ModelOut(name=str(info["model_name"]), version=str(info["registry_version"])))

    return app


app = create_app()
