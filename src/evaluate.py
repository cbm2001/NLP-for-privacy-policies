"""Shared scoring for every Q1 and Q2 model.

Every model writes predictions with the same columns, then calls score_q1 or
score_q2 here, so all numbers in the report come from one place.

Q1 prediction columns: pair_id, substantive, change_type, direction
Q2 prediction columns: practice_id, label

Macro-F1 averages over the classes present in the gold labels (L03), so a
class the model predicts but gold never has does not pull the score down.
"""
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, f1_score, precision_recall_fscore_support

Q1_TASKS = ["substantive", "change_type", "direction"]
N_BOOT = 1000
SEED = 42


def macro_f1(gold, pred, labels=None):
    gold, pred = np.asarray(gold), np.asarray(pred)
    if labels is None:
        labels = sorted(set(gold))
    return f1_score(gold, pred, labels=labels, average="macro", zero_division=0)


def per_class(gold, pred, labels=None):
    """Precision, recall, F1 and support for each gold class."""
    if labels is None:
        labels = sorted(set(gold))
    p, r, f, s = precision_recall_fscore_support(gold, pred, labels=labels, zero_division=0)
    return pd.DataFrame({"label": labels, "precision": p, "recall": r, "f1": f, "support": s})


def confusion(gold, pred, labels=None):
    """Rows are gold, columns are predictions."""
    if labels is None:
        labels = sorted(set(gold) | set(pred))
    m = confusion_matrix(gold, pred, labels=labels)
    return pd.DataFrame(m, index=[f"gold:{l}" for l in labels], columns=labels)


def _boot_idx(n, n_boot=N_BOOT, seed=SEED):
    rng = np.random.default_rng(seed)
    return rng.integers(0, n, size=(n_boot, n))


def bootstrap_ci(gold, pred, n_boot=N_BOOT, seed=SEED, alpha=0.05):
    """95% percentile interval for macro-F1, resampling test items with replacement."""
    gold, pred = np.asarray(gold), np.asarray(pred)
    labels = sorted(set(gold))
    scores = [macro_f1(gold[i], pred[i], labels) for i in _boot_idx(len(gold), n_boot, seed)]
    return np.quantile(scores, alpha / 2), np.quantile(scores, 1 - alpha / 2)


def paired_bootstrap(gold, pred_a, pred_b, n_boot=N_BOOT, seed=SEED):
    """Is system A better than B? Returns (observed delta, p-value).

    Both systems are scored on the same resampled test items. p is the share of
    resamples where A does not beat B (Berg-Kirkpatrick et al., 2012).
    """
    gold, a, b = map(np.asarray, (gold, pred_a, pred_b))
    labels = sorted(set(gold))
    delta = macro_f1(gold, a, labels) - macro_f1(gold, b, labels)
    deltas = np.array([macro_f1(gold[i], a[i], labels) - macro_f1(gold[i], b[i], labels)
                       for i in _boot_idx(len(gold), n_boot, seed)])
    return delta, float(np.mean(deltas <= 0))


def _align(pred, gold, key):
    m = gold[[key]].merge(pred, on=key, how="left", validate="one_to_one")
    missing = m.drop(columns=key).isna().any(axis=1).sum()
    if missing:
        raise ValueError(f"{missing} gold rows have no prediction")
    return m


def q1_gold(df):
    """Gold labels for Q1. Files without a substantive column get it from change_type."""
    g = df[["pair_id", "change_type", "direction"]].copy()
    if "substantive" in df:
        g["substantive"] = df["substantive"].values
    else:
        g["substantive"] = np.where(df["change_type"] == "none", "no", "yes")
    return g


def score_q1(pred, gold, ci=True):
    """One row per task: macro-F1, accuracy and (optionally) the bootstrap interval."""
    gold = q1_gold(gold)
    pred = _align(pred[["pair_id"] + Q1_TASKS], gold[["pair_id"]], "pair_id")
    rows = []
    for t in Q1_TASKS:
        g, p = gold[t].values, pred[t].values
        row = {"task": t, "macro_f1": macro_f1(g, p), "accuracy": float(np.mean(g == p)), "n": len(g)}
        if ci:
            row["ci_low"], row["ci_high"] = bootstrap_ci(g, p)
        rows.append(row)
    return pd.DataFrame(rows)


def score_q2(pred, gold, ci=True):
    """Macro-F1 overall and per field (retention, recipient)."""
    pred = _align(pred[["practice_id", "label"]], gold[["practice_id"]], "practice_id")
    rows = []
    for field in ["all", "retention", "recipient"]:
        mask = np.ones(len(gold), bool) if field == "all" else (gold["field"] == field).values
        g, p = gold["label"].values[mask], pred["label"].values[mask]
        row = {"field": field, "macro_f1": macro_f1(g, p), "accuracy": float(np.mean(g == p)), "n": int(mask.sum())}
        if ci:
            row["ci_low"], row["ci_high"] = bootstrap_ci(g, p)
        rows.append(row)
    return pd.DataFrame(rows)
