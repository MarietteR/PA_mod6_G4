# Reporte del Modelo Final

Modelo final del proyecto: **M3**, registrado en MLflow como `esc50-classifier@champion` (versión 1). Todas las cifras vienen de `reports/modeling/metrics.json`, `validation_results.json`, `cv_predictions.csv`, `models/selection.json` y `reports/deployment/parity.json`.

## Resumen Ejecutivo

- **Modelo:** embeddings de YAMNet (media + máximo, 2.048 valores) → escalado → PCA a 256 → regresión logística (`C = 0,01`). Solo 12.850 parámetros entrenados; YAMNet no se entrena.
- **Resultado en la prueba (fold 5):** F1 macro **0,869**, exactitud 0,869 y top-5 0,960.
- **Validación cruzada (5 folds):** F1 macro 0,852 ± 0,019.
- **Ganancia sobre la línea base B1:** +0,435 de F1 macro [0,413; 0,463].
- **Clase urgente:** detecta 36 de 40 vidrios rotos (recall 0,900) con 3 falsas alarmas en 1.951 clips de otras clases.
- **Metas propuestas:** cumple D1 (F1 macro ≥ 0,75) y D2 (recall de `glass_breaking` ≥ 0,85). Son metas **propuestas** por el equipo técnico y aún no confirmadas en el acta.
- **Desviaciones:** hay dos desviaciones del plan que no cambian al ganador:
  - una de las corridas finales: SpecAugment en M1;
  - una del entorno de ejecución: Google Colab.

  Ver «Desviaciones y limitaciones».

## Descripción del Problema

Muchas personas con necesidades especiales (adultos mayores, personas con discapacidad o con condiciones de salud que requieren supervisión) viven solas o con acompañamiento parcial. El sistema escucha el entorno, reconoce sonidos del hogar y ayuda a decidir **cuáles importan y cuándo avisar** (`docs/business_understanding/project_charter.md`).

El modelo recibe un clip de 5 s y devuelve una de las 50 clases de ESC-50. El sistema agrupa las clases por uso:

| Grupo | Clases | Uso en el sistema |
| --- | --- | --- |
| Urgente | 1 (`glass_breaking`) | Notificación inmediata |
| Salud | 4 (`coughing`, `sneezing`, `breathing`, `snoring`) | Conteo y tendencia |
| Actividad | 16 (pasos, puertas, agua, cocina, higiene, electrodomésticos…) | Señales de rutina |
| Ambiente | 29 (animales, clima, tráfico…) | Se descartan |

Por eso importan dos tipos de error:

- **Una alerta omitida** puede retrasar la atención.
- **Las falsas alarmas** hacen que los cuidadores ignoren el sistema.

## Descripción del Modelo

**Arquitectura** (`src/care_sound_monitor/models/classical.py`, `features/embeddings.py`):

```text
audio limpio 16 kHz (fase 2)
  → YAMNet (preentrenado, congelado): 10 cuadros × 1.024 valores
  → se ignoran los cuadros por debajo de −60 dBFS (el silencio distorsiona a YAMNet)
  → media + máximo en el tiempo: 2.048 valores (F4)
  → StandardScaler → PCA 256 → LogisticRegression(C = 0,01, max_iter = 3000)
  → 50 probabilidades
```

**Cómo se eligió.** Se entrenaron tres candidatos con los folds 1-3 y se compararon en el fold 4 (fuente: `models/selection.json`):

| Candidato | F1 macro fold 4 | Parámetros elegidos | Parámetros entrenados |
| --- | --- | --- | --- |
| **M3** | 0,860 | `C = 0,01`, PCA 256 | 12.850 |
| M2 | 0,839 | 128 unidades, dropout 0,2, tasa ≈ 0,0005 | 272.818 |
| M1 | 0,666 | 4 bloques, dropout 0,4, tasa 0,001, SpecAugment | 401.170 |

**Regla de selección:**
- Gana el mayor F1 macro en el fold 4.
- Si otro modelo queda a menos de 0,01, gana el que tiene menos parámetros entrenados.

