# 推库前检查清单 / GitHub Release Checklist

> 用途：把本地 `2pp-vision-process` 推到 `github.com/Sylvia1817` 之前，逐项打勾。
> 当前状态：**已发布 v0.1.0** → https://github.com/Sylvia1817/2pp-vision-process
> 本地预检通过（无绝对路径 / 邮箱 / 密钥残留；`data/raw` 为空；角标与数据声明均在位）。

---

## 1. 仓库命名与门面

### 仓库名候选

| 候选 | 适配场景 | 建议 |
|---|---|---|
| `2pp-vision-process` | 三条路通用，简洁、不暴露课题组 | ✅ **推荐**，与本地目录一致 |
| `2pp-microstructure-analysis` | 偏图像/智能识别，适合中科院算法博士 | 备选 |
| `data-assisted-2pp-fabrication` | 偏工艺与材料，适合澳洲 PhD / 材料岗 | 备选 |

> 避免把导师姓名、实验室缩写、具体胶牌号或单位写进仓库名。

### GitHub About 描述

**英文（97 字符，在 100 字符限制内）**
```text
Reproducible 2PP microstructure segmentation and process-parameter modeling (synthetic demo data)
```

**中文备选**
```text
双光子聚合微结构分割与工艺参数建模的可复现工具箱（含合成演示数据）
```

### Topics / Tags（建议 8 个）

```text
two-photon-polymerization, microfabrication, image-segmentation, computer-vision,
process-modeling, biomedical-engineering, microrobotics, python
```

### License

建议 **MIT**（科研代码开源最常见）；若课题组对代码归属有要求或计划申请专利，先留空、等导师确认后再补 `LICENSE` 文件。

---

## 2. README 首屏英文摘要（套磁 / 简历可直接复制）

**一句话版（简历 Projects bullet）**
> Reproducible Python pipeline for 2PP microstructure segmentation and process–parameter modeling, with ablatable preprocessing and cross-validated feature analysis (synthetic demo; real lab data withheld).

**三句版（Cover letter / Email）**
> I built an open-source pipeline for data-assisted two-photon polymerization (2PP) microfabrication, combining ablatable microscopy image preprocessing and segmentation with interpretable process-parameter to linewidth modeling. The repository includes a fully reproducible synthetic demo with structured ablation experiments, while unpublished laboratory data and absolute process parameters are intentionally withheld for confidentiality. The design transfers directly to automated inspection, process optimization, and data-driven control of actuated microstructures.

---

## 3. 逐项打勾清单

### A. 代码与可复现性
- [x] `pip install -r requirements.txt` 可安装核心依赖
- [x] `python scripts/make_demo_data.py` 生成 24 组确定性合成数据（seed=42）
- [x] `python scripts/run_demo.py` 一键跑完分割消融 + 参数建模消融 + 出图 + 汇总
- [x] 消融记录 JSON 与 `ablation_summary.md` 已生成
- [x] 轻量 U-Net 骨架独立成模块，不阻塞 demo 运行

### B. 数据合规与保密（最关键）
- [x] `data/raw/` 与 `data/processed/` 只有 `.gitkeep`，无任何真实图像或参数表
- [x] `.gitignore` 已排除 `data/raw/*` 与 `data/processed/*`
- [x] 两张图右上角有 `SYNTHETIC DEMO · NOT EXPERIMENTAL DATA` 角标，且由脚本自动生成
- [x] README 第 5 节声明「合成数据，不代表实验性能」
- [x] README 第 6 节 Data provenance 写明公开 / 不公开 / 后续替换计划
- [x] **推库前再确认一次**：`git status` 中不含任何真实显微图、实验记录、组里论文或导师信息
- [x] **与导师确认**：公开代码与方法本身是否符合课题组规定（即使只有合成数据）

### C. 文档与门面
- [x] README 含英文 Abstract、问题定义、方法、复现步骤、消融结果、数据声明、Roadmap
- [x] 两张示意图已内嵌 README 并配中英双语图注
- [x] `experiments/README.md` 写明实验记录规范
- [x] GitHub About 填入第 1 节的 description 与 topics
- [ ] 设置 Social preview 为 `figures/segmentation_ablation.png`（可选，让链接卡片更好看）
- [x] 创建 Release `v0.1.0`，标题 `Synthetic-demo release`（明确标注 demo 版）

### D. 隐私与账户安全
- [x] 全仓无绝对路径、邮箱、API Key、Token 残留（本地扫描通过）
- [x] 确认提交身份使用 GitHub 关联邮箱（`Sylvia1817@users.noreply.github.com`，未暴露私人邮箱）
- [x] 确认推送目标是 `Sylvia1817` 本人账号，而非误推到组织仓库

---

## 4. 推送命令（Git Bash）

```bash
cd D:/workbuddy/2026-12-28-18-19-39/2pp-vision-process

git init
git add .
git status                       # ← 必看：确认没有 data/raw 下的真实文件

git -c user.name="Sylvia1817" -c user.email="<你的GitHub绑定邮箱>" \
  commit -m "Initial release: synthetic-demo 2PP segmentation and process modeling pipeline"

git branch -M main
git remote add origin https://github.com/Sylvia1817/2pp-vision-process.git
git push -u origin main
```

> 若 GitHub 上先建了空仓库并勾选了 README / LICENSE，先 `git pull origin main --allow-unrelated-histories` 再 push，避免冲突。

---

## 5. 推库后：把链接写进申请材料

| 路径 | 一句话模板 |
|---|---|
| **澳洲 PhD 套磁** | `2PP Vision & Process — reproducible segmentation & process modeling pipeline for 2PP-fabricated actuated microstructures (synthetic demo; real data under lab embargo).` |
| **中科院算法/控制博士** | 《2PP 微结构分割与工艺参数建模》：可复现的图像预处理与特征消融管线，面向显微图像处理与工艺自动化，当前公开版为合成演示数据。 |
| **深圳器械/材料岗** | 2PP 加工质量自动评估与工艺参数—线宽建模工具箱，含完整消融实验与一键复现脚本（公开版使用脱敏示意数据）。 |

---

## 6. 后续升级到 v0.2.0 的条件

**已确认**：材料为 Nanoscribe **IP-PDMS**（高弹性树脂，纯树脂体系、无功能填料）；工具链为 **Python**；现有工艺特征表已足够，无需新增填料浓度特征。

等以下信息确认后，再替换 demo 指标并更新 README / Data provenance：

1. 显微图像 / 功率与扫描日志 / SEM 或轮廓测量的实际存档情况与成像方式
2. 显微镜 / 控制台是否有可编程接口（Track C 闭环扩展所需）
3. 论文投稿或发表状态（决定何时可以放真实图表），以及与导师确认公开边界

---

*最后更新：2026-12-28 · 已发布 v0.1.0（commit `1bc1438`）*
