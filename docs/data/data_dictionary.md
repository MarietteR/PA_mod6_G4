# Diccionario de datos

Dataset: **ESC-50** (commit `33c8ce9`). 2.000 clips de audio ambiental de 5 s, 50 clases balanceadas (40 clips por clase), 5 categorías principales, 5 folds predefinidos, 1.524 grabaciones de origen distintas de Freesound. Cifras verificadas con `scripts/data_acquisition/main.py` (v1) y `scripts/preprocessing/main.py` (v2).

| Base | Archivo | Versión | Filas × columnas |
| --- | --- | --- | --- |
| 1. Metadatos de clips | `data/raw/ESC-50-master/meta/esc50.csv` | v1 | 2.000 × 7 (+4 derivadas al cargar) |
| 2. Señales de audio | `data/raw/ESC-50-master/audio/*.wav` | v1 | 2.000 archivos |
| 3. Catálogo de clases | (valores de `target` / `category`) | v1 | 50 clases |
| 4. Auditoría acústica | `reports/audio_audit.csv` | v1 (medida) | 2.000 × 32 |
| 5. Metadatos procesados | `data/processed/metadata_processed.csv` | v2 | 2.000 × 32 |
| 6. Características | `data/processed/logmel_features.npy`, `mfcc_stats.npy` | v2 | (2.000, 64, 251) y (2.000, 40) |

## Base de datos 1: metadatos de clips (`meta/esc50.csv`)

Tabla con una fila por clip (2.000 filas × 7 columnas originales). La función `load_metadata()` la carga con los tipos indicados y agrega 4 columnas derivadas (marcadas como *derivada*).

| Variable | Descripción | Tipo de dato | Rango/Valores posibles | Fuente de datos |
| --- | --- | --- | --- | --- |
| `filename` | Nombre del archivo WAV, con formato `{FOLD}-{CLIP_ID}-{TAKE}-{TARGET}.wav`. Clave primaria. | texto (`string`) | 2.000 valores únicos, p. ej. `1-100032-A-0.wav` | `data/raw/ESC-50-master/meta/esc50.csv` |
| `fold` | Fold de validación cruzada predefinido. Agrupa los fragmentos de una misma grabación de origen para evitar fugas. **No se debe partir el dataset al azar.** | entero (`int8`) | {1, 2, 3, 4, 5}; 400 clips por fold | `meta/esc50.csv` |
| `target` | **Variable objetivo.** Índice numérico de la clase. | entero (`int8`), categórico nominal | [0, 49]; 40 clips por clase | `meta/esc50.csv` |
| `category` | Nombre de la clase (equivalente 1:1 a `target`). | categórico (`category`) | 50 valores; ver Base de datos 3 | `meta/esc50.csv` |
| `esc10` | Indica si el clip pertenece al subconjunto ESC-10 (10 clases, licencia CC BY). | booleano | `True` (400 clips, 10 clases) / `False` (1.600) | `meta/esc50.csv` |
| `src_file` | ID de la grabación original en Freesound de la que se extrajo el clip. Varios clips pueden venir de la misma grabación. | texto (`string`) | 1.524 IDs distintos; de 1 a 8 clips por grabación | `meta/esc50.csv` |
| `take` | Letra que distingue los fragmentos extraídos de una misma grabación. | texto (`string`) | A–H. Frecuencias: A 1.527, B 317, C 88, D 38, E 15, F 7, G 5, H 3 | `meta/esc50.csv` |
| `clip_id` | *Derivada.* ID de Freesound tomado del nombre de archivo; coincide con `src_file` en el 100 % de las filas. | texto (`string`) | igual que `src_file` | `load_metadata()` a partir de `filename` |
| `major_category` | *Derivada.* Categoría principal según el README (`target // 10`). | categórico (`category`) | Animals; Natural soundscapes & water sounds; Human, non-speech sounds; Interior/domestic sounds; Exterior/urban noises (400 clips cada una) | `load_metadata()` + README de ESC-50 |
| `use_group` | *Derivada.* Uso de la clase en el sistema de cuidado (project charter). | categórico (`category`) | `urgent` (1 clase, 40 clips), `health` (4, 160), `activity` (16, 640), `ambient` (29, 1.160) | `load_metadata()` + `config.USE_GROUPS` |
| `path` | *Derivada.* Ruta absoluta del WAV en la máquina local. | texto (`string`) | `<repo>/data/raw/ESC-50-master/audio/<filename>` | `load_metadata()` |

