"""
Phase 3: Feature Engineering — Spectral Indices & Annual Phenology Metrics.

Exact Formulas (computed on scaled surface reflectance [0, 1] from
COPERNICUS/S2_SR_HARMONIZED — NO extra 1000 DN subtraction!):
  NDVI  = (B8  - B4)  / (B8  + B4)
  NDWI  = (B3  - B8)  / (B3  + B8)     # McFeeters (1996) open water
  MNDWI = (B3  - B11) / (B3  + B11)    # Xu (2006) modified water
  NDBI  = (B11 - B8)  / (B11 + B8)     # Zha et al. (2003) built-up
  BSI   = ((B11 + B4) - (B8 + B2)) / ((B11 + B4) + (B8 + B2))  # Bare soil

Zero-denominator protection: uses ee.Image.expression() with denominator mask;
raw indices are NOT silently clipped before outlier diagnostics are recorded.
"""
from __future__ import annotations

import ee

INDEX_BANDS = ["NDVI", "NDWI", "MNDWI", "NDBI", "BSI"]


def _safe_norm_diff(img: ee.Image, b1: str, b2: str, name: str) -> ee.Image:
    num = img.select(b1).subtract(img.select(b2))
    den = img.select(b1).add(img.select(b2))
    return num.divide(den).updateMask(den.abs().gt(1e-6)).rename(name)


def add_spectral_indices(img: ee.Image) -> ee.Image:
    """Append NDVI, NDWI, MNDWI, NDBI, BSI bands to a reflectance-scaled S2 image."""
    ndvi = _safe_norm_diff(img, "B8", "B4", "NDVI")
    ndwi = _safe_norm_diff(img, "B3", "B8", "NDWI")
    mndwi = _safe_norm_diff(img, "B3", "B11", "MNDWI")
    ndbi = _safe_norm_diff(img, "B11", "B8", "NDBI")

    bsi_num = img.select("B11").add(img.select("B4")).subtract(img.select("B8").add(img.select("B2")))
    bsi_den = img.select("B11").add(img.select("B4")).add(img.select("B8").add(img.select("B2")))
    bsi = bsi_num.divide(bsi_den).updateMask(bsi_den.abs().gt(1e-6)).rename("BSI")

    return img.addBands([ndvi, ndwi, mndwi, ndbi, bsi]).toFloat()


def compute_annual_phenology(seasonal_images: list[ee.Image]) -> ee.Image:
    """Compute annual phenological range metrics from genuine seasonal index composites.
    Does NOT fabricate missing pixels — uses only unmasked observations.
    """
    col = ee.ImageCollection.fromImages([add_spectral_indices(im) for im in seasonal_images])
    ndvi_max = col.select("NDVI").max().rename("NDVI_max")
    ndvi_min = col.select("NDVI").min().rename("NDVI_min")
    ndvi_range = ndvi_max.subtract(ndvi_min).rename("NDVI_range")
    mndwi_max = col.select("MNDWI").max().rename("MNDWI_max")
    ndbi_max = col.select("NDBI").max().rename("NDBI_max")
    return ee.Image.cat([ndvi_max, ndvi_min, ndvi_range, mndwi_max, ndbi_max]).toFloat()
