"""One-command trial run: segmentation ablation + process-model ablation + figures."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.eval.metrics import dice_score, iou_score, mae, save_ablation
from src.preprocess.preprocess import load_gray, measure_linewidth, preprocess_pipeline
from src.process_model.model import evaluate_models, load_params

IMG_DIR = ROOT / "data" / "demo" / "images"
MASK_DIR = ROOT / "data" / "demo" / "masks"
PARAMS_CSV = ROOT / "data" / "demo" / "params.csv"
EXP_DIR = ROOT / "experiments"
FIG_DIR = ROOT / "figures"
PX_PER_UM = 4.0

SEG_CONFIGS = [
    ("raw_otsu", dict(use_bg=False, denoise_method="none", use_clahe=False, threshold_offset=0.0)),
    ("bg_only", dict(use_bg=True, denoise_method="none", use_clahe=False, threshold_offset=0.0)),
    ("bg_gaussian", dict(use_bg=True, denoise_method="gaussian", use_clahe=False, threshold_offset=0.0)),
    ("bg_gaussian_thr", dict(use_bg=True, denoise_method="gaussian", use_clahe=False, threshold_offset=0.08)),
    ("bg_median_thr", dict(use_bg=True, denoise_method="median", use_clahe=False, threshold_offset=0.08)),
    ("bg_gaussian_clahe", dict(use_bg=True, denoise_method="gaussian", use_clahe=True, threshold_offset=0.08)),
]
BEST_SEG_KEY = "bg_gaussian_thr"


def run_segmentation(params: pd.DataFrame) -> tuple[list[dict], dict]:
    records: list[dict] = []
    cache: dict[str, list[tuple[np.ndarray, np.ndarray, np.ndarray]]] = {}

    for config_name, cfg in SEG_CONFIGS:
        dices, ious, lw_errors = [], [], []
        cache[config_name] = []
        for row in params.itertuples(index=False):
            img = load_gray(str(IMG_DIR / f"{row.image_id}.png"))
            gt = load_gray(str(MASK_DIR / f"{row.image_id.replace('img', 'mask')}.png")) > 0.5
            pred, processed = preprocess_pipeline(img, **cfg)
            dices.append(dice_score(pred, gt))
            ious.append(iou_score(pred, gt))
            lw_errors.append(abs(measure_linewidth(pred) - measure_linewidth(gt)) / PX_PER_UM)
            if config_name in ("raw_otsu", BEST_SEG_KEY):
                cache[config_name].append((img, gt, pred))
        records.append(
            {
                "task": "segmentation",
                "config_name": config_name,
                "data": {"synthetic": True, "n_samples": len(params)},
                "config": cfg,
                "metrics": {
                    "dice_mean": round(float(np.mean(dices)), 4),
                    "iou_mean": round(float(np.mean(ious)), 4),
                    "linewidth_mae_um": round(float(np.mean(lw_errors)), 4),
                },
            }
        )
    return records, cache


def _stamp_demo_label(fig) -> None:
    """Mark every figure as synthetic so the disclaimer survives screenshot sharing."""
    fig.text(
        0.99, 0.985, "SYNTHETIC DEMO · NOT EXPERIMENTAL DATA",
        ha="right", va="top", fontsize=9, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="0.45", alpha=0.92),
    )


def plot_segmentation(cache: dict, out_path: Path) -> None:
    fig, axes = plt.subplots(2, 4, figsize=(11, 5.5))
    rows = [("raw_otsu", "Raw + Otsu"), (BEST_SEG_KEY, "Bg + denoise + thr")]
    for r, (key, title) in enumerate(rows):
        img, gt, pred = cache[key][0]
        axes[r, 0].imshow(img, cmap="gray")
        axes[r, 0].set_title("Input micrograph")
        axes[r, 1].imshow(gt, cmap="gray")
        axes[r, 1].set_title("Ground truth")
        axes[r, 2].imshow(pred, cmap="gray")
        axes[r, 2].set_title(title)
        overlay = np.stack([img, img, img], axis=-1)
        overlay[..., 0] = np.where(pred & ~gt, 1.0, overlay[..., 0])
        overlay[..., 1] = np.where(gt & ~pred, 1.0, overlay[..., 1])
        axes[r, 3].imshow(overlay)
        axes[r, 3].set_title("FP red / FN green")
        for ax in axes[r]:
            ax.axis("off")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    _stamp_demo_label(fig)
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_process(params: pd.DataFrame, best: dict, out_path: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    y, p = best["y_true"], best["y_pred"]
    axes[0].scatter(y, p, s=18, alpha=0.8)
    lims = [min(y.min(), p.min()) - 0.05, max(y.max(), p.max()) + 0.05]
    axes[0].plot(lims, lims, "k--", linewidth=1)
    axes[0].set_xlabel("Measured linewidth (um)")
    axes[0].set_ylabel("Predicted linewidth (um)")
    axes[0].set_title(f"CV prediction ({best['config']})")

    order = np.argsort(params["power_mw"].to_numpy())
    axes[1].scatter(params["power_mw"].to_numpy(), y, s=18, label="Measured")
    axes[1].scatter(params["power_mw"].to_numpy()[order], p[order], s=14, label="Predicted")
    axes[1].set_xlabel("Laser power (mW)")
    axes[1].set_ylabel("Linewidth (um)")
    axes[1].set_title("Power response")
    axes[1].legend()
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    _stamp_demo_label(fig)
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def main() -> None:
    if not PARAMS_CSV.exists():
        raise FileNotFoundError("Run `python scripts/make_demo_data.py` first.")
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    params = load_params(str(PARAMS_CSV))
    seg_records, cache = run_segmentation(params)
    save_ablation(seg_records, EXP_DIR / "segmentation_ablation.json")

    proc_records, best = evaluate_models(params, seed=42)
    save_ablation(proc_records, EXP_DIR / "process_model_ablation.json")

    plot_segmentation(cache, FIG_DIR / "segmentation_ablation.png")
    plot_process(params, best, FIG_DIR / "process_response.png")

    lines = [
        "# Ablation summary (synthetic demo data)",
        "",
        "> Trial run only. Replace with real 2PP experimental data before reporting in a paper.",
        "",
        "## Track A: preprocessing / segmentation",
        "",
        "| Config | Dice | IoU | Linewidth MAE (um) |",
        "| --- | --- | --- | --- |",
    ]
    for rec in seg_records:
        m = rec["metrics"]
        lines.append(f"| {rec['config_name']} | {m['dice_mean']:.4f} | {m['iou_mean']:.4f} | {m['linewidth_mae_um']:.4f} |")
    lines += [
        "",
        "## Track B: process-parameter modeling (5-fold CV)",
        "",
        "| Config | R2 | MAE (um) |",
        "| --- | --- | --- |",
    ]
    for rec in sorted(proc_records, key=lambda r: -r["metrics"]["r2"])[:8]:
        m = rec["metrics"]
        lines.append(f"| {rec['config_name']} | {m['r2']:.4f} | {m['mae_um']:.4f} |")
    lines += ["", f"Best process model: **{best['config']}** (CV R2 = {best['r2']:.4f})", ""]
    (EXP_DIR / "ablation_summary.md").write_text("\n".join(lines), encoding="utf-8")

    print("[run_demo] segmentation ablation:")
    for rec in seg_records:
        print(f"  {rec['config_name']:<20} dice={rec['metrics']['dice_mean']:.4f}  lw_mae={rec['metrics']['linewidth_mae_um']:.4f} um")
    print(f"[run_demo] best process model: {best['config']} (CV R2 = {best['r2']:.4f})")
    print(f"[run_demo] artifacts -> {EXP_DIR} and {FIG_DIR}")


if __name__ == "__main__":
    main()
