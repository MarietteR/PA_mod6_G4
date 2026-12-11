"""Choice of the winner from the validation results."""

from __future__ import annotations


def choose_winner(results: dict[str, dict], margin: float) -> dict:
    """Choose a model. ``results`` is ``{name: {"macro_f1": ..., "trained_params": ...}}``.

    From all the models closer than ``margin`` to the best macro-F1, the one with the
    fewest trained parameters wins.
    """
    best = max(results, key=lambda m: results[m]["macro_f1"])
    top = results[best]["macro_f1"]
    # 1e-9: a difference equal to the margin must not count as "closer" because of rounding.
    tied = [m for m in results if top - results[m]["macro_f1"] < margin - 1e-9]
    winner = min(tied, key=lambda m: results[m]["trained_params"])
    return {"winner": winner, "best_score_model": best, "best_score": top, "tied": tied, "margin": margin}