M3 ganó sin empate (0,021 sobre M2). Con la elección fija, se evaluaron todos los modelos una sola vez en el fold 5 y en los 5 folds. El modelo registrado es el que se entrenó para la prueba del fold 5 (folds 1-3 de entrenamiento).

**Búsqueda de parámetros:**
- M3 probó `C` ∈ {0,001; 0,01; 0,1; 1} y el mejor fue 0,01.
- M2 usó una búsqueda aleatoria de KerasTuner de 20 combinaciones × 3 entrenamientos, por menor `val_loss`.
- M1 probó dos tasas de aprendizaje.

Ver `training_validation_experiments.ipynb`, E3.2.

**Curvas de entrenamiento de M1 y M2** (M3 no tiene épocas; fuente: `reports/modeling/training_history.csv`):

![Curvas de aprendizaje](../../reports/figures/modeling/02_learning_curves.png)

**Estabilidad** (E3.4, tres semillas, fold 4):
- M3 varía 0,0025 entre semillas;
- M2 varía 0,0046;
- M1 varía 0,0210.

## Evaluación del Modelo

**Resultados por fold de M3** (fuente: `metrics.json`, `models.M3.folds`):

| Fold de prueba | Exactitud | Top-5 | F1 macro |
| --- | --- | --- | --- |
| 1 | 0,833 | 0,978 | 0,838 |
| 2 | 0,859 | 0,980 | 0,858 |
| 3 | 0,827 | 0,960 | 0,828 |
| 4 | 0,874 | 0,982 | 0,869 |
| 5 (prueba oficial) | 0,869 | 0,960 | 0,869 |
| Media ± desviación | 0,852 ± 0,022 | 0,972 ± 0,011 | 0,852 ± 0,019 |

**Comparación con los demás modelos** (prueba = fold 5):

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

![Comparación de modelos](../../reports/figures/modeling/01_model_comparison.png)

**Ventaja de M3 sobre cada modelo** (F1 macro en los 5 folds, bootstrap pareado por `src_file`, IC 95 %):

| Frente a | Ventaja de M3 | IC 95 % | ¿Significativa? |
| --- | --- | --- | --- |
| M2 | +0,010 | [−0,002; 0,023] | **No** |
| M1 | +0,216 | [0,194; 0,243] | Sí |
| F2_SVM | +0,298 | [0,275; 0,328] | Sí |
| F1_RF | +0,419 | [0,396; 0,446] | Sí |
| B1 | +0,435 | [0,413; 0,463] | Sí |
| F1_S1_RF | +0,503 | [0,479; 0,529] | Sí |
| B0 | +0,839 | [0,820; 0,854] | Sí |

**M3 frente a M2 no es una diferencia significativa:** el intervalo de la ventaja ([−0,002; 0,023]) contiene el 0.
- M3 se prefiere porque cumple la regla de selección.
- M3 tiene 21 veces menos parámetros entrenados (12.850 frente a 272.818).
- M3 entrena en 6,77 s por fold frente a 13,31 s.

**F1 macro por grupo de uso** (fuente: `metrics.json`, `use_groups`):

| Grupo de uso (clases) | B1 | M2 | M3 |
| --- | --- | --- | --- |
| urgent (1) | 0,673 | 0,947 | 0,911 |
| health (4) | 0,400 | 0,831 | 0,846 |
| activity (16) | 0,391 | 0,793 | 0,830 |
| ambient (29) | 0,429 | 0,871 | 0,867 |

**Dónde falla M3.** Hay 294 errores en 1.991 clips (5 folds). 7 de las 50 clases tienen F1 ≥ 0,95. Las 10 clases con menor F1 son:

