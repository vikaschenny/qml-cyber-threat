"""Centralized project configuration (paths, hyperparameters, seeds)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Data
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
NSL_KDD_DIR = DATA_RAW / "NSL-KDD"

# Artifacts
MODELS_DIR = ROOT / "models"
RESULTS_DIR = ROOT / "results"
PLOTS_DIR = RESULTS_DIR / "plots"
METRICS_FILE = RESULTS_DIR / "metrics.json"

for p in (DATA_RAW, DATA_PROCESSED, MODELS_DIR, RESULTS_DIR, PLOTS_DIR, NSL_KDD_DIR):
    p.mkdir(parents=True, exist_ok=True)

# Reproducibility
RANDOM_SEED = 42

# Preprocessing
N_FEATURES_PCA = 8           # qubits = features
TRAIN_RATIO = 0.70
VAL_RATIO = 0.15
TEST_RATIO = 0.15

# Quantum hyperparameters
N_QUBITS = N_FEATURES_PCA
ZZ_REPS = 2
VQC_LAYERS = 3
SHOTS = 1024

# Training subset (QSVM kernel matrix is O(n^2) — keep small for simulator)
QSVM_TRAIN_SAMPLES = 200
QSVM_TEST_SAMPLES = 80

# Class label mapping for NSL-KDD
LABEL_MAP = {"normal": 0, "dos": 1, "probe": 2, "r2l": 3, "u2r": 4}
INV_LABEL_MAP = {v: k for k, v in LABEL_MAP.items()}

# NSL-KDD attack-type → category map
NSL_ATTACK_CATEGORY = {
    "normal": "normal",
    # DoS
    "back": "dos", "land": "dos", "neptune": "dos", "pod": "dos",
    "smurf": "dos", "teardrop": "dos", "apache2": "dos", "udpstorm": "dos",
    "processtable": "dos", "worm": "dos", "mailbomb": "dos",
    # Probe
    "ipsweep": "probe", "nmap": "probe", "portsweep": "probe", "satan": "probe",
    "mscan": "probe", "saint": "probe",
    # R2L
    "ftp_write": "r2l", "guess_passwd": "r2l", "imap": "r2l", "multihop": "r2l",
    "phf": "r2l", "spy": "r2l", "warezclient": "r2l", "warezmaster": "r2l",
    "sendmail": "r2l", "named": "r2l", "snmpgetattack": "r2l", "snmpguess": "r2l",
    "xlock": "r2l", "xsnoop": "r2l", "httptunnel": "r2l",
    # U2R
    "buffer_overflow": "u2r", "loadmodule": "u2r", "perl": "u2r", "rootkit": "u2r",
    "ps": "u2r", "sqlattack": "u2r", "xterm": "u2r",
}
