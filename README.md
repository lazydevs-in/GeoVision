# GeoVision

Satellite-based green cover monitoring and forecasting for **Kolkata (KMC, 141 wards)**, years **2018–2024**.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

GEE project ID is in `configs/city_aoi.yaml` (`gee_project`).

## Phase 0 — normalize wards

```powershell
python -m src.gee.normalize_wards
```

Writes `ward_id` on `data/raw/boundaries/wards.geojson` and dissolves `aoi.geojson`.

## Phase 1 — first mosaic + NDVI

```powershell
earthengine authenticate
python -m src.gee.export_s2_one_year --year 2023   # or src.gee.export_s2_yearly for 2018–2024
# wait for https://code.earthengine.google.com/tasks, download Drive/green_cover_fyp/s2_median_2023.tif → data/raw/s2/
python -m src.indices.week1_ndvi --year 2023
```

Writes `data/processed/ndvi/ndvi_2023.tif` and `reports/figures/week1_ndvi.png`. Colab path: `notebooks/01_week1_ndvi.ipynb`.

## Phase 2 — multi-year ward green %

```powershell
python -m src.gee.export_s2_yearly   # then download all s2_median_{year}.tif → data/raw/s2/
python -m src.indices.ward_green
```

Writes `data/processed/ndvi/ndvi_{year}.tif`, `data/processed/stats/ward_year.csv`, `reports/tables/city_green_trend.csv` and `reports/figures/city_green_trend.png`. Missing years are skipped, never filled.

## Phase 3 — labels + tiles

```powershell
python -m src.gee.export_labels      # WorldCover 2020 (v100) + 2021 (v200); download worldcover_raw_{year}.tif → data/raw/labels/
python -m src.classify.remap_labels  # → data/raw/labels/worldcover_remapped_{year}.tif on the S2 grid
python -m src.preprocess.align       # every label/NDVI raster must print OK
python -m src.preprocess.tile        # → data/interim/tiles/{images,masks}/t_XXXX.npy + manifest.csv
python -m src.preprocess.qc_labels   # → reports/figures/label_qc.png
```

Tiles are 256×256 with stride 128. Train/val is split by 512 px map blocks (same blocks every year, seed 29); tiles crossing a train/val block border are dropped so no pixel is in both splits. WorldCover 2021 (v200) is the reference label: 2020 (v100) tiles are train-only and their pixels that disagree with 2021 are set to 255. Val is 2021 only. Masks hold {0,1,2,3,255}; train with `ignore_index=255`. Counts and class shares: `reports/tables/tile_summary.csv`.

## Docs

- Build plan: `docs/agent-build-plan.md`
- Agent rules: `AGENTS.md`
