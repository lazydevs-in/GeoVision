"""Export one post-monsoon Sentinel-2 median (B2,B3,B4,B8,B11,B12) to Google Drive."""

from __future__ import annotations

import argparse
import sys
from datetime import date, timedelta

import ee

from src.gee.normalize_wards import load_config

COLLECTION = "COPERNICUS/S2_SR_HARMONIZED"
# SCL classes masked out: 3 cloud shadow, 8 cloud medium, 9 cloud high, 10 cirrus.
SCL_MASK = [3, 8, 9, 10]


def season_dates(year: int, cfg: dict) -> tuple[str, str]:
    """Oct 1 of `year` → Feb 28 of `year + 1`; end is exclusive for filterDate."""
    sm, sd = map(int, cfg["season_start"].split("-"))
    em, ed = map(int, cfg["season_end"].split("-"))
    start = date(year, sm, sd)
    end = date(year + 1, em, ed) + timedelta(days=1)
    return start.isoformat(), end.isoformat()


def s2_median(year: int, cfg: dict) -> ee.Image:
    region = ee.Geometry.Rectangle(cfg["bbox"])
    start, end = season_dates(year, cfg)

    def mask_clouds(img: ee.Image) -> ee.Image:
        scl = img.select("SCL")
        clear = ee.Image(1)
        for c in SCL_MASK:
            clear = clear.And(scl.neq(c))
        return img.updateMask(clear)

    col = (
        ee.ImageCollection(COLLECTION)
        .filterBounds(region)
        .filterDate(start, end)
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", cfg["cloud_pct_max"]))
    )
    n = col.size().getInfo()
    if n == 0:
        raise RuntimeError(f"no S2 scenes for {year} ({start}..{end}); loosen cloud_pct_max")
    print(f"{year}: {n} scenes {start}..{end}")
    # SR digital numbers → reflectance (scale 1e-4).
    return col.map(mask_clouds).select(cfg["bands"]).median().divide(10000).toFloat().clip(region)


def export_year(year: int, cfg: dict) -> ee.batch.Task:
    name = f"s2_median_{year}"
    task = ee.batch.Export.image.toDrive(
        image=s2_median(year, cfg),
        description=name,
        folder=cfg["drive_folder"],
        fileNamePrefix=name,
        region=ee.Geometry.Rectangle(cfg["bbox"]),
        scale=cfg["scale_m"],
        crs=cfg["crs_export"],
        maxPixels=1e10,
    )
    task.start()
    print(f"started {name} → Drive/{cfg['drive_folder']}/{name}.tif")
    return task


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--year", type=int, default=2023)
    args = p.parse_args()
    cfg = load_config()
    ee.Initialize(project=cfg["gee_project"])
    export_year(args.year, cfg)
    print("monitor: https://code.earthengine.google.com/tasks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
