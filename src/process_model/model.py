"""Process-parameter to structure-property modeling with feature ablation.

Physical intuition for 2PP: polymerized linewidth grows with laser power and
exposure, and shrinks with scan speed; the P/v ratio acts as a dose proxy.
"""

from __future__ import annotations

from typing import Iterable

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold, cross_val_predict

BASE_FEATURES = ["power_mw", "scan_speed_mm_s", "hatch_um", "exposure_us"]
INTERACTION_FEATURES = ["dose_proxy", "power_x_exposure"]
TARGET = "linewidth_um"

FEATURE_MODES: dict[str, list[str]] = {
    "full": BASE_FEATURES + INTERACTION_FEATURES,
    "no_power": ["scan_speed_mm_s", "hatch_um", "exposure_us", "power_x_exposure"],
    "no_speed": ["power_mw", "hatch_um", "exposure_us", "dose_proxy"],
    "no_interaction": BASE_FEATURES,
    "power_only": ["power_mw"],
}


def load_params(csv_path: str) -> pd.DataFrame:
    """Load the parameter table and add physics-inspired interaction terms."""
    df = pd.read_csv(csv_path)
    df["dose_proxy"] = df["power_mw"] / np.maximum(df["scan_speed_mm_s"], 1e-3)
    df["power_x_exposure"] = df["power_mw"] * df["exposure_us"] / 1000.0
    return df


def build_features(df: pd.DataFrame, mode: str = "full") -> pd.DataFrame:
    if mode not in FEATURE_MODES:
        raise ValueError(f"Unknown feature mode: {mode}")
    cols = FEATURE_MODES[mode]
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise KeyError(f"Missing columns in parameter table: {missing}")
    return df[cols]


def make_models(seed: int = 42) -> dict:
    return {
        "Ridge": Ridge(alpha=1.0),
        "RandomForest": RandomForestRegressor(n_estimators=200, random_state=seed, n_jobs=-1),
        "GradientBoosting": GradientBoostingRegressor(n_estimators=120, random_state=seed),
    }


def evaluate_models(
    df: pd.DataFrame,
    modes: Iterable[str] = FEATURE_MODES.keys(),
    seed: int = 42,
    n_splits: int = 5,
) -> tuple[list[dict], dict]:
    """Cross-validated model comparison across feature ablation modes.

    Returns (records, best_predictions) where best_predictions holds the
    out-of-fold predictions of the best (mode, model) combination.
    """
    from src.eval.metrics import mae, r2_score

    y = df[TARGET].to_numpy(dtype=float)
    cv = KFold(n_splits=min(n_splits, len(df)), shuffle=True, random_state=seed)
    records: list[dict] = []
    best = {"r2": -np.inf, "config": None, "y_true": None, "y_pred": None}

    for mode in modes:
        X = build_features(df, mode).to_numpy(dtype=float)
        for name, estimator in make_models(seed).items():
            pred = cross_val_predict(estimator, X, y, cv=cv)
            r2 = r2_score(y, pred)
            err = mae(y, pred)
            records.append(
                {
                    "task": "process_model",
                    "config_name": f"{mode} + {name}",
                    "data": {"synthetic": True, "n_samples": int(len(df)), "target": TARGET},
                    "config": {"feature_mode": mode, "model": name, "cv_folds": cv.get_n_splits(), "seed": seed},
                    "metrics": {"r2": round(r2, 4), "mae_um": round(err, 4)},
                }
            )
            if r2 > best["r2"]:
                best = {"r2": r2, "config": f"{mode} + {name}", "y_true": y, "y_pred": pred}
    return records, best
