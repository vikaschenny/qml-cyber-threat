"""Evaluation & reporting module (FR-13..FR-15).

Computes accuracy, precision, recall, F1, ROC-AUC, generates
confusion matrices, and writes a unified comparison report.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from . import config as C


def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray, y_proba: np.ndarray | None = None) -> dict:
    labels = sorted(np.unique(np.concatenate([y_true, y_pred])))
    is_multi = len(labels) > 2
    avg = "macro" if is_multi else "binary"

    metrics: dict = {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, average=avg, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, average=avg, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, average=avg, zero_division=0)),
    }
    if y_proba is not None and is_multi:
        try:
            metrics["roc_auc"] = float(roc_auc_score(
                y_true, y_proba, multi_class="ovr", average="macro", labels=labels,
            ))
        except ValueError:
            metrics["roc_auc"] = None
    elif y_proba is not None:
        try:
            metrics["roc_auc"] = float(roc_auc_score(y_true, y_proba[:, 1]))
        except (ValueError, IndexError):
            metrics["roc_auc"] = None
    return metrics


def plot_confusion_matrix(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    model_name: str,
    out_dir: Path = C.PLOTS_DIR,
) -> Path:
    labels = sorted(np.unique(np.concatenate([y_true, y_pred])))
    label_names = [C.INV_LABEL_MAP.get(l, str(l)) for l in labels]
    cm = confusion_matrix(y_true, y_pred, labels=labels)

    fig, ax = plt.subplots(figsize=(6, 5))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
                xticklabels=label_names, yticklabels=label_names, ax=ax)
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    ax.set_title(f"Confusion Matrix — {model_name}")
    fig.tight_layout()

    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"cm_{model_name.lower().replace(' ', '_')}.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"[Eval] Saved confusion matrix to {path}")
    return path


def save_comparison_report(
    all_metrics: dict[str, dict],
    out_path: Path = C.METRICS_FILE,
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(all_metrics, f, indent=2)
    print(f"[Eval] Comparison report saved to {out_path}")

    # Pretty-print table
    header = f"{'Model':<20} {'Acc':>7} {'Prec':>7} {'Recall':>7} {'F1':>7}"
    print(header)
    print("-" * len(header))
    for name, m in all_metrics.items():
        print(f"{name:<20} {m['accuracy']:7.4f} {m['precision']:7.4f} "
              f"{m['recall']:7.4f} {m['f1']:7.4f}")
