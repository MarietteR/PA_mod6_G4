# Definición de los datos

El proyecto usa dos versiones de datos, ambas reproducibles desde el código y versionadas con DVC:

| Versión | Contenido | Se genera con | Dónde |
| --- | --- | --- | --- |
| **v1** (crudo) | ESC-50 tal como lo publica su autor: 2.000 WAV de 5 s a 44,1 kHz + metadatos | `scripts/data_acquisition/main.py` y `dvc add` | `data/raw/ESC-50-master/` |
| **v2** (procesado) | Audio limpio a 16 kHz convertido en log-mel (64 × 251) y estadísticas MFCC (40), con particiones sin fuga | `scripts/preprocessing/main.py` (etapa `preprocess` de `dvc.yaml`) | `data/processed/` |

Las versiones v3 (aumento de datos) y v4 (conjunto de prueba con ruido) del plan del proyecto corresponden a la fase de modelado. El aumento de datos ya está disponible en el generador de lotes (`LogMelBatchGenerator(augment=True)`) y la mezcla con ruido a una SNR dada en `mix_at_snr`.

## Origen de los datos

- **Fuente:** dataset público **ESC-50: Dataset for Environmental Sound Classification** (Piczak, 2015), repositorio oficial <https://github.com/karolpiczak/ESC-50>. Los clips fueron extraídos manualmente de grabaciones de campo públicas de [Freesound.org](https://freesound.org).
- **Forma de obtención:** descarga directa por HTTPS del archivo ZIP de GitHub **fijado a un commit**, no de la rama `master`, para que la versión de los datos no cambie aunque el repositorio de origen cambie.

| Atributo | Valor |
| --- | --- |
| Commit de origen | `33c8ce9eb2cf0b1c2f8bcf322eb349b6be34dbb6` (`master` al 2023-10-13) |
| URL de descarga | `https://codeload.github.com/karolpiczak/ESC-50/zip/33c8ce9eb2cf0b1c2f8bcf322eb349b6be34dbb6` |
| Tamaño del ZIP | 645.8 MB |
| SHA-256 del ZIP | `661183a6f53ef04f12c9bd618fed0ddc1713280d6c94a5a5431e844ba6f6a21f` |
| Tamaño extraído | 884 MB, 2.011 archivos (2.000 WAV + metadatos, licencia y README) |
| Formato del audio | WAV PCM, 44.100 Hz, mono, exactamente 5 s (220.500 muestras) por clip |
| Licencia | CC BY-NC 3.0 (uso no comercial); el subconjunto ESC-10 es CC BY. Atribuciones por clip en `LICENSE`. |
| Cita | Piczak, K. J. (2015). *ESC: Dataset for Environmental Sound Classification*. ACM Multimedia, 1015–1018. DOI `10.1145/2733373.2806390` |

El commit, la URL y el hash están centralizados en `src/care_sound_monitor/config.py` (`SOURCE_COMMIT`, `SOURCE_URL`, `SOURCE_SHA256`).

**Relación con el proyecto.** Las 50 clases se agrupan según el uso que les da el sistema de cuidado (project charter). La agrupación está en `config.USE_GROUPS` y se agrega a los datos como la columna `use_group`:

| Grupo | Clases | Clips | Uso en el sistema |
| --- | --- | --- | --- |
| `urgent` | `glass_breaking` | 40 | Notificación inmediata |
| `health` | `coughing`, `sneezing`, `breathing`, `snoring` | 160 | Conteo por hora y tendencia |
| `activity` | `footsteps`, `door_wood_knock`, `door_wood_creaks`, `pouring_water`, `water_drops`, `toilet_flush`, `brushing_teeth`, `drinking_sipping`, `can_opening`, `washing_machine`, `vacuum_cleaner`, `clock_alarm`, `keyboard_typing`, `mouse_click`, `laughing`, `clapping` | 640 | Señales de rutina; su ausencia prolongada puede generar una alerta |
| `ambient` | las 29 restantes (animales, clima, exteriores, etc.) | 1.160 | Se descartan |

## Especificación de los scripts para la carga de datos

### Adquisición y carga (v1)

