"""Synthetic wards + rasters → ward_year green % and UTM areas (no real S2 data)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

rasterio = pytest.importorskip("rasterio")
gpd = pytest.importorskip("geopandas")
from rasterio.transform import from_origin
from shapely.geometry import box

from src.indices.ward_green import run

PX = 0.001  # degrees


def _write_s2(path: Path, green_cols: int) -> None:
    stack = np.full((6, 10, 10), 0.05, dtype=np.float32)
    stack[3, :, :green_cols] = 0.45  # high B8 → NDVI 0.8
    with rasterio.open(
        path, "w", driver="GTiff", width=10, height=10, count=6, dtype="float32",
        crs="EPSG:4326", transform=from_origin(88.30, 22.51, PX, PX),
    ) as dst:
        dst.write(stack)


def test_ward_green_synthetic(tmp_path: Path) -> None:
    s2 = tmp_path / "data" / "raw" / "s2"
    s2.mkdir(parents=True)
    _write_s2(s2 / "s2_median_2020.tif", green_cols=5)   # ward A all green, B none
    _write_s2(s2 / "s2_median_2021.tif", green_cols=10)  # both green
    # 2022 missing on purpose → must be skipped, not filled

    wards = gpd.GeoDataFrame(
        {"ward_id": ["A", "B"]},
        geometry=[box(88.300, 22.500, 88.305, 22.510), box(88.305, 22.500, 88.310, 22.510)],
        crs="EPSG:4326",
    )
    wards_path = tmp_path / "wards.geojson"
    wards.to_file(wards_path, driver="GeoJSON")
    aoi_path = tmp_path / "aoi.geojson"
    aoi_path.write_text(json.dumps({"type": "FeatureCollection", "features": [{
        "type": "Feature", "properties": {},
        "geometry": box(88.30, 22.50, 88.31, 22.51).__geo_interface__}]}))

    cfg = {
        "years": [2020, 2021, 2022], "bands": ["B2", "B3", "B4", "B8", "B11", "B12"],
        "ndvi_green_threshold": 0.35, "crs_area": "EPSG:32645",
    }
    df = run(root=tmp_path, wards_path=wards_path, aoi_path=aoi_path, cfg=cfg)

    assert sorted(df["year"].unique()) == [2020, 2021]
    g = df.set_index(["year", "ward_id"])["green_pct"]
    assert g[(2020, "A")] == pytest.approx(100)
    assert g[(2020, "B")] == pytest.approx(0)
    assert g[(2021, "B")] == pytest.approx(100)
    # 0.005° × 0.01° near 22.5°N ≈ 514 m × 1107 m ≈ 57 ha — must be metres, not degrees
    assert df["area_ha"].iloc[0] == pytest.approx(57, rel=0.05)
    assert (df["valid_pct"] == 100).all()
    assert (tmp_path / "reports" / "figures" / "city_green_trend.png").exists()
    city = (tmp_path / "reports" / "tables" / "city_green_trend.csv").read_text()
    assert "green_pct_0.35" in city
