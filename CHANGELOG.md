# Changelog

Single progress log for GeoVision. Written by agents on both devices. Rules live in `AGENTS.md`.

**Format:** `- [Tag] TYPE (Phase N) what changed — key files — Human next: <command or "nothing">`
**Types:** `START` `ADDED` `CHANGED` `FIXED` `REMOVED` `DONE` `BLOCKED` `DROP` `NOTE`
**Append-only.** Newest day on top. Never edit someone else's line.
**Open claim** = a `START` for a phase with no later `DONE`, `BLOCKED` or `DROP` for it.

## [Unreleased]

### 2026-12-11
- [Debayan] DONE (Phase 3) Real tiles verified — agent-verified: 392 tiles (train 175×2020 + 175×2021 = 350, val 42×2021), masks ⊂ {0,1,2,3,255}, val years = {2021}, all label/NDVI rasters OK on S2 grid, pytest 12 passed, ruff clean; label QC figure reviewed (veg / built / water tiles match RGB); Human: QGIS QC on Maidan / dense core / Hooghly — Human next: QGIS check, then commit; Phase 4 next
- [Debayan] NOTE (Phase 3) Phase 4 MUST train with `ignore_index=255`. Barren is rare after the v200 switch (train 0.29–0.47 %, val 0.61 % of valid pixels) → expect weak barren IoU; use class weights. Some algae-green ponds are labelled water (NDVI will call them green) — Human next: nothing
- [Debayan] NOTE (Phase 3) Real tile summary (`reports/tables/tile_summary.csv`): train 2020 175 tiles valid 83.57 % veg 38.78 / built 55.17 / water 5.76 / barren 0.29; train 2021 175 valid 99.97 % 38.04 / 54.72 / 6.77 / 0.47; val 2021 42 valid 99.97 % 40.15 / 52.23 / 7.02 / 0.61. 2020 pixels agreeing with 2021: 83.5 % — Human next: nothing
- [Debayan] CHANGED (Phase 3) Plan Phase 3 acceptance now allows 255 = ignore_index in masks (user decision) — `docs/agent-build-plan.md` — Human next: tell Anuja
- [Debayan] CHANGED (Phase 3) Labels: 2021 (v200) is reference; 2020 (v100) train-only, pixels conflicting with 2021 → 255 (WorldCover 2020 barren was 46 % veg / 45 % built in 2021). Val 2021 only; split seed 42 → 29 (seed 42 gave 29 val tiles and 32 pp class-share gap; 29 gives 42 val, ≤2.5 pp); tile min valid 100 % → 50 %; size/stride unchanged; manifest `valid_frac`; `tile_summary.csv`; QC figure uses 2021 tiles — `src/preprocess/tile.py`, `src/preprocess/qc_labels.py`, `tests/test_labels_tiles.py`, `README.md` — Human next: `python -m src.preprocess.tile && python -m src.preprocess.qc_labels` (already run by agent)
- [Debayan] DONE (Phase 3) Agent steps done — agent-verified: pytest 12 passed (remap LUT vs class_map, grid snap, no train/val straddle, masks ⊂ {0..3}, no train/val overlap), ruff clean; tile-count estimate on real S2 grid ≈ 340 train / 58 val (assumes no label nodata); Human: WorldCover export + download, run remap/align/tile, ≥200/≥40 on real tiles, QGIS QC park/core/Hooghly — Human next: `python -m src.gee.export_labels`
- [Debayan] NOTE (Phase 3) WorldCover exists only for 2020 (`ESA/WorldCover/v100`) and 2021 (`ESA/WorldCover/v200`), band `Map` (verified on GEE catalog); labels paired with S2 seasons 2020 and 2021. Tiles cover the whole bbox (incl. outside KMC) with stride 128 — one year non-overlapping gives only ~63 tiles. Split by 512 px blocks, seed 42, val_frac 0.2; tiles need 100% valid mask — Human next: nothing
- [Debayan] CHANGED (Phase 3) README Phase 3 usage — `README.md` — Human next: nothing
- [Debayan] ADDED (Phase 3) Label QC figure (most veg/built/water tiles, RGB vs mask) — `src/preprocess/qc_labels.py` — Human next: `python -m src.preprocess.qc_labels` after tiling
- [Debayan] ADDED (Phase 3) Tiling + spatial split + manifest, synthetic tests — `src/preprocess/tile.py`, `tests/test_labels_tiles.py` — Human next: nothing
- [Debayan] ADDED (Phase 3) WorldCover export, remap to 0..3, grid alignment/check — `src/gee/export_labels.py`, `src/classify/__init__.py`, `src/classify/remap_labels.py`, `src/preprocess/__init__.py`, `src/preprocess/align.py` — Human next: nothing
- [Debayan] START (Phase 3) Labels + tiles — Human next: nothing while agent builds
- [Debayan] CHANGED (Phase 2) Add `matplotlib` (report figures; was only installed via geemap) — `requirements.txt` — Human next: `pip install -r requirements.txt` (no-op locally, already installed)
- [Debayan] DONE (Phase 2) Agent steps done and run on real data — agent-verified: 7 years (2018–2024) in `ward_year.csv` (141 wards × 7 = 987 rows, `green_pct`), trend chart saved, areas from ward polygons in EPSG:32645 (total 18,657.4 ha), pytest 8 passed, ruff clean; Human: spot-check 2–3 years for cloud holes (valid_pct ≥ 98.7% for every ward-year) — Human next: optional QGIS true-colour look at 2020 + 2021, then commit
- [Debayan] NOTE (Phase 2) City green % @ NDVI ≥ 0.35: 2018 32.59, 2019 36.49, 2020 30.54, 2021 38.68, 2022 32.52, 2023 33.38, 2024 29.21. 2024 < 2018 at all thresholds 0.25–0.45 (−1.7 to −3.5 pp), but year-to-year swings exceed the 7-year change → no year-by-year trend claim from NDVI alone — `reports/tables/ndvi_threshold_note.md` — Human next: nothing
- [Debayan] NOTE (Phase 2) Trend chart uses matplotlib, installed via geemap but not listed in `requirements.txt` — Human next: decide whether to add `matplotlib` to `requirements.txt`
- [Debayan] NOTE (Phase 2) S2 export pixels are ~9.2 × 9.9 m (scale 10 in EPSG:4326), so green % = pixel share per ward and hectares = share × ward area in EPSG:32645 — Human next: nothing
- [Debayan] CHANGED (Phase 2) README Phase 2 usage — `README.md` — Human next: nothing
- [Debayan] ADDED (Phase 2) City trend table, chart, threshold note — `reports/tables/city_green_trend.csv`, `reports/figures/city_green_trend.png`, `reports/tables/ndvi_threshold_note.md` — Human next: nothing
- [Debayan] ADDED (Phase 2) Batch NDVI + ward/city green % + threshold sweep + trend chart, synthetic test — `src/indices/ward_green.py`, `tests/test_green_fraction.py` — Human next: `python -m src.indices.ward_green`
- [Debayan] CHANGED (Phase 2) Extract `write_ndvi()` from week-1 script for reuse — `src/indices/week1_ndvi.py` — Human next: nothing
- [Debayan] START (Phase 2) Multi-year indices + ward green % — Human next: nothing
- [Debayan] NOTE (Phase 1) Human ran 2023 export + `week1_ndvi`: S2 6 bands (B2,B3,B4,B8,B11,B12) float32 EPSG:4326, 2450×2005 px; NDVI min −0.337, max 0.843, mean 0.294; valid_px 2,026,126; green_fraction 0.334 @ 0.35; figure `reports/figures/week1_ndvi.png` reviewed — acceptance met except optional true-colour QGIS check — Human next: commit figure + changelog, then start Phase 2 exports
- [Debayan] DONE (Phase 1) Agent steps done — agent-verified: NDVI formula unit tests + synthetic week1 script test (7 passed incl. Phase 0 test, in a temp venv), ruff clean; Human: S2 export opens with 6 bands covering AOI, NDVI min/max sane on real data, figure saved — Human next: `python -m src.gee.export_s2_one_year --year 2023`, download TIFF to `data/raw/s2/`, then `python -m src.indices.week1_ndvi --year 2023`
- [Debayan] NOTE (Phase 1) Local `.venv` is broken: only part of `requirements.txt` installed (no rasterio) and imports fail with `OSError: [Errno 11] Resource deadlock avoided` (likely iCloud Desktop sync, unconfirmed) — Human next: move repo off iCloud Desktop or disable Desktop sync, then rebuild `.venv`
- [Debayan] NOTE (Phase 1) Export uses config bbox as region (not AOI polygon); NDVI masks outside wards via `aoi.geojson`. Cloud mask uses S2 `SCL` 3/8/9/10 + `CLOUDY_PIXEL_PERCENTAGE` < `cloud_pct_max`; figure written with rasterio PNG (no matplotlib dep) — Human next: nothing
- [Debayan] CHANGED (Phase 1) README Phase 1 usage — `README.md` — Human next: nothing
- [Debayan] ADDED (Phase 1) Colab week-1 notebook — `notebooks/01_week1_ndvi.ipynb` — Human next: open in Colab if not running locally
- [Debayan] ADDED (Phase 1) Week-1 NDVI GeoTIFF + PNG + green fraction script and synthetic test — `src/indices/week1_ndvi.py`, `tests/test_week1_ndvi.py` — Human next: nothing
- [Debayan] ADDED (Phase 1) Spectral indices (NDVI/EVI/NDBI/NDWI/NDMI, green fraction) + tests — `src/indices/__init__.py`, `src/indices/compute.py`, `tests/test_ndvi.py` — Human next: nothing
- [Debayan] ADDED (Phase 1) S2 seasonal median export, one year + all years — `src/gee/export_s2_one_year.py`, `src/gee/export_s2_yearly.py` — Human next: nothing
- [Debayan] START (Phase 1) First mosaic + NDVI — Human next: nothing while agent builds

