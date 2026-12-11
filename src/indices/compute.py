"""Spectral indices on S2 reflectance arrays (bands B2,B3,B4,B8,B11,B12 per plan §4.2)."""

from __future__ import annotations

import numpy as np

BAND_ORDER = ["B2", "B3", "B4", "B8", "B11", "B12"]


def _nd(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """(a - b) / (a + b) as float32; NaN where the denominator is 0 or input is NaN."""
    a = np.asarray(a, dtype=np.float32)
    b = np.asarray(b, dtype=np.float32)
    den = a + b
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(den == 0, np.nan, (a - b) / den).astype(np.float32)


def ndvi(nir: np.ndarray, red: np.ndarray) -> np.ndarray:
    return _nd(nir, red)


def ndbi(swir1: np.ndarray, nir: np.ndarray) -> np.ndarray:
    return _nd(swir1, nir)


def ndwi(green: np.ndarray, nir: np.ndarray) -> np.ndarray:
    return _nd(green, nir)


def ndmi(nir: np.ndarray, swir1: np.ndarray) -> np.ndarray:
    return _nd(nir, swir1)


def evi(nir: np.ndarray, red: np.ndarray, blue: np.ndarray) -> np.ndarray:
    """Expects reflectance in 0..1 (export divides SR by 10000)."""
    nir, red, blue = (np.asarray(x, dtype=np.float32) for x in (nir, red, blue))
    den = nir + 6 * red - 7.5 * blue + 1
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(den == 0, np.nan, 2.5 * (nir - red) / den).astype(np.float32)


def all_indices(stack: np.ndarray) -> dict[str, np.ndarray]:
    """stack: (6, H, W) in BAND_ORDER."""
    b = dict(zip(BAND_ORDER, stack))
    return {
        "ndvi": ndvi(b["B8"], b["B4"]),
        "evi": evi(b["B8"], b["B4"], b["B2"]),
        "ndbi": ndbi(b["B11"], b["B8"]),
        "ndwi": ndwi(b["B3"], b["B8"]),
        "ndmi": ndmi(b["B8"], b["B11"]),
    }


def green_fraction(ndvi_arr: np.ndarray, threshold: float) -> float:
    """Share of valid (non-NaN) pixels with NDVI >= threshold."""
    valid = ~np.isnan(ndvi_arr)
    if not valid.any():
        return float("nan")
    return float((ndvi_arr[valid] >= threshold).mean())
