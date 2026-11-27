import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import geometry_mask
from rasterio.io import MemoryFile
from rasterio.windows import from_bounds
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
CHIRPS_RAW_DIR = RAW_DIR / "chirps"
INT_DIR = BASE_DIR / "data" / "intermediate"

GEOBOUNDARIES_API = "https://www.geoboundaries.org/api/current/gbOpen/SLE/ADM0/"
BOUNDARY_FILE = RAW_DIR / "sierra_leone_boundary.geojson"
CHIRPS_ANNUAL_BASE = "https://data.chc.ucsb.edu/products/CHIRPS/v3.0/annual/africa/tifs/"
CHIRPS_MONTHLY_BASE = "https://data.chc.ucsb.edu/products/CHIRPS/v3.0/monthly/africa/tifs/"
WET_MONTHS = {5, 6, 7, 8, 9, 10, 11}


def _make_session() -> requests.Session:
    s = requests.Session()
    retry = Retry(total=4, backoff_factor=1.0, status_forcelist=[429, 500, 502, 503, 504])
    s.mount("https://", HTTPAdapter(max_retries=retry, pool_connections=16, pool_maxsize=16))
    return s


def download_boundary(force: bool = False) -> gpd.GeoDataFrame:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if not BOUNDARY_FILE.exists() or force:
        meta = requests.get(GEOBOUNDARIES_API, timeout=30).json()
        gj_url = meta["gjDownloadURL"]
        print(f"Downloading Sierra Leone boundary from {gj_url}...")
        gj_resp = requests.get(gj_url, timeout=60)
        gj_resp.raise_for_status()
        BOUNDARY_FILE.write_bytes(gj_resp.content)
        (RAW_DIR / "sierra_leone_boundary_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    gdf = gpd.read_file(BOUNDARY_FILE)
    if gdf.crs is None:
        gdf = gdf.set_crs("EPSG:4326")
    elif gdf.crs.to_string() != "EPSG:4326":
        gdf = gdf.to_crs("EPSG:4326")
    return gdf


def _extract_from_bytes(tif_bytes: bytes, bounds: tuple, geoms: list, nodata_default: float = -9999.0) -> dict:
    with MemoryFile(tif_bytes) as memfile:
        with memfile.open() as src:
            win = from_bounds(*bounds, transform=src.transform).round_offsets().round_lengths()
            data = src.read(1, window=win)
            win_transform = src.window_transform(win)
            outside_mask = geometry_mask(geoms, transform=win_transform, invert=False, out_shape=data.shape)
            nodata = src.nodata if src.nodata is not None else nodata_default
            valid = (~outside_mask) & np.isfinite(data) & (data != nodata) & (data >= 0)
            vals = data[valid]
            return {
                "mean_mm": float(np.mean(vals)),
                "median_mm": float(np.median(vals)),
                "min_mm": float(np.min(vals)),
                "max_mm": float(np.max(vals)),
                "std_mm": float(np.std(vals, ddof=1)),
                "valid_pixels": int(vals.size),
                "crs": str(src.crs),
                "res_deg": [float(src.res[0]), float(src.res[1])],
            }


def _fetch_and_extract(session: requests.Session, url: str, bounds: tuple, geoms: list, save_path: Path | None = None) -> dict:
    if save_path is not None and save_path.exists():
        tif_bytes = save_path.read_bytes()
    else:
        resp = session.get(url, timeout=90)
        resp.raise_for_status()
        tif_bytes = resp.content
        if save_path is not None:
            save_path.write_bytes(tif_bytes)
    return _extract_from_bytes(tif_bytes, bounds, geoms)


def acquire_chirps(start_year: int = 1981, end_year: int = 2024) -> tuple[pd.DataFrame, pd.DataFrame]:
    CHIRPS_RAW_DIR.mkdir(parents=True, exist_ok=True)
    INT_DIR.mkdir(parents=True, exist_ok=True)

    gdf = download_boundary()
    bounds = tuple(gdf.total_bounds)
    geoms = list(gdf.geometry)
    session = _make_session()

    # 1. Download and extract all annual rasters (1981-2024)
    print(f"Downloading & extracting CHIRPS v3.0 annual rasters ({start_year}-{end_year})...")
    annual_records = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {}
        for yr in range(start_year, end_year + 1):
            fname = f"chirps-v3.0.{yr}.tif"
            url = f"{CHIRPS_ANNUAL_BASE}{fname}"
            save_path = CHIRPS_RAW_DIR / fname
            futs[ex.submit(_fetch_and_extract, session, url, bounds, geoms, save_path)] = yr
        for fut in as_completed(futs):
            yr = futs[fut]
            stats = fut.result()
            stats["year"] = yr
            annual_records.append(stats)

    annual_df = pd.DataFrame(annual_records).sort_values("year").reset_index(drop=True)

    # 2. Fetch and extract all monthly rasters (1981-01 to 2024-12 = 528 months) in memory
    print(f"Extracting CHIRPS v3.0 monthly masked statistics ({start_year}-01 to {end_year}-12)...")
    monthly_tasks = [(yr, mo) for yr in range(start_year, end_year + 1) for mo in range(1, 13)]
    monthly_records = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {
            ex.submit(_fetch_and_extract, session, f"{CHIRPS_MONTHLY_BASE}chirps-v3.0.{yr}.{mo:02d}.tif", bounds, geoms, None): (yr, mo)
            for yr, mo in monthly_tasks
        }
        for fut in as_completed(futs):
            yr, mo = futs[fut]
            stats = fut.result()
            stats["year"] = yr
            stats["month"] = mo
            monthly_records.append(stats)

    monthly_df = pd.DataFrame(monthly_records).sort_values(["year", "month"]).reset_index(drop=True)
    monthly_df.to_csv(INT_DIR / "chirps_sierra_leone_monthly_1981_2024.csv", index=False)

    wet_df = monthly_df[monthly_df["month"].isin(WET_MONTHS)].groupby("year")["mean_mm"].sum().rename("chirps_wet_season_mm")
    mon_sum_df = monthly_df.groupby("year")["mean_mm"].sum().rename("chirps_monthly_sum_mm")

    annual_merged = annual_df.merge(wet_df, on="year").merge(mon_sum_df, on="year")
    annual_merged.to_csv(INT_DIR / "chirps_sierra_leone_annual_1981_2024.csv", index=False)

    meta = {
        "source_name": "CHIRPS v3.0 (Climate Hazards Center, UCSB)",
        "source_url": "https://www.chc.ucsb.edu/data/chirps",
        "archive_url": "https://data.chc.ucsb.edu/products/CHIRPS/v3.0/",
        "license": "Public Domain",
        "boundary_source": "geoBoundaries SLE ADM0",
        "crs": str(annual_df["crs"].iloc[0]),
        "spatial_resolution_deg": annual_df["res_deg"].iloc[0],
        "sierra_leone_valid_pixels": int(annual_df["valid_pixels"].iloc[0]),
        "annual_years_extracted": int(len(annual_df)),
        "monthly_records_extracted": int(len(monthly_df)),
    }
    (RAW_DIR / "chirps_metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"CHIRPS extraction complete: {len(annual_merged)} years, {len(monthly_df)} monthly records, {meta['sierra_leone_valid_pixels']} pixels/slice.")
    return annual_merged, monthly_df


if __name__ == "__main__":
    acquire_chirps()