### 2026-11-14
- [Anuja] DONE (Phase 0) Repo skeleton + ward normalize — agent-verified: 141 wards+ward_id, aoi.geojson, config city/crs, pytest+ruff; Human: GEE OK already, optional QGIS 141 check — key files below — Human next: review then commit/push `feature/phase-0-skeleton` when ready
- [Anuja] ADDED (Phase 0) Folder tree, configs, normalize script, study area, SOURCE, test — `.gitignore`, `configs/city_aoi.yaml`, `configs/class_map.yaml`, `src/gee/normalize_wards.py`, `docs/study_area.md`, `data/raw/boundaries/SOURCE.md`, `tests/test_normalize_wards.py`, `README.md` — Human next: `python -m src.gee.normalize_wards` if re-download wards
- [Anuja] NOTE (Phase 0) Local branch `feature/phase-0-skeleton` (no commit by agent) — gee_project=`geovision-514712` — Human next: nothing
- [Anuja] START (Phase 0) Accounts, city lock, repo skeleton — Human next: nothing while agent builds
- [Debayan] ADDED (Phase 0) Locked-stack `requirements.txt` (unpinned; pin in Phase 11) — `requirements.txt` — Human next: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt` when ready to install
- [Debayan] ADDED (setup) Agent rules and skills — `AGENTS.md`, `.cursor/skills/ponytail/SKILL.md`, `.cursor/skills/geovision-phase/SKILL.md`, `CHANGELOG.md`, `.gitattributes` — Human next: copy `docs/agent-build-plan.md` into the repo, set the friend's name in `AGENTS.md`, commit
