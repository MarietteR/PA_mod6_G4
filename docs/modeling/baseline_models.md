# Reporte del Modelo Baseline

Este documento presenta el modelo base (B1) del proyecto y lo compara con los demás modelos de la fase 3. Todas las cifras vienen de `reports/modeling/metrics.json` y `reports/modeling/validation_results.json` (corrida final en Google Colab, 19 de diciembre de 2026). El diseño está en `DesignDocs/Phase_3_Modeling/02_Tech_Spec.md`.

## Descripción del modelo

**B1** es una regresión logística (`C = 1,0`, `max_iter = 3000`) sobre las 40 estadísticas MFCC de cada clip, con escalado previo. Tiene 2.050 parámetros entrenados y entrena en 0,80 s por fold.

Se eligió como línea base porque es simple, rápido, reproducible y es el punto de partida de la guía del proyecto. Cualquier modelo posterior debe superarlo de forma clara para justificar su costo.

Para leer los resultados hay otras dos referencias:

- **B0**, una predicción al azar estratificada: marca el mínimo posible (F1 macro esperado de 1/50 = 0,02).
- **La referencia publicada de ESC-50:** MFCC + random forest con 44,3 % de exactitud (Piczak, 2015), citada en el acta del proyecto. Nuestro F1_RF, que replica esa combinación, obtiene 44,8 % en la prueba, en línea con la referencia.

## Variables de entrada

B1 usa **F1**: la media y la desviación de 20 coeficientes MFCC a lo largo del clip (40 valores), calculadas en la fase 2 sobre el audio limpio a 16 kHz.

Para la comparación, la fase 3 extrajo y seleccionó otras representaciones (`scripts/feature_extraction/feature_experiments.ipynb`):

| ID | Técnica | Tamaño | Motivo |
| --- | --- | --- | --- |
| F1 | MFCC, media y desviación (fase 2) | 40 | Pequeña y conocida; da una línea base justa |
| F2 | Estadísticas log-mel por banda (media, desviación, percentiles 10 y 90, cambio entre cuadros) + F1 | 360 | Conserva más detalle de frecuencia que F1 |
| F3 | Imagen log-mel (fase 2) | 64 × 251 | Mantiene juntos tiempo y frecuencia, como necesita una CNN |
| F4 | Embeddings de YAMNet, media + máximo de 10 cuadros; se ignoran los cuadros por debajo de −60 dBFS | 2.048 | Usa lo que YAMNet aprendió de un conjunto de sonidos mucho mayor; el máximo conserva eventos cortos |
| S1 | Selección por información mutua, mejores 20 de F1 | 20 | Mide qué MFCC importan |
| S2 | PCA a 256 componentes sobre F4 (dentro del pipeline de M3) | 256 | Reduce F4 a la octava parte |

S1 y S2 aprenden de los datos, por eso van dentro del pipeline y se ajustan solo con los folds de entrenamiento.

## Variable objetivo

`target`: la clase del sonido, un entero de 0 a 49 (nombre en `category`). Las 50 clases están balanceadas: 40 clips por clase en ESC-50.

Se usan **1.991 clips**: se excluyen 9 cuyas grabaciones de origen (`src_file`) aparecen en más de un fold, para que ningún fragmento de una misma grabación quede a la vez en entrenamiento y en prueba.

## Evaluación del modelo

### Métricas de evaluación

| Métrica | Para qué sirve |
| --- | --- |
| **F1 macro** (principal) | Da el mismo peso a cada clase |
| Exactitud y exactitud top-5 | Permiten comparar con los resultados publicados de ESC-50 |
| Precisión, recall y F1 por clase; matriz de confusión | Muestran las clases débiles y las confusiones |
| Recall y falsas alarmas de `glass_breaking` | Es la única clase urgente del sistema |
| F1 macro por grupo de uso | Efecto en urgente, salud, actividad y ambiente |
| Ganancia de F1 macro frente a B1, con intervalo del 95 % | Muestra si la mejora es real (bootstrap pareado de 1.000 muestras por `src_file`) |
| Parámetros y tiempo de entrenamiento | Costo de cada modelo |

