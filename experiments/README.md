# 实验记录规范

每次消融实验保留一份独立的 JSON 记录，命名格式：

```text
<task>_<date>_<short_tag>.json
# 例：segmentation_2026-12-28_preprocess-ablation.json
```

必填字段：

| 字段 | 说明 |
|---|---|
| `task` | `segmentation` / `process_model` / `drive_response` |
| `data` | 数据来源与样本量；若为合成数据必须标注 `synthetic: true` |
| `config` | 完整超参数与开关状态 |
| `metrics` | 指标字典（Dice、IoU、MAE、R² 等） |
| `seed` | 随机种子 |
| `note` | 本次改动与结论一句话 |

`ablation_summary.md` 由 `scripts/run_demo.py` 自动生成，用于直接粘贴进论文实验表格或面试作品集说明。

> 原则：**没有消融，就没有「算法证据」**。面试官追问「为什么这么设计」时，答案应能在 JSON 里找到对应的一行对比。