| Clase | Grupo | Precisión | Recall | F1 | Clips |
| --- | --- | --- | --- | --- | --- |
| `helicopter` | ambient | 0,588 | 0,500 | 0,541 | 40 |
| `airplane` | ambient | 0,533 | 0,600 | 0,565 | 40 |
| `mouse_click` | activity | 0,521 | 0,625 | 0,568 | 40 |
| `washing_machine` | activity | 0,615 | 0,600 | 0,608 | 40 |
| `door_wood_creaks` | activity | 0,675 | 0,675 | 0,675 | 40 |
| `water_drops` | activity | 0,683 | 0,700 | 0,691 | 40 |
| `wind` | ambient | 0,660 | 0,775 | 0,713 | 40 |
| `clock_tick` | ambient | 0,682 | 0,789 | 0,732 | 38 |
| `engine` | ambient | 0,705 | 0,775 | 0,738 | 40 |
| `drinking_sipping` | activity | 0,733 | 0,825 | 0,776 | 40 |

Las 10 confusiones más frecuentes (fuente: `cv_predictions.csv`, filas de M3):

| Clase real | Clase predicha | Clips |
| --- | --- | --- |
| `helicopter` | `airplane` | 10 |
| `helicopter` | `engine` | 6 |
| `airplane` | `helicopter` | 6 |
| `washing_machine` | `engine` | 5 |
| `keyboard_typing` | `mouse_click` | 5 |
| `crickets` | `wind` | 4 |
| `coughing` | `sneezing` | 4 |
| `mouse_click` | `clock_tick` | 4 |
| `mouse_click` | `can_opening` | 4 |
| `drinking_sipping` | `water_drops` | 3 |

Los errores se concentran en tres tipos de sonido:
- **Motores y máquinas con espectro parecido:** helicóptero, avión, motor y lavadora.
- **Sonidos impulsivos cortos:** clic de ratón, teclado y tic de reloj.
- **Pares naturalmente confundibles:** tos y estornudo.

![Matriz de confusión](../../reports/figures/modeling/03_confusion_matrix.png)

![F1 por clase](../../reports/figures/modeling/04_per_class_f1.png)

**Efecto en las alertas** (5 folds, 1.991 clips):

- **Vidrio roto:** detecta 36 de 40 (recall 0,900, IC 95 % de Wilson [0,769; 0,960]; precisión 0,923).
- **Vidrios no detectados:** `can_opening` (2), `mouse_click` (1), `crackling_fire` (1). Se predicen como clases de actividad o ambiente, así que **no generan ninguna alerta**.
- **Falsas alarmas:** 3 clips de otras clases se predicen como vidrio roto: `clock_alarm` (2), `fireworks` (1). Se cuentan en clips y no por hora, porque ESC-50 no es audio continuo.
- **M2:** tiene el mismo recall (0,900) y 0 falsas alarmas. Para la clase urgente, M2 es una alternativa a considerar.

**Grupo de uso real (filas) frente a predicho (columnas)**, en clips (fuente: `cv_predictions.csv`):

| Real \ predicho | urgent | health | activity | ambient |
| --- | --- | --- | --- | --- |
| urgent | 36 | 0 | 3 | 1 |
| health | 0 | 152 | 6 | 2 |
| activity | 2 | 6 | 591 | 39 |
| ambient | 1 | 11 | 51 | 1090 |

![F1 por grupo de uso](../../reports/figures/modeling/05_use_group_f1.png)

**Comprobación en producción:** el paquete de servicio de la fase 4 reproduce las predicciones de la prueba en **397 de 397** clips del fold 5 (`reports/deployment/parity.json`).

## Conclusiones y Recomendaciones

**Puntos fuertes:**
- **Alto desempeño con muy poco entrenamiento:** F1 macro 0,869 con 12.850 parámetros y unos segundos de entrenamiento.
- **Estable:** varía poco entre semillas y entre folds.
- **Buena detección de la clase urgente:** 36 de 40, con pocas falsas alarmas.
- **Fácil de desplegar:** un pipeline de scikit-learn más YAMNet.

**Puntos débiles:**
- Confunde motores entre sí y sonidos impulsivos cortos.
- La salud tiene el F1 por grupo más bajo después de actividad (0,846).
- La tos y el estornudo se confunden, lo que importa para el conteo de salud.

