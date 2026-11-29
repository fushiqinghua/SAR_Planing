# 航迹规划章节图表素材清单 v2

> 第四部分：学位论文图表与可视化素材。与 `paper_materials/01_introduction/`、`02_methods/`、`03_experiments/` 衔接。沿用已讨论的 G1–G17、T1–T6 编号；分类用 D/S/P 标签，不另起一套互相冲突的图号。最终论文编号在排版时确定。本轮为目录和设计稿整理，尚未提交正式图件或修改仓库。
>
> 核验版本：论文素材与历史结果 `paper_writing` @ `645340f2e12c2c7d8e2a2bfed9be9d625cef5e8b`；总体补充对照 `overall-comparison-20261129` @ `2d56a2fd765c2428f1cb92a1920e6afe9e005f51`。后者输出目录目前仅有 README，不能填入总体主表新成绩。

## 1. 图表组织与原 A^SAR 的对应

参考 Mugford & Gammell, *A^SAR: ε-Optimal Graph Search for Minimum Expected-Detection-Time Paths with Path Budget Constraints for Search and Rescue (SAR)*, arXiv:2511.10792v2（2026-02-27），[原论文 HTML](https://arxiv.org/html/2511.10792v2)。借鉴图表的论证角色，不复制图面、原作者数据或实飞照片。

| 原论文图表 | 本论文对应图 | 采用的组织思想与差异 |
|---|---|---|
| Fig.1 现场试验与漂移/路径总览 | G1 | 真实历史风流驱动的仿真任务总览；无实飞/GPS真值冒充现场验证 |
| Fig.2 toy 概率状态演化 | G4a，G4b | 先用可核算的简化例子解释概率递推，再用真实历史仿真展示时序演化 |
| Fig.3 总体性能 | G10、G11、G12、G14 | 统一墙钟对照、日期级配对；不将目标归一到未知全局最优值 |
| Fig.4 粒子及同阶段航迹对比 | G1、G13、G16 | 同物理时刻并列航迹及相应概率图；不是简单对齐第n个航点 |
| Table I 场景配置 | T1 | 真实历史数据、对象、网格、观测及两类时间 |
| Table II 求解效率 | G15、T6 | 同一执行协议下的时间、内存、OPEN与交付；不将 ε 当作本方法已认证最优性 |

## 2. 三种制作身份

- **D：数据驱动**。已有冻结粒子、路线、CSV/JSON支撑。使用 Python/Matplotlib/矢量工具读取数据并绘制，数值和轨迹可回溯。这里的“真实”指真实历史环境下的仿真，不是人体实测、现场飞行或真实GPS轨迹。
- **S：原创机制示意**。结构、箭头、公式、几何和构造示例由实际方法决定。可使用矢量绘图或程序生成。图注明确“示意”；toy数值必须由给定公式计算，不用模型随机生成结果。不得将示意图当实验证据。
- **P：待实验**。依赖总体对照 MAIN/WARM 的正式有效结果。可预设排版与读取接口，数据缺失时禁止填估计值、模拟结果或虚构占位曲线。

同一编号如包含不同身份，用 a/b 后缀分别出图；不能把历史不同协议的结果与新主表画在同一排名图中。原讨论中的 R 类对应 D，S 类保持 S，P 类保持 P；G 编号作为唯一工作编号。

## 3. 完整清单

路径缩写（以下均相对 `asar_repro/`）：

- `H2` = `outputs/eight_neighbor_h2_20261127/local_r2/`
- `H3D` = `outputs/p2_h3_frontier_diagnostic/results/local_r1/analysis_final/`
- `H3G` = `outputs/p2_h3_gated_30s/results/local_r1/`
- `H4` = `outputs/second_innovation_h4_20261129/local_r1/`
- `H4R` = `H4/reports/20261129T040008278524Z/`
- `ABL` = `outputs/second_innovation_h4_ablation_20261129/local_r1/`
- `ABLR` = `ABL/reports/20261129T043849325707Z/`
- `MAIN/WARM` = `outputs/overall_comparison_20261129/local_rN/reports/<timestamp>/`（实际有效执行目录确定后填写，不代表文件已生成）。

| 编号 | 图题（暂定） | 身份 | 内容、证据入口 | 优先级/当前状态 |
|---|---|---|---|---|
| G1 | 真实历史环境下的目标漂移预测与无人机概率搜索任务总览 | D | H2 Lake 3101：输入NPZ、配置、八邻接代表航迹；LKP→CST→H | A；首批详细设计，NPZ文件存在，待本地读取制图 |
| G2 | 连续搜救过程到时变概率搜索任务的建模映射 | S | 外生漂移→观测时钟→状态/权重→J/Pd；见方法v2 | B；可画 |
| G3 | 原离散 A^SAR 与物理时间一致模型及基础求解对比 | S | 原论文III/IV-B、MODEL.md、search.py、physical_refinement.py | A；首批详细设计 |
| G4a | 搜索推进与未发现概率质量递推的构造示例 | S | 公式与可重复小图；参考原Fig.2 | A；待定义并计算toy |
| G4b | 真实历史仿真中概率分布随同一航迹演化 | D | H2 3101或3301，k=0/5/19/49，逐ID观测回放 | A；数据具备，需生成逐tick后验 |
| G5 | 四/八邻接动作、变时长航段和边内观测 | S | 正交d/v、对角√2d/v、共同t_k；末边H截断 | A；与G3局部几何合并或独立放大 |
| G6 | 第一项物理化概率航迹规划完整框架 | S | 环境输入→统一模型→A*式前缀→完整回放 | A；已有Mermaid草稿，待矢量化 |
| G7 | FullGated 自适应门控、调度与受限前缀续接框架 | S | gated_solver.py、physical_lazy_prefix.py、physical_progress_prefix.py | A；首批详细设计 |
| G8a | FullGated 固定墙钟预算下的检查与续接时序 | S | 5/18s为内层名义检查点；侧路串行计费；示意非实测时间轴 | B；可画 |
| G8b | 困难实例的实际候选生成及搜索进展记录 | D | H3G 4601、H4 5401，raw solver历史/检查/波次日志 | B；待逐字段提取，日志稀疏不插值成连续轨迹 |
| G9 | MAIN 与 WARM 两种公平对照计费协议 | S | overall-comparison 分支 PROTOCOL.md/config | A；首批详细设计，非成绩图 |
| G10 | 六种规划方法的累计未发现质量总体比较 | P | MAIN overall_table.csv、seed_representatives.csv | A；待完整有效结果 |
| G11 | 六种方法的终点累计发现概率比较 | P | MAIN同一J中位路线Pd；地区分组 | A；待有效结果，可与G10合图 |
| G12 | ASAR→C0-4→C0-8→FullGated-8 递进收益 | P | MAIN/WARM独立 paired_seed.csv、date_pairs.csv | A；待有效结果，不预设正收益 |
| G13a | 第一项四/八邻接真实历史仿真航迹对比 | D | H2 Lake 3301/3302，代表run、粒子及survival | A；已有证据，先画同钟四/八对照 |
| G13b | 六种方法的代表性完整航迹并列 | P | MAIN同一实例、同一物理时刻、同输入，按J中位代表路线 | A；待新主表 |
| G14a | H2/H4 已完成的新日期相对J收益 | D | H2 date_comparison.csv、H4R date_pairs.csv，各自独立面板 | A；H2 6/6达0.5%，H4 2/6达0.1%未过总体门槛 |
| G14b | 总体补充对照的日期级配对收益分布 | P | MAIN/WARM date_pairs.csv | B；待有效结果 |
| G15a | OPEN扩张、内存与五臂消融的机制证据 | D | H3D fixed_work.csv、capacity_4601.csv；ABLR runs.csv | A；固定展开、120s诊断、30s消融分别绘制 |
| G15b | 总体对照的计算时间/内存/OPEN | P | MAIN/WARM runs.csv、overall_table.csv | B；待结果；无意义的OPEN为空值 |
| G16 | 受限续接的典型收益及实际概率曲线 | D | H3 4601、H4 5401，原路线与H4R survival_differences.csv | A；已有数据，区分已见消融与独立H4单seed |
| G17a | FullGated 相对 Lazy 的局限性案例 | D | H4 5402、5601 的配对路线/概率曲线；相对C0持平也保留 | A；已有证据，不作因果过度解释 |
| G17b | 目标漂移出搜索区域的困难案例 | D | H2 Hudson 4201/4202 mass_audit.json与粒子/路线 | B；保留域外、陆地、失活、未知质量 |

A = 优先主文或核心材料；B = 支撑性图或可合并图。没有必要在最终论文全部独立放置：G2/G6可合并，G3/G5可合并，G10/G11、G14a/G15a可合理组合，G17可放在局限性分析或附录。不要因版面压缩而删去不利日期。

## 4. 表格清单

| 编号 | 表题 | 身份 | 数据与说明 |
|---|---|---|---|
| T1 | 搜救仿真场景与参数设置 | D | H2/H4 request/metadata；Lake PIW-2，Hudson救生筏；H与30s规划预算分列 |
| T2 | A^SAR、复现基线及改进方法关系 | S | 文献与方法源码；说明继承、扩展、最优性边界 |
| T3 | 六种方法的统一端到端总体性能主表 | P | MAIN overall_table.csv；地区内J、跨地区J/K，Pd、相对收益和资源 |
| T4a | H2 四/八邻接对比与覆盖敏感性 | D | H2 summary.json/seed_comparison.csv；不是原ASAR整套改进对照 |
| T4b | 三层算法的统一递进对比 | P | MAIN/WARM 各自独立；ASAR_paper→C0-4→C0-8→FullGated |
| T5 | 第二项五臂机制消融 | D | ABLR runs.csv/seed_pairs.csv；5实例×5臂×3重复 |
| T6a | 已有计算诊断与资源对比 | D | H3D/H4R/ABLR 各按原协议分表 |
| T6b | 六方法计算效率与资源开销 | P | MAIN/WARM 同预算，非图搜索方法OPEN列为“—” |

## 5. 真实结果图制作通用规则

1. 固定源版本、实例ID、UTC、粒子seed、模型、footprint、邻接、实验预算、代表运行ID；从原manifest检查NPZ和结果记录哈希。每张数据图都附同名 `provenance.json`，记录输入、原始证据链接、脚本版本、参数和输出文件哈希。
2. 使用原AEQD投影（CSP为中心，WGS84，米），不以经纬度差直接作平面距离；坐标轴注明 East/North，相同对照统一范围、等比例坐标、网格和色条。底图可选，但使用真实可复核岸线及来源许可；若无底图数据，使用清楚标注的局部米制坐标图。
3. `raw_time_utc/raw_lon/raw_lat/raw_status/raw_land_binary_mask` 用于预漂移原生帧；`time_utc/lon/lat/cell_ids/initial_weights/trajectory_id` 用于规划时钟。按ID与UTC匹配，不能将 native 帧下标当观测 tick。
4. 初始/外生未搜索概率质量使用初始权重，后验未发现质量根据对应路线的实际命中记录递推；不对未发现质量重新归一化。两种概率含义不可共享错误的图例。不能用KDE/插值热图冒充算法的网格概率输入；如为辅助视觉平滑，单独注明。
5. 每个tick的覆盖仅对 `searchable` 粒子；特殊状态质量保留、单独标注。避免将域外粒子用裁剪隐藏后称为总概率为1。真实命中按 `sensed_particle_indices` 与 `sensed_trajectory_ids` 核验。
6. 航迹使用实际 `segments.start_xy/actual_end_xy` 以及观测 `aircraft_xy`；最后截断边不能直接连接至尚未到达的计划格心。比较固定物理时刻，而非不同连接度的相同航点序号。
7. 统计：按每seed三次J取中位对应同一路线的Pd；资源中位单独取。日期由两seed的相对收益中位汇总；不把计时重复当独立海况。不同地区绝对J不直接平均，跨地区用J/K或配对相对值。保留负值、持平、失败；H2/H4门槛及状态各自注明。
8. 真实结果不由生成式图像创作；所有公式/示意与实验结果明确区分。任何缺少数据或证据冲突的图先标记blocked，不补造点、线、气象箭头或统计数据。

## 6. 统一视觉与交付约定

| 项目 | 设计规范 |
|---|---|
| 版面 | 适配毕业论文整栏，建议全宽约160–170mm（最终以学校模板版芯为准）；组合图有(a)(b)(c)及简短标题；版式尽量一致 |
| 文字 | 中文宋体/思源宋体一类清晰字体，英文及数字Times New Roman或相容字体；公式LaTeX；缩放到最终版面后8–10pt可辨；无复杂阴影和3D柱 |
| 方法色 | ASAR灰 `#606B77`；PT灰虚线 `#9AA3AC`；ACO紫 `#8066A2`；C0-4蓝灰 `#52758C`；C0-8深蓝 `#28649C`；FullGated橙红 `#C75B39`；Lazy使用紫/点划线，和ACO同图时需另外区分 |
| 模型/语义色 | 外生粒子浅灰/青蓝、概率质量单调序列色（如Blues）、不可搜索状态灰；绿色只表示已通过具体检查而非所有优化均胜出；不同方法另加线型/点形，保证灰度打印可读 |
| 真实概率色条 | 共同归一范围及单位“每格未发现概率质量”或“未搜索概率质量”；不混用颜色与概率密度；实际零显示为白或浅色 |
| 计算/物理时钟 | t 或 t_k 为物理飞行，τ 或 c 为计算墙钟；两者单独轴、单位和色标 |
| 输出 | PDF/SVG矢量原件 + 300/600dpi PNG预览 + 生成脚本/配置 + provenance.json；实际图件生成阶段再做导出质量检查 |
| 题注 | 一句说明图表达的问题，再说明数据/参数和对照条件；机制图写“示意”，数据图写“历史环境重建仿真”，不把作者实飞结果移植进本文 |

## 7. 制作排期与仓库建议

第一批：本轮设计 G1、G3、G7、G9；其中 G1 直接读取真实档案，G3/G7/G9 原创矢量绘图。详细稿见 `01_G1_G3_G7_G9_详细设计稿.md`。

第二批：G4a/G4b、G13a、G14a、G15a、G16/G17、T1/T2/T4a/T5/T6a；优先真实结果和有辨识力的案例，不依赖新总体实验。

第三批：总体对照达到协议的有效性门槛后，制作 G10/G11/G12/G13b/G14b/G15b、T3/T4b/T6b。输出目录在核对报告后锁定；保留 MAIN/WARM 独立身份，不能替换 H4 原失败判定。

建议确认后在 `paper_writing` 创建：

```text
paper_materials/04_figures/
  README.md
  00_figure_catalog_v2.md
  01_G1_G3_G7_G9_design_briefs.md
  01_data_driven/          # 已有数据图与来源
  02_schematic/            # 原创示意与可编辑源
  03_overall_comparison/   # 尚待实验结果
  04_tables/
  plot_scripts/
```

不要为尚未生成的文件创建假PNG/PDF；各目录可先用 README 登记待办。原冻结数据目录保持只读引用，不复制或覆盖原实验。当前仅本地目录/设计素材，未同步仓库。
