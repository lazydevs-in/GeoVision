# Changelog

Single progress log for GeoVision. Written by agents on both devices. Rules live in `AGENTS.md`.

**Format:** `- [Tag] TYPE (Phase N) what changed — key files — Human next: <command or "nothing">`
**Types:** `START` `ADDED` `CHANGED` `FIXED` `REMOVED` `DONE` `BLOCKED` `DROP` `NOTE`
**Append-only.** Newest day on top. Never edit someone else's line.
**Open claim** = a `START` for a phase with no later `DONE`, `BLOCKED` or `DROP` for it.

## [Unreleased]

### 2026-12-11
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
