import json
import os
import re
import zipfile
from pathlib import Path
import pandas as pd
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
INT_DIR = BASE_DIR / "data" / "intermediate"

FAOSTAT_URL = "https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_Africa.zip"
RAW_ZIP = RAW_DIR / "faostat_Production_Crops_Livestock_E_Africa.zip"


def acquire_faostat(force_download: bool = False) -> pd.DataFrame:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    INT_DIR.mkdir(parents=True, exist_ok=True)

    if not RAW_ZIP.exists() or force_download:
        print(f"Downloading FAOSTAT Africa bulk archive from {FAOSTAT_URL}...")
        resp = requests.get(FAOSTAT_URL, timeout=120, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()
        RAW_ZIP.write_bytes(resp.content)
        print(f"Saved raw archive: {RAW_ZIP} ({RAW_ZIP.stat().st_size:,} bytes)")
    else:
        print(f"Using existing raw archive: {RAW_ZIP} ({RAW_ZIP.stat().st_size:,} bytes)")

    with zipfile.ZipFile(RAW_ZIP, "r") as zf:
        with zf.open("Production_Crops_Livestock_E_Flags.csv") as f:
            flags_df = pd.read_csv(f)
            flags_df.to_csv(INT_DIR / "faostat_flags_legend.csv", index=False)

        with zf.open("Production_Crops_Livestock_E_Africa.csv") as f:
            df = pd.read_csv(f, low_memory=False)

    sl_all = df[df["Area"] == "Sierra Leone"].copy()
    rice_wide = sl_all[sl_all["Item"] == "Rice"].copy()
    rice_wide.to_csv(INT_DIR / "faostat_sierra_leone_rice_wide.csv", index=False)

    year_cols = sorted([c for c in rice_wide.columns if re.match(r"^Y\d{4}$", c)])
    years = [int(c[1:]) for c in year_cols]

    records = []
    by_el = {row["Element"]: row for _, row in rice_wide.iterrows()}
    for yr in years:
        yc = f"Y{yr}"
        fc = f"Y{yr}F"
        prod = pd.to_numeric(by_el["Production"][yc], errors="coerce")
        area = pd.to_numeric(by_el["Area harvested"][yc], errors="coerce")
        yld_kg = pd.to_numeric(by_el["Yield"][yc], errors="coerce")
        records.append({
            "year": yr,
            "area": "Sierra Leone",
            "item": "Rice",
            "rice_production_tonnes": prod,
            "rice_production_flag": by_el["Production"][fc],
            "rice_harvested_area_ha": area,
            "rice_harvested_area_flag": by_el["Area harvested"][fc],
            "rice_yield_kg_per_ha": yld_kg,
            "rice_yield_tonnes_per_ha": yld_kg / 1000.0 if pd.notna(yld_kg) else pd.NA,
            "rice_yield_flag": by_el["Yield"][fc],
        })

    long_df = pd.DataFrame(records)
    long_df.to_csv(INT_DIR / "faostat_sierra_leone_rice_long.csv", index=False)

    metadata = {
        "source_name": "FAOSTAT Production: Crops and livestock products (QCL)",
        "source_url": "https://www.fao.org/faostat/en/#data/QCL",
        "bulk_download_url": FAOSTAT_URL,
        "license": "CC BY 4.0",
        "raw_file": str(RAW_ZIP.relative_to(BASE_DIR)),
        "raw_africa_rows": int(len(df)),
        "raw_africa_cols": int(df.shape[1]),
        "sierra_leone_total_rows": int(len(sl_all)),
        "sierra_leone_rice_wide_rows": int(len(rice_wide)),
        "year_min": int(min(years)),
        "year_max": int(max(years)),
        "total_years": int(len(years)),
        "missing_rice_values": int(long_df[["rice_production_tonnes", "rice_harvested_area_ha", "rice_yield_kg_per_ha"]].isna().sum().sum()),
        "elements_and_units": {row["Element"]: row["Unit"] for _, row in rice_wide.iterrows()},
    }
    (RAW_DIR / "faostat_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Extracted FAOSTAT Sierra Leone Rice: {len(long_df)} years ({min(years)}-{max(years)}), missing={metadata['missing_rice_values']}")
    return long_df


if __name__ == "__main__":
    acquire_faostat()
