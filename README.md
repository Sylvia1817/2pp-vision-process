# 2PP Vision & Process

**Data-assisted two-photon polymerization (2PP) microfabrication: microstructure segmentation and process–property modeling.**

> 面向双光子聚合（2PP）微纳加工的数据辅助分析与工艺建模工具箱：从显微图像中自动分割并量化微结构，同时建立加工参数与成型质量之间的可解释映射。

**Abstract.** This repository provides a reproducible, transferable pipeline for data-assisted two-photon polymerization (2PP) microfabrication of magnetically / optically / acoustically actuated microstructures. It combines ablatable image preprocessing and microstructure segmentation (Track A) with interpretable process-parameter to linewidth modeling (Track B), and is designed to serve as the computational companion to an experimental manuscript. All publicly released figures and metrics are generated from physically consistent synthetic demo data; unpublished laboratory data and absolute process parameters are intentionally withheld (see Data provenance).

---

## 1. 课题背景与动机

双光子聚合（Two-Photon Polymerization, 2PP）利用飞秒激光的非线性吸收，在光刻胶内部实现亚微米尺度的三维定点聚合，是制备**体内可驱动微结构**（磁控 / 光控 / 声控）的关键工艺。本课题当前采用 **Nanoscribe IP-PDMS** 高弹性光敏树脂（折射率 ≈ 1.450，杨氏模量 ≈ 0.015 GPa，伸长率 ≥ 240%）打印柔性微结构，**前驱液为纯树脂体系、不含磁性 / 光热功能填料**；低模量与高弹性使其在外场驱动下可大幅弯曲而不断裂，功能化与体内驱动验证属于后续阶段。

IP-PDMS 的低折射率与高透明性也带来一个具体的算法挑战：**明场显微图像的结构对比度偏低**，叠加照明不均与散斑噪声后，全局阈值分割极易失效——这正是本仓库把「背景校正 + 去噪 + 阈值消融」放在 Track A 首位的原因。工具链统一为 **Python**（PyTorch / scikit-image / scikit-learn）。

在实际加工中，有两个环节高度依赖人工经验：

1. **成型质量评估**：加工后的显微图像需要人工目测线宽、孔径、断线与过曝缺陷，主观且不可复现；
2. **工艺参数调优**：激光功率、扫描速度、线间距、曝光时间共同决定聚合阈值与结构保真度，参数—形貌关系通常是非线性、强耦合的，靠试错成本高。

本仓库把这两件事做成**可复现、可量化、可迁移**的算法管线：

- **Track A · 视觉**：显微图像预处理 → 微结构分割 → 线宽 / 孔径 / 缺陷自动测量
- **Track B · 参数**：加工参数 → 成型质量的回归建模与消融分析
- **Track C · 驱动（Roadmap）**：磁 / 光 / 声驱动下显微视频序列的微结构跟踪与位移响应建模

---

## 2. 问题定义

| 任务 | 输入 | 输出 | 评价指标 |
|---|---|---|---|
| 微结构分割 | 明场 / 荧光显微图像 $I$ | 二值掩膜 $M$ | Dice、IoU、Hausdorff 距离 |
| 尺寸测量 | 掩膜 $M$ | 线宽 / 孔径 / 缺陷数 | 与人工测量的 MAE |
| 工艺建模 | 参数向量 $\mathbf{x}=[P, v, h, t, \dots]$ | 成型线宽 / 形貌误差 $\hat{y}$ | MAE、$R^2$、5-fold CV |
| 驱动响应（规划中） | 显微视频帧序列 + 驱动场参数 | 微结构轨迹 / 位移 | 轨迹误差、速度估计误差 |

其中 $P$ 为激光功率、$v$ 为扫描速度、$h$ 为线间距、$t$ 为曝光时间。

---

## 3. 方法

### 3.1 预处理与分割基线（Track A）

`src/preprocess/preprocess.py` 提供可组合、可消融的模块：

- **背景校正**：大尺度高斯估计不均匀照明并归一化，抑制视野边缘亮度漂移
- **去噪**：Gaussian / Median / Non-local Means（可选）
- **对比度增强**：CLAHE（可选消融项；在已平坦化的图像上会放大残余散斑，故不设为默认）
- **分割基线**：Otsu 阈值 + 阈值偏置 + 形态学闭运算 + 小连通域剔除
- **线宽测量**：沿行/列连通段取主导厚度，用于基线与真值的定量对比

默认推荐配置为 `background + Gaussian denoise + Otsu(offset=0.08)`。每个步骤均可独立开关，用于消融实验，而非黑盒堆叠。

### 3.2 工艺参数建模（Track B）

