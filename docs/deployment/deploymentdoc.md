# Despliegue de modelos

Servicio web que recibe un clip de audio y devuelve el nombre del sonido, su grupo de uso y su estado de alerta, como pide el acta del proyecto (sección «Despliegue»). El diseño del código está en `src/care_sound_monitor/inference/README.md` (núcleo de inferencia) y `src/care_sound_monitor/api/README.md` (API).

> **Estado (19 de diciembre de 2026).** El servicio usa el campeón de la fase 3 (M3, versión 1 del registro). El paquete se exportó en el entorno bloqueado de Poetry y coincide con las predicciones de la fase 3 en los 397 clips del fold 5. Las cifras de este documento se midieron con ese modelo.

## Infraestructura

- **Nombre del modelo:** `esc50-classifier`, alias `champion`, en el registro de MLflow (`mlruns.db`). Modelo: **M3**, versión **1** del registro (run `80af3fdaae584a25a4d98254f1bb4f4f`), es decir, embeddings YAMNet (media y máximo, 2048 valores), escalado, PCA a 256 y regresión logística. El paquete de servicio guarda el origen exacto del modelo en `models/serving/serving_config.json`: `model_name`, `registry_version`, `run_id`, `git_commit` y `data_version`. La etiqueta de la imagen Docker es la versión del registro (`care-sound-monitor:1`). El modelo se entrenó en Google Colab con el código del commit `b1bc09e`; MLflow y el paquete muestran `git_commit: unknown` porque el archivo enviado a Colab no incluía `.git` (ver `docs/modeling/model_report.md`).
- **Plataforma de despliegue:** contenedor Docker. La referencia es un computador de la red local, por ejemplo el del hogar o el del cuidador. Así el audio no sale de la casa y no hay costo de nube. La misma imagen funciona en una VM en la nube o en un servicio de contenedores sin servidor (ver «Costos»).
- **Requisitos técnicos:**

  | Recurso | Valor | Nota |
  | --- | --- | --- |
  | CPU | 2 vCPU (x86-64 o ARM64) | No necesita GPU |
  | RAM | 1 GB por proceso (2 GB recomendados) | Medido: 493 MiB por contenedor |
  | Disco | 3 GB | Imagen de 2,79 GB; TensorFlow ocupa 2,04 GB |
  | Software | Docker 24 o más reciente | Sin Docker: Python 3.12 y Poetry |
  | Paquetes de la imagen | `requirements-serving.txt` | Mismas versiones que `poetry.lock`: TensorFlow 2.22.0, Keras 3.16.0, scikit-learn 1.9.1, FastAPI 0.168.3, Uvicorn 0.58.0 |
  | Red | Puerto 8000/TCP | Detrás de un proxy HTTPS si sale de la red local |

- **Requisitos de seguridad:**
  - **Privacidad del audio:** el servicio no guarda el audio y no lo escribe en los registros. Cada solicitud deja una sola línea de registro, con el identificador, el estado, la clase, la probabilidad, la alerta, el tiempo y la versión del modelo. Una prueba lo comprueba.
  - **Acceso:** clave opcional. Con `CSM_API_KEY` definida, `POST /predict` exige el encabezado `X-API-Key` y responde 401 si falta o es incorrecto. `GET /health` no pide clave.
  - **Tamaño de las solicitudes:** el servicio rechaza un cuerpo mayor que `CSM_MAX_UPLOAD_MB` (5 MB por defecto) con 413, antes de decodificarlo. Acepta audio de 0,25 s a 30 s.
  - **Cifrado:** la API usa HTTP. Fuera de la red local hay que poner un proxy inverso con TLS delante (por ejemplo Caddy o Nginx), o usar el HTTPS de la plataforma en la nube.
  - **Contenedor:** se ejecuta con el usuario `app`, no con `root`. El paquete del modelo es de solo lectura. La imagen no contiene datos, MLflow, DVC ni notebooks.
  - **Licencia:** ESC-50 es CC BY-NC. El servicio solo puede tener un uso no comercial.
