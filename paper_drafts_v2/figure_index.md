# 第三章图件接入索引

基点：`5254e009cd864d272a6683cac41acfb5618e7590`。本索引服务第二版逐节精修。采用已有素材目录的原始文件作为唯一图源，Markdown嵌入PNG，正式排版优先采用对应矢量PDF；不重复存储图片。以下七张PNG均已直接读取并与题注、当前正文及原图版本核对。未重新生成实验或实际排版。

## 已接入正文

| 图号 | 对应正文 | PNG原图 | 正式排版PDF | 图件内容 |
|---|---|---|---|---|
| 图3-1 | [3.1](chapter_03/3.1_introduction.md) | [G1_task_overview.png](../paper_materials/04_figures/01_data_driven/G1/local_r3/G1_task_overview.png) | [PDF](../paper_materials/04_figures/01_data_driven/G1/local_r3/G1_task_overview.pdf) | 预漂移、初始概率场、八邻接仿真航迹与公共观测时钟 |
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

## 已复核方法图（原件待补传）

三张方法图已由研究者复核通过。原件及完整性指纹已整理，见[正式方法图归档索引](../paper_materials/04_figures/02_schematic/formal/README.md)与[manifest](../paper_materials/04_figures/02_schematic/formal/manifest.json)。本次仅提交归档记录，二进制补传后再接入正式正文。

| 最新确认图号 | 图件 | 对应正文旧图号 | 状态 |
|---|---|---|---|
| 图3-2 | TAPS-SAR自适应概率航迹规划方法总体框架 | 图3-2 | 已复核，二进制待补传 |
| 图3-3 | TPS-SAR概率航迹规划方法总体框架 | 图3-3 | 已复核，二进制待补传 |
| 图3-4 | TAPS-SAR发现收益时序感知与自适应航迹优化框架 | 图3-6 | 已复核，二进制待补传 |

注意：研究者最新明确图3-4是第二项创新TAPS-SAR方法图，原第二版正文图3-4为运动/观测耦合示意，原图3-6才是该TAPS-SAR图。后续按统一图文安排调整编号；本轮不修改正文。此前错位的运动/观测时钟图不纳入已复核归档。

## 待完成及编号协调的核心图件

| 暂定图号 | 内容 | 状态 |
|---|---|---|
| 3-2 | TAPS-SAR自适应概率航迹规划方法总体框架 | 已复核；待原件补传与插图接入 |
| 3-3 | TPS-SAR总体框架 | 已复核；待原件补传与插图接入 |
| 原3-4 | 多方向变时长运动与公共观测时钟 | 非本轮确认的图3-4；待决定图件取舍及统一编号 |
| 原3-6 | TAPS-SAR门控与自适应航迹优化框架 | 最新确认编号为3-4；已复核，待原件补传 |
| 3-7 | 动态前缀调度机制 | 原稿占位，待绘制 |
| 3-8 | 多前缀限宽续接机制 | 原稿占位，待绘制 |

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
