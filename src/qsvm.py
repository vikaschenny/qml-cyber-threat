"""Quantum Support Vector Machine classifier (FR-08, FR-10, FR-11).

Uses Qiskit's FidelityQuantumKernel with ZZFeatureMap and delegates
optimisation to scikit-learn SVC. Includes helpers for noise-aware
kernel computation.
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

import joblib
import numpy as np
from sklearn.svm import SVC

from . import config as C
from .encoding import zz_feature_map


def _build_kernel(n_qubits: int = C.N_QUBITS, reps: int = C.ZZ_REPS, noise_model=None):
    """Build a FidelityQuantumKernel backed by Qiskit Aer."""
    from qiskit_aer import AerSimulator
    from qiskit_machine_learning.kernels import FidelityQuantumKernel

    fmap = zz_feature_map(n_qubits, reps)

    if noise_model is not None:
        backend = AerSimulator(noise_model=noise_model)
    else:
        backend = AerSimulator()

    kernel = FidelityQuantumKernel(feature_map=fmap)
    return kernel


class QSVMClassifier:
    """QSVM = quantum kernel matrix + classical SVC."""

    def __init__(
        self,
        n_qubits: int = C.N_QUBITS,
        reps: int = C.ZZ_REPS,
        noise_model=None,
        C_param: float = 1.0,
    ):
        self.n_qubits = n_qubits
        self.kernel = _build_kernel(n_qubits, reps, noise_model)
        self.svc = SVC(kernel="precomputed", C=C_param, probability=True,
                       random_state=C.RANDOM_SEED)
        self.X_train: np.ndarray | None = None
        self._train_time = 0.0

    def fit(self, X_train: np.ndarray, y_train: np.ndarray) -> "QSVMClassifier":
        self.X_train = X_train
        print(f"[QSVM] Computing {X_train.shape[0]}x{X_train.shape[0]} training kernel matrix ...")
        t0 = time.time()
        K_train = self.kernel.evaluate(X_train)
        self.svc.fit(K_train, y_train)
        self._train_time = time.time() - t0
        print(f"[QSVM] Training done in {self._train_time:.1f}s")
        return self

    def predict(self, X_test: np.ndarray) -> np.ndarray:
        K_test = self.kernel.evaluate(X_test, self.X_train)
        return self.svc.predict(K_test)

    def predict_proba(self, X_test: np.ndarray) -> np.ndarray:
        K_test = self.kernel.evaluate(X_test, self.X_train)
        return self.svc.predict_proba(K_test)

    def save(self, path: Path = C.MODELS_DIR / "qsvm_model.pkl") -> None:
        joblib.dump({"svc": self.svc, "X_train": self.X_train,
                      "n_qubits": self.n_qubits}, path)
        print(f"[QSVM] Model saved to {path}")

    @classmethod
    def load(cls, path: Path = C.MODELS_DIR / "qsvm_model.pkl") -> "QSVMClassifier":
        data = joblib.load(path)
        obj = cls(n_qubits=data["n_qubits"])
        obj.svc = data["svc"]
        obj.X_train = data["X_train"]
        return obj


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--train", action="store_true")
    parser.add_argument("--features", type=int, default=C.N_QUBITS)
    parser.add_argument("--shots", type=int, default=C.SHOTS)
    args = parser.parse_args()

    if args.train:
        from .data_pipeline import load_processed
        X_tr, _, X_te, y_tr, _, y_te = load_processed()
        # subsample for QSVM (kernel matrix is O(n^2))
        idx_tr = np.random.default_rng(C.RANDOM_SEED).choice(
            len(X_tr), min(C.QSVM_TRAIN_SAMPLES, len(X_tr)), replace=False)
        idx_te = np.random.default_rng(C.RANDOM_SEED).choice(
            len(X_te), min(C.QSVM_TEST_SAMPLES, len(X_te)), replace=False)
        model = QSVMClassifier(n_qubits=args.features)
        model.fit(X_tr[idx_tr], y_tr[idx_tr])
        preds = model.predict(X_te[idx_te])
        acc = (preds == y_te[idx_te]).mean()
        print(f"[QSVM] Test accuracy = {acc:.4f}")
        model.save()
