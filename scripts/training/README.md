# Phase 3: training, model choice, and evaluation

This folder trains the models, chooses the winner on fold 4, and locks the choice. Then `scripts/evaluation/main.py` tests every model one time on fold 5 and on all five folds, and registers the winner in MLflow as `esc50-classifier@champion`.

## Folds

The ESC-50 folds are used as they are, never a random split:

| Fold | Use |
| --- | --- |
| 1, 2, 3 | Training |
| 4 | Validation: parameter search and model choice |
| 5 | Test: one time only, after the choice is locked |

- **Excluded clips:** 9 clips are excluded, because their source recording (`src_file`) is in more than one fold.
- **Fold 5 protection:** `training.data.load_folds()` refuses fold 5 without `allow_test=True`. Only `scripts/evaluation/main.py` uses it.

## Procedure

Do the steps in this order. Step 3 must come before step 4, because experiment E3.3 of the notebook gives the value of `models.M1.augment` (SpecAugment for the CNN).

```bash
NB=scripts/training/training_validation_experiments.ipynb
RUN="poetry run jupyter nbconvert --to notebook --execute --inplace"

poetry run python scripts/feature_extraction/main.py   # 1. features F2 and F4 (data/features/)
poetry run python scripts/modeling/main.py             # 2. check that each model can be built
${=RUN} --allow-errors $NB                             # 3. Part A (folds 1-4). Part B stops: expected
#                                                        4. read E3.3; write models.M1.augment in params.yaml
poetry run python scripts/training/main.py             # 5. search, choose, lock (models/selection.json)
poetry run python scripts/evaluation/main.py           # 6. fold 5 and five folds; register the champion
${=RUN} $NB                                            # 7. the full notebook, without errors
poetry run python scripts/inference/main.py export     # 8. serving bundle (Phase 4)
poetry run python scripts/inference/main.py check      # 9. parity with the fold 5 predictions
```

`${=RUN}` is for zsh. In bash, use `$RUN`.

**Caution:** `--allow-errors` also hides errors in Part A. Read the notebook before step 4.

## Rules

- **Model choice.** The highest fold 4 macro-F1 wins. If another model is closer than `selection.tie_margin` (0.01), the model with fewer trained parameters wins.
- **Search goal.** M1 and M3 search for the highest fold 4 macro-F1. M2 uses KerasTuner and the lowest `val_loss`. If a trial does not complete, the search stops with an error.
- **Lock.** After step 6, do not change any parameter. If the final metrics exist and a new run chooses another winner, `scripts/training/main.py` stops. `--force` overrides this. Do not use it after the fold 5 test.
- **Repeat runs.** M1 and M2 train with seeds 0, 1, and 2 (`repeat_seeds`). M3 has almost no randomness, so it trains one time.
- **Cache.** The notebook and the tuner save their runs in `data/interim/experiments/` and `data/interim/tuner/`. The key includes the data hash. New data trains the models again.
- **MLflow.** Every training run goes to `sqlite:///mlruns.db`, with the tags `git_commit`, `data_version`, and `tdsp_stage`.

## Outputs

| File | Step |
| --- | --- |
| `models/selection.json` | 5: winner, parameters, fold 4 scores |
| `reports/modeling/validation_results.json`, `training_history.csv` | 5 |
| `reports/modeling/metrics.json`, `cv_predictions.csv` | 6 |
| `reports/figures/modeling/*.png` | 6: five figures |
| `mlruns.db`, `mlartifacts/` | 5 and 6: runs and the registered champion |
| `models/serving/`, `reports/deployment/parity.json` | 8 and 9 |

The reports are `docs/modeling/baseline_models.md` and `docs/modeling/model_report.md`.

## Running on Google Colab (GPU)

Steps 3 to 7 need about 30 to 60 minutes on a T4 GPU. On Colab, keep these points, so the results stay equal to the local environment:

1. **Install the locked versions.** Make a requirements file from `poetry.lock`:

   ```bash
   poetry export -f requirements.txt --only main --without-hashes -o /tmp/requirements-colab.txt
   ```

   Install it on the Colab VM, then restart the kernel. Colab's own packages (for example another scikit-learn) make a model that does not load locally or in Docker.

2. **Check the versions after the restart.** `scikit-learn`, `keras`, `mlflow`, `numpy`, and `keras-tuner` must be the `poetry.lock` versions. The project supports Python 3.11 and 3.12. If the runtime has another version, write it in the model report.

3. **Send the Git commit.** The code archive has no `.git/`, so set the commit in the kernel after each restart:

   ```python
   import os; os.environ["CSM_GIT_COMMIT"] = "<output of git rev-parse HEAD>"
   ```

   `training.tracking` uses it for the `git_commit` tag when Git is not available.

4. **Upload the data. Do not make it again.** Upload `data/processed/` and `data/features/`. Do not run the preprocessing or feature commands in the same session: they write the data again, and then the models train on data that DVC does not track.

5. **Keep the order of the procedure** above (Part A, `params.yaml`, training, evaluation, notebook). Upload `params.yaml` again after step 4.

6. **Download everything before the session stops:** `reports/`, `models/`, `mlruns.db`, `mlartifacts/`, `data/interim/experiments/`. Then, in `mlruns.db`, replace the Colab artifact path (`file:///content/<repo>/mlartifacts`) with the local one, so `load_champion()` works.

7. **Export the bundle in the Poetry environment** (steps 8 and 9 on your computer), unless the version check of point 2 passed on Colab.

The run of 19 December 2026 used Python 3.13 and Colab's own packages, ran Part A after the training, and has `git_commit: unknown`. The model report ("Desviaciones y limitaciones") gives the effect of each point.
