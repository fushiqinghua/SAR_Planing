# 第三章第二版论文精修工作区

基于原始论文初稿 [paper_drafts/chapter_03](../paper_drafts/chapter_03/)（paper_writing @ 6fc8621bf81d528390529f8aa7a3c5ce041e8d3f）独立建立。原稿、研究素材、冻结实现和实验结果完整保留。本目录为贡献导向重构稿，逐节人工复核；不视为已定稿或已经按学校模板排版。

## 写作主线

- TPS-SAR：动态概率搜索任务的物理时间一致性建模与基础航迹求解。完整的任务建模及对应A*式基础求解是本文第一项创新，不窄化为八邻接，也不因复用Leeway、概率搜索及A*思想而将实际原创模型与求解机制降格为普通支撑技术。
- TAPS-SAR：时变目标概率场下的发现收益时序感知与自适应航迹优化。保持TPS-SAR的物理任务、目标及评分不变，通过入口门控与两条条件化求解分支优化有限计算预算下的航迹构造。
- 采用[硕士学位论文核心创新点写作与重构指南](https://github.com/fushiqinghua/BOT-SORT-Plus/blob/e7dbcc66d6ecf3bf6017236d9e53559549b67a33/paper_writing/THESIS_WRITING_GUIDE.md)，并结合规划章节的理论建模特点，不机械压缩重要公式。

## 逐节推进

| 章节 | 当前状态 |
|---|---|
| 3.1 引言 | [第二版引言](chapter_03/3.1_introduction.md)，待人工复核 |
| 3.2 总体概述 | [完整方法总体概述](chapter_03/3.2_overall_framework.md)，已接入正式图3-2，完成图文协同精修及学术行文润色，待研究者复核 |
| 3.2.1 A^SAR基础算法与问题分析 | [第二版衔接精修稿](chapter_03/3.2.1_asar_baseline.md)，待人工复核 |
| 3.2.2 TPS-SAR | [第二版贡献导向精修稿](chapter_03/3.2.2_tps_sar.md)，待人工复核 |
| 3.2.3 TAPS-SAR | [第二版学术行文精修稿](chapter_03/3.2.3_taps_sar.md)，待人工复核 |
| 3.3 实验结果与分析 | [完整第二版实验正文](chapter_03/3.3_experiments.md)，3.3.1—3.3.5已由研究者复核通过 |
| 3.4 本章小结 | [第二版本章小结](chapter_03/3.4_summary.md)，待人工复核 |

本轮保留TPS-SAR的式(3-1)～(3-19)、截断发现时间期望推导、算法3-1与原图号3-3～3-5，避免提前修改尚未精修的后续小节交叉引用。总体框架图3-2已接入`figures/`中的正式PNG，矢量PDF用于正式排版；其余已上传方法图将随对应小节接入，原多方向/观测时钟示意的取舍及后续图号仍待统一。实际历史环境仿真图3-5引用已复核G4b原件。3.1、3.3.3及3.3.5已在图件接入后完成正文精修。统一图件版本、原件路径、适用证据及备选图见[第三章图件接入索引](figure_index.md)。细节取舍、原文映射、参数及图件核查见 [复核清单](review_notes.md)。

研究依据：[完整方法素材](../paper_materials/02_methods/01_methods_materials_v2.md)、[两项贡献定位](../paper_materials/01_introduction/12_contribution_framework.md)、[方法证据索引](../paper_materials/02_methods/02_method_evidence_index.md)、[实验素材](../paper_materials/03_experiments/01_experiment_materials_v1.md)。

3.2.1已完成衔接精修：凝练任务背景，补足原离散模型的目标与启发式前缀搜索原理，明确两项研究各自的改进依据。沿用[R4]，采用必要行内数学表达，不新增编号公式或插图；3.2.2既有编号、正文和图件不变。

3.2.3已完成第二版精修，采用方法动机及总体框架＋三项核心机制＋完整算法与凝练复杂度分析的结构。保留式(3-20)～(3-29)、算法3-2及原图3-6～3-8的规划；以发现收益时序差异及搜索资源利用、完整航迹生成问题直接引出方法，4501固定工作量与4601容量诊断的具体数据和过程保留于研究素材及复核清单，不在方法正文罗列。两种求解模式分支及实际预算、状态继承、候选验收条件不变。3.2.1、3.2.2、其他章节正文及原始实验图件保持不变。G15a诊断图暂保留为实验分析备选，方法正文不再罗列研发诊断数据；相应方法图原件已上传`figures/`目录，待在3.2.3精修时接入并统一编号。

## 3.3 实验章节精修

按照研究者确认的贡献导向与学术行文标准，保留原有五节结构、六张表、式3-30/31及五幅真实历史仿真图。先总体性能、再两项核心改进、再机制归因与典型航迹，最后在3.3.5末尾独立讨论性能取舍和适用范围。保留全部表格、H2/H4完整日期结果与未通过预设整体门槛的事实，不以精选正例代替完整实验；新增简明模型一致性验证说明，实验计费及统计口径按原记录区分。原始结果不改动，详见[实验精修复核](experiment_review_notes.md)。

- [3.3 总述](chapter_03/3.3_experiments.md)
- [3.3.1 实验环境与评价指标](chapter_03/3.3.1_experimental_setup.md)
- [3.3.2 算法总体性能对比](chapter_03/3.3.2_overall_comparison.md)
- [3.3.3 核心改进消融](chapter_03/3.3.3_core_ablation.md)
- [3.3.4 自适应机制消融](chapter_03/3.3.4_mechanism_ablation.md)
- [3.3.5 航迹可视化及实验结果讨论](chapter_03/3.3.5_trajectory_visualization.md)

## 全章首尾衔接与合稿状态

第二版全部正文已写成。3.1、3.2总体概述及3.4依据已形成的两项核心方法和研究者复核通过的实验结果统一撰写；重点介绍研究贡献、方法体系与已验证效果，不重复3.3末尾的适用边界讨论。图3-2已接入正式总体框架图，3.2按分图(a)/(b)说明任务建模、基础求解、初始模式选择、条件化优化和统一回放输出。最新一轮依据研究者意见理顺段落衔接，减少“研究层次”及连续机制罗列的表达，补足累计未发现概率质量目标与发现时效性的联系；技术关系与图源不变，修改稿待研究者复核。3.1继续引用原G1图件。本轮未修改3.2.1—3.2.3及3.3正文，复核状态以上表为准。其余方法图接入、引用编号与全章PDF排版仍待后续统一核验。

### 正文合稿顺序

- [3.1_introduction.md](chapter_03/3.1_introduction.md)
- [3.2_overall_framework.md](chapter_03/3.2_overall_framework.md)
- [3.2.1_asar_baseline.md](chapter_03/3.2.1_asar_baseline.md)
- [3.2.2_tps_sar.md](chapter_03/3.2.2_tps_sar.md)
- [3.2.3_taps_sar.md](chapter_03/3.2.3_taps_sar.md)
- [3.3_experiments.md](chapter_03/3.3_experiments.md)
- [3.3.1_experimental_setup.md](chapter_03/3.3.1_experimental_setup.md)
- [3.3.2_overall_comparison.md](chapter_03/3.3.2_overall_comparison.md)
- [3.3.3_core_ablation.md](chapter_03/3.3.3_core_ablation.md)
- [3.3.4_mechanism_ablation.md](chapter_03/3.3.4_mechanism_ablation.md)
- [3.3.5_trajectory_visualization.md](chapter_03/3.3.5_trajectory_visualization.md)
- [3.4_summary.md](chapter_03/3.4_summary.md)