- **Variable**: nombre de la variable.
- **Descripción**: breve descripción de la variable.
- **Tipo de dato**: tipo de dato que contiene la variable.
- **Rango/Valores posibles**: rango o valores que puede tomar la variable.
- **Fuente de datos**: fuente de los datos de la variable.

## Base de datos 2: señales de audio (`audio/*.wav`)

2.000 archivos WAV (844 MB) que se cargan uno a uno con `load_clip(path)`. Cada archivo corresponde a una fila de la Base de datos 1 a través de `filename`.

| Variable | Descripción | Tipo de dato | Rango/Valores posibles | Fuente de datos |
| --- | --- | --- | --- | --- |
| `waveform` | Señal de audio muestreada (forma de onda). 359 de los 2.000 clips terminan con ≥ 0,5 s de silencio digital (ceros) de relleno hasta completar 5 s. | arreglo `numpy` `float32`, forma `(220500,)` | amplitud en [-1,0, 1,0]; offset DC < 0,2 en todos los clips (verificado) | `data/raw/ESC-50-master/audio/<filename>` |
| `sample_rate` | Frecuencia de muestreo. | entero | 44.100 Hz en los 2.000 clips (verificado) | cabecera WAV (`soundfile`) |
| `channels` | Número de canales. | entero | 1 (mono) en los 2.000 clips (verificado) | cabecera WAV |
| `frames` / duración | Número de muestras por clip. | entero | 220.500 muestras = 5,0 s en los 2.000 clips (verificado) | cabecera WAV |

## Base de datos 3: catálogo de clases

Valores de `target` y `category`, agrupados por `major_category`. ⭐ = clase del subconjunto ESC-10. Todas las clases tienen 40 clips; entre paréntesis, el número de grabaciones de origen (`src_file`) distintas por clase.

| `major_category` | Clases (`target`: `category`) |
| --- | --- |
| **Animals** (0–9) | 0: dog ⭐ (38) · 1: rooster ⭐ (33) · 2: pig (21) · 3: cow (27) · 4: frog (21) · 5: cat (27) · 6: hen (28) · 7: insects (26) · 8: sheep (20) · 9: crow (28) |
| **Natural soundscapes & water sounds** (10–19) | 10: rain ⭐ (40) · 11: sea_waves ⭐ (26) · 12: crackling_fire ⭐ (32) · 13: crickets (38) · 14: chirping_birds (31) · 15: water_drops (32) · 16: wind (25) · 17: pouring_water (31) · 18: toilet_flush (40) · 19: thunderstorm (23) |
| **Human, non-speech sounds** (20–29) | 20: crying_baby ⭐ (18) · 21: sneezing ⭐ (40) · 22: clapping (33) · 23: breathing (33) · 24: coughing (39) · 25: footsteps (32) · 26: laughing (36) · 27: brushing_teeth (29) · 28: snoring (33) · 29: drinking_sipping (33) |
| **Interior/domestic sounds** (30–39) | 30: door_wood_knock (36) · 31: mouse_click (38) · 32: keyboard_typing (37) · 33: door_wood_creaks (26) · 34: can_opening (39) · 35: washing_machine (26) · 36: vacuum_cleaner (30) · 37: clock_alarm (36) · 38: clock_tick ⭐ (40) · 39: glass_breaking (37) |
| **Exterior/urban noises** (40–49) | 40: helicopter ⭐ (15) · 41: chainsaw ⭐ (22) · 42: siren (28) · 43: car_horn (37) · 44: engine (34) · 45: train (28) · 46: church_bells (36) · 47: airplane (32) · 48: fireworks (16) · 49: hand_saw (22) |

