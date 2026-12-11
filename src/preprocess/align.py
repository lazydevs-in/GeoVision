"""Grid alignment: every yearly raster must share the S2 grid (CRS, transform, shape)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import rasterio
from rasterio.warp import Resampling, reproject

from src.gee.normalize_wards import ROOT


def same_grid(a: dict, b: dict) -> bool:
    return (
        a["crs"] == b["crs"]
        and (a["width"], a["height"]) == (b["width"], b["height"])
        and a["transform"].almost_equals(b["transform"])
    )


def reproject_to(arr: np.ndarray, src: dict, ref: dict, nodata: int = 255) -> np.ndarray:
    """Nearest-neighbour resample a single-band class raster onto the ref grid."""
    out = np.full((ref["height"], ref["width"]), nodata, dtype=arr.dtype)
    reproject(
        arr, out,
        src_transform=src["transform"], src_crs=src["crs"], src_nodata=nodata,
        dst_transform=ref["transform"], dst_crs=ref["crs"], dst_nodata=nodata,
        resampling=Resampling.nearest,
    )
    return out


def check(root: Path = ROOT) -> list[Path]:
    """Return rasters (labels, NDVI) whose grid differs from their year's S2 median."""
    bad = []
    for path in sorted([
        *(root / "data" / "raw" / "labels").glob("worldcover_remapped_*.tif"),
        *(root / "data" / "processed" / "ndvi").glob("ndvi_*.tif"),
    ]):
        year = path.stem.rsplit("_", 1)[1]
        ref_path = root / "data" / "raw" / "s2" / f"s2_median_{year}.tif"
        with rasterio.open(path) as a, rasterio.open(ref_path) as b:
            ok = same_grid(a.profile, b.profile)
        print(f"{'OK ' if ok else 'BAD'} {path.relative_to(root)} vs {ref_path.name}")
        if not ok:
            bad.append(path)
    return bad


def main() -> int:
    return 1 if check() else 0


if __name__ == "__main__":
    sys.exit(main())