- **Diagrama de arquitectura:** puertos y adaptadores (arquitectura hexagonal). El núcleo de inferencia no conoce HTTP, y la API no conoce TensorFlow.

  ```mermaid
  flowchart LR
      CLIENT["Cliente<br/>(terminal, UI, curl)"]
      subgraph DOCKER["Contenedor care-sound-monitor:&lt;versión&gt;"]
          subgraph API["API (care_sound_monitor.api)"]
              HTTP["Adaptador de entrada<br/>app.py (FastAPI)<br/>archivo o base64 → bytes"]
              PORT{{"Puerto<br/>SoundPredictor"}}
          end
          subgraph CORE["Inferencia (care_sound_monitor.inference)"]
              PRED["Predictor<br/>bytes → onda → limpieza → YAMNet → M3"]
              BUNDLE[("models/serving/<br/>modelo, YAMNet, etiquetas, configuración")]
          end
      end
      MLFLOW[("Registro MLflow<br/>esc50-classifier@champion")]
      CLIENT -->|"POST /predict"| HTTP --> PORT
      PORT -. "implementado por" .-> PRED --> BUNDLE
      MLFLOW -->|"scripts/inference/main.py export<br/>(entorno de entrenamiento)"| BUNDLE
  ```

  **Fuera del alcance actual:** la exportación a ONNX, `POST /feedback`, la base de datos de producción y las notificaciones a dispositivos. Con puertos y adaptadores, se pueden agregar sin cambiar el núcleo de inferencia. El contrato de interfaz es el esquema OpenAPI (`/docs`, `/openapi.json`).

### Costos

Los precios se revisaron el 18 de diciembre de 2026 en las páginas de precios de AWS y Google Cloud y en calculadoras de terceros, y son aproximados. Confírmelos en la calculadora oficial antes de comprometer un presupuesto, porque cambian por región y en el tiempo.

| Opción | Recursos | Costo mensual aproximado (USD) | Ventajas y límites |
| --- | --- | --- | --- |
| **Computador local o servidor del hogar (referencia)** | Un equipo existente, 2 vCPU, 2 GB de RAM | 0 (solo electricidad) | El audio no sale de la casa. Sin escalado automático. |
| VM en la nube: AWS EC2 `t3.medium` (2 vCPU, 4 GiB), us-east-1, Linux, bajo demanda | 1 VM encendida todo el mes (730 h × 0,0416 USD/h) | ≈ 30, más el disco (≈ 1-2) | Simple y con costo fijo. Hay que administrar el sistema operativo. Con un plan de ahorro de 1 año, ≈ 22. |
| Contenedores sin servidor: Google Cloud Run (1 vCPU, 2 GiB, mínimo 0 instancias) | Pago por uso: 0,000024 USD por vCPU-s y 0,0000025 USD por GiB-s; 0,40 USD por millón de solicitudes | ≈ 0 para una demostración (cabe en la capa gratuita) | Sin servidor que administrar. El arranque en frío tarda unos segundos porque TensorFlow debe cargar (3,9 s medidos en Docker local). |
| Cloud Run con 1 instancia siempre activa | 1 vCPU y 2 GiB durante 730 h | ≈ 75 o menos (la tarifa de instancia inactiva es menor) | Sin arranque en frío. |

Otros costos: el registro de imágenes (≈ 0,10 USD por GB al mes, es decir ≈ 0,30 USD para esta imagen) y la transferencia de datos (un clip WAV de 5 s pesa ≈ 0,44 MB).

**Costo de las personas:** el mantenimiento de abajo necesita unas 4 horas al mes, más 2 horas cada vez que llega un modelo nuevo. Con la tarifa del acta del proyecto (100.000 COP por hora), son ≈ 400.000 COP al mes.

## Código de despliegue

