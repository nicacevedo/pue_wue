"""Find the USGS plant-month water-use result inside the official release ZIP.

Usage:
    pip install requests
    python get_usgs_monthly.py

If galanter_and_others_2023.zip is already in this directory, no download is needed.
If absent, attempts to download it from the official USGS ScienceBase release.

Crucially, does not assume that a generated filename is present in the archive.
Searches CSV contents for plant, month, heat-water result columns, including
CSV files stored inside nested ZIPs. On failure, writes an archive inventory.
"""

from pathlib import Path
import csv
import io
import os
import shutil
import tempfile
import zipfile

import requests

ITEM_ID = "63adc826d34e92aad3ca5af4"
BASE = "https://www.sciencebase.gov/catalog"
ZIP_NAME = "galanter_and_others_2023.zip"
TARGET = "monthly_thermoelectric_water_use_estimates_2008-2020.csv"
HERE = Path.cwd()
ZIP_FILE = HERE / ZIP_NAME
OUTPUT = HERE / TARGET
INVENTORY = HERE / "usgs_archive_inventory.txt"
REQUIRED = {"plant.code", "month", "year", "cu_mgd", "wd_mgd"}


def download_archive():
    if ZIP_FILE.is_file() and zipfile.is_zipfile(ZIP_FILE):
        print(f"Using existing archive: {ZIP_FILE}")
        return

    url = f"{BASE}/file/get/{ITEM_ID}"
    print("Downloading official USGS archive:", ZIP_NAME)
    with requests.get(
        url, params={"name": ZIP_NAME}, stream=True,
        timeout=(30, 180),
        headers={"User-Agent": "USGS-water-research/1.0"},
    ) as response:
        response.raise_for_status()
        with ZIP_FILE.open("wb") as destination:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    destination.write(chunk)

    if not zipfile.is_zipfile(ZIP_FILE):
        ZIP_FILE.unlink(missing_ok=True)
        raise RuntimeError("ScienceBase did not return a ZIP archive.")


def header_of_stream(stream, name):
    """Read only the CSV header, without loading the entire CSV."""
    try:
        if name.lower().endswith(".gz"):
            import gzip
            with gzip.GzipFile(fileobj=stream) as uncompressed:
                line = uncompressed.readline(16384)
        else:
            line = stream.readline(16384)
        line = line.decode("utf-8-sig", errors="replace").strip()
        sep = ";" if line.count(";") > line.count(",") else ","
        return [x.strip() for x in next(csv.reader([line], delimiter=sep))]
    except Exception:
        return []


def is_correct_table(header):
    return REQUIRED.issubset({x.lower() for x in header})


def investigate_zip(archive, prefix="", depth=0, log=None):
    """Return (archive, member) when a matching CSV is found."""
    for member in archive.infolist():
        if member.is_dir():
            continue
        path = prefix + member.filename
        lower = member.filename.lower()
        log.append(f"FILE: {path}")

        if lower.endswith((".csv", ".csv.gz")):
            with archive.open(member) as f:
                header = header_of_stream(f, lower)
            key = {x.lower() for x in header}
            if is_correct_table(header):
                log.append(f"MATCH: {path} | {header}")
                return archive, member
            if ("cu_mgd" in key or "wd_mgd" in key or
                any(x in lower for x in ("monthly", "water_use", "result"))):
                log.append(f"POSSIBLE: {path} | {header[:24]}")

        elif lower.endswith(".zip") and depth < 3:
            log.append(f"NESTED ARCHIVE: {path}")
            # Spool large nested archives to disk instead of RAM.
            nested = tempfile.SpooledTemporaryFile(max_size=32 * 1024**2)
            with archive.open(member) as f:
                shutil.copyfileobj(f, nested)
            nested.seek(0)
            if zipfile.is_zipfile(nested):
                inner = zipfile.ZipFile(nested)
                match = investigate_zip(inner, path + " :: ", depth + 1, log)
                if match:
                    return match  # Keep nested file handle alive for extraction.
                inner.close()
            nested.close()

    return None


def main():
    if OUTPUT.is_file():
        print(f"Already exists: {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")
        return

    download_archive()
    log = []
    with zipfile.ZipFile(ZIP_FILE) as outer:
        log.append(f"Archive: {ZIP_FILE.name} ({len(outer.infolist())} members)")
        match = investigate_zip(outer, log=log)
        INVENTORY.write_text("\n".join(log) + "\n", encoding="utf-8")

        if match:
            zf, member = match
            with zf.open(member) as src:
                if member.filename.lower().endswith(".gz"):
                    import gzip
                    with gzip.GzipFile(fileobj=src) as uncompressed, OUTPUT.open("wb") as dest:
                        shutil.copyfileobj(uncompressed, dest)
                else:
                    with OUTPUT.open("wb") as dest:
                        shutil.copyfileobj(src, dest)
            print(f"Saved: {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")
            return

    print("\nThe downloaded archive does NOT contain a CSV with these columns:")
    print("  Plant.Code, YEAR, Month, cu_mgd, wd_mgd")
    print(f"Archive inspection saved to {INVENTORY}")
    print("Archive contents (first entries):")
    for line in log[1:26]:
        print(" ", line[:240])
    print("\nThe expected CSV is written by the USGS R model pipeline, but it may not\n"
          "be included in the released ZIP. If so, downloading cannot recreate it;\n"
          "the original R pipeline or a separate published results file is needed.")
    raise SystemExit(1)


if __name__ == "__main__":
    main()
