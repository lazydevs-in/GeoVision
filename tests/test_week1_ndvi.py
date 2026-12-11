"""Synthetic 6-band raster → week1 NDVI outputs (no real S2 data)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

rasterio = pytest.importorskip("rasterio")
from rasterio.transform import from_origin

from src.indices.week1_ndvi import run


def test_week1_ndvi_synthetic(tmp_path: Path) -> None:
    s2_dir = tmp_path / "data" / "raw" / "s2"
    s2_dir.mkdir(parents=True)
    stack = np.full((6, 10, 10), 0.05, dtype=np.float32)
    stack[3, :, :5] = 0.45  # B8 high on left half → green
    transform = from_origin(88.30, 22.60, 0.001, 0.001)
    with rasterio.open(
        s2_dir / "s2_median_2099.tif", "w", driver="GTiff", width=10, height=10,
        count=6, dtype="float32", crs="EPSG:4326", transform=transform,
    ) as dst:
        dst.write(stack)

    # AOI covers top 5 rows only.
    aoi = {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {},
           "geometry": {"type": "Polygon", "coordinates": [[[88.30, 22.60], [88.31, 22.60],
                        [88.31, 22.595], [88.30, 22.595], [88.30, 22.60]]]}}]}
    aoi_path = tmp_path / "aoi.geojson"
    aoi_path.write_text(json.dumps(aoi))

    stats = run(2099, root=tmp_path, aoi_path=aoi_path)

    assert stats["valid_px"] == 50
    assert stats["green_fraction"] == pytest.approx(0.5)
    assert -1 <= stats["ndvi_min"] <= stats["ndvi_max"] <= 1
    assert (tmp_path / "data" / "processed" / "ndvi" / "ndvi_2099.tif").exists()
    assert (tmp_path / "reports" / "figures" / "week1_ndvi.png").exists()
