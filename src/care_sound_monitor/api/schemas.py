"""Request and response bodies of the API (the interface contract, published at ``/openapi.json``)."""

from __future__ import annotations

from pydantic import BaseModel, Field

from care_sound_monitor.api.ports import Prediction


class PredictJSON(BaseModel):
    """``POST /predict`` with ``Content-Type: application/json``."""

    audio_base64: str = Field(description="The audio file (WAV, FLAC or OGG), encoded in base64")
    filename: str | None = Field(None, description="Optional file name; it sets the noise seed of the cleaning")


class ClassScoreOut(BaseModel):
    class_id: int
    label: str
    probability: float


class ModelOut(BaseModel):
    name: str
    version: str


class PredictResponse(BaseModel):
    label: str = Field(description="Most probable class")
    class_id: int
    probability: float
    use_group: str = Field(description="urgent, health, activity or ambient")
    alert: bool = Field(description="True if the class and its probability meet the alert rule")
    top_k: list[ClassScoreOut] = Field(description="The most probable classes, highest first")
    audio_seconds: float = Field(description="Length of the received audio; only the first 5 s are used")
    model: ModelOut
    processing_ms: int

    @classmethod
    def from_prediction(cls, p: Prediction, processing_ms: int) -> PredictResponse:
        return cls(label=p.label, class_id=p.class_id, probability=p.probability, use_group=p.use_group,
                   alert=p.alert, audio_seconds=p.audio_seconds, model=ModelOut(**p.model),
                   top_k=[ClassScoreOut(class_id=s.class_id, label=s.label, probability=s.probability)
                          for s in p.top],
                   processing_ms=processing_ms)


class HealthResponse(BaseModel):
    status: str
    model: ModelOut | None = None
    git_commit: str | None = None
