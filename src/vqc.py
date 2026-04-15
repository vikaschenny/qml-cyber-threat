"""Variational Quantum Classifier using PennyLane (FR-09, FR-10).

Implements a hardware-efficient ansatz with Ry/Rz rotations and CNOT
entanglement, trained with COBYLA (binary) or Adam + parameter-shift
(multi-class via one-vs-rest).
"""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pennylane as qml
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.preprocessing import LabelBinarizer

from . import config as C


def _create_device(n_qubits: int, shots: int | None = None):
    return qml.device("default.qubit", wires=n_qubits, shots=shots)


def _circuit_template(n_qubits: int, n_layers: int):
    """Return a QNode for VQC forward pass."""
    dev = _create_device(n_qubits)

    @qml.qnode(dev, interface="autograd")
    def circuit(weights, x):
        # Angle encoding
        for i in range(n_qubits):
            qml.RY(x[i], wires=i)
        # Variational layers
        for layer in range(n_layers):
            for i in range(n_qubits):
                qml.RY(weights[layer, i, 0], wires=i)
                qml.RZ(weights[layer, i, 1], wires=i)
            for i in range(n_qubits - 1):
                qml.CNOT(wires=[i, i + 1])
        return qml.expval(qml.PauliZ(0))

    return circuit


class VQCClassifier(BaseEstimator, ClassifierMixin):
    """Binary / multi-class VQC with sklearn-compatible interface."""

    def __init__(
        self,
        n_qubits: int = C.N_QUBITS,
        n_layers: int = C.VQC_LAYERS,
        max_iter: int = 80,
        lr: float = 0.1,
        seed: int = C.RANDOM_SEED,
    ):
        self.n_qubits = n_qubits
        self.n_layers = n_layers
        self.max_iter = max_iter
        self.lr = lr
        self.seed = seed
        self.weights_: np.ndarray | None = None
        self.label_binarizer_ = LabelBinarizer()
        self._train_time = 0.0

    def _init_weights(self) -> np.ndarray:
        rng = np.random.default_rng(self.seed)
        return rng.uniform(-np.pi, np.pi, (self.n_layers, self.n_qubits, 2))

    def _binary_fit(self, X: np.ndarray, y: np.ndarray) -> np.ndarray:
        """Train a single binary VQC head."""
        circuit = _circuit_template(self.n_qubits, self.n_layers)
        weights = self._init_weights()
        opt = qml.GradientDescentOptimizer(self.lr)

        def cost(w):
            preds = np.array([circuit(w, x) for x in X])
            labels = 2 * y.astype(float) - 1  # {0,1} → {-1,+1}
            return np.mean((preds - labels) ** 2)

        for epoch in range(self.max_iter):
            weights = opt.step(cost, weights)
            if (epoch + 1) % 20 == 0:
                loss = cost(weights)
                print(f"  [VQC] epoch {epoch+1}/{self.max_iter}  loss={loss:.4f}")
        return weights

    def fit(self, X: np.ndarray, y: np.ndarray) -> "VQCClassifier":
        t0 = time.time()
        Y = self.label_binarizer_.fit_transform(y)
        self.classes_ = self.label_binarizer_.classes_

        if Y.shape[1] == 1:
            # true binary
            print("[VQC] Training binary classifier ...")
            self.weights_ = self._binary_fit(X, Y.ravel())
        else:
            # one-vs-rest
            self.weights_ = []
            for i, cls in enumerate(self.classes_):
                print(f"[VQC] Training head {i} (class={cls}) ...")
                w = self._binary_fit(X, Y[:, i])
                self.weights_.append(w)
        self._train_time = time.time() - t0
        print(f"[VQC] Training done in {self._train_time:.1f}s")
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        circuit = _circuit_template(self.n_qubits, self.n_layers)
        if isinstance(self.weights_, list):
            scores = np.zeros((len(X), len(self.classes_)))
            for i, w in enumerate(self.weights_):
                scores[:, i] = np.array([circuit(w, x) for x in X])
            return self.classes_[scores.argmax(axis=1)]
        else:
            raw = np.array([circuit(self.weights_, x) for x in X])
            preds = (raw > 0).astype(int)
            return self.label_binarizer_.inverse_transform(preds.reshape(-1, 1))

    def save(self, path: Path = C.MODELS_DIR / "vqc_params.npz") -> None:
        if isinstance(self.weights_, list):
            np.savez(path, *self.weights_, classes=self.classes_)
        else:
            np.savez(path, weights=self.weights_, classes=self.classes_)
        print(f"[VQC] Params saved to {path}")
