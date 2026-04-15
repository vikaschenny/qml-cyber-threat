# QML-CTI: Quantum Machine Learning for Cyber Threat Intelligence

Quantum-enhanced intrusion detection using QSVM and VQC on NSL-KDD / CICIDS 2017 datasets.

## Quick Start

```bash
# 1. Create virtual environment
python -m venv qml_env && source qml_env/bin/activate   # Linux/Mac
python -m venv qml_env && qml_env\Scripts\activate       # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) Download NSL-KDD dataset
python scripts/download_data.py

# 4. Run full training pipeline (uses synthetic data if dataset not found)
python train.py --skip-vqc        # fast run (classical + QSVM only)
python train.py                    # full run including VQC
python train.py --binary           # binary classification mode

# 5. Start the API server
uvicorn api.main:app --reload --port 8000

# 6. Test prediction
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"features": [0.1, 0.5, 0.3, 0.8, 0.2, 0.7, 0.4, 0.6]}'
```

## Project Structure

```
qml_cti/
├── src/
│   ├── config.py              # Centralized configuration
│   ├── data_pipeline.py       # Data loading & preprocessing
│   ├── encoding.py            # Quantum feature encoding
│   ├── qsvm.py                # Quantum SVM classifier
│   ├── vqc.py                 # Variational Quantum Classifier
│   ├── noise_sim.py           # Qiskit Aer noise models
│   ├── classical_baselines.py # SVM & Random Forest baselines
│   └── evaluation.py          # Metrics & confusion matrices
├── api/
│   ├── main.py                # FastAPI app
│   └── routers/predict.py     # /predict, /health, /metrics
├── scripts/download_data.py   # Dataset downloader
├── train.py                   # End-to-end training script
├── tests/                     # Unit tests
├── data/                      # Raw & processed datasets
├── models/                    # Trained model artifacts
├── results/                   # Metrics JSON & plots
├── requirements.txt
└── Dockerfile
```

## API Endpoints

| Method | Endpoint    | Description                        |
|--------|-------------|------------------------------------|
| POST   | /predict    | Classify a feature vector          |
| GET    | /health     | System health check                |
| GET    | /metrics    | Model performance metrics          |
| GET    | /docs       | Swagger UI                         |

## Models

- **QSVM**: Quantum kernel SVM using Qiskit ZZFeatureMap + sklearn SVC
- **VQC**: Variational Quantum Classifier using PennyLane (Ry/Rz + CNOT ansatz)
- **Classical SVM**: RBF kernel SVM baseline
- **Random Forest**: Ensemble baseline

## Tech Stack

Qiskit | PennyLane | scikit-learn | FastAPI | pandas | numpy | matplotlib