| Archivo | Responsabilidad |
| --- | --- |
| `scripts/data_acquisition/main.py` | Punto de entrada (CLI). Descarga, extrae, carga, valida y escribe `reports/data_acquisition.json`. Devuelve código de salida `1` si falla alguna validación de severidad *error*. |
| `src/care_sound_monitor/config.py` | Constantes: rutas, origen fijado, el "contrato" del dataset (2.000 clips, 50 clases × 40, 5 folds × 400, 44,1 kHz, mono, 5 s) y los grupos de uso. |
| `src/care_sound_monitor/database/acquisition.py` | `download_archive` (descarga en streaming a un archivo `.part`, renombrado solo si el SHA-256 coincide), `extract_archive` (extracción protegida contra *zip-slip* y normalización de la carpeta a `ESC-50-master`) y `acquire` (orquesta ambos pasos; es idempotente). |
| `src/care_sound_monitor/database/loading.py` | `load_metadata` (CSV → `DataFrame` tipado con `clip_id`, `major_category`, `use_group` y la ruta de cada WAV), `load_clip`, `iter_clips`, `fold_split`, `class_names`, `summarize` y `validate_dataset` (15 verificaciones de integridad). |

### Análisis exploratorio y preprocesamiento (v2)

| Archivo | Responsabilidad |
| --- | --- |
| `scripts/eda/exploratory_data_analysis.ipynb` | EDA comentado: estructura, variable objetivo, variables individuales, relaciones, ranking de variables y decisiones de limpieza. |
| `scripts/eda/main.py` | Versión reproducible del EDA: genera las figuras de `reports/figures/eda/` y las cifras de `reports/eda_summary.json` citadas en `data_summary.md`. |
| `scripts/preprocessing/audio_preprocessing_esc50_revisado.ipynb` | Preprocesamiento explicado paso a paso, con la verificación de los resultados y el generador de lotes. |
| `scripts/preprocessing/main.py` | Punto de entrada (CLI) del preprocesamiento: v1 → v2, auditoría, prueba de fuga y verificación. Devuelve `1` si falla la validación o la verificación. |
| `src/care_sound_monitor/preprocessing/audio.py` | Funciones por clip: `AudioConfig` (todos los parámetros), `read_mono`, `analyze_clip` (13 descriptores), `trim_padding`, `resample`, `preprocess_clip`, `generate_noise`, `mix_at_snr`, `extract_logmel` y `extract_mfcc_stats`. |
| `src/care_sound_monitor/preprocessing/pipeline.py` | Funciones sobre el dataset: `audit_dataset`, `add_quality_flags`, `assign_splits`, `leakage_probe`, `process_dataset` (paralelo, una lectura por archivo), `save_processed`, `load_processed` y `verify_processed`. |
| `src/care_sound_monitor/preprocessing/generator.py` | `LogMelBatchGenerator`, la versión para audio del `DataGenerator` del curso: lotes estandarizados con estadísticas de entrenamiento y SpecAugment solo en entrenamiento. |
| `src/care_sound_monitor/eda/statistics.py`, `src/care_sound_monitor/visualization/eda.py` | Estadísticas descriptivas (Kruskal-Wallis, información mutua, redundancia) y figuras del EDA. |
| `dvc.yaml` | Etapas `preprocess` y `eda`; `dvc repro` las vuelve a ejecutar solo si cambian sus dependencias. |
| `tests/test_preprocessing.py`, `tests/test_eda.py` | 24 pruebas unitarias sobre señales y un mini-dataset sintéticos (sin descarga; aptas para CI). |

**Ejecución** (desde la raíz del repositorio, ver `utils/DEPENDENCIES_USAGE.md`):

```bash
poetry install
poetry run python scripts/data_acquisition/main.py     # v1: descarga + extracción + validación (~1 min)
poetry run python scripts/preprocessing/main.py        # v2: limpieza + características + verificación (~20 s)
poetry run python scripts/eda/main.py                  # figuras y cifras del reporte (~10 s)
poetry run pytest -q                                   # pruebas unitarias
# o, con DVC: dvc repro  (ejecuta preprocess y eda si cambiaron sus dependencias)
```

**Uso desde código** (fase de modelado):

```python
from care_sound_monitor.preprocessing import LogMelBatchGenerator, load_processed, train_statistics

logmel, mfcc, table = load_processed("data/processed")          # log-mel como memory map
train, val = table[table["split"] == "train"], table[table["split"] == "val"]
stats = train_statistics(logmel, train["idx"])                  # media y desviación solo de train
train_gen = LogMelBatchGenerator(logmel, train, stats, shuffle=True, augment=True)
val_gen = LogMelBatchGenerator(logmel, val, stats)              # sin aumento de datos
X, y = train_gen[0]                                             # X: (32, 64, 251, 1) float32, y: (32,)
X_base, y_base = mfcc[train["idx"]], train["target"]            # baseline MFCC + random forest
```

### Validaciones implementadas (`validate_dataset`) y resultado sobre los datos reales