- **Archivo principal:** `src/care_sound_monitor/api/app.py` (la aplicación FastAPI y `create_app()`). Se inicia con `scripts/deployment/main.py`, que ejecuta Uvicorn. El núcleo de inferencia está en `src/care_sound_monitor/inference/predictor.py`.
- **Rutas de acceso a los archivos:**

  | Archivo | Función |
  | --- | --- |
  | `src/care_sound_monitor/inference/predictor.py` | `Predictor` y `predict()`: audio → limpieza → YAMNet → modelo → resultado |
  | `src/care_sound_monitor/inference/bundle.py` | Exporta y carga el paquete de servicio, y comprueba el SHA-256 y las versiones |
  | `src/care_sound_monitor/api/ports.py` | Puerto `SoundPredictor` |
  | `src/care_sound_monitor/api/schemas.py` | Cuerpos de solicitud y respuesta (Pydantic) |
  | `src/care_sound_monitor/api/app.py` | Adaptador FastAPI: rutas, errores, clave y registros |
  | `scripts/inference/main.py` | `export`, `predict` y `check` (paridad con la fase 3) |
  | `scripts/deployment/main.py` | Inicia la API, y `--benchmark` la mide |
  | `models/serving/` | Paquete de servicio: `model.joblib`, `yamnet/`, `labels.json` y `serving_config.json`. Lo versiona DVC (etapa `export`), no Git. |
  | `Dockerfile`, `.dockerignore`, `requirements-serving.txt` | Imagen de producción |
  | `tests/test_inference.py`, `tests/test_api.py` | Pruebas de los dos módulos |

- **Variables de entorno:**

  | Variable | Valor por defecto | Significado |
  | --- | --- | --- |
  | `CSM_BUNDLE_DIR` | `models/serving` (`/app/models/serving` en Docker) | Carpeta del paquete de servicio |
  | `CSM_HOST` / `CSM_PORT` | `0.0.0.0` / `8000` | Dirección y puerto |
  | `CSM_WORKERS` | `1` | Procesos de Uvicorn. Cada uno carga el modelo (≈ 0,5 GB). |
  | `CSM_TOP_K` | `5` | Clases que devuelve la respuesta si la solicitud no indica `top_k` |
  | `CSM_MAX_UPLOAD_MB` | `5` | Tamaño máximo de la solicitud |
  | `CSM_API_KEY` | (vacía) | Si tiene valor, `POST /predict` exige `X-API-Key` |
  | `CSM_DOCS` | `true` | `false` quita `/docs` y `/openapi.json` |
  | `CSM_LOG_LEVEL` | `info` | Nivel de registro |
  | `TF_NUM_INTRAOP_THREADS` | (el de TensorFlow) | Hilos de YAMNet por solicitud |

  Los valores del modelo no son variables de entorno, sino que vienen de `params.yaml` (sección `serving`) y quedan fijos en el paquete al exportarlo: regla de alerta (grupo `urgent` con probabilidad ≥ 0,5), duración mínima y máxima, agregación de YAMNet y umbral de silencio.

## Documentación del despliegue

- **Instrucciones de instalación:**

  1. En el entorno de entrenamiento, con la fase 3 terminada (el campeón está en `mlruns.db`), exporte y compruebe el paquete:

     ```bash
     poetry install
     poetry run python scripts/inference/main.py export   # crea models/serving/
     poetry run python scripts/inference/main.py check    # paridad con el fold 5 de la fase 3 (≥ 99,5 %)
     ```

  2. Construya la imagen con la versión del modelo como etiqueta:

     ```bash
     VERSION=$(python -c "import json; print(json.load(open('models/serving/serving_config.json'))['registry_version'])")
     docker build -t care-sound-monitor:$VERSION .
     ```

  3. Inicie el contenedor:

     ```bash
     docker run -d --name care-sound-monitor -p 8000:8000 --restart unless-stopped care-sound-monitor:$VERSION
     ```

  **Sin Docker** (desarrollo): `poetry run python scripts/deployment/main.py`.

  **En un Mac con Apple Silicon**, la imagen se construye para `linux/arm64`, porque TensorFlow 2.22 tiene rueda para esa plataforma. Para un servidor x86-64, agregue `--platform linux/amd64` a `docker build`.

