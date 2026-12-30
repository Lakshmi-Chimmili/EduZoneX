"""Reproducible IEEE Statistical, Classification, Confidence-Interval & Spatial Accuracy Metrics Engine."""

from __future__ import annotations

import math
from typing import Any, Iterable, Sequence

import numpy as np
from scipy.stats import beta, binomtest, chi2


def wilson_ci(k: int, n: int, alpha: float = 0.05) -> tuple[float | None, float | None]:
    """Return 95% Wilson score confidence interval (percentage points 0-100) for binomial proportion k/n."""
    if n <= 0:
        return None, None
    z = 1.959963984540054 if abs(alpha - 0.05) < 1e-9 else float(chi2.ppf(1.0 - alpha, 1) ** 0.5)
    p = k / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    return round(100.0 * max(0.0, center - half), 4), round(100.0 * min(1.0, center + half), 4)


def clopper_pearson_ci(k: int, n: int, alpha: float = 0.05) -> tuple[float | None, float | None]:
    """Return exact Clopper-Pearson binomial confidence interval (percentage points 0-100)."""
    if n <= 0:
        return None, None
    lo = 0.0 if k == 0 else float(beta.ppf(alpha / 2.0, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1.0 - alpha / 2.0, k + 1, n - k))
    return round(100.0 * lo, 4), round(100.0 * hi, 4)


def build_confusion_matrix(
    y_true: Sequence[Any],
    y_pred: Sequence[Any],
    class_order: Sequence[str],
) -> dict[str, Any]:
    """Compute confusion matrix and exact classification metrics preserving class order and zero-support classes."""
    if len(y_true) != len(y_pred):
        raise ValueError(f"Mismatched lengths: y_true={len(y_true)}, y_pred={len(y_pred)}")
    valid_pairs = [(t, p) for t, p in zip(y_true, y_pred) if t is not None and str(t).strip() != ""]
    n_total = len(y_true)
    n_valid = len(valid_pairs)
    if n_valid == 0:
        return {
            "status": "NOT_CALCULABLE_MISSING_REFERENCE_LABELS",
            "total_records": n_total,
            "valid_labeled_n": 0,
            "class_order": list(class_order),
            "matrix": [[0 for _ in class_order] for _ in class_order],
            "overall_accuracy_pct": None,
            "macro_f1": None,
            "weighted_f1": None,
            "per_class": {},
        }

    idx = {c: i for i, c in enumerate(class_order)}
    k_cls = len(class_order)
    cm = np.zeros((k_cls, k_cls), dtype=int)
    unmapped = 0
    for t, p in valid_pairs:
        ts, ps = str(t), str(p)
        if ts in idx and ps in idx:
            cm[idx[ts], idx[ps]] += 1
        else:
            unmapped += 1

    # Always keep full labeled denominator n_valid (do NOT drop unmapped failed predictions from denominator)
    correct = int(np.trace(cm))
    overall_acc = round(100.0 * correct / n_valid, 4)
    w_lo, w_hi = wilson_ci(correct, n_valid)
    cp_lo, cp_hi = clopper_pearson_ci(correct, n_valid)

    per_class: dict[str, dict[str, Any]] = {}
    f1_for_macro: list[float] = []
    weighted_f1_num = 0.0
    for i, c in enumerate(class_order):
        tp = int(cm[i, i])
        fp = int(cm[:, i].sum() - tp)
        fn = int(cm[i, :].sum() - tp)
        support = int(cm[i, :].sum())
        pred_total = int(cm[:, i].sum())

        prec = round(tp / pred_total, 6) if pred_total > 0 else None
        rec = round(tp / support, 6) if support > 0 else None
        if prec is not None and rec is not None and (prec + rec) > 0:
            f1 = round(2.0 * prec * rec / (prec + rec), 6)
        elif support > 0 or pred_total > 0:
            f1 = 0.0
        else:
            f1 = None

        per_class[c] = {
            "support": support,
            "predicted": pred_total,
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": prec,
            "recall": rec,
            "f1": f1,
        }
        if support > 0 and f1 is not None:
            f1_for_macro.append(f1)
            weighted_f1_num += f1 * support

    macro_f1 = round(float(np.mean(f1_for_macro)), 6) if f1_for_macro else None
    weighted_f1 = round(weighted_f1_num / n_valid, 6) if n_valid > 0 and f1_for_macro else None

    return {
        "status": "COMPUTED",
        "total_records": n_total,
        "valid_labeled_n": n_valid,
        "unmapped_failed_predictions": unmapped,
        "correct_n": correct,
        "class_order": list(class_order),
        "matrix": cm.tolist(),
        "overall_accuracy_pct": overall_acc,
        "wilson_95_ci_pct": [w_lo, w_hi],
        "clopper_pearson_95_ci_pct": [cp_lo, cp_hi],
        "macro_f1_active_classes": macro_f1,
        "weighted_f1": weighted_f1,
        "per_class": per_class,
    }