Resultado: **PASS, 14/15 verificaciones superadas y 1 advertencia documentada**.

| # | Verificación | Severidad | Resultado |
| --- | --- | --- | --- |
| 1 | 2.000 filas en `esc50.csv` | error | ✅ |
| 2 | Sin valores faltantes | error | ✅ |
| 3 | `filename` único | error | ✅ |
| 4 | 50 clases | error | ✅ |
| 5 | 40 clips por clase (balance perfecto) | error | ✅ |
| 6 | Relación `target` ↔ `category` 1:1 | error | ✅ |
| 7 | 5 folds de 400 clips | error | ✅ |
| 8 | El nombre de archivo coincide con `fold`, `take` y `target` | error | ✅ 0 discrepancias |
| 9 | Cada `src_file` está en un único fold **dentro de su clase** (sin fuga) | error | ✅ |
| 10 | Cada `src_file` está en un único fold **entre clases** | advertencia | ⚠️ 4 grabaciones (ver abajo) |
| 11 | ESC-10 = 10 clases completas (400 clips) | error | ✅ |
| 12 | Todos los WAV listados existen | error | ✅ |
| 13 | No hay WAV sin listar | error | ✅ |
| 14 | Formato 44.100 Hz, mono, 220.500 muestras (5 s) | error | ✅ 0 no conformes |
| 15 | Contenido decodificable, no silencioso y offset DC < 0,2 (igual que las pruebas del propio ESC-50) | error | ✅ |

**Hallazgo (advertencia 10):** 4 grabaciones de origen de Freesound se reutilizan en **dos clases distintas y en folds distintos**: `131943` y `209698` (*clock_tick* / *clock_alarm*), y `134049` y `234879` (*hen* / *rooster*). Son 9 clips en total. En v1 no se modifica el dataset, para conservar la comparabilidad con la literatura. En v2 esos 9 clips se marcan como `excluded` en la columna `split`, para que ninguna grabación quede en dos particiones de desarrollo.

## Referencias a rutas o bases de datos origen y destino

El proyecto no usa un motor de base de datos: el almacén es un **sistema de archivos versionado con DVC**. Las tablas se cargan en memoria como `pandas.DataFrame` y las características como arreglos `numpy`, con *memory map* para el log-mel.

```text
GitHub (commit fijado) ──HTTPS──▶ data/external/ESC-50-33c8ce9.zip ──unzip──▶ data/raw/ESC-50-master/  (v1, dvc add)
                                                                                  │
                                         scripts/preprocessing/main.py  (dvc repro: preprocess)
                                                                                  ▼
                                                                         data/processed/  (v2)
                                                                                  │
                                                 scripts/eda/main.py  (dvc repro: eda)
                                                                                  ▼
                                                    reports/figures/eda/, reports/eda_summary.json
```

### Rutas de origen de datos

- **Ubicación:** `https://codeload.github.com/karolpiczak/ESC-50/zip/<SOURCE_COMMIT>`; copia local cacheada en `data/external/ESC-50-33c8ce9.zip`. Para v2, el origen es v1 en `data/raw/ESC-50-master/`.
- **Estructura del archivo de origen** (tras extraer y normalizar la carpeta raíz):

```text
data/raw/ESC-50-master/
├── audio/               2.000 archivos {FOLD}-{CLIP_ID}-{TAKE}-{TARGET}.wav (PCM, 44,1 kHz, mono, 5 s; 844 MB)
├── meta/
│   ├── esc50.csv        metadatos, una fila por clip (ver diccionario de datos)
│   └── esc50-human.xlsx resultados del experimento de clasificación humana (no se usa)
├── LICENSE              licencia y atribución por clip
├── README.md            descripción oficial del dataset
├── esc50.gif, pytest.ini, requirements.txt, tests/   material del repositorio original (no se usa)
```

- **Procedimientos de transformación y limpieza.** v1 es el dataset crudo e inmutable: la carga solo tipa las columnas del CSV, agrega `clip_id`, `major_category`, `use_group` y `path`, y valida. Las transformaciones de v2 se derivan de los hallazgos del EDA (`data_summary.md`). Se aplican a cada clip en este orden (`preprocess_clip`):