- **Instrucciones de configuración:**
  - Use `-e` en `docker run` para cambiar las variables de entorno. Ejemplo con clave y sin documentación: `docker run -e CSM_API_KEY=<clave> -e CSM_DOCS=false -p 8000:8000 care-sound-monitor:$VERSION`.
  - **Más capacidad:** el servicio no guarda estado, así que se puede escalar de dos formas. Horizontal: más contenedores iguales detrás de un balanceador. Vertical: aumentar `CSM_WORKERS` si el equipo tiene núcleos y RAM libres (≈ 0,5 GB por proceso).
  - **HTTPS:** ponga un proxy inverso delante del puerto 8000, o use el HTTPS de la plataforma.
  - **Estado:** Docker revisa `GET /health` cada 30 s (`HEALTHCHECK`). Un balanceador debe usar la misma ruta.

- **Instrucciones de uso:**

  Enviar un archivo (multipart):

  ```bash
  curl -X POST "http://localhost:8000/predict?top_k=3" -F "file=@5-221528-A-39.wav"
  ```

  Enviar el audio en base64 (JSON):

  ```bash
  curl -X POST http://localhost:8000/predict -H "Content-Type: application/json" \
       -d "{\"audio_base64\": \"$(base64 -i 5-221528-A-39.wav)\", \"filename\": \"5-221528-A-39.wav\"}"
  ```

  Respuesta (200) del contenedor `care-sound-monitor:1`:

  ```json
  {
    "label": "glass_breaking", "class_id": 39, "probability": 0.958,
    "use_group": "urgent", "alert": true,
    "top_k": [{"class_id": 39, "label": "glass_breaking", "probability": 0.958},
              {"class_id": 34, "label": "can_opening", "probability": 0.009},
              {"class_id": 12, "label": "crackling_fire", "probability": 0.006}],
    "audio_seconds": 5.0, "model": {"name": "M3", "version": "1"}, "processing_ms": 57
  }
  ```

  | Código | Causa |
  | --- | --- |
  | 400 | El base64 no es válido, o el archivo no es audio legible (WAV, FLAC u OGG) |
  | 401 | Falta `X-API-Key` o es incorrecta (solo con `CSM_API_KEY`) |
  | 413 | La solicitud supera `CSM_MAX_UPLOAD_MB` |
  | 415 | El `Content-Type` no es `multipart/form-data` ni `application/json` |
  | 422 | Falta un campo, `top_k` está fuera de 1-50, o el audio es muy corto, muy largo o silencioso |
  | 503 | El modelo aún no está cargado |

  - Todos los errores tienen el formato `{"detail": "<motivo>"}`.
  - `GET /health` responde `{"status": "ok", "model": {...}, "git_commit": "..."}`.
  - La documentación interactiva está en `http://localhost:8000/docs`.
  - Desde Python, sin la API: `from care_sound_monitor.inference import predict; predict("clip.wav").pairs()`.

- **Instrucciones de mantenimiento:**

  1. **Modelo nuevo** (responsable: científico de datos). La fase 3 registra un nuevo campeón. Luego:
     1. Ejecute `export` y después `check`. La paridad debe ser ≥ 99,5 %.
     2. Ejecute `docker build -t care-sound-monitor:<versión nueva> .`.
     3. Inicie el contenedor nuevo y espere a que `GET /health` = 200 muestre la versión nueva.
     4. Detenga el contenedor anterior.
     5. Ejecute `scripts/deployment/main.py --benchmark 50` y actualice la tabla de resultados.

     **Para volver atrás**, inicie de nuevo la etiqueta anterior. Por eso cada imagen lleva la versión del modelo y las imágenes anteriores se conservan.
  2. **Dependencias** (cada mes; responsable: ingeniero de datos).
     1. Actualice `poetry.lock` y `requirements-serving.txt` con las mismas versiones.
     2. Ejecute `poetry run pytest -q` y `check`.
     3. Si cambia scikit-learn o Keras, exporte el paquete de nuevo. Si no lo hace, `load_bundle()` se niega a cargar un paquete de otra versión.
  3. **Monitoreo** (semanal; responsable: líder del proyecto). Revise los registros (`docker logs care-sound-monitor`):
     - errores 4xx y 5xx;
     - `processing_ms`;
     - número de alertas por día.

     Muchas alertas o muchos 422 pueden indicar un problema del micrófono o un cambio en el audio. El estado del contenedor está en `docker inspect --format '{{.State.Health.Status}}' care-sound-monitor`.
  4. **YAMNet:** el paquete incluye su copia y el servicio no lo descarga al iniciar, porque la dirección de descarga puede dejar de funcionar. Conserve `data/external/yamnet/yamnet.tar.gz` en el remoto de DVC.
  5. **Seguridad:** cambie `CSM_API_KEY` si se filtra. Actualice la imagen base `python:3.12-slim` cada mes para recibir los parches de seguridad. Nunca active registros que incluyan el cuerpo de las solicitudes.