def mcnemar_paired_test(
    y_true: Sequence[Any],
    pred_a: Sequence[Any],
    pred_b: Sequence[Any],
) -> dict[str, Any]:
    """Perform exact & continuity-corrected McNemar test on paired predictions over identical samples."""
    if not (len(y_true) == len(pred_a) == len(pred_b)):
        raise ValueError("All paired sequences must have identical length.")
    if len(y_true) == 0:
        return {"status": "NOT_APPLICABLE_NO_PAIRED_SAMPLES", "n": 0}

    n10 = 0  # A correct, B wrong
    n01 = 0  # A wrong, B correct
    both_ok = 0
    both_err = 0
    for t, a, b in zip(y_true, pred_a, pred_b):
        if t is None:
            continue
        ok_a = str(a) == str(t)
        ok_b = str(b) == str(t)
        if ok_a and ok_b:
            both_ok += 1
        elif ok_a and not ok_b:
            n10 += 1
        elif not ok_a and ok_b:
            n01 += 1
        else:
            both_err += 1

    discordant = n10 + n01
    if discordant == 0:
        return {
            "status": "IDENTICAL_OUTCOMES_ZERO_DISCORDANT_PAIRS",
            "n": both_ok + both_err,
            "n10": 0,
            "n01": 0,
            "exact_p_value": 1.0,
            "chi2_cc": 0.0,
            "chi2_p_value": 1.0,
        }
    exact_p = float(binomtest(min(n10, n01), discordant, 0.5, alternative="two-sided").pvalue)
    chi2_cc = ((abs(n10 - n01) - 1.0) ** 2) / discordant if abs(n10 - n01) >= 1 else 0.0
    chi2_p = float(chi2.sf(chi2_cc, 1))
    return {
        "status": "COMPUTED",
        "n": both_ok + both_err + discordant,
        "both_correct": both_ok,
        "both_wrong": both_err,
        "n10_a_only": n10,
        "n01_b_only": n01,
        "exact_p_value": round(exact_p, 6),
        "chi2_cc": round(chi2_cc, 6),
        "chi2_p_value": round(chi2_p, 6),
    }


def area_error_pct(gis_area: float, ref_area: float) -> float | None:
    """Compute Absolute(GIS - Ref) / Ref * 100 safely."""
    if ref_area <= 0:
        return None
    return round(abs(gis_area - ref_area) / ref_area * 100.0, 4)


def rmse_2d(dx: Iterable[float], dy: Iterable[float]) -> float | None:
    """Compute horizontal 2D positional RMSE from dx, dy residuals."""
    arr_x = np.asarray(list(dx), dtype=float)
    arr_y = np.asarray(list(dy), dtype=float)
    if len(arr_x) == 0 or len(arr_x) != len(arr_y):
        return None
    return round(float(np.sqrt(np.mean(arr_x ** 2 + arr_y ** 2))), 6)
