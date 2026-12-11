"""Week-1 proof: S2 median → NDVI GeoTIFF + PNG figure + rough city green fraction."""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import rasterio
from rasterio.errors import NotGeoreferencedWarning
from rasterio.features import geometry_mask

from src.gee.normalize_wards import AOI_PATH, ROOT, load_config
from src.indices.compute import green_fraction, ndvi


def ndvi_colormap() -> dict[int, tuple[int, int, int, int]]:
    """0..254 brown → pale yellow → green for NDVI −1..1; 255 = nodata (transparent)."""
    stops = np.array([[140, 80, 20], [255, 255, 190], [0, 110, 0]], dtype=float)
    cmap = {}
    for i in range(255):
        t = i / 254 * 2
        lo = int(min(t, 1))
        rgb = stops[lo] + (stops[lo + 1] - stops[lo]) * (t - lo)
        cmap[i] = (*rgb.astype(int), 255)
    cmap[255] = (0, 0, 0, 0)
    return cmap


def write_ndvi(
    year: int, cfg: dict, root: Path = ROOT, aoi_path: Path = AOI_PATH
) -> tuple[np.ndarray, dict]:
    """S2 median → AOI-masked NDVI GeoTIFF. Returns (ndvi array, raster profile)."""
    src_path = root / "data" / "raw" / "s2" / f"s2_median_{year}.tif"
    out_tif = root / "data" / "processed" / "ndvi" / f"ndvi_{year}.tif"
    if not src_path.exists():
        raise FileNotFoundError(f"{src_path} missing — download the GEE export from Drive first")

    with rasterio.open(src_path) as src:
        if src.count != len(cfg["bands"]):
            raise ValueError(f"expected {len(cfg['bands'])} bands, got {src.count}")
        red = src.read(cfg["bands"].index("B4") + 1)
        nir = src.read(cfg["bands"].index("B8") + 1)
        profile = src.profile
        aoi = json.loads(aoi_path.read_text())
        outside = geometry_mask(
            [f["geometry"] for f in aoi["features"]],
            out_shape=(src.height, src.width),
            transform=src.transform,
        )

    arr = ndvi(nir, red)
    arr[outside] = np.nan

    out_tif.parent.mkdir(parents=True, exist_ok=True)
    profile.update(count=1, dtype="float32", nodata=np.nan, compress="deflate")
    with rasterio.open(out_tif, "w", **profile) as dst:
        dst.write(arr, 1)
    print(f"wrote {out_tif}")
    return arr, profile


def run(year: int, root: Path = ROOT, aoi_path: Path = AOI_PATH) -> dict:
    cfg = load_config()
    out_png = root / "reports" / "figures" / "week1_ndvi.png"
    arr, _ = write_ndvi(year, cfg, root, aoi_path)

    img = np.full(arr.shape, 255, dtype=np.uint8)
    valid = ~np.isnan(arr)
    img[valid] = np.round((np.clip(arr[valid], -1, 1) + 1) / 2 * 254).astype(np.uint8)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", NotGeoreferencedWarning)
        with rasterio.open(
            out_png, "w", driver="PNG", width=img.shape[1], height=img.shape[0],
            count=1, dtype="uint8",
        ) as dst:
            dst.write(img, 1)
            dst.write_colormap(1, ndvi_colormap())

    stats = {
        "year": year,
        "ndvi_min": float(np.nanmin(arr)),
        "ndvi_max": float(np.nanmax(arr)),
        "ndvi_mean": float(np.nanmean(arr)),
        "valid_px": int(valid.sum()),
        "green_fraction": green_fraction(arr, cfg["ndvi_green_threshold"]),
    }
    for k, v in stats.items():
        print(f"{k}: {v}")
    print(f"wrote {out_png}")
    return stats


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--year", type=int, default=2023)
    run(p.parse_args().year)
    return 0


if __name__ == "__main__":
    sys.exit(main())