### Resultados

| Medida | Valor | Fuente |
| --- | --- | --- |
| Paridad de características: YAMNet del servicio frente a `data/features/yamnet_meanmax.npy` (40 clips del fold 5) | Idénticas (diferencia máxima 0,0) | Plan 1, estado |
| Paridad de predicciones con `cv_predictions.csv` (397 clips del fold 5) | 397 de 397 (100 %) | `scripts/inference/main.py check` → `reports/deployment/parity.json` |
| Arranque del contenedor hasta `GET /health` = 200 | 3,9 s (meta: < 30 s) | `reports/deployment/benchmark.json` |
| Latencia de `POST /predict` con un WAV de 5 s en Docker (50 solicitudes) | Mediana 41 ms, p95 58 ms (meta: p95 < 500 ms) | `reports/deployment/benchmark.json` |
| Latencia sin Docker (macOS, M1 Pro) | Mediana 16,6 ms, p95 17 ms (arranque hasta `GET /health` = 200: 10,2 s) | `reports/deployment/benchmark.json` |
| Memoria del contenedor | 493 MiB | `docker stats` |
| Tamaño de la imagen | 2,79 GB (meta: < 2 GB, **no cumplida**) | `docker image ls` |
| Pruebas | 34 de inferencia y 23 de la API; las pruebas de la API no cargan TensorFlow | `poetry run pytest -q` |

**La imagen no cumple la meta de 2 GB** porque TensorFlow 2.22 ocupa 2,04 GB y el resto suma ≈ 0,75 GB. Hay dos opciones para reducirla en una fase posterior: convertir YAMNet y el modelo a ONNX o TFLite, que eliminaría TensorFlow, o calcular el embedding en el dispositivo del borde.

### Limitaciones

- **Solo se analizan los primeros 5 s** del audio, después de recortar el silencio. Lo que viene después no se escucha. Una ventana deslizante es una mejora pendiente.
- **Clases fijas:** el modelo solo conoce las 50 clases de ESC-50. Un sonido de otra clase recibe igual la clase más parecida.
- **Datos de laboratorio:** los resultados con ESC-50 pueden ser mejores que con audio real del hogar (micrófono, distancia, ruido). Falta probar con grabaciones reales.
- **Alertas sin envío:** el servicio calcula la alerta, pero no la envía a dispositivos (fuera del alcance actual).
- **Uso no comercial:** licencia CC BY-NC de ESC-50.

## Fuentes

- [Precios de Amazon EC2 bajo demanda](https://aws.amazon.com/ec2/pricing/on-demand/) y [Amazon EC2 T3](https://aws.amazon.com/ec2/instance-types/t3/); referencias de terceros para `t3.medium`: [Holori](https://calculator.holori.com/aws/ec2/t3.medium) y [DoIT](https://www.doit.com/compute/spot/us-east-1/t3.medium).
- [Precios de Google Cloud Run](https://cloud.google.com/run/pricing).
- Diseño del código: `src/care_sound_monitor/inference/README.md` y `src/care_sound_monitor/api/README.md`.
