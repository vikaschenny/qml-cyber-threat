"""Classical ML baselines for comparison (FR-12).

Trains SVM (RBF) and Random Forest on the same preprocessed features
and exposes an sklearn-compatible interface identical to the quantum models.
"""
from __future__ import annotations

import time
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC

from . import config as C


def train_classical_svm(X: np.ndarray, y: np.ndarray, C_param: float = 1.0) -> SVC:
    print("[Classical] Training SVM (RBF) ...")
    t0 = time.time()
    clf = SVC(kernel="rbf", C=C_param, probability=True, random_state=C.RANDOM_SEED)
    clf.fit(X, y)
    print(f"[Classical] SVM done in {time.time()-t0:.1f}s")
    return clf


def train_random_forest(X: np.ndarray, y: np.ndarray, n_estimators: int = 100) -> RandomForestClassifier:
    print("[Classical] Training Random Forest ...")
    t0 = time.time()
    clf = RandomForestClassifier(n_estimators=n_estimators, random_state=C.RANDOM_SEED)
    clf.fit(X, y)
    print(f"[Classical] RF done in {time.time()-t0:.1f}s")
    return clf


def save_classical(model, name: str, out_dir: Path = C.MODELS_DIR) -> None:
    path = out_dir / f"{name}.pkl"
    joblib.dump(model, path)
    print(f"[Classical] Saved {path}")
