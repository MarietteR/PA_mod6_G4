"""Start the REST API, or measure a running one.

Usage (from the repository root, inside the project environment):

    python scripts/deployment/main.py                     # start the API (uvicorn)
    python scripts/deployment/main.py --benchmark 50      # measure a running API

Environment variables (start):
    CSM_BUNDLE_DIR      serving bundle (default models/serving; scripts/inference/main.py export)
    CSM_HOST, CSM_PORT  address and port (default 0.0.0.0 and 8000)
    CSM_WORKERS         processes; each one loads the model (default 1)
    CSM_TOP_K, CSM_MAX_UPLOAD_MB, CSM_API_KEY, CSM_DOCS, CSM_LOG_LEVEL   see the deployment document

Outputs (--benchmark):
    reports/deployment/benchmark.json     time to the first GET /health = 200, and POST /predict latency

Exit code is 1 if the bundle is missing (start), or if the API does not answer (benchmark).
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import statistics
import sys
import time
import urllib.error
import urllib.request
import uuid
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from care_sound_monitor import config

log = logging.getLogger("deployment")

DEFAULT_CLIP = config.DATASET_DIR / config.AUDIO_RELDIR / "5-221528-A-39.wav"   # glass_breaking, fold 5
DEFAULT_REPORT = config.PROJECT_ROOT / "reports" / "deployment" / "benchmark.json"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--benchmark", type=int, metavar="N", help="Send N requests to a running API and measure them")
    p.add_argument("--url", default=f"http://localhost:{os.environ.get('CSM_PORT', '8000')}",
                   help="API address for --benchmark (default: %(default)s)")
    p.add_argument("--file", type=Path, default=DEFAULT_CLIP, help="Audio file for --benchmark (default: %(default)s)")
    p.add_argument("--wait", type=float, default=120.0, help="Seconds to wait for GET /health = 200 (default: 120)")
    p.add_argument("--report", type=Path, default=DEFAULT_REPORT, help="Benchmark result (default: %(default)s)")
    return p.parse_args(argv)


def serve() -> int:
    import uvicorn

    bundle = Path(os.environ.get("CSM_BUNDLE_DIR", config.PROJECT_ROOT / "models" / "serving"))
    if not (bundle / "serving_config.json").exists():
        log.error("No serving bundle in %s. Run: python scripts/inference/main.py export", bundle)
        return 1
    uvicorn.run("care_sound_monitor.api.app:app", host=os.environ.get("CSM_HOST", "0.0.0.0"),
                port=int(os.environ.get("CSM_PORT", "8000")), workers=int(os.environ.get("CSM_WORKERS", "1")),
                log_level=os.environ.get("CSM_LOG_LEVEL", "info"))
    return 0


def _multipart(path: Path) -> tuple[bytes, str]:
    boundary = uuid.uuid4().hex
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{path.name}\"\r\n"
            "Content-Type: application/octet-stream\r\n\r\n").encode() + path.read_bytes() + \
        f"\r\n--{boundary}--\r\n".encode()
    return body, f"multipart/form-data; boundary={boundary}"


def _headers() -> dict[str, str]:
    key = os.environ.get("CSM_API_KEY")
    return {"X-API-Key": key} if key else {}


def wait_for_health(url: str, timeout: float) -> tuple[float, dict]:
    """Seconds until ``GET /health`` gives 200, and its body."""
    start = time.perf_counter()
    while True:
        try:
            with urllib.request.urlopen(f"{url}/health", timeout=5) as r:
                return time.perf_counter() - start, json.load(r)
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            if time.perf_counter() - start > timeout:
                raise TimeoutError(f"{url}/health did not give 200 in {timeout:.0f} s") from None
            time.sleep(0.25)


def benchmark(args: argparse.Namespace) -> dict:
    waited, health = wait_for_health(args.url, args.wait)
    body, content_type = _multipart(args.file)
    times, label = [], None
    for i in range(args.benchmark + 1):  # the first request is a warm-up; it is not measured
        req = urllib.request.Request(f"{args.url}/predict", data=body, method="POST",
                                     headers={"Content-Type": content_type, **_headers()})
        start = time.perf_counter()
        with urllib.request.urlopen(req, timeout=60) as r:
            label = json.load(r)["label"]
        if i:
            times.append(1000 * (time.perf_counter() - start))
    return {
        "measured_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "url": args.url, "file": args.file.name, "file_bytes": args.file.stat().st_size,
        "model": health.get("model"), "label": label, "requests": len(times),
        "wait_for_health_s": round(waited, 2),
        "latency_ms": {"median": round(statistics.median(times), 1),
                       "p95": round(float(np.percentile(times, 95)), 1),
                       "mean": round(statistics.fmean(times), 1),
                       "min": round(min(times), 1), "max": round(max(times), 1)},
    }


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    args = parse_args(argv)
    if not args.benchmark:
        return serve()
    try:
        result = benchmark(args)
    except (OSError, TimeoutError, ValueError, KeyError) as e:  # urllib errors are OSError
        log.error("Benchmark failed: %s", e)
        return 1
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    lat = result["latency_ms"]
    log.info("%d requests: median %.0f ms, p95 %.0f ms (health after %.1f s); written to %s",
             result["requests"], lat["median"], lat["p95"], result["wait_for_health_s"], args.report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
