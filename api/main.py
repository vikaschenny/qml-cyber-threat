"""FastAPI application entry point (Tier 4 — API Layer)."""
import sys
from pathlib import Path

# Ensure qml_cti/ is on sys.path so both `src` and `api` resolve
_project_root = str(Path(__file__).resolve().parents[1])
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routers.predict import router as predict_router

app = FastAPI(
    title="QML Cyber Threat Intelligence API",
    description="Quantum ML powered threat classification service",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(predict_router)


@app.get("/")
def root():
    return {"message": "QML-CTI API is running. See /docs for Swagger UI."}
