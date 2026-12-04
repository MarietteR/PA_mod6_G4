# Reporte de Datos

Este documento contiene los resultados del análisis exploratorio de datos de **ESC-50** (versión cruda v1, commit `33c8ce9`) y el efecto del preprocesamiento (versión procesada v2).

- **Código:** `scripts/eda/exploratory_data_analysis.ipynb` (análisis comentado) y `scripts/preprocessing/audio_preprocessing_esc50_revisado.ipynb` (limpieza paso a paso).
- **Reproducción:** `scripts/eda/main.py` regenera todas las figuras (`reports/figures/eda/`) y cifras (`reports/eda_summary.json`) de este reporte; `dvc repro` lo ejecuta junto con el preprocesamiento.
- **Definición y diccionario de datos:** `data_definition.md` y `data_dictionary.md`.

**Conclusiones clave** (detalle en la última sección):

1. **Estructura limpia:** 2.000 clips en formato homogéneo (WAV, 44,1 kHz, mono, 5 s), sin valores faltantes ni duplicados, y 50 clases perfectamente balanceadas (40 clips cada una).
2. **Desbalance en lo que importa al sistema:** la única clase urgente (`glass_breaking`) es el 2 % de los datos, con **8 clips por fold**.
3. **Artefactos dependientes de la clase:** relleno con cero digital, nivel y ancho de banda. Solo con descriptores de bajo nivel un *random forest* acierta **24,8 %** frente al 2 % del azar. Los artefactos afectan sobre todo a la clase urgente: **87,5 %** de sus clips tiene relleno, con una mediana de 65 % del clip en silencio digital.
4. **La limpieza elimina el atajo del relleno** (de 3,7 % a 2,3 %, el nivel del azar) y homogeneiza el nivel. No elimina la limitación de banda dependiente de la clase, que se documenta como limitación.
5. **Remuestrear a 16 kHz quita energía a la clase urgente:** el 100 % de los clips de `glass_breaking` tiene más del 1 % de su energía por encima de 8 kHz.

## Resumen general de los datos

| Aspecto | Valor |
| --- | --- |
| Observaciones | 2.000 clips de audio (una fila de metadatos + un WAV por clip) |
| Variables en los metadatos | 7 originales: `filename` (clave), `fold`, `target` (**variable objetivo**), `category`, `esc10`, `src_file`, `take`. La carga agrega 4 derivadas: `clip_id`, `major_category`, `use_group`, `path` |
| Tipos | `target` y `fold`: enteros (`int8`) que actúan como categorías nominales; `category`, `major_category`, `use_group`: categóricas; `filename`, `src_file`, `take`, `clip_id`: texto; `esc10`: booleana |
| Variables de la señal | 13 descriptores acústicos medidos en cada WAV (nivel, pico, cresta, saturación, cero digital, relleno, audio activo, ancho de banda, centroide, cruces por cero, offset DC); ver `data_dictionary.md`, Base 4 |
| Valores faltantes | **0** en todas las columnas; 0 archivos ausentes; 0 WAV sin listar |
| Duplicados | 0 nombres de archivo duplicados; 0 filas duplicadas |
| Formato del audio | 100 % WAV PCM a 44.100 Hz, mono y exactamente 5 s (220.500 muestras) |
| Clases | 50 clases, 5 categorías principales de 10 clases y 4 grupos de uso del sistema |
| Grabaciones de origen | 1.524 grabaciones de Freesound distintas |
| Particiones | 5 folds predefinidos de 400 clips, que agrupan los fragmentos de cada grabación |

**Distribución de las variables.**

- Las variables de metadatos son categóricas y están balanceadas por diseño.
- Los descriptores acústicos son continuos y casi todos **asimétricos**. El relleno (`padding_s`), el centroide y los cruces por cero tienen sesgo > 2. Por eso se resumen con medianas y percentiles y se comparan con pruebas no paramétricas.

