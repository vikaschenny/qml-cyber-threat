"""POST /predict, GET /health, GET /metrics endpoints (FR-16..FR-18)."""
from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from src import config as C
from src.qsvm import QSVMClassifier

router = APIRouter()

# Lazy-loaded model singleton
_model: QSVMClassifier | None = None


def _get_model() -> QSVMClassifier:
    global _model
    if _model is None:
        model_path = C.MODELS_DIR / "qsvm_model.pkl"
        if not model_path.exists():
            raise HTTPException(503, detail="Model not trained yet. Run training first.")
        _model = QSVMClassifier.load(model_path)
    return _model


class PredictRequest(BaseModel):
    features: list[float] = Field(..., min_length=1, description="Feature vector (length = n_qubits)")


class PredictResponse(BaseModel):
    prediction: str
    confidence: float
    model: str = "QSVM"


@router.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest):
    import numpy as np

    model = _get_model()
    x = np.array(req.features).reshape(1, -1)
    if x.shape[1] != model.n_qubits:
        raise HTTPException(422, detail=f"Expected {model.n_qubits} features, got {x.shape[1]}")
    pred = model.predict(x)[0]
    proba = model.predict_proba(x)[0]
    confidence = float(proba.max())
    return PredictResponse(
        prediction=C.INV_LABEL_MAP.get(int(pred), str(pred)),
        confidence=round(confidence, 4),
    )


@router.get("/health")
def health():
    model_loaded = (C.MODELS_DIR / "qsvm_model.pkl").exists()
    return {"status": "healthy", "model_loaded": model_loaded, "backend": "qasm_simulator"}


@router.get("/metrics")
def metrics():
    if not C.METRICS_FILE.exists():
        raise HTTPException(404, detail="No metrics available. Run evaluation first.")
    with open(C.METRICS_FILE) as f:
        return json.load(f)
