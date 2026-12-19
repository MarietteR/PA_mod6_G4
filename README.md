# Team Data Science Project Template

Esta plantilla es una implementación de la plantilla de proyecto de Team Data Science Process que actualmente se utiliza en el "Programa de Formación en Machine Learning y Data Science" en la Universidad Nacional de Colombia.

Esta plantilla proporciona las siguientes carpetas y archivos:

* `src`: acá debe ir el código o implementación del proyecto en Python.
* `docs`: en esta carpeta se encuentran las plantillas de los documentos definidos en la metodología.
* `scripts`: esta carpeta debe contener los scripts/notebooks que se ejecutarán.
* `pyproject.toml`: archivo de definición del proyecto en Python.

---

## Proyecto G4: sistema de reconocimiento de sonidos para el apoyo en el cuidado de personas con necesidades especiales

Ciclo de vida MLOps reproducible (Git + DVC + MLflow, metodología TDSP) sobre el dataset [ESC-50](https://github.com/karolpiczak/ESC-50). Paquete Python: `src/care_sound_monitor`.

### Inicio rápido: datos v1 (crudos) y v2 (procesados)

Instalación del entorno con Poetry: ver [`utils/DEPENDENCIES_USAGE.md`](utils/DEPENDENCIES_USAGE.md).

```bash
poetry install
poetry run python scripts/data_acquisition/main.py   # v1: descarga ESC-50 (commit fijado, SHA-256 verificado), extrae y valida
poetry run python scripts/preprocessing/main.py      # v2: limpieza, log-mel y MFCC, particiones y verificación
poetry run python scripts/eda/main.py                # figuras y cifras del reporte de datos
poetry run python scripts/feature_extraction/main.py  # fase 3: características F2 y F4 (YAMNet) en data/features/
poetry run python scripts/modeling/main.py           # fase 3: construye y comprueba los modelos (sin entrenarlos)
poetry run python scripts/training/main.py           # fase 3: entrena, elige el ganador con el fold 4 y lo fija
poetry run python scripts/evaluation/main.py         # fase 3: validación de 5 folds, métricas, figuras y registro en MLflow
poetry run python scripts/inference/main.py export   # fase 4: paquete de servicio del campeón en models/serving/ (sin MLflow)
poetry run python scripts/inference/main.py check    # fase 4: compara el paquete con las predicciones del fold 5 de la fase 3
poetry run python scripts/inference/main.py predict data/raw/ESC-50-master/audio/5-221528-A-39.wav  # clase, grupo y alerta
poetry run pytest -q                                 # pruebas unitarias (offline)
poetry run dvc repro                                 # alternativa: ejecuta las etapas de dvc.yaml que cambiaron
```

Inferencia desde Python (fase 4; carga `models/serving/` o `$CSM_BUNDLE_DIR` en la primera llamada):

```python
from care_sound_monitor.inference import predict
predict("data/raw/ESC-50-master/audio/5-221528-A-39.wav").pairs()   # [("glass_breaking", 0.93), ...]
```

API REST (fase 4; detalles en [`docs/deployment/deploymentdoc.md`](docs/deployment/deploymentdoc.md); diseño del código en [`src/care_sound_monitor/inference/README.md`](src/care_sound_monitor/inference/README.md) y [`src/care_sound_monitor/api/README.md`](src/care_sound_monitor/api/README.md)):

```bash
poetry run python scripts/deployment/main.py                # inicia la API en http://localhost:8000 (docs en /docs)
poetry run python scripts/deployment/main.py --benchmark 50 # mide una API en marcha: arranque y latencia
docker build -t care-sound-monitor:<versión> .              # imagen con models/serving/ (<versión> = registry_version)
docker run --rm -p 8000:8000 care-sound-monitor:<versión>
curl -X POST "http://localhost:8000/predict?top_k=3" -F "file=@data/raw/ESC-50-master/audio/5-221528-A-39.wav"
```

Notebooks comentados: [`scripts/eda/exploratory_data_analysis.ipynb`](scripts/eda/exploratory_data_analysis.ipynb), [`scripts/preprocessing/audio_preprocessing_esc50_revisado.ipynb`](scripts/preprocessing/audio_preprocessing_esc50_revisado.ipynb), [`scripts/feature_extraction/feature_experiments.ipynb`](scripts/feature_extraction/feature_experiments.ipynb), [`scripts/modeling/modeling_experiments.ipynb`](scripts/modeling/modeling_experiments.ipynb) y [`scripts/training/training_validation_experiments.ipynb`](scripts/training/training_validation_experiments.ipynb).

Procedimiento de entrenamiento y evaluación (también en Google Colab): [`scripts/training/README.md`](scripts/training/README.md).

Reportes de modelado: [`docs/modeling/baseline_models.md`](docs/modeling/baseline_models.md) y [`docs/modeling/model_report.md`](docs/modeling/model_report.md). Para ver los experimentos: `poetry run mlflow ui --backend-store-uri sqlite:///mlruns.db`.

Documentación: [`docs/business_understanding/project_charter.md`](docs/business_understanding/project_charter.md), [`docs/data/data_definition.md`](docs/data/data_definition.md), [`docs/data/data_dictionary.md`](docs/data/data_dictionary.md), [`docs/data/data_summary.md`](docs/data/data_summary.md).