| Descriptor (clips originales) | Media | Desv. | Mín. | P25 | Mediana | P75 | Máx. | Sesgo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Nivel RMS (dBFS) | -24,5 | 9,1 | -50,1 | -30,5 | -22,8 | -17,7 | -3,2 | -0,48 |
| Pico \|x\| | 0,68 | 0,32 | 0,02 | 0,40 | 0,79 | 1,00 | 1,00 | -0,55 |
| Factor de cresta (dB) | 19,5 | 6,4 | 3,2 | 14,9 | 18,5 | 23,5 | 44,6 | 0,64 |
| Fracción en cero digital | 0,106 | 0,226 | 0 | 0 | 0,001 | 0,018 | 0,931 | 2,10 |
| Relleno (s) | 0,48 | 1,10 | 0 | 0 | 0 | 0 | 4,64 | 2,23 |
| Audio activo (s) | 3,85 | 1,55 | 0,18 | 2,64 | 4,94 | 5,00 | 5,00 | -1,00 |
| Ancho de banda 99 % (Hz) | 6.835 | 4.803 | 154 | 2.869 | 5.655 | 10.321 | 21.705 | 0,69 |
| Centroide espectral (Hz) | 1.777 | 1.861 | 22 | 596 | 1.218 | 2.199 | 14.803 | 2,45 |
| Tasa de cruces por cero | 0,086 | 0,074 | 0,002 | 0,038 | 0,068 | 0,108 | 0,784 | 2,55 |

![Histogramas de los descriptores acústicos](../../reports/figures/eda/03_descriptor_histograms.png)

## Resumen de calidad de los datos

| Problema | Clips | % | Detección | Acción tomada (v2) |
| --- | --- | --- | --- | --- |
| Valores faltantes / archivos ausentes | 0 | 0 % | `validate_dataset` | Ninguna; se valida en cada ejecución |
| Duplicados | 0 | 0 % | `validate_dataset` | Ninguna |
| Errores de formato (Hz, canales, duración) | 0 | 0 % | `validate_dataset` | Ninguna; se remuestrea a 16 kHz por diseño |
| **Relleno con cero digital** (> 0,05 s) | 402 | 20,1 % | `is_padded` | **Recorte** del cero digital y **relleno con ruido rosa** al nivel de fondo del clip; el evento queda en una posición aleatoria |
| Eventos cortos (< 1 s activo) | 169 | 8,5 % | `is_short_event` | Se conservan; el evento se recorta y se reubica |
| **Saturación** (> 1 % de muestras en \|x\| ≥ 0,999) | 55 | 2,8 % | `is_clipped` | Se conservan y se marcan; la saturación no se puede deshacer. Más frecuente en `cow` (6), `clock_alarm` (5) y `door_wood_knock`, `thunderstorm` y `coughing` (4 cada una) |
| Clip casi silencioso (RMS < -50 dBFS) | 1 | 0,05 % | `is_silent` | Se conserva: `3-132830-A-32.wav` (*keyboard_typing*, -50,1 dBFS) es tecleo suave real |
| **Nivel muy variable** (47 dB de rango) | 2.000 | 100 % | `rms_dbfs` | **Normalización** del RMS a -26 dBFS con un límite de pico de 0,95 |
| Energía sobre 8 kHz (> 1 %) | 714 | 35,7 % | `is_hf_rich` | Se pierde al remuestrear a 16 kHz; se acepta y se documenta (ver "Relación entre variables") |
| Grabaciones de origen en varios folds | 9 | 0,45 % | `validate_dataset` (advertencia) | Se marcan como `excluded` en la partición de v2 |
| Valores extremos | — | — | colas de `crest_db`, `centroid_hz`, `zcr` | No se eliminan: son sonidos legítimos (impulsivos, agudos); se usan medianas y pruebas no paramétricas |

**Efecto de la limpieza** (fila superior: distribuciones antes y después; derecha: prueba de fuga):

![Antes y después de la limpieza](../../reports/figures/eda/11_cleaning_before_after.png)

- **Nivel:** tras la limpieza, la mediana del RMS es -26,0 dBFS. En **604 clips impulsivos** (30 %) el límite de pico impide llegar a -26 dBFS (mínimo -43,1 dBFS).
- **Relleno:** desaparece en los 402 clips recortados; el máximo después de la limpieza es 0,17 s, en dos clips completos con pasajes muy silenciosos.
- **Ancho de banda:** queda acotado a 8 kHz por el remuestreo.
- **Prueba de fuga.** Un *random forest* entrenado solo con descriptores que no describen el sonido, evaluado con los 5 folds:

