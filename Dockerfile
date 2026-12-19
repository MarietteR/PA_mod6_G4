# Care Sound Monitor API: the Phase 3 champion behind POST /predict (see src/care_sound_monitor/api/README.md).
#   python scripts/inference/main.py export          # 1. write models/serving/
#   docker build -t care-sound-monitor:<version> .   # 2. <version> = registry_version in serving_config.json
#   docker run --rm -p 8000:8000 care-sound-monitor:<version>
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    TF_CPP_MIN_LOG_LEVEL=2 \
    CSM_BUNDLE_DIR=/app/models/serving \
    CSM_PORT=8000

WORKDIR /app

# Dependencies first: this layer changes only when requirements-serving.txt changes.
COPY requirements-serving.txt .
RUN pip install -r requirements-serving.txt

# The package without its training dependencies (MLflow, DVC, KerasTuner, ...).
COPY pyproject.toml README.md ./
COPY src/ src/
RUN pip install --no-deps . && rm -rf src

COPY scripts/deployment/main.py scripts/deployment/main.py
COPY models/serving/ models/serving/

# Not root. The bundle is readable by all users and writable by none (also for a bundle that was copied by hand).
RUN useradd --create-home --uid 1000 app && chmod -R a+rX,a-w models/serving
USER app

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=4)"

CMD ["python", "scripts/deployment/main.py"]
