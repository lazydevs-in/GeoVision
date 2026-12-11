"""Side-by-side RGB vs label mask for the most vegetation-, built- and water-rich tiles."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from src.gee.normalize_wards import ROOT, load_config
from src.preprocess.tile import PRIMARY_LABEL_YEAR

# vegetation, built-up, water, barren (WorldCover-like colours); 255 (ignore) = black.
COLORS = np.array([[0, 140, 0], [220, 30, 30], [0, 100, 200], [180, 180, 180]], dtype=np.uint8)


def rgb(img: np.ndarray, bands: list[str]) -> np.ndarray:
    stack = np.stack([img[bands.index(b)] for b in ("B4", "B3", "B2")], axis=-1)
    lo, hi = np.percentile(stack, [2, 98])
    return np.clip((stack - lo) / (hi - lo + 1e-9), 0, 1)


def colorize(mask: np.ndarray) -> np.ndarray:
    out = np.zeros((*mask.shape, 3), dtype=np.uint8)
    known = mask < 4
    out[known] = COLORS[mask[known]]
    return out


def run(root: Path = ROOT) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch

    cfg = load_config()
    manifest = pd.read_csv(root / "data" / "interim" / "tiles" / "manifest.csv")
    manifest = manifest[manifest["year"] == PRIMARY_LABEL_YEAR].reset_index(drop=True)
    picks = [(c, manifest.loc[manifest[f"frac_{c}"].idxmax()]) for c in ("vegetation", "built-up", "water")]

    fig, axes = plt.subplots(len(picks), 2, figsize=(8, 4 * len(picks)))
    for (cls, t), (ax_img, ax_mask) in zip(picks, axes):
        img = np.load(root / t["image_path"])
        mask = np.load(root / t["mask_path"])
        ax_img.imshow(rgb(img, cfg["bands"]))
        ax_mask.imshow(colorize(mask))
        ax_img.set_title(f"{t['tile_id']} {t['year']} RGB (most {cls})", fontsize=9)
        ax_mask.set_title(f"WorldCover → 4 classes ({cls} {t[f'frac_{cls}']:.0%})", fontsize=9)
        for ax in (ax_img, ax_mask):
            ax.axis("off")
    fig.legend(
        handles=[Patch(color=COLORS[i] / 255, label=n) for i, n in enumerate(cfg["classes"])],
        loc="lower center", ncol=4,
    )
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    out = root / "reports" / "figures" / "label_qc.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=120)
    plt.close(fig)
    print(f"wrote {out}")
    return out


def main() -> int:
    run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
