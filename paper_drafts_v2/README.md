# 第三章第二版论文精修工作区

基于原始论文初稿 [paper_drafts/chapter_03](../paper_drafts/chapter_03/)（paper_writing @ 6fc8621bf81d528390529f8aa7a3c5ce041e8d3f）独立建立。原稿、研究素材、冻结实现和实验结果完整保留。本目录为贡献导向重构稿，逐节人工复核；不视为已定稿或已经按学校模板排版。

## 写作主线

- TPS-SAR：动态概率搜索任务的物理时间一致性建模与基础航迹求解。完整的任务建模及对应A*式基础求解是本文第一项创新，不窄化为八邻接，也不因复用Leeway、概率搜索及A*思想而将实际原创模型与求解机制降格为普通支撑技术。
- TAPS-SAR：时变目标概率场下的发现收益时序感知与自适应航迹优化。保持TPS-SAR的物理任务、目标及评分不变，通过入口门控与两条条件化求解分支优化有限计算预算下的航迹构造。
- 采用[硕士学位论文核心创新点写作与重构指南](https://github.com/fushiqinghua/BOT-SORT-Plus/blob/e7dbcc66d6ecf3bf6017236d9e53559549b67a33/paper_writing/THESIS_WRITING_GUIDE.md)，并结合规划章节的理论建模特点，不机械压缩重要公式。

## 逐节推进

| 章节 | 当前状态 |
|---|---|
| 3.1 引言 | [原稿图件接入版](chapter_03/3.1_introduction.md)，待方法、实验定型后统一凝练 |
| 3.2 总体概述 | 待撰写，突出两项研究递进关系 |
| 3.2.1 A^SAR基础算法与问题分析 | [第二版衔接精修稿](chapter_03/3.2.1_asar_baseline.md)，待人工复核 |
| 3.2.2 TPS-SAR | [第二版贡献导向精修稿](chapter_03/3.2.2_tps_sar.md)，待人工复核 |
| 3.2.3 TAPS-SAR | 待精修 |
| 3.3 实验结果与分析 | [3.3.3核心改进消融](chapter_03/3.3.3_core_ablation.md)、[3.3.5航迹可视化](chapter_03/3.3.5_trajectory_visualization.md)已接入正式图件，正文待证据驱动精修；其他小节待迁移 |
| 3.4 本章小结 | 待统一撰写 |

本轮保留TPS-SAR的式(3-1)～(3-19)、截断发现时间期望推导、算法3-1与原图号3-3～3-5，避免提前修改尚未精修的后续小节交叉引用。总体框架图及多方向/观测时钟耦合示意图仍待正式绘制归档；实际历史环境仿真图3-5引用已复核G4b原件。本轮另将已有图件直接接入3.1、3.3.3及3.3.5的原稿工作副本，仅修改插图及必要图文衔接，不视为这些小节已经完成精修。统一图件版本、原件路径、适用证据及备选图见[第三章图件接入索引](figure_index.md)。细节取舍、原文映射、参数及图件核查见 [复核清单](review_notes.md)。

研究依据：[完整方法素材](../paper_materials/02_methods/01_methods_materials_v2.md)、[两项贡献定位](../paper_materials/01_introduction/12_contribution_framework.md)、[方法证据索引](../paper_materials/02_methods/02_method_evidence_index.md)、[实验素材](../paper_materials/03_experiments/01_experiment_materials_v1.md)。

3.2.1已完成衔接精修：凝练任务背景，补足原离散模型的目标与启发式前缀搜索原理，明确两项研究各自的改进依据。沿用[R4]，采用必要行内数学表达，不新增编号公式或插图；3.2.2既有编号、正文和图件不变。
