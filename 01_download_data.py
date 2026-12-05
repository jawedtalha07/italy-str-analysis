"""Download Inside Airbnb data for Sicily and Bologna into data/raw/<city>/.

Data: Inside Airbnb (https://insideairbnb.com), licensed CC BY 4.0.
Usage:  python 01_download_data.py            # skip files already downloaded
        python 01_download_data.py --force    # re-download everything
To use a newer snapshot, change the dates in SNAPSHOTS.
"""
import argparse
from pathlib import Path

import requests

BASE_URL = "https://data.insideairbnb.com/italy"

# city -> (region/city path on Inside Airbnb, snapshot date)
SNAPSHOTS = {
    "sicily": ("sicilia/sicily", "2026-09-25"),
    "bologna": ("emilia-romagna/bologna", "2026-09-19"),
}

FILES = [
    "data/listings.csv.gz",
    "data/calendar.csv.gz",
    "data/reviews.csv.gz",
    "visualisations/neighbourhoods.geojson",
]

RAW_DIR = Path(__file__).resolve().parent / "data" / "raw"


def download(url: str, dest: Path, force: bool) -> None:
    if dest.exists() and not force:
        print(f"  skip  {dest.relative_to(RAW_DIR.parent)} (already there)")
        return
    tmp = dest.with_suffix(dest.suffix + ".part")
    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(chunk_size=1 << 20):
                f.write(chunk)
    tmp.rename(dest)  # only keep complete files
    print(f"  ok    {dest.relative_to(RAW_DIR.parent)} ({dest.stat().st_size / 1e6:.1f} MB)")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="re-download existing files")
    args = parser.parse_args()

    for city, (path, date) in SNAPSHOTS.items():
        print(f"{city} (snapshot {date})")
        city_dir = RAW_DIR / city
        city_dir.mkdir(parents=True, exist_ok=True)
        for file in FILES:
            url = f"{BASE_URL}/{path}/{date}/{file}"
            download(url, city_dir / Path(file).name, args.force)


if __name__ == "__main__":
    main()
