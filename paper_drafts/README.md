# 毕业论文正文初稿

本目录用于管理《面向海上落水目标搜救的无人机自主搜索任务规划与多模态检测跟踪研究》的论文正文初稿，与 `paper_materials/` 研究素材目录相互独立。

## 目录组织

- `chapter_03/`：第三章 面向海上落水目标搜救的无人机自适应概率航迹规划方法
- 后续根据实际写作进度增加章节目录和小节文件。

## 第三章写作进度

| 小节 | 正文文件 | 状态 |
|---|---|---|
| 3.1 引言 | [3.1_introduction.md](chapter_03/3.1_introduction.md) | V2.0，用户复核通过 |
| 3.2 TAPS-SAR自适应概率航迹规划方法（总体概述） | — | 待撰写 |
| 3.2.1 A^SAR基础算法与问题分析 | [3.2.1_asar_baseline.md](chapter_03/3.2.1_asar_baseline.md) | V2.1（衔接性修订稿），用户复核通过 |
| 3.2.2 基于物理时间一致性建模与A*式启发式搜索的无人机概率航迹规划方法（TPS-SAR） | [3.2.2_tps_sar.md](chapter_03/3.2.2_tps_sar.md) | V2.1（理论完善稿），用户确认上传 |
| 3.2.3 面向时变目标概率场的自适应门控与受限前缀续接航迹规划方法（TAPS-SAR） | [3.2.3_taps_sar.md](chapter_03/3.2.3_taps_sar.md) | V1.0 初稿，待复核 |
| 3.3 实验结果与分析 | — | 待撰写 |
| 3.4 本章小结 | — | 待撰写 |

3.2.1仅概述基础算法及适配问题。详细概率任务建模、目标函数推导和启发式求解原理统一在3.2.2中结合TPS-SAR展开，明确继承理论与实际创新的区别。原拟置于3.2.1的离散模型与物理时间一致性模型对比图调整至3.2.2，具体图号随全文编排确定。

3.2.2 理论完善稿 V2.1 保留五部分结构、式（3-1）至式（3-19）及一组未编号的截断发现时间期望推导（共20组独立展示公式）、图3-3至图3-5占位及算法3-1。图3-3、图3-4待正式绘制，图3-5沿用已有真实仿真图件G4b。

3.2.3 初稿 V1.0 保留五部分结构、式（3-20）至式（3-29）、图3-6至图3-8占位及算法3-2；相关图件正式绘制与全文编号统一在后续完成。正文待复核，不视为定稿。

## 正式算法命名

- TPS-SAR：Time-consistent Probabilistic Search for Maritime SAR，第一项研究的物理时间一致性概率航迹规划方法。
- TAPS-SAR：Time-consistent Adaptive Probabilistic Search for Maritime SAR，两项创新构成的完整算法。

| 原实验标识 | 正式论文名称 |
|---|---|
| ParallelTrack | Parallel Track |
| ASAR_paper | A^SAR（本地复现） |
| ACO_inspired_4 | ACO-inspired |
| C0-4 | TPS-SAR-4 |
| C0-8 / C0（八邻接消融基线） | TPS-SAR-8 |
| Lazy | TPS-SAR-L |
| GateOnly | TPS-SAR-G |
| RescueOnly | TPS-SAR-R |
| FullGated-8 / FullGated | TAPS-SAR |

论文命名不改变已有代码、原始实验标识及实验结果。动态前缀调度和限宽续接为门控选择的不同分支中的条件触发机制，并非串联执行。

## 正文管理约定

- 每个独立写作小节使用一个 UTF-8 Markdown 文件，文件名以章节编号开头，后续修订更新原文件并通过 Git 提交记录保留版本历史。
- 正文仅包含论文正式内容、必要公式、临时文献引用、图表题注及插图占位；写作过程说明与研究证据仍保存在研究素材目录中。
- 暂时沿用素材文献编号 [R#]，待整篇论文定稿时统一参考文献编号和图表编号。
- 仅在用户确认上传后更新相应文件；经明确要求上传的待复核初稿须标明版本和状态，不视为定稿。不修改冻结算法、实验配置及原始结果。

## 研究依据与图件

- [研究素材总目录](../paper_materials/README.md)
- [引言文献索引](../paper_materials/01_introduction/07_references.md)
- [方法素材](../paper_materials/02_methods/README.md)
- [实验素材](../paper_materials/03_experiments/README.md)
- [图件素材](../paper_materials/04_figures/README.md)
- 图3-1：[G1 正式 PDF 图件](../paper_materials/04_figures/01_data_driven/G1/local_r3/G1_task_overview.pdf)，[已有图件题注与归档说明](../paper_materials/04_figures/01_data_driven/G1/thesis_caption_zh.md)。正文采用经复核的新图题。
