from collections.abc import Callable
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import Annotated, Protocol
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, UploadFile


class AudioPredictor(Protocol):
    name: str
    version: str

    def predict(self, payload: bytes, filename: str) -> dict: ...


@dataclass
class DummyPredictor:
    name: str = "dummy"
    version: str = "0"

    def predict(self, payload: bytes, filename: str) -> dict:
        return {
            "label": "unknown",
            "confidence": 0.0,
            "filename": filename,
            "bytes_received": len(payload),
        }


class API:
    def __init__(
        self,
        predictor: AudioPredictor | None = None,
        predictor_factory: Callable[[], AudioPredictor] | None = None,
        max_bytes: int = 10 * 1024 * 1024,
    ) -> None:
        self.predictor = predictor
        self.predictor_factory = predictor_factory or DummyPredictor
        self.max_bytes = max_bytes
        self.app = FastAPI(title="Care Sound Monitor", version="0.1.0", lifespan=self._lifespan)
        self._register_routes()

    @asynccontextmanager
    async def _lifespan(self, _app: FastAPI):
        if self.predictor is None:
            self.predictor = self.predictor_factory()
        yield

    def _register_routes(self) -> None:
        @self.app.get("/health")
        def health() -> dict[str, str]:
            model = self.predictor or DummyPredictor()
            return {"status": "ok", "model": model.name, "model_version": model.version}

        @self.app.post("/predict")
        async def predict(file: Annotated[UploadFile, File()]) -> dict:
            payload = await file.read()
            if not payload:
                raise HTTPException(status_code=400, detail="Archivo vacío")
            if len(payload) > self.max_bytes:
                raise HTTPException(status_code=413, detail="Archivo demasiado grande")

            model = self.predictor or DummyPredictor()
            result = model.predict(payload, file.filename or "audio.wav")
            return {
                "prediction_id": str(uuid4()),
                "model": {"name": model.name, "version": model.version},
                **result,
            }
