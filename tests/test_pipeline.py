"""Smoke tests for the preprocessing pipeline and encoding modules."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data_pipeline import DataLoader, Preprocessor
from src.encoding import encode_angle, encode_amplitude, zz_feature_map
from src.evaluation import compute_metrics


def test_synthetic_loader():
    loader = DataLoader(data_dir=Path("__nonexistent__"))
    train, test = loader.load()
    assert len(train) == 8000
    assert len(test) == 2000


def test_preprocessor_shapes():
    loader = DataLoader(data_dir=Path("__nonexistent__"))
    train, test = loader.load()
    pre = Preprocessor(n_components=4, seed=0)
    X_tr, X_val, X_te, y_tr, y_val, y_te = pre.fit_transform(train, test)
    assert X_tr.shape[1] == 4
    assert X_te.shape[1] == 4
    assert len(y_tr) == len(X_tr)


def test_angle_encoding():
    x = np.random.rand(4) * np.pi
    qc = encode_angle(x)
    assert qc.num_qubits == 4


def test_amplitude_encoding():
    x = np.random.rand(8)
    qc = encode_amplitude(x)
    assert qc.num_qubits == 3  # ceil(log2(8))=3


def test_zz_feature_map():
    fm = zz_feature_map(n_qubits=4, reps=1)
    assert fm.num_qubits == 4


def test_compute_metrics_binary():
    y_true = np.array([0, 0, 1, 1])
    y_pred = np.array([0, 1, 1, 1])
    m = compute_metrics(y_true, y_pred)
    assert 0 < m["accuracy"] <= 1.0
    assert "f1" in m