Grupos de uso (`use_group`): `urgent` = glass_breaking; `health` = coughing, sneezing, breathing, snoring; `activity` = footsteps, door_wood_knock, door_wood_creaks, pouring_water, water_drops, toilet_flush, brushing_teeth, drinking_sipping, can_opening, washing_machine, vacuum_cleaner, clock_alarm, keyboard_typing, mouse_click, laughing, clapping; `ambient` = el resto.

## Base de datos 4: auditoría acústica de los clips originales (`reports/audio_audit.csv`)

Una fila por clip original, en el orden de `esc50.csv`. Repite los identificadores de la Base 1 (`filename`, `fold`, `target`, `category`, `major_category`, `use_group`, `esc10`, `src_file`, `take`) y las columnas de partición de la Base 5, y agrega los descriptores calculados por `analyze_clip` y las marcas de `add_quality_flags`. Los rangos son los observados en los 2.000 clips.

| Variable | Descripción | Tipo de dato | Rango observado | Fuente de datos |
| --- | --- | --- | --- | --- |
| `sr` | Frecuencia de muestreo del archivo. | entero (Hz) | 44.100 en todos | cabecera WAV |
| `channels` | Número de canales. | entero | 1 en todos | cabecera WAV |
| `duration_s` | Duración. | real (s) | 5,0 en todos | `analyze_clip` |
| `peak` | Amplitud máxima absoluta. | real | 0,02 – 1,0 (mediana 0,79) | `analyze_clip` |
| `rms_dbfs` | Nivel RMS del clip completo. | real (dBFS) | -50,1 – -3,2 (mediana -22,8) | `analyze_clip` |
| `crest_db` | Factor de cresta: pico / RMS. Alto = sonido impulsivo. | real (dB) | 3,2 – 44,6 | `analyze_clip` |
| `clip_frac` | Fracción de muestras saturadas (\|x\| ≥ 0,999). | real [0, 1] | 0 – 0,23 | `analyze_clip` |
| `zero_frac` | Fracción de muestras en cero digital (\|x\| ≤ 1e-5). | real [0, 1] | 0 – 0,93 | `analyze_clip` |
| `lead_zero_s`, `tail_zero_s` | Cero digital continuo al inicio / al final (relleno). | real (s) | 0 – 3,0 / 0 – 4,6 | `analyze_clip` |
| `active_s` | Tiempo en tramos de 20 ms por encima de -50 dBFS. | real (s) | 0,18 – 5,0 (mediana 4,94) | `analyze_clip` |
| `bw_99` | Frecuencia por debajo de la cual está el 99 % de la energía. | real (Hz) | 154 – 21.705 (mediana 5.655) | `analyze_clip` |
| `centroid_hz` | Centroide espectral (frecuencia media ponderada por energía). | real (Hz) | 22 – 14.803 | `analyze_clip` |
| `zcr` | Tasa de cruces por cero (sin contar el cero digital). | real [0, 1] | 0,002 – 0,78 | `analyze_clip` |
| `dc_offset` | Media de la señal. | real | -0,19 – 0,14 | `analyze_clip` |
| `is_silent` | RMS < -50 dBFS. | booleano | 1 clip | `add_quality_flags` |
| `is_clipped` | Más del 1 % de muestras saturadas. | booleano | 55 clips | `add_quality_flags` |
| `is_padded` | Más de 0,05 s de cero digital al inicio y al final, sumados. | booleano | 402 clips | `add_quality_flags` |
| `is_short_event` | Menos de 1 s de audio activo. | booleano | 169 clips | `add_quality_flags` |
| `is_hf_rich` | Más del 1 % de la energía sobre 8 kHz (se pierde al remuestrear a 16 kHz). | booleano | 714 clips | `add_quality_flags` |

## Base de datos 5: metadatos de los datos procesados (`data/processed/metadata_processed.csv`)

Una fila por clip procesado (versión **v2**). La fila `idx` corresponde a la posición `idx` de los arreglos de la Base 6. Incluye los identificadores de la Base 1 y además:

