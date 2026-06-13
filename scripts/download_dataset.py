"""Download the MovieLens latest-small dataset.

Run this script once before starting the website if you want the full MovieLens
sample instead of the built-in seed dataset.
"""

from pathlib import Path
from zipfile import ZipFile
import shutil

import requests

MOVIELENS_URL = "https://files.grouplens.org/datasets/movielens/ml-latest-small.zip"
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
ZIP_PATH = DATA_DIR / "ml-latest-small.zip"
EXTRACT_DIR = DATA_DIR / "ml-latest-small"


def download_file(url: str, destination: Path) -> None:
    """Stream the zip file in chunks so memory usage stays small."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, stream=True, timeout=60) as response:
        response.raise_for_status()
        with destination.open("wb") as file:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    file.write(chunk)


def main() -> None:
    print("Downloading MovieLens latest-small dataset...")
    download_file(MOVIELENS_URL, ZIP_PATH)

    if EXTRACT_DIR.exists():
        shutil.rmtree(EXTRACT_DIR)

    print("Extracting dataset...")
    with ZipFile(ZIP_PATH, "r") as zip_file:
        zip_file.extractall(DATA_DIR)

    print("Done. Restart Flask so the recommender reloads MovieLens data.")
    print(f"Dataset path: {EXTRACT_DIR}")


if __name__ == "__main__":
    main()
