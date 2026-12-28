# Ablation summary (synthetic demo data)

> Trial run only. Replace with real 2PP experimental data before reporting in a paper.

## Track A: preprocessing / segmentation

| Config | Dice | IoU | Linewidth MAE (um) |
| --- | --- | --- | --- |
| raw_otsu | 0.1465 | 0.0792 | 0.0938 |
| bg_only | 0.6117 | 0.4889 | 0.1354 |
| bg_gaussian | 0.7426 | 0.5916 | 0.3073 |
| bg_gaussian_thr | 0.9184 | 0.8512 | 0.0156 |
| bg_median_thr | 0.9140 | 0.8440 | 0.0312 |
| bg_gaussian_clahe | 0.3401 | 0.2086 | 0.0833 |

## Track B: process-parameter modeling (5-fold CV)

| Config | R2 | MAE (um) |
| --- | --- | --- |
| full + Ridge | 0.9683 | 0.0240 |
| no_speed + Ridge | 0.9673 | 0.0251 |
| no_interaction + Ridge | 0.9672 | 0.0236 |
| full + RandomForest | 0.7331 | 0.0688 |
| no_speed + RandomForest | 0.7052 | 0.0703 |
| no_power + Ridge | 0.6985 | 0.0749 |
| power_only + Ridge | 0.6753 | 0.0741 |
| no_interaction + RandomForest | 0.6434 | 0.0796 |

Best process model: **full + Ridge** (CV R2 = 0.9683)
