"""Data ingestion and preprocessing pipeline (FR-01..FR-04).

Loads NSL-KDD CSVs, encodes categorical features, normalizes,
applies PCA dimensionality reduction, performs a stratified split,
and persists the processed arrays as .npy files.

If NSL-KDD files are not present, generates a synthetic IDS-like
dataset so that the pipeline (and downstream quantum models)
remain runnable end-to-end without external downloads.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, MinMaxScaler

from . import config as C

NSL_COLUMNS = [
    "duration", "protocol_type", "service", "flag", "src_bytes", "dst_bytes",
    "land", "wrong_fragment", "urgent", "hot", "num_failed_logins", "logged_in",
    "num_compromised", "root_shell", "su_attempted", "num_root", "num_file_creations",
    "num_shells", "num_access_files", "num_outbound_cmds", "is_host_login",
    "is_guest_login", "count", "srv_count", "serror_rate", "srv_serror_rate",
    "rerror_rate", "srv_rerror_rate", "same_srv_rate", "diff_srv_rate",
    "srv_diff_host_rate", "dst_host_count", "dst_host_srv_count",
    "dst_host_same_srv_rate", "dst_host_diff_srv_rate", "dst_host_same_src_port_rate",
    "dst_host_srv_diff_host_rate", "dst_host_serror_rate", "dst_host_srv_serror_rate",
    "dst_host_rerror_rate", "dst_host_srv_rerror_rate", "label", "difficulty",
]

CATEGORICAL_COLS = ["protocol_type", "service", "flag"]


class DataLoader:
    """Loads NSL-KDD CSV files (or synthetic fallback)."""

    def __init__(self, data_dir: Path = C.NSL_KDD_DIR):
        self.data_dir = Path(data_dir)

    def _find(self, *names: str) -> Path | None:
        for n in names:
            for p in self.data_dir.rglob(n):
                if p.is_file():
                    return p
        return None

    def load(self) -> tuple[pd.DataFrame, pd.DataFrame]:
        train_path = self._find("KDDTrain+.txt", "KDDTrain+.csv")
        test_path = self._find("KDDTest+.txt", "KDDTest+.csv")
        if train_path and test_path:
            print(f"[DataLoader] Loading NSL-KDD from {self.data_dir}")
            train = pd.read_csv(train_path, names=NSL_COLUMNS, header=None)
            test = pd.read_csv(test_path, names=NSL_COLUMNS, header=None)
            return train, test
        print("[DataLoader] NSL-KDD files not found. Generating synthetic dataset.")
        return _synthetic_nsl(8000), _synthetic_nsl(2000)


def _synthetic_nsl(n: int) -> pd.DataFrame:
    """Generate a tiny NSL-KDD-shaped synthetic dataset for smoke testing."""
    rng = np.random.default_rng(C.RANDOM_SEED)
    rows = []
    classes = list(C.LABEL_MAP.keys())
    weights = [0.55, 0.30, 0.10, 0.04, 0.01]
    proto = ["tcp", "udp", "icmp"]
    svc = ["http", "smtp", "ftp", "ssh", "dns", "private", "other"]
    flag = ["SF", "S0", "REJ", "RSTO", "RSTR", "S1", "OTH"]
    attack_to_label = {
        "normal": "normal", "dos": "neptune", "probe": "ipsweep",
        "r2l": "guess_passwd", "u2r": "buffer_overflow",
    }
    for _ in range(n):
        cat = rng.choice(classes, p=weights)
        bias = {"normal": 0, "dos": 1, "probe": 2, "r2l": 3, "u2r": 4}[cat]
        row = [
            float(rng.exponential(2 + bias)),                # duration
            rng.choice(proto), rng.choice(svc), rng.choice(flag),
            float(rng.integers(0, 5000) + bias * 200),       # src_bytes
            float(rng.integers(0, 5000)),                    # dst_bytes
        ]
        # remaining numeric fields
        row += [float(rng.random() * (1 + 0.2 * bias)) for _ in range(35)]
        row += [attack_to_label[cat], 20]
        rows.append(row)
    return pd.DataFrame(rows, columns=NSL_COLUMNS)


class Preprocessor:
    """Encode → normalize → PCA → stratified split."""

    def __init__(self, n_components: int = C.N_FEATURES_PCA, seed: int = C.RANDOM_SEED):
        self.n_components = n_components
        self.seed = seed
        self.encoders: dict[str, LabelEncoder] = {}
        self.scaler = MinMaxScaler()
        self.pca = PCA(n_components=n_components, random_state=seed)

    def _encode_categorical(self, df: pd.DataFrame, fit: bool) -> pd.DataFrame:
        df = df.copy()
        for col in CATEGORICAL_COLS:
            if fit:
                enc = LabelEncoder()
                df[col] = enc.fit_transform(df[col].astype(str))
                self.encoders[col] = enc
            else:
                enc = self.encoders[col]
                known = set(enc.classes_)
                df[col] = df[col].astype(str).map(
                    lambda v: v if v in known else enc.classes_[0]
                )
                df[col] = enc.transform(df[col])
        return df

    def _map_labels(self, df: pd.DataFrame) -> np.ndarray:
        return df["label"].astype(str).map(
            lambda a: C.LABEL_MAP[C.NSL_ATTACK_CATEGORY.get(a, "normal")]
        ).to_numpy()

    def fit_transform(self, train_df: pd.DataFrame, test_df: pd.DataFrame):
        train_df = train_df.dropna()
        test_df = test_df.dropna()
        y_train = self._map_labels(train_df)
        y_test = self._map_labels(test_df)

        train_enc = self._encode_categorical(train_df, fit=True)
        test_enc = self._encode_categorical(test_df, fit=False)

        feature_cols = [c for c in NSL_COLUMNS if c not in ("label", "difficulty")]
        X_train = train_enc[feature_cols].astype(float).to_numpy()
        X_test = test_enc[feature_cols].astype(float).to_numpy()

        X_train = self.scaler.fit_transform(X_train)
        X_test = self.scaler.transform(X_test)

        X_train = self.pca.fit_transform(X_train)
        X_test = self.pca.transform(X_test)

        # Re-normalize PCA outputs to [0, pi] for angle encoding compatibility.
        post = MinMaxScaler(feature_range=(0.0, np.pi))
        X_train = post.fit_transform(X_train)
        X_test = post.transform(X_test)
        self.post_scaler = post

        # Carve a validation set out of the training portion.
        X_tr, X_val, y_tr, y_val = train_test_split(
            X_train, y_train,
            test_size=C.VAL_RATIO / (C.TRAIN_RATIO + C.VAL_RATIO),
            stratify=y_train, random_state=self.seed,
        )
        return X_tr, X_val, X_test, y_tr, y_val, y_test


def save_processed(arrays: dict[str, np.ndarray], out_dir: Path = C.DATA_PROCESSED) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, arr in arrays.items():
        np.save(out_dir / f"{name}.npy", arr)
    print(f"[Preprocessor] Saved processed arrays to {out_dir}")


def load_processed(in_dir: Path = C.DATA_PROCESSED):
    names = ["X_train", "X_val", "X_test", "y_train", "y_val", "y_test"]
    return tuple(np.load(in_dir / f"{n}.npy") for n in names)


def run_pipeline() -> None:
    loader = DataLoader()
    train_df, test_df = loader.load()
    pre = Preprocessor()
    X_tr, X_val, X_te, y_tr, y_val, y_te = pre.fit_transform(train_df, test_df)
    save_processed({
        "X_train": X_tr, "X_val": X_val, "X_test": X_te,
        "y_train": y_tr, "y_val": y_val, "y_test": y_te,
    })
    print(f"[Pipeline] shapes  X_train={X_tr.shape}  X_test={X_te.shape}")
    print(f"[Pipeline] classes train={np.unique(y_tr, return_counts=True)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", default="nsl-kdd")
    parser.parse_args()
    run_pipeline()
