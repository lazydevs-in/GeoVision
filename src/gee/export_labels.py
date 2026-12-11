"""Export raw ESA WorldCover (2020 v100, 2021 v200) on the S2 export grid to Google Drive."""

from __future__ import annotations

import sys

import ee

from src.gee.normalize_wards import load_config

# WorldCover only exists for these years (GEE catalog, band "Map").
WORLDCOVER = {2020: "ESA/WorldCover/v100", 2021: "ESA/WorldCover/v200"}


def export_labels(year: int, cfg: dict) -> ee.batch.Task:
    name = f"worldcover_raw_{year}"
    region = ee.Geometry.Rectangle(cfg["bbox"])
    img = ee.ImageCollection(WORLDCOVER[year]).first().select("Map").toUint8().clip(region)
    task = ee.batch.Export.image.toDrive(
        image=img,
        description=name,
        folder=cfg["drive_folder"],
        fileNamePrefix=name,
        region=region,
        scale=cfg["scale_m"],
        crs=cfg["crs_export"],
        maxPixels=1e10,
    )
    task.start()
    print(f"started {name} → Drive/{cfg['drive_folder']}/{name}.tif")
    return task


def main() -> int:
    cfg = load_config()
    ee.Initialize(project=cfg["gee_project"])
    for year in WORLDCOVER:
        export_labels(year, cfg)
    print("monitor: https://code.earthengine.google.com/tasks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