| Variables que ve el modelo | Antes | Después | Azar |
| --- | --- | --- | --- |
| 7 descriptores de bajo nivel (`rms_dbfs`, `peak`, `zero_frac`, `lead_zero_s`, `tail_zero_s`, `active_s`, `bw_99`) | 24,8 % | 20,4 % | 2,0 % |
| Posición del relleno (`lead_zero_s`, `tail_zero_s`) | 3,7 % | **2,3 %** | 2,0 % |

La posición del relleno deja de ser informativa. El 20,4 % restante se debe a dos factores:

- esos descriptores también miden propiedades legítimas del sonido (duración del evento, ancho de banda);
- los 604 clips impulsivos conservan parte de su firma de nivel.

Ejemplos de la limpieza, un clip por grupo de uso (izquierda: original; centro: limpio; derecha: log-mel):

![Ejemplos por grupo de uso](../../reports/figures/eda/12_clip_examples.png)

## Variable objetivo

La variable objetivo es **`target`** (entero 0-49), equivalente 1:1 a `category` (nombre de la clase). Es categórica nominal con 50 niveles.

![Balance de clases y folds](../../reports/figures/eda/01_class_balance.png)

- **Balance perfecto entre clases:** 40 clips por clase (2 % cada una), 400 por categoría principal y 80 por categoría y fold. No se necesita sobremuestreo ni ponderación para clasificar las 50 clases.
- **Desbalance entre grupos de uso**, que es lo que importa al sistema de cuidado:

| Grupo de uso | Clases | Clips | % | Clips por fold | Train / val / test (v2) |
| --- | --- | --- | --- | --- | --- |
| Urgente | 1 | 40 | 2 % | 8 | 24 / 8 / 8 |
| Salud | 4 | 160 | 8 % | 32 | 96 / 32 / 32 |
| Actividad | 16 | 640 | 32 % | 128 | 383 / 127 / 128 |
| Ambiente | 29 | 1.160 | 58 % | 232 | 693 / 231 / 229 |

- **Implicación:** el recall de `glass_breaking` en el fold de prueba se mide sobre **8 clips**, así que un solo error cambia el resultado en 12,5 puntos. Debe reportarse con validación cruzada de 5 folds (40 clips) y con su intervalo de confianza.
- La partición de v2 (folds 1-3 / 4 / 5) conserva la proporción de cada grupo: **1.196 / 398 / 397 clips**, más 9 excluidos (7 de ambiente y 2 de actividad).

## Variables individuales

**Grabaciones de origen (`src_file`) y `take`.**

![Grabaciones de origen](../../reports/figures/eda/02_source_recordings.png)

- 1.524 grabaciones para 2.000 clips:
  * 1.205 grabaciones (79 %) aportan un solo clip;
  * 230 aportan 2;
  * 3 aportan hasta 8 (`take` A-H: A 1.527, B 317, C 88, D 38, E 15, F 7, G 5, H 3).
- La diversidad real varía por clase: de **15 grabaciones distintas** (`helicopter`) y 16 (`fireworks`) a 40 (`rain`, `sneezing`, `toilet_flush`, `clock_tick`). Las clases con pocas grabaciones tienen más riesgo de que el modelo memorice la grabación y no el sonido.
- Los folds predefinidos agrupan los fragmentos de cada grabación. **Nunca se debe particionar al azar.**

**Descriptores acústicos por grupo de uso** (medianas):

| Grupo | Clips con relleno | Relleno mediano | Audio activo | RMS (dBFS) | Ancho de banda 99 % | Cresta (dB) | Energía > 8 kHz |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Urgente | **87,5 %** | **3,23 s (65 %)** | **0,88 s** | -25,2 | **16.111 Hz** | 24,7 | **100 %** |
| Salud | 45,0 % | 0 s | 2,23 s | -26,7 | 6.824 Hz | 21,7 | 40,6 % |
| Actividad | 25,0 % | 0 s | 4,19 s | -27,2 | 8.731 Hz | 22,1 | 53,4 % |
| Ambiente | 11,6 % | 0 s | 5,00 s | -20,8 | 4.083 Hz | 16,9 | 23,0 % |

