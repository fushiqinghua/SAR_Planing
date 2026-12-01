# 第三章图件接入索引

本索引服务第三章第二版逐节精修。已接入的数据图沿用`paper_materials/04_figures/01_data_driven/`中的原始版本，方法图采用研究者上传至`paper_drafts_v2/figures/`的正式文件。Markdown嵌入PNG，正式排版优先采用对应矢量PDF。早期七张数据图的接入基点为`5254e009cd864d272a6683cac41acfb5618e7590`；图3-2已于前轮接入，该轮已实际读取其PNG与PDF并核对分图、标签和正文对应关系。本轮仅润色3.2的学术行文，继续沿用同一图源、图题及图号，正文待研究者复核。

## 已接入正文

| 图号 | 对应正文 | PNG原图 | 正式排版PDF | 图件内容 |
|---|---|---|---|---|
| 图3-1 | [3.1](chapter_03/3.1_introduction.md) | [G1_task_overview.png](../paper_materials/04_figures/01_data_driven/G1/local_r3/G1_task_overview.png) | [PDF](../paper_materials/04_figures/01_data_driven/G1/local_r3/G1_task_overview.pdf) | 预漂移、初始概率场、八邻接仿真航迹与公共观测时钟 |
| 图3-2 | [3.2](chapter_03/3.2_overall_framework.md) | [Fig3-2总体框架PNG](figures/Fig3-2_TAPS-SAR_总体框架_高清.png) | [PDF](figures/Fig3-2_TAPS-SAR_总体框架_矢量版.pdf) | (a) TPS-SAR物理时间一致性任务建模与基础求解；(b) 共享模型和规则下的收益时序感知、条件化优化与统一回放输出 |
| 图3-5 | [3.2.2（3）](chapter_03/3.2.2_tps_sar.md) | [G4b_probability_evolution.png](../paper_materials/04_figures/01_data_driven/G4b/local_r3/G4b_probability_evolution.png) | [PDF](../paper_materials/04_figures/01_data_driven/G4b/local_r3/G4b_probability_evolution.pdf) | 同一航迹下第0、5、19、49次观测状态及全局未发现质量 |
| 图3-9 | [3.3.3（1）](chapter_03/3.3.3_core_ablation.md) | [G14a_H2_single_panel.png](../paper_materials/04_figures/01_data_driven/G14a/local_r3/G14a_H2_single_panel.png) | [PDF](../paper_materials/04_figures/01_data_driven/G14a/local_r3/G14a_H2_single_panel.pdf) | H2完整六日期与两种覆盖代理，保留0.5%门槛 |
| 图3-10 | [3.3.3（2）](chapter_03/3.3.3_core_ablation.md) | [G14a_H4_single_panel.png](../paper_materials/04_figures/01_data_driven/G14a/local_r3/G14a_H4_single_panel.png) | [PDF](../paper_materials/04_figures/01_data_driven/G14a/local_r3/G14a_H4_single_panel.pdf) | H4完整六日期，保留持平、负向和未通过筛选结论 |
| 图3-11 | [3.3.5（1）](chapter_03/3.3.5_trajectory_visualization.md) | [G13a_trajectory_k16.png](../paper_materials/04_figures/01_data_driven/G13a/local_r1/G13a_trajectory_k16.png) | [PDF](../paper_materials/04_figures/01_data_driven/G13a/local_r1/G13a_trajectory_k16.pdf) | 3301/3302第16次观测后的航迹和未发现概率场及完整Pd曲线 |
| 图3-12 | [3.3.5（2）](chapter_03/3.3.5_trajectory_visualization.md) | [G16_5401_routes.png](../paper_materials/04_figures/01_data_driven/G16/local_r2/G16_5401_routes.png) | [PDF](../paper_materials/04_figures/01_data_driven/G16/local_r2/G16_5401_routes.pdf) | 5401完整航迹，共用CST初始概率场（不是搜索后概率场） |
| 图3-13 | [3.3.5（2）](chapter_03/3.3.5_trajectory_visualization.md) | [G16_5401_pd.png](../paper_materials/04_figures/01_data_driven/G16/local_r2/G16_5401_pd.png) | [PDF](../paper_materials/04_figures/01_data_driven/G16/local_r2/G16_5401_pd.pdf) | 5401同一代表航迹的预测发现概率曲线及首次正预测收益 |

### 图源版本与题注

- [G1正式题注](../paper_materials/04_figures/01_data_driven/G1/thesis_caption_zh.md)、[G4b正式题注](../paper_materials/04_figures/01_data_driven/G4b/thesis_caption_zh.md)、[G14a正式题注](../paper_materials/04_figures/01_data_driven/G14a/thesis_caption_zh.md)、[G13a正式题注](../paper_materials/04_figures/01_data_driven/G13a/thesis_caption_zh.md)、[G16题注及核验](../paper_materials/04_figures/01_data_driven/G16/README.md)。
- 图内旧名称：C0-4=TPS-SAR-4，C0/C0-8=TPS-SAR-8（当前对应八邻接实验），Lazy=TPS-SAR-L，FullGated/FullGated-8=TAPS-SAR。原图保持不变；最终如需统一图内名称，应另存新版本并复核，不覆盖冻结原件。
- 图3-5原图中的“特殊质量”即不可搜索未发现概率质量；图3-10的−0.2/0.0横轴标签较近，正式排版时检查字号及间距；图3-12底图是CST初始概率场，星号为首次正预测收益位置，不是真实发现事件。图3-11和图3-5较高，版芯排版时检查实际整栏高度。

