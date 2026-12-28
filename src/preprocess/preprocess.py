"""Composable preprocessing and classical segmentation baselines for 2PP micrographs.

Every step can be toggled independently so that preprocessing choices are
ablatable rather than hidden inside a black box.
"""

from __future__ import annotations

import numpy as np
from PIL import Image
from skimage import exposure, filters, measure, morphology, restoration


def load_gray(path: str) -> np.ndarray:
    """Load an image as float32 in [0, 1]."""
    arr = np.asarray(Image.open(path).convert("L"), dtype=np.float32)
    return arr / 255.0 if arr.max() > 1.0 else arr


def estimate_background(img: np.ndarray, sigma: float = 30.0) -> np.ndarray:
    """Estimate uneven illumination with a large-scale Gaussian blur."""
    return filters.gaussian(img, sigma=sigma, preserve_range=True).astype(np.float32)


def correct_background(img: np.ndarray, sigma: float = 30.0) -> np.ndarray:
    """Divide out the smooth background to flatten illumination drift."""
    bg = estimate_background(img, sigma=sigma)
    out = img / np.maximum(bg, 1e-4)
    return np.clip(out / max(float(out.max()), 1e-4), 0.0, 1.0).astype(np.float32)


def denoise(img: np.ndarray, method: str = "gaussian", sigma: float = 1.0) -> np.ndarray:
    """Denoise with Gaussian, median, or non-local means."""
    if method == "none":
        return img.astype(np.float32)
    if method == "gaussian":
        return filters.gaussian(img, sigma=sigma, preserve_range=True).astype(np.float32)
    if method == "median":
        return filters.median(img, footprint=morphology.disk(max(1, int(sigma)))).astype(np.float32)
    if method == "nl_means":
        return restoration.denoise_nl_means(
            img, patch_size=5, patch_distance=6, h=0.12 * sigma, preserve_range=True
        ).astype(np.float32)
    raise ValueError(f"Unknown denoise method: {method}")


def enhance_contrast(img: np.ndarray, clip_limit: float = 0.02) -> np.ndarray:
    """Contrast-limited adaptive histogram equalization."""
    return exposure.equalize_adapthist(img, clip_limit=clip_limit).astype(np.float32)


def _filter_small_objects(mask: np.ndarray, min_area: int) -> np.ndarray:
    """Remove connected components smaller than min_area (skimage-version safe)."""
    labeled = measure.label(mask)
    sizes = np.bincount(labeled.ravel())
    sizes[0] = 0
    return sizes[labeled] >= min_area


def segment_otsu(
    img: np.ndarray,
    min_area: int = 8,
    close_radius: int = 0,
    offset: float = 0.0,
) -> np.ndarray:
    """Otsu threshold + optional morphological closing + small-component removal.

    `offset` shifts the threshold upward to suppress residual background noise
    after illumination flattening; it is treated as an ablatable hyperparameter.
    """
    thresh = filters.threshold_otsu(img) + offset
    mask = img > thresh
    if close_radius > 0:
        mask = morphology.closing(mask, footprint=morphology.disk(close_radius))
    if min_area > 0:
        mask = _filter_small_objects(mask, min_area)
    return mask.astype(bool)


def preprocess_pipeline(
    img: np.ndarray,
    use_bg: bool = True,
    denoise_method: str = "gaussian",
    use_clahe: bool = False,
    min_area: int = 8,
    close_radius: int = 0,
    threshold_offset: float = 0.08,
) -> tuple[np.ndarray, np.ndarray]:
    """Run a configurable pipeline and return (binary_mask, processed_image)."""
    x = img.astype(np.float32)
    if use_bg:
        x = correct_background(x)
    x = denoise(x, method=denoise_method)
    if use_clahe:
        x = enhance_contrast(x)
    mask = segment_otsu(x, min_area=min_area, close_radius=close_radius, offset=threshold_offset)
    return mask, x


def _run_lengths(scan: np.ndarray, upper: int) -> list[int]:
    runs: list[int] = []
    for line in scan:
        padded = np.concatenate(([False], line, [False]))
        starts = np.flatnonzero(~padded[:-1] & padded[1:])
        ends = np.flatnonzero(padded[:-1] & ~padded[1:])
        runs.extend([int(r) for r in (ends - starts) if 2 <= r <= upper])
    return runs


def measure_linewidth(mask: np.ndarray, axis: str = "auto") -> float:
    """Estimate dominant linewidth in pixels for parallel-line test structures.

    `axis="auto"` takes the smaller of the row-wise and column-wise median runs,
    which corresponds to the thickness of horizontal or vertical printed lines.
    Full-line runs (>25% of the extent) and speckles (<2 px) are discarded.
    For arbitrary 3D networks use skeleton-based local thickness instead.
    """
    h, w = mask.shape
    row_runs = _run_lengths(mask, int(w * 0.25))
    col_runs = _run_lengths(mask.T, int(h * 0.25))
    row_med = float(np.median(row_runs)) if row_runs else None
    col_med = float(np.median(col_runs)) if col_runs else None
    if axis == "row":
        return row_med or 0.0
    if axis == "col":
        return col_med or 0.0
    candidates = [v for v in (row_med, col_med) if v is not None]
    return min(candidates) if candidates else 0.0


def connected_count(mask: np.ndarray, min_area: int = 8) -> int:
    """Count connected structures above a minimum area (defect/feature proxy)."""
    labeled = measure.label(mask)
    return int(sum(1 for r in measure.regionprops(labeled) if r.area >= min_area))
