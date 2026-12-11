"""Cut S2 + remapped-label pairs into 256×256 .npy tiles with a leakage-free spatial train/val split."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio

from src.gee.normalize_wards import ROOT, load_config
from src.preprocess.align import same_grid

NODATA = 255  # also the training ignore_index
# WorldCover v200 (2021) is the reference; v100 (2020) is supplementary, train-only.
PRIMARY_LABEL_YEAR = 2021
# Picked from seeds 0–199: ≥40 primary-year val tiles and train/val class shares within 2.5 pp.
SEED = 29


def block_splits(n_brows: int, n_bcols: int, val_frac: float, seed: int) -> np.ndarray:
    """Randomly mark ~val_frac of map blocks as val. Same blocks for every year."""
    n = n_brows * n_bcols
    val = np.random.default_rng(seed).permutation(n)[: max(1, round(val_frac * n))]
    split = np.full(n, "train", dtype=object)
    split[val] = "val"
    return split.reshape(n_brows, n_bcols)


def tile_windows(h: int, w: int, size: int, stride: int, block: int, splits: np.ndarray):
    """Yield (row, col, split) for tiles whose blocks all share one split; straddlers dropped."""
    for r in range(0, h - size + 1, stride):
        for c in range(0, w - size + 1, stride):
            blocks = {
                splits[br, bc]
                for br in {r // block, (r + size - 1) // block}
                for bc in {c // block, (c + size - 1) // block}
            }
            if len(blocks) == 1:
                yield r, c, blocks.pop()


def make_tiles(
    root: Path = ROOT,
    cfg: dict | None = None,
    stride: int | None = None,
    val_frac: float = 0.2,
    seed: int = SEED,
    min_valid: float = 0.5,
) -> pd.DataFrame:
    """Primary-year labels are the reference: other years keep only pixels that agree with it
    (conflicts → NODATA, used as ignore_index) and are train-only; val is primary year only."""
    cfg = cfg if cfg is not None else load_config()
    size = cfg["tile_size"]
    stride = stride or size // 2
    block = 2 * size
    out = root / "data" / "interim" / "tiles"
    for sub in ("images", "masks"):
        (out / sub).mkdir(parents=True, exist_ok=True)
        for old in (out / sub).glob("t_*.npy"):
            old.unlink()

    labels = root / "data" / "raw" / "labels"
    primary_path = labels / f"worldcover_remapped_{PRIMARY_LABEL_YEAR}.tif"
    if not primary_path.exists():
        raise FileNotFoundError(f"{primary_path} missing — run src.classify.remap_labels")
    with rasterio.open(primary_path) as m:
        primary = m.read(1)

    rows, splits, k = [], None, 0
    for lp in sorted(labels.glob("worldcover_remapped_*.tif")):
        year = int(lp.stem.rsplit("_", 1)[1])
        with rasterio.open(root / "data" / "raw" / "s2" / f"s2_median_{year}.tif") as s, \
                rasterio.open(lp) as m:
            if not same_grid(s.profile, m.profile):
                raise ValueError(f"{lp.name} not on S2 grid — run src.preprocess.align / remap again")
            img = s.read().astype(np.float32)
            mask = m.read(1)
        if year != PRIMARY_LABEL_YEAR:
            agree = (mask == primary) & (primary != NODATA)
            print(f"{year}: {100 * agree.mean():.1f}% of pixels agree with {PRIMARY_LABEL_YEAR}; rest → ignore")
            mask = np.where(agree, mask, NODATA).astype(np.uint8)
        h, w = mask.shape
        if splits is None:
            splits = block_splits(-(-h // block), -(-w // block), val_frac, seed)

        for r, c, split in tile_windows(h, w, size, stride, block, splits):
            if split == "val" and year != PRIMARY_LABEL_YEAR:
                continue
            t_img = img[:, r:r + size, c:c + size]
            t_mask = mask[r:r + size, c:c + size].copy()
            t_mask[np.isnan(t_img).any(axis=0)] = NODATA
            valid = t_mask != NODATA
            if valid.mean() < min_valid:
                continue
            tid = f"t_{k:04d}"
            np.save(out / "images" / f"{tid}.npy", np.nan_to_num(t_img, nan=0.0))
            np.save(out / "masks" / f"{tid}.npy", t_mask)
            frac = np.bincount(t_mask[valid], minlength=4)[:4] / valid.sum()
            rows.append({
                "tile_id": tid, "year": year, "row": r, "col": c, "split": split,
                "image_path": f"data/interim/tiles/images/{tid}.npy",
                "mask_path": f"data/interim/tiles/masks/{tid}.npy",
                "valid_frac": round(float(valid.mean()), 4),
                **{f"frac_{n}": round(float(f), 4) for n, f in zip(cfg["classes"], frac)},
            })
            k += 1

    manifest = pd.DataFrame(rows)
    manifest.to_csv(out / "manifest.csv", index=False)
    summary = summarize(manifest)
    tables = root / "reports" / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    summary.to_csv(tables / "tile_summary.csv", index=False)
    print(summary.to_string(index=False))
    print(f"wrote {len(manifest)} tiles → {out}\nwrote {tables / 'tile_summary.csv'}")
    return manifest


def summarize(manifest: pd.DataFrame) -> pd.DataFrame:
    """Tiles, mean valid-pixel %, and pixel-weighted class % (over valid pixels) per split/year."""
    frac_cols = [c for c in manifest.columns if c.startswith("frac_")]
    rows = []
    for (split, year), g in manifest.groupby(["split", "year"]):
        w = g["valid_frac"]
        rows.append({
            "split": split, "year": year, "tiles": len(g),
            "valid_pct": round(100 * w.mean(), 2),
            **{c.replace("frac_", "") + "_pct": round(100 * (g[c] * w).sum() / w.sum(), 2)
               for c in frac_cols},
        })
    return pd.DataFrame(rows)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--val-frac", type=float, default=0.2)
    p.add_argument("--seed", type=int, default=SEED)
    a = p.parse_args()
    make_tiles(val_frac=a.val_frac, seed=a.seed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
