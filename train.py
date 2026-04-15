"""End-to-end training & evaluation script.

Runs the full pipeline: preprocess → classical baselines → QSVM → VQC
→ evaluation → comparison report + confusion matrices.

Usage:
    python train.py                    # full pipeline (synthetic if no dataset)
    python train.py --skip-vqc         # skip VQC (slower)
    python train.py --binary           # binary Normal vs Attack only
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

# Ensure imports resolve
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src import config as C
from src.data_pipeline import DataLoader, Preprocessor, save_processed
from src.evaluation import compute_metrics, plot_confusion_matrix, save_comparison_report
from src.classical_baselines import train_classical_svm, train_random_forest, save_classical
from src.qsvm import QSVMClassifier
from src.vqc import VQCClassifier


def _maybe_binarize(y: np.ndarray) -> np.ndarray:
    """Collapse multi-class labels to binary: 0=normal, 1=attack."""
    return (y > 0).astype(int)


def main():
    parser = argparse.ArgumentParser(description="QML-CTI Training Pipeline")
    parser.add_argument("--skip-vqc", action="store_true", help="Skip VQC training (saves time)")
    parser.add_argument("--binary", action="store_true", help="Binary classification (Normal vs Attack)")
    parser.add_argument("--qsvm-samples", type=int, default=C.QSVM_TRAIN_SAMPLES)
    args = parser.parse_args()

    # ── 1. Data Pipeline ───────────────────────────────────────────────
    print("=" * 60)
    print("STEP 1: Data Pipeline")
    print("=" * 60)
    loader = DataLoader()
    train_df, test_df = loader.load()
    pre = Preprocessor(n_components=C.N_FEATURES_PCA)
    X_tr, X_val, X_te, y_tr, y_val, y_te = pre.fit_transform(train_df, test_df)
    save_processed({
        "X_train": X_tr, "X_val": X_val, "X_test": X_te,
        "y_train": y_tr, "y_val": y_val, "y_test": y_te,
    })
    print(f"  Train: {X_tr.shape}   Val: {X_val.shape}   Test: {X_te.shape}")

    if args.binary:
        y_tr, y_val, y_te = _maybe_binarize(y_tr), _maybe_binarize(y_val), _maybe_binarize(y_te)
        print("  [Binary mode] labels collapsed to Normal(0) / Attack(1)")

    all_metrics: dict[str, dict] = {}

    # ── 2. Classical Baselines ─────────────────────────────────────────
    print("\n" + "=" * 60)
    print("STEP 2: Classical Baselines")
    print("=" * 60)

    svm_clf = train_classical_svm(X_tr, y_tr)
    svm_pred = svm_clf.predict(X_te)
    svm_proba = svm_clf.predict_proba(X_te)
    m = compute_metrics(y_te, svm_pred, svm_proba)
    all_metrics["Classical SVM"] = m
    save_classical(svm_clf, "classical_svm")
    plot_confusion_matrix(y_te, svm_pred, "Classical SVM")

    rf_clf = train_random_forest(X_tr, y_tr)
    rf_pred = rf_clf.predict(X_te)
    rf_proba = rf_clf.predict_proba(X_te)
    m = compute_metrics(y_te, rf_pred, rf_proba)
    all_metrics["Random Forest"] = m
    save_classical(rf_clf, "random_forest")
    plot_confusion_matrix(y_te, rf_pred, "Random Forest")

    # ── 3. QSVM ───────────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("STEP 3: Quantum SVM (QSVM)")
    print("=" * 60)

    rng = np.random.default_rng(C.RANDOM_SEED)
    n_tr = min(args.qsvm_samples, len(X_tr))
    n_te = min(C.QSVM_TEST_SAMPLES, len(X_te))
    idx_tr = rng.choice(len(X_tr), n_tr, replace=False)
    idx_te = rng.choice(len(X_te), n_te, replace=False)
    Xq_tr, yq_tr = X_tr[idx_tr], y_tr[idx_tr]
    Xq_te, yq_te = X_te[idx_te], y_te[idx_te]

    qsvm = QSVMClassifier(n_qubits=C.N_QUBITS)
    qsvm.fit(Xq_tr, yq_tr)
    qsvm_pred = qsvm.predict(Xq_te)
    try:
        qsvm_proba = qsvm.predict_proba(Xq_te)
    except Exception:
        qsvm_proba = None
    m = compute_metrics(yq_te, qsvm_pred, qsvm_proba)
    all_metrics["QSVM"] = m
    qsvm.save()
    plot_confusion_matrix(yq_te, qsvm_pred, "QSVM")

    # ── 4. VQC (optional) ─────────────────────────────────────────────
    if not args.skip_vqc:
        print("\n" + "=" * 60)
        print("STEP 4: Variational Quantum Classifier (VQC)")
        print("=" * 60)

        # VQC is even slower — use a small subset
        n_vqc = min(100, len(Xq_tr))
        vqc = VQCClassifier(n_qubits=C.N_QUBITS, n_layers=C.VQC_LAYERS, max_iter=40)
        vqc.fit(Xq_tr[:n_vqc], yq_tr[:n_vqc])
        vqc_pred = vqc.predict(Xq_te)
        m = compute_metrics(yq_te, vqc_pred)
        all_metrics["VQC"] = m
        vqc.save()
        plot_confusion_matrix(yq_te, vqc_pred, "VQC")
    else:
        print("\n[Skipping VQC training]")

    # ── 5. Comparison Report ───────────────────────────────────────────
    print("\n" + "=" * 60)
    print("STEP 5: Comparison Report")
    print("=" * 60)
    save_comparison_report(all_metrics)

    print("\n[DONE] Training pipeline complete. Artifacts in:")
    print(f"  Models:  {C.MODELS_DIR}")
    print(f"  Metrics: {C.METRICS_FILE}")
    print(f"  Plots:   {C.PLOTS_DIR}")


if __name__ == "__main__":
    main()
