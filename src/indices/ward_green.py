"""Phase 2: NDVI for every year → ward + city green % (NDVI threshold) → trend chart."""

from __future__ import annotations

import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from rasterio.features import rasterize

from src.gee.normalize_wards import AOI_PATH, ROOT, WARDS_PATH, load_config
from src.indices.week1_ndvi import write_ndvi

# Sensitivity sweep around the configured threshold.
SWEEP = (-0.10, -0.05, 0.0, 0.05, 0.10)


def ward_index(wards: gpd.GeoDataFrame, profile: dict) -> np.ndarray:
    """Raster of ward row number + 1 (0 = outside every ward)."""
    shapes = ((geom, i + 1) for i, geom in enumerate(wards.geometry))
    return rasterize(
        shapes,
        out_shape=(profile["height"], profile["width"]),
        transform=profile["transform"],
        fill=0,
        dtype="int32",
    )


def run(
    root: Path = ROOT,
    wards_path: Path = WARDS_PATH,
    aoi_path: Path = AOI_PATH,
    cfg: dict | None = None,
) -> pd.DataFrame:
    cfg = cfg if cfg is not None else load_config()
    thr = cfg["ndvi_green_threshold"]
    sweep = [round(thr + d, 2) for d in SWEEP]

    wards = gpd.read_file(wards_path)
    # shortcut: green % = share of equal-size pixels in the EPSG:4326 grid (pixel area varies
    # <0.1% across KMC); hectares come from ward polygons in the UTM area CRS.
    area_ha = wards.to_crs(cfg["crs_area"]).area.to_numpy() / 1e4
    n = len(wards)

    rows, city, idx = [], [], None
    for year in cfg["years"]:
        if not (root / "data" / "raw" / "s2" / f"s2_median_{year}.tif").exists():
            print(f"{year}: s2_median missing — skipped (gap, not filled)")
            continue
        arr, profile = write_ndvi(year, cfg, root, aoi_path)
        if idx is None or idx.shape != arr.shape:
            idx = ward_index(wards.to_crs(profile["crs"]), profile)

        valid = ~np.isnan(arr) & (idx > 0)
        ids = idx[valid]
        vals = arr[valid]
        total_px = np.bincount(idx.ravel(), minlength=n + 1)[1:]
        valid_px = np.bincount(ids, minlength=n + 1)[1:]
        ndvi_sum = np.bincount(ids, weights=vals, minlength=n + 1)[1:]
        green_px = np.bincount(ids, weights=(vals >= thr).astype(float), minlength=n + 1)[1:]

        with np.errstate(divide="ignore", invalid="ignore"):
            green_pct = 100 * green_px / valid_px
            ward_df = pd.DataFrame({
                "ward_id": wards["ward_id"].to_numpy(),
                "year": year,
                "ndvi_mean": ndvi_sum / valid_px,
                "green_pct": green_pct,
                "green_ha": green_pct / 100 * area_ha,
                "area_ha": area_ha,
                "valid_pct": 100 * valid_px / total_px,
            })
        rows.append(ward_df)

        c = {"year": year, "valid_pct": 100 * valid_px.sum() / total_px.sum()}
        for t in sweep:
            c[f"green_pct_{t:.2f}"] = 100 * float((vals >= t).mean())
        c["green_ha"] = float(np.nansum(ward_df["green_ha"]))
        city.append(c)
        print(f"{year}: city green {c[f'green_pct_{thr:.2f}']:.2f}% @ NDVI>={thr}")

    if not rows:
        raise FileNotFoundError("no s2_median_{year}.tif found in data/raw/s2/")

    ward_year = pd.concat(rows, ignore_index=True)
    city_df = pd.DataFrame(city)

    stats_path = root / "data" / "processed" / "stats" / "ward_year.csv"
    stats_path.parent.mkdir(parents=True, exist_ok=True)
    ward_year.to_csv(stats_path, index=False)
    tables = root / "reports" / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    city_df.to_csv(tables / "city_green_trend.csv", index=False)
    plot_trend(city_df, thr, sweep, root / "reports" / "figures" / "city_green_trend.png")
    print(f"wrote {stats_path}\nwrote {tables / 'city_green_trend.csv'}")
    return ward_year


def plot_trend(city_df: pd.DataFrame, thr: float, sweep: list[float], out: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 4.5))
    for t in sweep:
        main = t == thr
        ax.plot(
            city_df["year"], city_df[f"green_pct_{t:.2f}"],
            marker="o" if main else None,
            lw=2.5 if main else 1,
            alpha=1 if main else 0.4,
            color="tab:green" if main else "grey",
            label=f"NDVI ≥ {t:.2f}" + (" (config)" if main else ""),
        )
    ax.set(
        title="Kolkata (KMC) green cover, post-monsoon Sentinel-2",
        xlabel="Season start year (Oct–Feb)",
        ylabel="Green pixels (% of KMC)",
        xticks=city_df["year"],
    )
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="upper left", bbox_to_anchor=(1.01, 1))
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"wrote {out}")


def main() -> int:
    run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
