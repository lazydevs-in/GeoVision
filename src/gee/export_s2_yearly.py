"""Start Sentinel-2 median exports for every year in configs/city_aoi.yaml."""

from __future__ import annotations

import sys

import ee

from src.gee.export_s2_one_year import export_year
from src.gee.normalize_wards import load_config


def main() -> int:
    cfg = load_config()
    ee.Initialize(project=cfg["gee_project"])
    for year in cfg["years"]:
        export_year(year, cfg)
    print("monitor: https://code.earthengine.google.com/tasks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
