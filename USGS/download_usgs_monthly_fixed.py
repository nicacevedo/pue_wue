"""Fetch the published USGS 2008–2020 monthly thermoelectric water-use CSV.

Requires: pip install requests
Source: https://doi.org/10.5066/P9ZE2FVM
Unlike the earlier version, this discovers actual filenames rather than guessing
an archive name. It supports a CSV attached directly or contained in a ZIP.
"""
from pathlib import Path
from io import BytesIO
import shutil
import zipfile

import requests

ITEM_ID = "63adc826d34e92aad3ca5af4"
BASE = "https://www.sciencebase.gov/catalog"
TARGET = "monthly_thermoelectric_water_use_estimates_2008-2020.csv"
OUT = Path(TARGET)

session = requests.Session()
session.headers.update({"User-Agent": "USGS-water-use-research/1.0", "Accept": "*/*"})


def fetch(url, **kwargs):
    try:
        response = session.get(url, timeout=(20, 180), **kwargs)
        response.raise_for_status()
        return response
    except requests.RequestException as exc:
        raise RuntimeError(
            f"Cannot reach USGS ScienceBase: {url}\n{exc}\n"
            "Try opening https://doi.org/10.5066/P9ZE2FVM in your browser."
        ) from exc


def item_json(item_id):
    return fetch(f"{BASE}/item/{item_id}", params={"format": "json"}).json()


def candidate_items():
    """Data release plus its descendant items (some releases nest files)."""
    items = [item_json(ITEM_ID)]
    try:
        response = fetch(
            f"{BASE}/items",
            params={"q": "", "filter": f"ancestors={ITEM_ID}",
                    "max": 1000, "format": "json"},
        ).json()
        for child in response.get("items", []):
            try:
                items.append(item_json(child["id"]))
            except (KeyError, RuntimeError, ValueError):
                continue
    except (RuntimeError, ValueError):
        pass  # Root item may still contain the required file.
    return items


def save_csv_from_response(response, filename):
    data = response.content
    if zipfile.is_zipfile(BytesIO(data)):
        with zipfile.ZipFile(BytesIO(data)) as archive:
            matches = [p for p in archive.namelist() if Path(p).name == TARGET]
            if not matches:
                return False
            with archive.open(matches[0]) as source, OUT.open("wb") as target:
                shutil.copyfileobj(source, target)
    elif filename.lower().endswith(".csv"):
        if not data.lstrip().lower().startswith((b"<!doctype", b"<html")):
            OUT.write_bytes(data)
        else:
            return False
    else:
        return False
    return True


def main():
    if OUT.exists():
        print(f"Already exists: {OUT.resolve()}")
        return

    entries = []
    for item in candidate_items():
        for f in item.get("files", []):
            name = f.get("name", "")
            if name:
                entries.append((item["id"], name, f.get("url")))

    # Try exact CSV first, then ZIP files that might contain it.
    selected = sorted(
        (e for e in entries if e[1] == TARGET or e[1].lower().endswith(".zip")),
        key=lambda e: 0 if e[1] == TARGET else 1,
    )
    if not selected:
        print("Files listed by ScienceBase:", [name for _, name, _ in entries])
        raise FileNotFoundError("Neither target CSV nor downloadable ZIP found in release.")

    for item_id, name, file_url in selected:
        print(f"Checking: {name}")
        url = file_url or f"{BASE}/file/get/{item_id}"
        params = None if file_url else {"name": name}
        try:
            response = fetch(url, params=params)
            if save_csv_from_response(response, name):
                print(f"Saved {OUT.resolve()} ({OUT.stat().st_size:,} bytes)")
                return
        except (RuntimeError, zipfile.BadZipFile) as exc:
            print(f"Skipping {name}: {exc}")

    raise FileNotFoundError(
        f"Could not locate {TARGET} in the published downloads.\n"
        "Open https://doi.org/10.5066/P9ZE2FVM and check the release attachments."
    )


if __name__ == "__main__":
    main()
