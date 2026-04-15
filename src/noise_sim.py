"""Qiskit Aer noise model wrappers (FR-11).

Provides ready-made noise configurations for simulating NISQ hardware:
  - no_noise: ideal simulation
  - low_noise: depolarizing p=0.005, readout p=0.01
  - high_noise: depolarizing p=0.02, readout p=0.05
"""
from __future__ import annotations

from qiskit_aer.noise import NoiseModel, depolarizing_error, ReadoutError


def build_noise_model(
    depol_rate: float = 0.01,
    readout_rate: float = 0.02,
) -> NoiseModel:
    """Construct a simple depolarizing + readout noise model."""
    noise = NoiseModel()

    # Single-qubit depolarizing error on all single-qubit gates
    err_1q = depolarizing_error(depol_rate, 1)
    noise.add_all_qubit_quantum_error(err_1q, ["ry", "rz", "h", "x"])

    # Two-qubit depolarizing error on CNOT
    err_2q = depolarizing_error(depol_rate * 2, 2)
    noise.add_all_qubit_quantum_error(err_2q, ["cx"])

    # Measurement (readout) error
    p_ok = 1.0 - readout_rate
    ro_err = ReadoutError([[p_ok, readout_rate], [readout_rate, p_ok]])
    noise.add_all_qubit_readout_error(ro_err)

    return noise


# Pre-built profiles matching the project spec
NOISE_PROFILES = {
    "none": None,
    "low": build_noise_model(depol_rate=0.005, readout_rate=0.01),
    "high": build_noise_model(depol_rate=0.02, readout_rate=0.05),
}