| # | Paso | Motivo (hallazgo del EDA) | Parámetro |
| --- | --- | --- | --- |
| 1 | **Validación** y control de faltantes: metadatos sin NaN, todos los WAV existen y son decodificables | Garantizar que no hay que imputar | `validate_dataset` |
| 2 | **Recorte del cero digital** del inicio y del final (eventos de ≥ 0,25 s) | 402 clips con relleno artificial, concentrado en las clases urgentes y de salud | `zero_eps = 1e-5`, `min_event_s = 0.25` |
| 3 | **Remuestreo** polifásico de 44,1 a 16 kHz | Entrada estándar de YAMNet y del CNN; datos 2,8 veces más pequeños | `sr = 16000` |
| 4 | **Normalización de nivel**: RMS a -26 dBFS con un límite de pico de 0,95 | El RMS original va de -50 a -3 dBFS y el volumen no debe identificar la clase | `target_rms_dbfs`, `peak_limit` |
| 5 | **Relleno con ruido rosa** al nivel de fondo del propio clip (entre -70 y -35 dBFS), con el evento en una posición aleatoria reproducible y fundidos de 10 ms. Los clips sin relleno no se mezclan con ruido | Elimina la pista de "dónde está el silencio" sin introducir un silencio artificial nuevo | `noise_type = "pink"`, `seed = 42` |
| 6 | **Log-mel**: 64 bandas, 20 Hz-8 kHz, ventana de 1.024 y salto de 320 (20 ms) → 64 × 251 en dB | Representación tiempo-frecuencia para el CNN | `n_mels`, `n_fft`, `hop`, `fmin`, `fmax` |
| 7 | **MFCC**: 20 coeficientes, media y desviación en el tiempo → 40 valores | Entrada del baseline (*random forest*) | `n_mfcc = 20` |
| 8 | **Partición por fold**: 1-3 → `train`, 4 → `val`, 5 → `test`; los 9 clips de grabaciones compartidas entre folds → `excluded` | Los folds agrupan las grabaciones; una partición aleatoria filtraría información | `split_by_fold` |
| 9 | **Verificación**: formas, orden, ausencia de NaN, sin cero digital en los clips recortados y sin grabaciones compartidas entre particiones | Detectar errores antes del modelado | `verify_processed` |

Los clips saturados (55) y el clip casi silencioso (1) se **conservan y quedan marcados** en `reports/audio_audit.csv`: la saturación no se puede deshacer y el clip silencioso es un sonido legítimo (tecleo suave).

### Base de datos de destino

- **Destino v1:** `data/raw/ESC-50-master/`, versionado con **DVC** (`data/raw/ESC-50-master.dvc`, hash de directorio `58f5f86caf19fe90fab4d1a7fcd430bc.dir`, 884.047.129 bytes, 2.011 archivos). Git versiona únicamente el archivo `.dvc`.
- **Destino v2:** `data/processed/`, salida de la etapa `preprocess` de `dvc.yaml` (Git la ignora; DVC guarda su hash en `dvc.lock`). Pesa 130 MB:

```text
data/processed/
├── logmel_features.npy        (2000, 64, 251) float32, log-mel en dB; fila i = fila i de metadata_processed.csv
├── mfcc_stats.npy             (2000, 40) float32, media y desviación de 20 MFCC
├── metadata_processed.csv     una fila por clip: identificadores, partición, pasos de limpieza y descriptores del audio limpio
└── preprocessing_config.json  parámetros de AudioConfig usados (para reproducir o comparar versiones)
```

- **Reportes (en Git):**
  - `reports/audio_audit.csv`: 13 descriptores y 5 marcas de calidad de los 2.000 clips originales;
  - `reports/preprocessing_report.json`: resumen de la limpieza, particiones, clips excluidos y prueba de fuga antes/después;
  - `reports/eda_summary.json` y `reports/figures/eda/*.png`: cifras y figuras del EDA.
- **Estructura:** las columnas de cada archivo están en `docs/data/data_dictionary.md`.
- **Procedimiento de carga y versionado:**

```bash
python scripts/data_acquisition/main.py          # 1. adquirir + validar v1 (exit 0)
dvc add data/raw/ESC-50-master                   # 2. registrar v1 (ya hecho; genera el .dvc)
dvc repro                                        # 3. generar v2 y el EDA; escribe dvc.lock
git add dvc.yaml dvc.lock reports/ && git commit -m "data: processed ESC-50 (v2)"
dvc remote add -d storage <ruta-o-url-del-remoto-compartido>   # una sola vez, pendiente de definir por el equipo
dvc push && git tag -a data-v2 -m "Processed ESC-50" && git push origin --tags
# Reproducir en otra máquina:  git checkout data-v2 && dvc pull
```

- **Idempotencia y determinismo:** la adquisición reutiliza el ZIP verificado y la carpeta extraída. El preprocesamiento es determinista: la posición del evento y el ruido dependen solo de `seed` y del nombre del archivo, así que dos ejecuciones producen arreglos idénticos.
