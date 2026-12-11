"""WorldCover codes → classes 0..3 (configs/class_map.yaml), snapped onto the same-year S2 grid."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import rasterio
import yaml

from src.gee.normalize_wards import ROOT
from src.preprocess.align import reproject_to, same_grid

CLASS_MAP_PATH = ROOT / "configs" / "class_map.yaml"


def lookup_table(class_map: dict) -> np.ndarray:
    """256-entry LUT; codes not listed in the class map → nodata."""
    lut = np.full(256, class_map["nodata"], dtype=np.uint8)
    for code, cls in class_map["remap"].items():
        lut[int(code)] = cls
    return lut


def remap_year(year: int, root: Path = ROOT, class_map_path: Path = CLASS_MAP_PATH) -> Path:
    class_map = yaml.safe_load(class_map_path.read_text())
    nodata = class_map["nodata"]
    labels = root / "data" / "raw" / "labels"
    raw_path = labels / f"worldcover_raw_{year}.tif"
    ref_path = root / "data" / "raw" / "s2" / f"s2_median_{year}.tif"
    out_path = labels / f"worldcover_remapped_{year}.tif"

    with rasterio.open(raw_path) as src:
        arr = lookup_table(class_map)[src.read(1)]
        src_profile = src.profile
    with rasterio.open(ref_path) as ref:
        ref_profile = ref.profile

    if not same_grid(src_profile, ref_profile):
        print(f"{year}: label grid differs from S2 — nearest-neighbour resample onto S2 grid")
        arr = reproject_to(arr, src_profile, ref_profile, nodata)

    profile = {**ref_profile, "count": 1, "dtype": "uint8", "nodata": nodata, "compress": "deflate"}
    with rasterio.open(out_path, "w", **profile) as dst:
        dst.write(arr, 1)

    counts = np.bincount(arr.ravel(), minlength=256)
    share = {class_map["classes"][c]: round(100 * counts[c] / arr.size, 2) for c in range(4)}
    print(f"{year}: {share} nodata {round(100 * counts[nodata] / arr.size, 2)}% → {out_path}")
    return out_path


def main() -> int:
    raws = sorted((ROOT / "data" / "raw" / "labels").glob("worldcover_raw_*.tif"))
    if not raws:
        print("no data/raw/labels/worldcover_raw_{year}.tif — run src.gee.export_labels and download")
        return 1
    for raw in raws:
        remap_year(int(raw.stem.rsplit("_", 1)[1]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
