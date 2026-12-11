# NDVI threshold sensitivity (Phase 2)

Source: `reports/tables/city_green_trend.csv` (written by `python -m src.indices.ward_green`).
Green = pixel NDVI ≥ threshold, inside the 141 KMC wards; config threshold `ndvi_green_threshold: 0.35`.

| Threshold | 2018 green % | 2024 green % | Change (pp) |
|---|---|---|---|
| 0.25 | 50.59 | 48.87 | −1.72 |
| 0.30 | 40.94 | 38.06 | −2.88 |
| **0.35** | **32.59** | **29.21** | **−3.38** |
| 0.40 | 25.42 | 21.93 | −3.49 |
| 0.45 | 19.14 | 15.85 | −3.29 |

- 2024 is below 2018 at every threshold tested; the size of the drop depends on the threshold (1.7–3.5 pp).
- Year-to-year swings are larger than the 7-year change (e.g. 2020 → 2021 at 0.35: 30.54 → 38.68 %), and all thresholds move together, so they come from the yearly composites (season greenness, atmosphere, scene mix), not from the threshold choice.
- Do not claim a year-by-year trend from NDVI threshold alone; use it as the baseline that the U-Net LULC maps (Phase 4–5) are compared against.
- Absolute green % depends heavily on the threshold (≈ 19–51 % in 2018), so always report it with the threshold.