`src/process_model/model.py` 以加工参数为特征、实测线宽为标签，对比 Ridge / Random Forest / Gradient Boosting，并支持**特征消融**（去掉功率项、去掉扫描速度、去掉物理交互项 $P/v$、$P\cdot v$），用 5 折交叉验证输出可复现指标。

### 3.3 深度学习扩展（可选）

`src/segmentation/unet_baseline.py` 提供轻量 U-Net + Dice Loss 的训练骨架，用于接入真实标注数据后的性能上限验证。当前**未**在 demo 中强制运行，避免在没有真实数据时产生虚假指标。

---

## 4. 快速复现（Trial Run）

无需真实实验数据即可先跑通整条管线：合成数据同时生成显微图像、真值掩膜与参数表，且图像线宽与参数表由同一物理启发式函数驱动，保证两条主线内部一致。

```bash
pip install -r requirements.txt

python scripts/make_demo_data.py   # 生成 data/demo/ 下的合成数据
python scripts/run_demo.py         # 跑分割消融 + 工艺建模消融 + 出图 + 汇总表
```

输出：

- `experiments/segmentation_ablation.json`
- `experiments/process_model_ablation.json`
- `experiments/ablation_summary.md`
- `figures/segmentation_ablation.png`
- `figures/process_response.png`

> **注意**：`data/demo/` 是合成演示数据，仅用于验证代码管线，不可用于论文结论。接入真实数据后请重新运行全部实验。

### 接入真实数据

1. 将显微图像放入 `data/raw/images/`，对应掩膜（若有）放入 `data/raw/masks/`；
2. 将加工参数与测量结果整理为 `data/raw/params.csv`，列名：`image_id, power_mw, scan_speed_mm_s, hatch_um, exposure_us, linewidth_um`；
3. 按 `scripts/run_demo.py` 中的配置替换数据路径即可。

> **IP-PDMS 实数据校准提示**：`make_demo_data.py` 中的功率/速度区间是通用示意值，**并非 IP-PDMS 的真实工艺窗口**，必须以实测数据重新标定。由于 IP-PDMS 折射率低（≈1.450）、明场对比度弱，若前景与背景难以分开，优先考虑相差 / DIC 成像或轻微荧光标记，并在 `segment_otsu` 中重新扫 `offset` 与 `denoise_method`。当前为纯树脂体系、无纳米颗粒散射干扰，现有四列工艺特征已足够；若后续引入磁性 / 光热填料，再把填料浓度作为额外特征纳入 `params.csv`。

---

## 5. 试运行结果（合成数据，仅供管线验证）

以下指标来自 `scripts/make_demo_data.py` 生成的 24 张合成显微图，**不是真实 2PP 实验结论**，仅证明代码管线、指标计算与消融逻辑可复现。

**Track A · 预处理 / 分割消融**

| 配置 | Dice | IoU | 线宽 MAE (µm) |
| --- | --- | --- | --- |
| `raw_otsu`（无预处理） | 0.1465 | 0.0792 | 0.0938 |
| `bg_only` | 0.6117 | 0.4889 | 0.1354 |
| `bg_gaussian` | 0.7426 | 0.5916 | 0.3073 |
| `bg_gaussian_thr`（默认） | **0.9184** | **0.8512** | **0.0156** |
| `bg_median_thr`（去噪消融） | 0.9140 | 0.8440 | 0.0312 |
| `bg_gaussian_clahe`（过度增强反例） | 0.3401 | 0.2086 | 0.0833 |

**Track B · 工艺参数建模（5-fold CV，预测线宽）**

| 配置 | R² | MAE (µm) |
| --- | --- | --- |
| `full + Ridge` | **0.9683** | 0.0240 |
| `no_speed + Ridge` | 0.9673 | 0.0251 |
| `no_interaction + Ridge` | 0.9672 | 0.0236 |
| `full + RandomForest` | 0.7331 | 0.0688 |
| `no_power + Ridge`（关键特征消融） | 0.6985 | 0.0749 |
| `power_only + Ridge` | 0.6753 | 0.0741 |

**两条可讲清的实验结论**：

1. 不均匀照明是首要误差源：仅加背景校正就把 Dice 从 0.15 提到 0.61；叠加去噪与 Otsu 阈值偏置后达到 0.92。而 CLAHE 在平坦化图像上放大残余散斑，属于「看似合理但实测有害」的反例。
2. 激光功率是线宽的主导因素：去掉 `power_mw` 后 R² 从 0.968 掉到 0.699；仅用功率也能到 0.675，符合 2PP 的剂量—聚合阈值物理机制。
3. 线宽 MAE 必须与 Dice 联合解读：`raw_otsu` 的 MAE 看似不差，但 Dice 仅 0.15，说明它只是漏检了大部分结构、恰好保留了少数接近真值的区域——单一指标会掩盖漏检。