**Partición.** Se usan los folds oficiales de ESC-50, nunca una partición al azar:

- **Fold 4** (validación): elegir parámetros y ganador.
- **Fold 5** (prueba oficial): medir una sola vez, con todo fijo.
- **5 folds:** validación cruzada; cada fold es prueba una vez, con el fold anterior como validación y los otros tres como entrenamiento.

### Resultados de evaluación

**Resultados de B1** (fuente: `metrics.json`, `models.B1`):

| Fold de prueba | Exactitud | Top-5 | F1 macro |
| --- | --- | --- | --- |
| 1 | 0,393 | 0,718 | 0,390 |
| 2 | 0,399 | 0,706 | 0,380 |
| 3 | 0,457 | 0,729 | 0,440 |
| 4 | 0,482 | 0,781 | 0,461 |
| 5 (prueba oficial) | 0,401 | 0,730 | 0,389 |
| Media ± desviación | 0,426 ± 0,041 | 0,733 ± 0,029 | 0,412 ± 0,036 |

**Comparación completa de los ocho modelos** (ordenados por F1 macro en la prueba; fuente: `metrics.json` y `validation_results.json`):

| Modelo | Descripción | F1 macro fold 4 | F1 macro prueba | Exactitud prueba | Top-5 prueba | F1 macro 5 folds | Ganancia sobre B1 [IC 95 %] |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **M3** | F4 (YAMNet, media + máximo) + escalado + PCA 256 + regresión logística | 0,860 | 0,869 | 0,869 | 0,960 | 0,852 ± 0,019 | +0,435 [0,413; 0,463] |
| M2 | F4 (YAMNet, media + máximo) + cabeza densa de Keras | 0,839 | 0,827 | 0,829 | 0,955 | 0,842 ± 0,014 | +0,425 [0,402; 0,453] |
| M1 | F3 (imagen log-mel) + CNN pequeña entrenada desde cero | 0,666 | 0,611 | 0,635 | 0,887 | 0,624 ± 0,059 | +0,219 [0,190; 0,246] |
| F2_SVM | F2 (360 estadísticas log-mel) + SVM | 0,625 | 0,508 | 0,531 | 0,834 | 0,546 ± 0,057 | +0,137 [0,110; 0,162] |
| F1_RF | F1 (40 MFCC) + random forest | 0,437 | 0,419 | 0,448 | 0,793 | 0,431 ± 0,027 | +0,016 [−0,008; 0,040] |
| B1 | **Línea base:** F1 (40 MFCC) + escalado + regresión logística | 0,451 | 0,389 | 0,401 | 0,730 | 0,412 ± 0,036 | (referencia) |
| F1_S1_RF | F1 + S1 (20 MFCC por información mutua) + random forest | 0,371 | 0,357 | 0,380 | 0,713 | 0,348 ± 0,042 | −0,068 [−0,094; −0,040] |
| B0 | Azar estratificado (referencia mínima) | 0,018 | 0,012 | 0,013 | 0,091 | 0,015 ± 0,007 | −0,404 [−0,423; −0,377] |

**Clase urgente, `glass_breaking`** (40 clips de los 5 folds; fuente: `metrics.json`, `urgent`):

| Modelo | Vidrios detectados (de 40) | Recall [IC 95 % Wilson] | Falsas alarmas (clips) | Precisión |
| --- | --- | --- | --- | --- |
| **M3** | 36 | 0,900 [0,769; 0,960] | 3 | 0,923 |
| M2 | 36 | 0,900 [0,769; 0,960] | 0 | 1,000 |
| M1 | 31 | 0,775 [0,625; 0,877] | 14 | 0,689 |
| F2_SVM | 25 | 0,625 [0,470; 0,758] | 13 | 0,658 |
| F1_RF | 25 | 0,625 [0,470; 0,758] | 38 | 0,397 |
| B1 | 33 | 0,825 [0,680; 0,913] | 25 | 0,569 |
| F1_S1_RF | 22 | 0,550 [0,398; 0,693] | 33 | 0,400 |
| B0 | 0 | 0,000 [0,000; 0,088] | 41 | 0,000 |