![Descriptores por grupo de uso](../../reports/figures/eda/04_descriptors_by_use_group.png)

- **Urgente** (`glass_breaking`): eventos breves (mediana de 0,88 s activos), muy impulsivos, con mucho relleno y energía muy aguda. Además, el 55 % de sus clips tiene menos de 1 s de audio activo.
- **Ambiente:** sonidos continuos (5 s activos), más fuertes (-20,8 dBFS) y graves.
- **Salud y actividad** quedan en medio, con alta variabilidad interna.

## Ranking de variables

Información mutua entre cada variable candidata y `target`, calculada **solo con los folds de entrenamiento (1-3)**. Candidatas: 11 descriptores de los clips originales y 40 estadísticas MFCC de los clips limpios. En rojo, los descriptores de artefacto.

![Ranking por información mutua](../../reports/figures/eda/09_feature_ranking_mutual_information.png)

| Puesto | Variable | Información mutua (nats) | Tipo |
| --- | --- | --- | --- |
| 1 | `centroid_hz` | 0,676 | contenido espectral |
| 2 | `bw_99` | 0,669 | **artefacto / contenido** (limitación de banda) |
| 3 | `zero_frac` | 0,601 | **artefacto** (relleno) |
| 4 | `crest_db` | 0,565 | dinámica del sonido |
| 5 | `mfcc0_mean` | 0,562 | energía media (MFCC) |
| 6-20 | `mfcc12_std`, `mfcc16_std`, `mfcc18_std`, `mfcc17_std`, `mfcc15_std`, `mfcc0_std`, `mfcc13_std`, `mfcc19_std`, `mfcc2_std`, `mfcc11_std`, `mfcc7_std`, `mfcc14_std`, `mfcc3_std`, `mfcc10_std`, `mfcc8_std` | 0,49 – 0,56 | variación del timbre en el tiempo (MFCC) |

- Dos de las tres variables más informativas son **artefactos** (`bw_99`, `zero_frac`). Esto confirma que un modelo entrenado sobre los datos crudos podría aprender el atajo. `rms_dbfs` (puesto 31) y `peak` (29) aportan poco por sí solos.
- Entre las MFCC dominan las **desviaciones estándar**, es decir, cómo cambia el sonido en el tiempo, por encima de las medias.
- Ninguna variable separa las 50 clases por sí sola: la máxima es 0,68 nats frente a ln 50 ≈ 3,9 nats necesarios. El modelo debe combinar el patrón tiempo-frecuencia completo (log-mel).
- **Selección:** los descriptores acústicos **no** serán entradas del modelo; se usan para auditar la calidad. Las entradas son el log-mel (CNN) y las 40 estadísticas MFCC (baseline).

**Redundancia entre descriptores** (Spearman, |ρ| > 0,7): `zero_frac`-`active_s` (-0,90), `centroid_hz`-`zcr` (0,80), `peak`-`clip_frac` (0,77), `bw_99`-`centroid_hz` (0,76), `rms_dbfs`-`crest_db` (-0,73), `bw_99`-`zcr` (0,73), `zero_frac`-`padding_s` (0,72). Miden tres fenómenos: **cuánto silencio hay**, **cuánta energía aguda hay** y **qué tan impulsivo es el sonido**. Basta un descriptor por fenómeno (`padding_s`, `bw_99`, `crest_db`) para auditar la calidad.

![Correlación entre descriptores](../../reports/figures/eda/07_descriptor_correlation.png)

## Relación entre variables explicativas y variable objetivo

**Asociación de cada descriptor con la clase** (Kruskal-Wallis entre las 50 clases; épsilon² = fracción de la varianza de los rangos explicada por la clase):