![Segmentation ablation on synthetic micrographs](figures/segmentation_ablation.png)

*Fig. 1. Pipeline validation on synthetic 2PP-like micrographs (n = 24). Illustrative data generated by `scripts/make_demo_data.py`; absolute laser power, resin formulation and experimental parameters are deliberately omitted. These numbers validate code correctness only and do not represent experimental performance.*

> 图 1. 合成 2PP 类显微图像的管线验证（n = 24）。由脚本生成，仅用于验证代码与消融逻辑；不含任何真实实验参数或组内数据，不代表实际加工性能。

![Process-response modeling on synthetic parameters](figures/process_response.png)

*Fig. 2. Cross-validated linewidth prediction on synthetic process parameters. Illustrative demo only; not experimental measurements.*

> 图 2. 合成工艺参数下的线宽交叉验证预测。仅作示意，非实测数据。

---

## 6. Data provenance / 数据边界声明

| 范围 | 内容 | 说明 |
|---|---|---|
| **公开** | 代码、消融管线、合成演示数据、带 `SYNTHETIC DEMO` 角标的示意图 | 由 `scripts/make_demo_data.py` 确定性生成，可一键复现 |
| **不公开** | 真实显微图像、IP-PDMS 前驱液配方（含填料与否）、绝对激光功率与扫描参数、未发表论文图表 | 归属课题组且尚未发表，遵守组内保密约定 |
| **后续计划** | 论文发表后，以脱敏真实数据替换 demo 指标并更新图注 | 同步补充 SEM / 轮廓测量与驱动响应结果 |

所有公开图像均由 `scripts/run_demo.py` 中的 `_stamp_demo_label()` 自动加注 `SYNTHETIC DEMO · NOT EXPERIMENTAL DATA`，避免图片被单独转发后与声明脱节。本仓库的指标**不得**引用为实验性能结论。

**面试 / 套磁一句话说明**
> "The public repository uses synthetic demo data to keep the lab's unpublished results confidential; the real 2PP dataset and paper figures will be substituted once the manuscript is out."

---

## 7. 目录结构

```text
2pp-vision-process/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/                  # 真实实验数据（不入库或脱敏后入库）
│   ├── processed/            # 预处理结果
│   └── demo/                 # 合成演示数据，用于试运行
├── src/
│   ├── preprocess/           # 背景校正、去噪、对比度、基线分割
│   ├── segmentation/         # U-Net 训练骨架
│   ├── process_model/        # 参数→成型质量回归与特征消融
│   └── eval/                 # Dice/IoU/MAE/R² 与消融汇总
├── scripts/
│   ├── make_demo_data.py     # 合成数据生成器
│   └── run_demo.py           # 一键复现入口
├── experiments/              # 每次消融的 JSON 记录与 Markdown 汇总
└── figures/                  # 可视化结果
```

---

## 8. 实验记录规范

详见 `experiments/README.md`。每次实验保留配置、指标、随机种子与时间戳，确保论文与仓库一一对应。

---

## 9. Roadmap

- [x] 合成数据管线与预处理 / 分割基线（试运行通过）
- [x] 工艺参数回归与特征消融（试运行通过）
- [x] 统一指标与消融汇总
- [ ] 接入真实 2PP 显微图像与加工参数表
- [ ] 少量精修标注 + 轻量 U-Net 训练
- [ ] SEM / 轮廓测量数据接入，补充三维形貌误差指标
- [ ] Track C：磁 / 光 / 声驱动显微视频序列中的微结构跟踪与位移响应建模
- [ ] 与一作论文实验章节对齐，定版归档

---

## 10. 迁移性说明

本仓库刻意采用**「图像 + 参数 + 自动化」**而非纯光学工程的叙事，因此同一套代码与实验设计可对应三类场景：

- **计算 / 自动化方向博士申请**：弱监督显微分割、可解释工艺建模、驱动响应分析
- **生物医学工程 / 应用光学方向**：2PP 加工质量自动评估、闭环工艺优化基础
- **医疗器械 / 半导体材料岗位**：工艺窗口建模、缺陷检测与良率提升

---

## 11. 已确认与待确认信息

**已确认**
- 材料体系：Nanoscribe **IP-PDMS** 高弹性光敏树脂，纯树脂体系、无磁性 / 光热填料
- 工具链：**Python**（PyTorch / scikit-image / scikit-learn）

**仍待确认（不影响代码管线，仅影响真实数据接入）**
- 显微图像 / 功率与扫描日志 / SEM 或轮廓测量的实际存档情况与成像方式（明场 / DIC / 荧光）
- 显微镜 / 控制台是否有可编程接口（用于 Track C 闭环扩展）

确认后更新 README 数据说明，并在论文允许公开时以真实实验结果替换 demo 指标。