**Costo** (fuente: `metrics.json`):

| Modelo | Parámetros entrenados | Segundos de entrenamiento por fold |
| --- | --- | --- |
| **M3** | 12.850 | 6,77 |
| M2 | 272.818 | 13,31 |
| M1 | 401.170 | 67,13 |
| F2_SVM | — (no se cuenta) | 0,37 |
| F1_RF | — (no se cuenta) | 6,58 |
| B1 | 2.050 | 0,80 |
| F1_S1_RF | — (no se cuenta) | 6,63 |
| B0 | — (no se cuenta) | 0,00 |

## Análisis de los resultados

**Puntos fuertes de B1:**

- Es 33 veces mejor que el azar en F1 macro (0,389 frente a 0,012) con solo 2.050 parámetros y 0,80 s de entrenamiento.
- Detecta 33 de 40 vidrios rotos (recall 0,825).

**Puntos débiles de B1:**

- Su F1 macro en la prueba (0,389) está lejos de un uso real.
- Genera **25 falsas alarmas** de vidrio roto (precisión 0,569). En el sistema de cuidado, eso haría que los cuidadores ignoren las alertas.
- Varía bastante entre folds (desviación 0,036).

**Efecto de cada técnica de características** (F1 macro en la prueba):

| Cambio | De | A | Diferencia | Lectura |
| --- | --- | --- | --- | --- |
| Clasificador: regresión logística → random forest (F1) | 0,389 | 0,419 | +0,031 | No significativa en 5 folds: ganancia 0,016 [−0,008; 0,040] |
| S1: 40 → 20 MFCC (random forest) | 0,419 | 0,357 | −0,062 | La selección empeora: las MFCC ya son pocas y cada una aporta |
| F1 → F2: más detalle por banda (SVM) | 0,389 | 0,508 | +0,119 | El detalle de frecuencia que resumen las MFCC sí es útil |
| F3: imagen log-mel + CNN | 0,389 | 0,611 | +0,223 | Aprender del espectrograma ayuda, pero 24 clips por clase son pocos para entrenar desde cero |
| F4: embeddings de YAMNet (regresión logística, M3) | 0,389 | 0,869 | +0,481 | **La mayor mejora**: conocimiento previo de millones de sonidos |

**S2 (PCA a 256)** reduce F4 a la octava parte y conserva el 97,5 % de la varianza. En el fold 4 da un F1 macro de 0,860 frente a 0,867 con los 2.048 valores, una diferencia no concluyente (`feature_experiments.ipynb`, E1.3). Por eso M3 lo usa.

## Conclusiones

- B1 cumple su papel: es un piso claro, barato y reproducible. Ningún modelo útil para el sistema puede quedar cerca de él.
- **Lo que más mejora el resultado es la representación, no el clasificador.** Cambiar a random forest o seleccionar MFCC no ayuda. Pasar a embeddings preentrenados (F4) sube el F1 macro en 0,481 y reduce las falsas alarmas de vidrio de 25 a 3.
- El modelo final debe:
  - superar a B1 con un intervalo de ganancia por encima de 0;
  - mantener alto el recall de `glass_breaking` con pocas falsas alarmas;
  - ser estable entre folds.

  M3 cumple las tres condiciones (`docs/modeling/model_report.md`).

## Referencias

- Piczak, K. J. (2015). *ESC: Dataset for Environmental Sound Classification*. ACM Multimedia. https://github.com/karolpiczak/ESC-50 (licencia CC BY-NC 3.0).
- YAMNet, modelo preentrenado de clasificación de audio (TensorFlow Hub / Kaggle Models).
- Pedregosa, F. et al. (2011). *Scikit-learn: Machine Learning in Python*. JMLR 12.
- Diseño y planes de la fase 3: `DesignDocs/Phase_3_Modeling/`; experimentos: `scripts/feature_extraction/feature_experiments.ipynb`, `scripts/modeling/modeling_experiments.ipynb`, `scripts/training/training_validation_experiments.ipynb`.