| Variable | Descripción | Tipo de dato | Rango/Valores posibles | Fuente de datos |
| --- | --- | --- | --- | --- |
| `idx` | Posición del clip en `logmel_features.npy` y `mfcc_stats.npy`. | entero | 0 – 1.999 | `process_dataset` |
| `split_official` | Partición según el fold: 1-3 `train`, 4 `val`, 5 `test`. | categórico | `train` 1.200, `val` 400, `test` 400 | `assign_splits` |
| `cross_fold_src` | La grabación de origen aparece en más de un fold. | booleano | `True` en 9 clips | `assign_splits` |
| `split` | **Partición que se debe usar**: `split_official`, salvo los clips con `cross_fold_src`, que quedan como `excluded`. | categórico | `train` 1.196, `val` 398, `test` 397, `excluded` 9 | `assign_splits` |
| `trim_start_s`, `trim_end_s` | Tramo del original que se conservó tras recortar el cero digital. | real (s) | 0 – 3,0 / 0,37 – 5,0 | `preprocess_clip` |
| `event_s` | Duración del evento conservado (5,0 si no se recortó). | real (s) | 0,36 – 5,0; 402 clips < 5 s | `preprocess_clip` |
| `offset_s` | Posición donde se colocó el evento dentro de los 5 s. | real (s) | 0 – 4,46 | `preprocess_clip` |
| `gain_db` | Ganancia aplicada para normalizar el nivel. | real (dB) | -22,4 – 42,9 (mediana -3,5) | `preprocess_clip` |
| `noise_floor_dbfs` | Nivel del ruido rosa de relleno. | real (dBFS) | -70 – -35 (mediana -41,2) | `preprocess_clip` |
| `duration_s` … `dc_offset` | Los mismos 13 descriptores de la Base 4, medidos **sobre el audio limpio a 16 kHz**. | real | p. ej. `rms_dbfs` -43,1 – -26,0 (mediana -26,0); `bw_99` ≤ 8.000 Hz; `lead_zero_s` = `tail_zero_s` = 0 en los clips recortados | `analyze_clip` |

## Base de datos 6: características (`data/processed/*.npy`)

| Variable | Descripción | Tipo de dato | Forma / rango | Fuente de datos |
| --- | --- | --- | --- | --- |
| `logmel_features` | Espectrograma log-mel del audio limpio: 64 bandas mel (20 Hz – 8 kHz) × 251 frames de 20 ms (ventana de 1.024 muestras, salto de 320). Potencia en dB absolutos (`ref = 1`). | `numpy` `float32` | (2.000, 64, 251); sin NaN; media de entrenamiento -31,8 dB, desviación 19,0 dB | `extract_logmel` |
| `mfcc_stats` | Media (columnas 0-19) y desviación estándar en el tiempo (columnas 20-39) de 20 MFCC calculados sobre el log-mel. Nombres en `mfcc_feature_names()`: `mfcc0_mean` … `mfcc19_std`. | `numpy` `float32` | (2.000, 40); sin NaN | `extract_mfcc_stats` |
| `preprocessing_config.json` | Parámetros de `AudioConfig` con los que se generaron los arreglos. | JSON | 25 claves | `save_processed` |

## Notas de calidad y uso

- **Particiones:** usar siempre la columna `split` de la Base 5 (entrenamiento folds 1–3, validación 4, prueba 5) o validación cruzada de 5 folds con `split_official`. Una partición aleatoria pondría fragmentos de la misma grabación en entrenamiento y en prueba.
- **Fuga entre clases (hallazgo):** 4 grabaciones de origen aparecen en dos clases y en folds distintos (`131943`, `209698`: clock_tick/clock_alarm; `134049`, `234879`: hen/rooster). v1 no se modifica; en v2 esos 9 clips quedan como `excluded` (ver `data_definition.md`).
- **Estandarización:** calcular la media y la desviación del log-mel **solo con `train`** (`train_statistics`) y aplicarlas a validación y prueba.
- **Relleno con cero digital:** 402 clips originales tienen relleno; la limpieza de v2 lo reemplaza por ruido rosa (ver `data_summary.md`).
- **Sesgo conocido (README del autor):** algunas grabaciones originales tuvieron un preprocesamiento dependiente de la clase (principalmente limitación de banda), lo que puede filtrar información al modelo. Se reportará como limitación.
- **Licencia:** CC BY-NC (uso académico permitido). Si se suben clips de muestra a Git, deben ser de ESC-10 (CC BY) y conservar su atribución.