## 方法图原件与正文接入状态

五张核心方法图原件已上传至[figures目录](figures/)。图3-2已正式接入，其余图件随对应小节逐步接入。此前三张方法图的归档来源与完整性记录保留于[历史归档索引](../paper_materials/04_figures/02_schematic/formal/README.md)和[manifest](../paper_materials/04_figures/02_schematic/formal/manifest.json)；当前正文使用下表指定的已上传版本。

| 最新确认图号 | 图件 | 对应正文 | 原件与接入状态 |
|---|---|---|---|
| 图3-2 | TAPS-SAR自适应概率航迹规划方法总体框架 | 3.2，图3-2 | PNG/PDF已上传并接入；本轮正文待研究者复核；当前figures目录尚未见PPTX |
| 图3-3 | TPS-SAR概率航迹规划方法总体框架 | 3.2.2，图3-3 | PPTX/PDF/PNG已上传，待本节精修时接入 |
| 图3-4 | TAPS-SAR发现收益时序感知与自适应航迹优化框架 | 3.2.3，正文旧图3-6 | 布局修复版PPTX/PDF/PNG已上传，待接入与编号协调 |
| 图3-7 | 动态前缀调度机制示意图 | 3.2.3，图3-7 | 最新微调版PPTX/PDF/PNG已上传，待本节精修时接入 |
| 图3-8 | 多前缀限宽续接机制示意图 | 3.2.3，图3-8 | 可编辑PPTX、矢量PDF和PNG已上传，待本节精修时接入 |

研究者已明确当前图3-4是第二项创新TAPS-SAR方法图；第二版正文旧图3-4为运动/观测耦合示意，旧图3-6才对应该TAPS-SAR方法图。此编号冲突将在3.2.2与3.2.3对应轮次处理。本轮仅接入图3-2，不调整后续图号。此前错位的运动/观测时钟图不作为当前图3-4使用。

## 后续图件衔接事项

| 对象 | 后续处理 |
|---|---|
| 图3-2 | 补齐当前figures目录中的可编辑PPTX，PNG/PDF及正文接入已完成 |
| 图3-3 | 在3.2.2精修时接入，并对齐状态表示、物理时间模型与基础求解流程 |
| 原正文图3-4 | 结合3.2.2正文确定运动/观测耦合示意的取舍与最终图号 |
| 当前图3-4／原正文图3-6 | 将TAPS-SAR框架接入3.2.3，并协调首次引用、图题及后续编号 |
| 图3-7、图3-8 | 在3.2.3精修时接入，核对互斥分支、启用条件与局部机制解释 |
| 全章 | 合稿时按首次引用顺序统一最终图号、交叉引用和版面 |

## 可按需要复用的补充图件（暂不增加正式正文图号）

| 推荐位置 | 现有图件 | 用途与取舍 |
|---|---|---|
| 3.2.3方法动机 | [G15a_4501_fixed_work](../paper_materials/04_figures/01_data_driven/G15a/local_r1/G15a_4501_fixed_work.pdf) | 固定32768次有效展开的无益前沿扩张诊断，非30秒正式成绩；3.2.3学术行文精修仅阐述研究结论与方法动机，诊断数值和图件保留为实验分析或附录备选 |
| 3.3.4机制消融 | [G15a_4501_ablation_resources](../paper_materials/04_figures/01_data_driven/G15a/local_r1/G15a_4501_ablation_resources.pdf)、[G15a_4601_ablation_quality](../paper_materials/04_figures/01_data_driven/G15a/local_r1/G15a_4601_ablation_quality.pdf) | 30秒五臂消融的资源与质量证据；与表3-5/3-6部分重复，可择优替代而非全量叠加 |
| 3.3.3/3.3.4补充分析 | [G15a_H4_resources](../paper_materials/04_figures/01_data_driven/G15a/local_r1/G15a_H4_resources.pdf)、[G14a_H4_limitations](../paper_materials/04_figures/01_data_driven/G14a/local_r2/G14a_H4_limitations.pdf) | H4资源取舍与终点Pd风险；与完整六日期图配合，不用精选正例替代全体 |
| 3.3.5/附录 | [G13a_trajectory_k49](../paper_materials/04_figures/01_data_driven/G13a/local_r1/G13a_trajectory_k49.pdf) | 与图3-11同两实例的完整航迹，避免正文重复 |
| 3.3.4/附录 | [G16_4601_routes](../paper_materials/04_figures/01_data_driven/G16/local_r2/G16_4601_routes.pdf)、[G16_4601_pd](../paper_materials/04_figures/01_data_driven/G16/local_r2/G16_4601_pd.pdf) | 已见开发实例的续接收益，与H4独立5401区分；4601首次正预测收益更晚，主要改善来自中后段 |
| 3.3.3备选 | [G14a_H4_positive](../paper_materials/04_figures/01_data_driven/G14a/local_r2/G14a_H4_positive.pdf) | 只用于已注明的典型正例分析，不替代图3-10完整统计 |

上述备选文件已核对存在及归档说明，尚未逐张重新目视检查，后续若正式选用则再核验。当前仅接入原稿中已有明确对应位置的图件，保留章节精修的独立性。
