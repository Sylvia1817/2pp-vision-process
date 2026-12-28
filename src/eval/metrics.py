"""Evaluation metrics and ablation record serialization."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np


def dice_score(pred: np.ndarray, gt: np.ndarray) -> float:
    pred = np.asarray(pred, dtype=bool)
    gt = np.asarray(gt, dtype=bool)
    denom = pred.sum() + gt.sum()
    return float(2.0 * (pred & gt).sum() / denom) if denom > 0 else 1.0


def iou_score(pred: np.ndarray, gt: np.ndarray) -> float:
    pred = np.asarray(pred, dtype=bool)
    gt = np.asarray(gt, dtype=bool)
    union = (pred | gt).sum()
    return float((pred & gt).sum() / union) if union > 0 else 1.0


def mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(np.mean(np.abs(np.asarray(y_true) - np.asarray(y_pred))))


def r2_score(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    ss_res = float(np.sum((y_true - y_pred) ** 2))
    ss_tot = float(np.sum((y_true - y_true.mean()) ** 2))
    return 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0


def save_ablation(
    records: list[dict[str, Any]],
    json_path: str | Path,
    md_path: str | Path | None = None,
    title: str = "Ablation summary",
) -> None:
    """Persist ablation records to JSON and optionally a Markdown table."""
    json_path = Path(json_path)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")

    if md_path is None:
        return
    md_path = Path(md_path)
    md_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"# {title}", "", "| Config | Metric | Value |", "| --- | --- | --- |"]
    for rec in records:
        cfg = rec.get("config_name", rec.get("config", "unknown"))
        if isinstance(cfg, dict):
            cfg = ", ".join(f"{k}={v}" for k, v in cfg.items())
        for key, val in rec.get("metrics", {}).items():
            formatted = f"{val:.4f}" if isinstance(val, (float, np.floating)) else str(val)
            lines.append(f"| {cfg} | {key} | {formatted} |")
    lines.append("")
    md_path.write_text("\n".join(lines), encoding="utf-8")