### Desviaciones y limitaciones

| Punto | Detalle |
| --- | --- |
| **SpecAugment en M1 (desviación)** | El experimento E3.3 recomienda `augment: false`: F1 macro de 0,702 sin SpecAugment frente a 0,674 con él (diferencia de 0,028, mayor que el ruido de 0,02). **Las corridas finales usaron `augment: true`**, porque la Parte A del notebook se ejecutó después del entrenamiento y la evaluación. Solo afecta a M1, que queda 0,26 por debajo de M3 en la prueba; el ganador no cambia. No se repitió el entrenamiento porque el fold 5 ya se había usado (decisión D3.1). |
| **Entorno de ejecución (desviación)** | El entrenamiento y la evaluación se hicieron en Google Colab (GPU T4) con Python 3.13, scikit-learn 1.6.1 y Keras 3.15.1. El proyecto fija Python 3.11-3.12, scikit-learn 1.9.1 y Keras 3.16.0 (`poetry.lock`). El campeón, cargado en el entorno fijado, da las mismas 397 clases en el fold 5. |
| Versión del código | MLflow muestra `git_commit: unknown`, porque el código se envió a Colab sin `.git`. El código usado es el del commit `b1bc09e` (fusión de la fase 4). |
| Datos | Colab generó de nuevo los datos v2 y las características, con diferencias mínimas de redondeo (cambian las sumas de verificación de F2 y F4). Las predicciones del campeón no cambian con las características locales. |
| Optimismo de los 5 folds | Los parámetros se eligieron con el fold 4, que también es fold de prueba en la validación cruzada. Por eso la media de 5 folds puede ser un poco alta. El resultado principal es el de la prueba (fold 5). |
| M3 frente a M2 | Empate estadístico. M3 se elige por la regla de selección y por su menor costo. |
| Cuadros silenciosos | La regla de −60 dBFS reduce, pero no elimina, el atajo del relleno de la fase 2: 58 de 1.594 clips siguen siendo atípicos. |
| Datos de ESC-50 | Clips limpios y cortos (5 s), 40 por clase. En el hogar, con otro micrófono, distancia y ruido, el desempeño puede ser menor. Licencia CC BY-NC: solo uso no comercial. |

**Recomendaciones y próximos pasos:**

1. Usar M3 en el servicio de la fase 4 (`docs/deployment/deploymentdoc.md`). Revisar la regla de alerta (probabilidad ≥ 0,5) con datos reales.
2. Probar el modelo con grabaciones reales del hogar antes de cualquier uso.
3. Para mejorar motores y sonidos cortos, probar ventanas más cortas o más cuadros de YAMNet por clip.
4. Considerar M2 si el sistema necesita aún menos falsas alarmas de vidrio roto.
5. En la próxima corrida en Colab:
   - instalar las versiones de `poetry.lock`;
   - enviar el commit (`CSM_GIT_COMMIT`);
   - ejecutar la Parte A antes del entrenamiento.

   Ver la guía de Colab.

## Referencias

- Piczak, K. J. (2015). *ESC: Dataset for Environmental Sound Classification*. ACM Multimedia. https://github.com/karolpiczak/ESC-50 (licencia CC BY-NC 3.0).
- YAMNet, modelo preentrenado de clasificación de audio (TensorFlow Hub / Kaggle Models).
- Pedregosa, F. et al. (2011). *Scikit-learn: Machine Learning in Python*. JMLR 12.
- Acta del proyecto: `docs/business_understanding/project_charter.md`; reporte del modelo base: `docs/modeling/baseline_models.md`.
- Diseño: `DesignDocs/Phase_3_Modeling/02_Tech_Spec.md`; verificación de la corrida en Colab: `DesignDocs/Phase_3.1_Modeling_and_training_finish/01_phase3_verification.md`; guía: `DesignDocs/Phase_4_1_Refinement/Colab-CLI-Poetry-Notebooks-Guide.md`.
