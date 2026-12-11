"""Synthetic checks: WorldCover remap, grid snap, tiling + leakage-free split (no real data)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
import yaml

rasterio = pytest.importorskip("rasterio")
from rasterio.transform import from_origin

from src.classify.remap_labels import CLASS_MAP_PATH, lookup_table, remap_year
from src.preprocess.tile import block_splits, make_tiles, tile_windows

PX = 0.0001


def _write(path: Path, arr: np.ndarray, dtype: str, x0: float = 88.30, nodata=None) -> None:
    arr = arr if arr.ndim == 3 else arr[None]
    path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(
        path, "w", driver="GTiff", width=arr.shape[2], height=arr.shape[1], count=arr.shape[0],
        dtype=dtype, crs="EPSG:4326", transform=from_origin(x0, 22.60, PX, PX), nodata=nodata,
    ) as dst:
        dst.write(arr)


def test_lookup_table_matches_class_map() -> None:
    lut = lookup_table(yaml.safe_load(CLASS_MAP_PATH.read_text()))
    assert [lut[c] for c in (10, 40, 50, 60, 70, 80, 90, 95)] == [0, 0, 1, 3, 2, 2, 0, 0]
    assert lut[0] == 255 and lut[255] == 255


def test_remap_snaps_to_s2_grid(tmp_path: Path) -> None:
    _write(tmp_path / "data/raw/s2/s2_median_2020.tif", np.ones((6, 20, 20), np.float32), "float32")
    raw = np.full((20, 20), 50, np.uint8)
    raw[:, :10] = 10
    # half-pixel shift → must be resampled onto the S2 grid
    _write(tmp_path / "data/raw/labels/worldcover_raw_2020.tif", raw, "uint8", x0=88.30 + PX / 2)

    out = remap_year(2020, root=tmp_path)
    with rasterio.open(out) as m, rasterio.open(tmp_path / "data/raw/s2/s2_median_2020.tif") as s:
        assert m.shape == s.shape and m.transform.almost_equals(s.transform)
        vals = set(np.unique(m.read(1)))
    assert vals <= {0, 1, 255} and {0, 1} <= vals


def test_tile_windows_never_straddle_splits() -> None:
    splits = block_splits(4, 4, 0.5, seed=0)
    for r, c, split in tile_windows(128, 128, 16, 8, 32, splits):
        assert splits[r // 32, c // 32] == split == splits[(r + 15) // 32, (c + 15) // 32]


def test_make_tiles_ignore_index_val_primary_and_no_leakage(tmp_path: Path) -> None:
    rng = np.random.default_rng(0)
    mask21 = rng.integers(0, 4, (128, 128)).astype(np.uint8)
    mask20 = mask21.copy()
    mask20[:, :8] = (mask21[:, :8] + 1) % 4  # 2020 disagrees with 2021 in the first 8 columns
    for year, mask in ((2020, mask20), (2021, mask21)):
        img = rng.random((6, 128, 128)).astype(np.float32)
        img[:, 0, :] = np.nan  # edge row like the real export
        _write(tmp_path / f"data/raw/s2/s2_median_{year}.tif", img, "float32")
        _write(tmp_path / f"data/raw/labels/worldcover_remapped_{year}.tif", mask, "uint8", nodata=255)

    cfg = {"tile_size": 16, "classes": ["vegetation", "built-up", "water", "barren"]}
    man = make_tiles(root=tmp_path, cfg=cfg, val_frac=0.5, seed=1)

    assert set(man["split"]) == {"train", "val"}
    assert set(man.loc[man.split == "val", "year"]) == {2021}
    assert set(man.loc[man.split == "train", "year"]) == {2020, 2021}
    for _, t in man.iterrows():
        m = np.load(tmp_path / t["mask_path"])
        assert set(np.unique(m)) <= {0, 1, 2, 3, 255}
        if t["row"] == 0:
            assert (m[0] == 255).all()  # NaN image row → ignore
        if t["year"] == 2020 and t["col"] == 0:
            assert (m[:, :8] == 255).all()  # conflict with 2021 → ignore
        assert (m != 255).mean() == pytest.approx(t["valid_frac"], abs=1e-4)
    assert np.load(tmp_path / man["image_path"].iloc[0]).shape == (6, 16, 16)
    assert (tmp_path / "reports/tables/tile_summary.csv").exists()

    tr, va = man[man.split == "train"], man[man.split == "val"]
    for _, a in tr.iterrows():
        overlap = (abs(va["row"] - a["row"]) < 16) & (abs(va["col"] - a["col"]) < 16)
        assert not overlap.any()
