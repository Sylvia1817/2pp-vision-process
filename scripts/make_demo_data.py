"""Generate a physically consistent synthetic 2PP demo dataset.

The same process-parameter function drives both the rendered linewidth in the
micrographs and the linewidth column in params.csv, so Track A (vision) and
Track B (process modeling) are mutually consistent. Synthetic data is for
pipeline verification only -- never for paper conclusions.
"""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
from PIL import Image
from skimage import filters

ROOT = Path(__file__).resolve().parents[1]
IMG_DIR = ROOT / "data" / "demo" / "images"
MASK_DIR = ROOT / "data" / "demo" / "masks"
PARAMS_CSV = ROOT / "data" / "demo" / "params.csv"

SEED = 42
N_SAMPLES = 24
SIZE = 256
PX_PER_UM = 4.0
N_LINES = 3


def truth_linewidth(power: float, speed: float, hatch: float, exposure: float, rng: np.random.Generator) -> float:
    """Physics-inspired linewidth response (micrometers)."""
    lw = 0.25 + 0.016 * (power - 20.0) - 0.010 * (speed - 2.0) + 0.04 * (hatch - 1.0) + 0.0010 * (exposure - 50.0)
    lw += rng.normal(0.0, 0.025)
    return float(np.clip(lw, 0.30, 1.80))


def render_sample(power: float, speed: float, hatch: float, exposure: float, lw_um: float, rng: np.random.Generator):
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    # Uneven illumination: strong gradient makes naive global Otsu fail
    background = 0.32 + 0.26 * (xx / SIZE) + 0.16 * (yy / SIZE) ** 2
    signal = 0.30 + 0.0045 * (power - 20.0)

    mask = np.zeros((SIZE, SIZE), dtype=bool)
    spacing_px = 28.0 + hatch * 8.0
    centers = [SIZE / 2.0 + (k - (N_LINES - 1) / 2.0) * spacing_px for k in range(N_LINES)]
    half_width = max(1.0, lw_um * PX_PER_UM / 2.0)

    image = background.copy()
    for cy in centers:
        dist = np.abs(yy - cy)
        mask |= dist <= half_width
        image += signal * np.exp(-0.5 * (dist / max(half_width * 0.9, 1.0)) ** 2)

    image = filters.gaussian(image, sigma=0.8, preserve_range=True)
    image += rng.normal(0.0, 0.045, size=(SIZE, SIZE)).astype(np.float32)
    # Sparse speckle artifacts
    n_speckle = rng.integers(6, 18)
    sy = rng.integers(0, SIZE, size=n_speckle)
    sx = rng.integers(0, SIZE, size=n_speckle)
    image[sy, sx] += rng.uniform(0.12, 0.28, size=n_speckle)
    image = np.clip(image, 0.0, 1.0)
    return image.astype(np.float32), mask


def main() -> None:
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    MASK_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    rows = []

    for i in range(N_SAMPLES):
        power = float(rng.uniform(20.0, 60.0))
        speed = float(rng.uniform(2.0, 20.0))
        hatch = float(rng.uniform(1.0, 3.0))
        exposure = float(rng.uniform(50.0, 300.0))
        lw = truth_linewidth(power, speed, hatch, exposure, rng)
        img, mask = render_sample(power, speed, hatch, exposure, lw, rng)

        name = f"img_{i:03d}"
        Image.fromarray((img * 255).astype(np.uint8)).save(IMG_DIR / f"{name}.png")
        Image.fromarray((mask * 255).astype(np.uint8)).save(MASK_DIR / f"{name.replace('img', 'mask')}.png")
        rows.append(
            {
                "image_id": name,
                "power_mw": round(power, 3),
                "scan_speed_mm_s": round(speed, 3),
                "hatch_um": round(hatch, 3),
                "exposure_us": round(exposure, 3),
                "linewidth_um": round(lw, 4),
            }
        )

    with PARAMS_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"[demo data] {N_SAMPLES} synthetic micrographs + masks -> {ROOT / 'data' / 'demo'}")
    print(f"[demo data] parameter table -> {PARAMS_CSV}")


if __name__ == "__main__":
    main()
