"""Download the NSL-KDD dataset from the public mirror.

Usage:  python scripts/download_data.py
"""
import io
import urllib.request
import zipfile
from pathlib import Path

DST = Path(__file__).resolve().parents[1] / "data" / "raw" / "NSL-KDD"

URLS = {
    "KDDTrain+.txt": "https://raw.githubusercontent.com/defcom17/NSL_KDD/master/KDDTrain%2B.txt",
    "KDDTest+.txt": "https://raw.githubusercontent.com/defcom17/NSL_KDD/master/KDDTest%2B.txt",
}


def main():
    DST.mkdir(parents=True, exist_ok=True)
    for name, url in URLS.items():
        dest = DST / name
        if dest.exists():
            print(f"[download] {name} already exists, skipping.")
            continue
        print(f"[download] Fetching {name} ...")
        try:
            urllib.request.urlretrieve(url, dest)
            print(f"[download] Saved {dest}  ({dest.stat().st_size:,} bytes)")
        except Exception as e:
            print(f"[download] WARN: could not download {name}: {e}")
            print("           You can manually place KDDTrain+.txt / KDDTest+.txt in", DST)


if __name__ == "__main__":
    main()
