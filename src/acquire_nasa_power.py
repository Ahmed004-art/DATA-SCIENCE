import io
import json
from pathlib import Path
import numpy as np
import pandas as pd
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw" / "nasa_power"
INT_DIR = BASE_DIR / "data" / "intermediate"

PARAMETERS = ["T2M", "T2M_MAX", "T2M_MIN", "PRECTOTCORR", "RH2M", "ALLSKY_SFC_SW_DWN"]
MONTH_COLS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
WET_SEASON_MONTHS = ["MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV"]

# Representative coordinates across Sierra Leone's agricultural & rice-growing regions
LOCATIONS = {
    "central_bo": {"lat": 8.46, "lon": -11.78, "label": "Central (Bo/Moyamba)"},
    "northwest_kambia": {"lat": 9.12, "lon": -12.92, "label": "North-West (Kambia)"},
    "north_makeni": {"lat": 8.88, "lon": -12.05, "label": "North (Makeni/Bombali)"},
    "east_kenema": {"lat": 7.88, "lon": -11.19, "label": "East (Kenema)"},
    "south_pujehun": {"lat": 7.35, "lon": -11.72, "label": "South (Pujehun/Bonthe)"},
}


def parse_nasa_power_csv(raw_text: str, region_key: str) -> tuple[list[str], pd.DataFrame]:
    lines = raw_text.splitlines()
    end_idx = next(i for i, line in enumerate(lines) if "-END HEADER-" in line)
    header_lines = lines[: end_idx + 1]
    df = pd.read_csv(io.StringIO("\n".join(lines[end_idx + 1 :])))
    df["REGION"] = region_key
    # Replace NASA POWER missing sentinel (-999) with NaN
    for col in MONTH_COLS + ["ANN"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df.loc[df[col] <= -990, col] = np.nan
    return header_lines, df


def acquire_nasa_power(force_download: bool = False) -> pd.DataFrame:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    INT_DIR.mkdir(parents=True, exist_ok=True)

    all_dfs = []
    meta_records = {}

    for key, loc in LOCATIONS.items():
        raw_file = RAW_DIR / f"nasa_power_monthly_{key}_1981_2025.csv"
        url = (
            "https://power.larc.nasa.gov/api/temporal/monthly/point"
            f"?parameters={','.join(PARAMETERS)}&community=AG"
            f"&longitude={loc['lon']}&latitude={loc['lat']}"
            "&start=1981&end=2025&format=CSV"
        )
        if not raw_file.exists() or force_download:
            print(f"Downloading NASA POWER for {key} ({loc['lat']}, {loc['lon']})...")
            resp = requests.get(url, timeout=60, headers={"User-Agent": "Mozilla/5.0"})
            resp.raise_for_status()
            raw_file.write_text(resp.text, encoding="utf-8")
        else:
            print(f"Using cached NASA POWER file: {raw_file.name}")

        raw_text = raw_file.read_text(encoding="utf-8")
        hdr, df = parse_nasa_power_csv(raw_text, key)
        all_dfs.append(df)
        meta_records[key] = {
            "url": url,
            "lat": loc["lat"],
            "lon": loc["lon"],
            "label": loc["label"],
            "raw_rows": int(len(df)),
            "header": hdr,
        }

    combined = pd.concat(all_dfs, ignore_index=True)

    # Tidy monthly long format (preserving all monthly observations)
    long_df = combined.melt(
        id_vars=["REGION", "PARAMETER", "YEAR"],
        value_vars=MONTH_COLS,
        var_name="MONTH",
        value_name="VALUE",
    )
    month_map = {m: i + 1 for i, m in enumerate(MONTH_COLS)}
    long_df["MONTH_NUM"] = long_df["MONTH"].map(month_map)
    long_df = long_df.sort_values(["REGION", "PARAMETER", "YEAR", "MONTH_NUM"]).reset_index(drop=True)
    long_df.to_csv(INT_DIR / "nasa_power_monthly_long.csv", index=False)

    # Annual & wet-season (May-Nov) indicators aggregated across the 5 representative points
    combined["WET_MEAN"] = combined[WET_SEASON_MONTHS].mean(axis=1)
    # Note: PRECTOTCORR is in mm/day; convert monthly mean mm/day -> approximate annual mm using days/month
    days_in_month = {"JAN": 31, "FEB": 28.25, "MAR": 31, "APR": 30, "MAY": 31, "JUN": 30,
                     "JUL": 31, "AUG": 31, "SEP": 30, "OCT": 31, "NOV": 30, "DEC": 31}
    precip_mask = combined["PARAMETER"] == "PRECTOTCORR"
    ann_precip_mm = sum(combined.loc[precip_mask, m] * d for m, d in days_in_month.items())
    wet_precip_mm = sum(combined.loc[precip_mask, m] * days_in_month[m] for m in WET_SEASON_MONTHS)
    combined.loc[precip_mask, "ANN_TOTAL_MM"] = ann_precip_mm
    combined.loc[precip_mask, "WET_TOTAL_MM"] = wet_precip_mm

    nat_annual = (
        combined.groupby(["YEAR", "PARAMETER"], as_index=False)
        .agg(
            ANN_MEAN=("ANN", "mean"),
            WET_MEAN=("WET_MEAN", "mean"),
            ANN_TOTAL_MM=("ANN_TOTAL_MM", "mean"),
            WET_TOTAL_MM=("WET_TOTAL_MM", "mean"),
        )
    )

    ann_pivot = nat_annual.pivot(index="YEAR", columns="PARAMETER", values="ANN_MEAN")
    wet_pivot = nat_annual.pivot(index="YEAR", columns="PARAMETER", values="WET_MEAN")

    annual_out = pd.DataFrame({"year": ann_pivot.index})
    annual_out["nasa_mean_temp_c"] = ann_pivot["T2M"].values
    annual_out["nasa_max_temp_c"] = ann_pivot["T2M_MAX"].values
    annual_out["nasa_min_temp_c"] = ann_pivot["T2M_MIN"].values
    annual_out["nasa_rel_humidity_pct"] = ann_pivot["RH2M"].values
    annual_out["nasa_solar_rad_mj_m2_day"] = ann_pivot["ALLSKY_SFC_SW_DWN"].values
    annual_out["nasa_precip_mm_day"] = ann_pivot["PRECTOTCORR"].values
    annual_out["nasa_wet_mean_temp_c"] = wet_pivot["T2M"].values
    annual_out["nasa_wet_max_temp_c"] = wet_pivot["T2M_MAX"].values
    annual_out["nasa_wet_rel_humidity_pct"] = wet_pivot["RH2M"].values

    # Add annual & wet-season total mm from PRECTOTCORR
    p_totals = nat_annual[nat_annual["PARAMETER"] == "PRECTOTCORR"].set_index("YEAR")
    annual_out["nasa_precip_annual_mm"] = annual_out["year"].map(p_totals["ANN_TOTAL_MM"])
    annual_out["nasa_precip_wet_mm"] = annual_out["year"].map(p_totals["WET_TOTAL_MM"])

    annual_out = annual_out[annual_out["year"].between(1981, 2024)].reset_index(drop=True)
    annual_out.to_csv(INT_DIR / "nasa_power_annual_1981_2024.csv", index=False)

    (RAW_DIR / "nasa_power_metadata.json").write_text(json.dumps(meta_records, indent=2), encoding="utf-8")
    print(f"Saved NASA POWER monthly long ({len(long_df)} rows) and annual ({len(annual_out)} years, 1981-2024).")
    return annual_out


if __name__ == "__main__":
    acquire_nasa_power()