| Descriptor | H | épsilon² | p |
| --- | --- | --- | --- |
| Factor de cresta | 1.175 | 0,59 | < 1e-20 |
| Fracción en cero digital | 1.094 | 0,55 | < 1e-20 |
| Ancho de banda 99 % | 1.083 | 0,54 | < 1e-20 |
| Audio activo | 1.050 | 0,53 | < 1e-20 |
| Centroide espectral | 1.048 | 0,52 | < 1e-20 |
| Nivel RMS | 909 | 0,45 | < 1e-20 |
| Cruces por cero | 875 | 0,44 | < 1e-20 |
| Relleno | 666 | 0,33 | < 1e-20 |
| Pico | 558 | 0,28 | < 1e-20 |
| Saturación | 460 | 0,23 | < 1e-20 |
| Offset DC | 211 | 0,11 | < 1e-20 |

![Asociación con la clase](../../reports/figures/eda/08_descriptor_association.png)

**El relleno depende de la clase.** Las clases con más relleno son eventos breves que el autor completó con ceros: `glass_breaking` (mediana 3,2 s), `door_wood_knock` (2,2 s), `sneezing` (2,2 s), `rooster` (2,0 s), `coughing` (1,7 s) y `can_opening` (1,1 s). En la mayoría de las clases continuas el relleno es 0.

![Relleno por clase](../../reports/figures/eda/05_padding_by_class.png)

**El ancho de banda depende de la clase.** `glass_breaking` (mediana 16,1 kHz) y `can_opening` concentran energía muy aguda. En el otro extremo, `thunderstorm` (878 Hz), `wind` (1.319 Hz) y `door_wood_knock` (1.469 Hz) concentran el 99 % de su energía en graves. Esto coincide con la advertencia del autor de ESC-50: parte del dataset tuvo una limitación de banda dependiente de la clase. La línea roja marca lo que conserva el remuestreo a 16 kHz.

![Ancho de banda por clase](../../reports/figures/eda/06_bandwidth_by_class.png)

**Estructura de las características procesadas.** En la PCA de las estadísticas MFCC (ajustada con los folds 1-3), los clips **urgentes forman un grupo compacto**, mientras que salud y actividad se solapan con ambiente. El log-mel medio por grupo muestra la misma diferencia:

- ambiente: sonido continuo con energía en graves;
- urgente: sonido impulsivo que llega a las bandas altas;
- salud y actividad: casos intermedios.

![PCA de MFCC](../../reports/figures/eda/10_mfcc_pca.png)

![Log-mel medio por grupo de uso](../../reports/figures/eda/13_mean_logmel_by_use_group.png)

## Conclusiones

1. **Calidad estructural:** el dataset no requiere imputación, deduplicación ni corrección de formato. Las 15 verificaciones de integridad pasan, con 1 advertencia documentada.
2. **Calidad de la señal:** los problemas están dentro del audio y **dependen de la clase**:
   - 20 % de los clips tiene relleno con cero digital;
   - el nivel varía en 47 dB;
   - 2,8 % de los clips está saturado;
   - el ancho de banda depende de la clase.

   Solo con esos artefactos un clasificador acierta 24,8 % (12 veces el azar). El problema se concentra en el grupo urgente (87,5 % con relleno).
3. **Preprocesamiento (v2):**
   - recorte del cero digital y relleno con ruido rosa, que deja la posición del relleno al nivel del azar (2,3 %);
   - normalización de nivel;
   - remuestreo a 16 kHz;
   - log-mel 64 × 251 y MFCC 40;
   - partición por fold con 9 clips excluidos.

   El resultado está verificado: sin NaN, sin grabaciones compartidas entre particiones, determinista y con 24 pruebas unitarias.
4. **Limitaciones que pasan al modelado:**
   - la limitación de banda dependiente de la clase no se puede corregir;
   - remuestrear a 16 kHz quita energía a la clase urgente (100 % de sus clips tiene > 1 % de energía sobre 8 kHz);
   - 604 clips impulsivos conservan parte de su firma de nivel.
5. **Recomendaciones para el modelado:**
   - medir el recall de `glass_breaking` con validación cruzada de 5 folds (8 clips por fold de prueba);
   - comparar 16 kHz con 22,05 o 32 kHz en el CNN;
   - estandarizar con estadísticas de entrenamiento;
   - usar SpecAugment solo en entrenamiento (`LogMelBatchGenerator`);
   - comparar contra el baseline MFCC + *random forest* publicado (44,3 %).
