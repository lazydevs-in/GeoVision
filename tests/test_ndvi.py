"""Synthetic checks for index formulas and green fraction."""

from __future__ import annotations

import numpy as np

from src.indices.compute import all_indices, green_fraction, ndvi


def test_ndvi_known_values() -> None:
    nir = np.array([0.5, 0.3, 0.1])
    red = np.array([0.1, 0.3, 0.5])
    np.testing.assert_allclose(ndvi(nir, red), [4 / 6, 0.0, -4 / 6], rtol=1e-6)


def test_ndvi_zero_denominator_is_nan() -> None:
    out = ndvi(np.array([0.0, 0.2]), np.array([0.0, 0.2]))
    assert np.isnan(out[0]) and out[1] == 0
    assert out.dtype == np.float32


def test_ndvi_range() -> None:
    rng = np.random.default_rng(0)
    out = ndvi(rng.random(1000), rng.random(1000))
    assert np.nanmin(out) >= -1 and np.nanmax(out) <= 1


def test_all_indices_uses_band_order() -> None:
    # B2,B3,B4,B8,B11,B12 — only B8 high → strong vegetation
    stack = np.array([0.05, 0.05, 0.05, 0.45, 0.05, 0.05], dtype=np.float32).reshape(6, 1, 1)
    out = all_indices(stack)
    assert out["ndvi"][0, 0] > 0.7
    assert out["ndbi"][0, 0] < 0


def test_green_fraction_ignores_nan() -> None:
    arr = np.array([0.5, 0.1, np.nan, 0.35])
    assert green_fraction(arr, 0.35) == 2 / 3
    assert np.isnan(green_fraction(np.array([np.nan]), 0.35))
