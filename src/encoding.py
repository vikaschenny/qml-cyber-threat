"""Quantum feature encoding modules (FR-05..FR-07).

Provides angle encoding, amplitude encoding, and ZZFeatureMap wrappers
for mapping classical feature vectors into quantum states.
"""
from __future__ import annotations

import numpy as np
from qiskit.circuit import QuantumCircuit
from qiskit.circuit.library import ZZFeatureMap

from . import config as C


def angle_encoding_circuit(n_qubits: int = C.N_QUBITS) -> QuantumCircuit:
    """Create a parameterised angle-encoding circuit.

    Each feature f_i is encoded as Ry(f_i) on qubit i.
    Expects input data already scaled to [0, pi].
    """
    qc = QuantumCircuit(n_qubits, name="AngleEnc")
    params = [qc._parameter_table]  # noqa – just for docstring clarity
    from qiskit.circuit import ParameterVector

    x = ParameterVector("x", n_qubits)
    for i in range(n_qubits):
        qc.ry(x[i], i)
    return qc


def amplitude_encoding_circuit(n_qubits: int = C.N_QUBITS) -> QuantumCircuit:
    """Create an amplitude-encoding circuit.

    Maps 2^n amplitudes to n qubits via initialize gate.
    Returns a *template* circuit; call with normalized state vector at runtime.
    """
    qc = QuantumCircuit(n_qubits, name="AmpEnc")
    return qc


def zz_feature_map(n_qubits: int = C.N_QUBITS, reps: int = C.ZZ_REPS) -> ZZFeatureMap:
    """Qiskit ZZFeatureMap for quantum kernel estimation.

    Creates second-order Pauli-Z expansion with configurable depth.
    """
    return ZZFeatureMap(feature_dimension=n_qubits, reps=reps, entanglement="linear")


def encode_angle(features: np.ndarray) -> QuantumCircuit:
    """Bind a single feature vector to an angle-encoding circuit."""
    n = features.shape[0]
    qc = QuantumCircuit(n)
    for i, f in enumerate(features):
        qc.ry(float(f), i)
    return qc


def encode_amplitude(features: np.ndarray) -> QuantumCircuit:
    """Bind a feature vector as amplitudes (must be power-of-2 length, unit norm)."""
    n_qubits = int(np.ceil(np.log2(len(features))))
    padded = np.zeros(2**n_qubits)
    padded[: len(features)] = features
    norm = np.linalg.norm(padded)
    if norm > 0:
        padded /= norm
    qc = QuantumCircuit(n_qubits)
    qc.initialize(padded.tolist(), range(n_qubits))
    return qc
