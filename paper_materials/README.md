# 海上搜救无人机概率路径规划：毕业论文素材工作区

**写作分支**：paper_writing（从 `eight-neighbor-rolling-pilot-20261128` 提交 `38d60b2030cded3334d2062201104d93dd13823d` 分出）。本分支用于**整理和撰写**，不得在素材提交中修改冻结求解器、原始结果或来源数据。

**已完成主题**：`01_introduction/`（引言第三版）、`02_methods/`（具体方法素材 v2）与 `03_experiments/`（实验结果与分析素材 v1）。引言按“现实任务→研究痛点→科学问题→现有研究定位→两项创新点→实验依据”组织；方法素材按“原 A^SAR 及 Baseline v1.1→任务建模与物理化基础求解 C0→自适应求解优化 FullGated”组织。本分支内文稿均为可进一步修改的**素材/初稿**，不表示真实实飞、最优性认证或跨所有日期性能已得到验证。第三创新点尚未确定，不在当前文稿中虚构。

## 文件组织

| 路径 | 作用 | 使用建议 |
|---|---|---|
| `01_introduction/README.md` | 第一部分总览与写作路线 | 新 session 首先读 |
| `01_introduction/01_context_and_problem.md` | 场景、约束、现实难题、科学问题 | 组建研究背景和动机 |
| `01_introduction/02_research_positioning.md` | 文献脉络及与 A^SAR 的准确区别 | 整理国内外研究现状 |
| `01_introduction/03_introduction_draft.md` / `11_introduction_draft_v2.md` | 第一、第二版历史初稿 | 仅回溯 |
| `01_introduction/04_math_and_examples.md` | 引言层面的关键公式、思维实验和解释 | 图文互补，后续方法章可扩展 |
| `01_introduction/05_figure_briefs.md` | 问题示意图、机制图、证据图的学术风格设计稿 | 后续再正式绘制 |
| `01_introduction/06_evidence_index.md` | 代码/实验/结果/负结论/证据等级索引 | 引言中的每个事实都可回查 |
| `01_introduction/07_references.md` | 经原始来源核对的参考文献、链接与用途 | 后续统一参考文献格式 |
| `01_introduction/08_next_session_handoff.md` | 写作边界、正文改写流程及下一 session 交接 | 新 session 直接复用 |
| `01_introduction/12_contribution_framework.md` | 最新任务建模与基础求解—搜索优化框架 | 优先阅读 |
| `01_introduction/13_introduction_draft_v3.md` | 第三版引言正文底稿 | 当前写作依据 |
| `01_introduction/14_framework_diagrams.md` | 总体框架与第一项求解流程图稿 | Mermaid 源码，后续矢量绘制 |
| `02_methods/README.md` | 第二部分总览、阅读路线与版本说明 | 方法写作入口 |
| `02_methods/01_methods_materials_v2.md` | 已确认的完整方法素材 v2（1154 行），含 A^SAR 基线、两项改进、公式、伪代码与图稿 | 当前方法底稿 |
| `02_methods/02_method_evidence_index.md` | 方法论点与冻结源码、诊断、消融及日期结果索引 | 核验方法与实验 |
| `02_methods/03_writing_handoff.md` | 论文方法章节写作交接及适用边界 | 下一会话直接复用 |
| `03_experiments/README.md` | 实验素材总览、章节导航、版本指纹 | 实验写作入口 |
| `03_experiments/01_experiment_materials_v1.md` | 完整800行实验素材，含22张编号数据表、H2/H3/H4与10类图稿设计 | 当前实验底稿 |
| `03_experiments/02_experiment_evidence_index.md` | 科学问题—原始证据—结论及绘图快捷索引 | 核查数据与结论 |
| `03_experiments/03_writing_handoff.md` | 实验章节交接、总体性能主表待补充对照需求 | 下一批实验设计入口 |

| `04_figures/README.md` | 图表目录、首批设计、生成入口 | 图表制作入口 |
| `04_figures/00_figure_catalog_v2.md` | G1–G17、T1–T6 的 D/S/P 分类与来源 | 当前图表清单 |
| `04_figures/01_G1_G3_G7_G9_design_briefs.md` | 四张首批图的详细设计、公式及题注 | 首批制图依据 |
| `04_figures/02_local_figure_generation.md` | 本地生成、视觉验收及结果回传说明 | 先运行 G1 核验 |

**尚待完善**：统一协议下的总体性能主表与正式学术图件。第四部分已建立图表素材目录、首批设计及 G1 可执行绘图入口；尚未在真实档案环境中生成和验收正式图，不编造数据。

## 两项既定研究贡献的暂定技术名称

1. **基于物理时间一致性建模与 A* 式启发式搜索的无人机概率航迹规划方法**：完整任务建模（漂移粒子、动态概率、运动、定时观测、固定航时评价）与 A* 式基础求解（前缀状态、精确转移、累计 J、排序引导、可行上界剪枝、基础贪心补全和完整回放）。四/八邻接同框架对照检验动作空间变化，八邻接、漂移与 A* 本身不是首创。
2. **基于概率收益感知与受限前缀续接的自适应搜索优化方法**：保持第一项模型、目标和评分不变，基于初始路线收益时序选择全局/Lazy，并监控真实 OPEN、触发多前缀限宽后缀构造，以有限计算预算改善特定困难实例。

二者均仍以**真实历史 forcing 的离线仿真**为验证条件；现有相机模型未标定，尚未包含转弯动力学与返航硬约束，不能直接宣称无人机实体可安全完成所示航迹。

## 摘要式证据守则

- H2 第一创新点：6个新日期（每日期2个粒子seed）、原算法 4/8 同输入对照，`new_date_J_transfer_signal`；6/6日期达到原定 J 改善门槛（至少0.5%），以日期为单位。
- H3 原 Lazy：6个新 forcing 日期 `date_J_screen_failed`，Lake3/3达0.1%，Hudson0/3；不能只引用 Lake 正值。
- H4 新 Gated：12个 S30、108个 E30 全部有效；新日期 `h4_no_transfer`（Gated 对 C0 2/6达0.1%，未通过预注册的4/6及两区各2/3）；5401的受限前缀续接有明显收益，但属于部分种子。
- H4 已见开发集消融：75/75有效，4601中 RescueOnly 与 FullGated 同样改善，4501 门控有 OPEN/RSS 节约。
- 最新 Stall：144/144有效，已有 H4 数据上的额外诊断，多个冻结局部门槛未过；不是当前核心方法，也不作新日期外推证据。

**写作主张：解释“特定困难场景为什么改善”和“统一模型为什么可比”，避免直接写成“所有海况均显著优于 A^SAR”。**

## 使用

建议新 session 第一条信息：
“请先读取当前 GitHub `fushiqinghua/SAR_Planing` 的 `paper_writing` 分支，依次阅读 `paper_materials/README.md`、`paper_materials/01_introduction/12_contribution_framework.md`、`13_introduction_draft_v3.md` 和 `08_next_session_handoff.md`。再读取 `paper_materials/02_methods/README.md`、`01_methods_materials_v2.md` 和 `03_writing_handoff.md`。再读取 `paper_materials/03_experiments/README.md`、`01_experiment_materials_v1.md` 和 `03_writing_handoff.md`。仅从现有证据撰写毕业论文规划章节引言、方法与实验；另读 `paper_materials/04_figures/README.md` 及首批设计、生成说明；总体性能主表待有效补充实验，不拼接跨协议分数，不编造第三创新点。”

引言、方法及实验素材建立：2026-11-29；原实验固定起点：`38d60b2030cded3334d2062201104d93dd13823d`。


## 引言第二版补充

2026-11-29 在原文件基础上新增 [引言文献差异审查](01_introduction/09_prior_work_and_novelty_audit.md)、[原始问题诊断案例册](01_introduction/10_diagnostic_casebook.md)、[正式文体第二版底稿](01_introduction/11_introduction_draft_v2.md)，以及图示设计任务书（SVG 成品尚未提交）。11作为第二版历史正文，03为最初版本归档。另将 Larsen 等（2025）[R12] 海上 A^SAR 纳入相关研究，用以校准第一项创新点的学术定位。所有新增素材只涉及文字与图示设计，不修改 `asar_repro` 代码、冻结测试、forcing与历史指标。

## 引言第三版（最新口径）

用户已确认两项研究的递进定位：第一项解决任务建模与基础 A* 式求解，第二项在同一模型上优化搜索过程。请从 [12 贡献框架](01_introduction/12_contribution_framework.md) 和 [13 引言第三版](01_introduction/13_introduction_draft_v3.md) 开始，结合 [14 研究框架图](01_introduction/14_framework_diagrams.md) 阅读；06/07 继续作为证据和文献索引。原 03/11 保留历史版本。冻结代码、数据、实验结果与负结论不修改。

## 第二部分：具体方法素材（当前 v2）

已归档用户确认的 [完整方法素材 v2](02_methods/01_methods_materials_v2.md)，完整保留 1154 行原文、数学公式、算法伪代码、图示设计、证据链接及负结果。先读 [方法阅读指南](02_methods/README.md)，再结合 [方法证据索引](02_methods/02_method_evidence_index.md) 和 [方法写作交接](02_methods/03_writing_handoff.md)。研究起点明确为原 Mugford–Gammell A^SAR 与本地 Baseline v1.1；第一项为任务物理化与 A* 式基础求解，第二项保持同一评价模型进行有限预算求解优化。原文中“未同步仓库”是本地整理时的历史备注。实验素材见第三部分更新；正式矢量图尚待整理，不修改任何冻结算法、数据与实验结果。

## 第三部分：实验结果与分析素材（当前 v1）

已归档用户确认的 [完整实验素材 v1](03_experiments/01_experiment_materials_v1.md)，800行原文逐字节保留，含实验设置、原 A^SAR 基线、第一项模型正确性与H2、第二项H3/H4诊断/消融/新日期结果、22张编号数据表、10类图稿及冻结证据。通过 [阅读指南](03_experiments/README.md)、[实验索引](03_experiments/02_experiment_evidence_index.md) 和 [写作交接](03_experiments/03_writing_handoff.md) 续写实验章节。保留H4负结果和所有比较边界。本次仅素材同步；总体性能主表优先作为下一批补充实验任务，具体实验协议尚待设计，正式SVG/PDF图件暂未生成。冻结算法、forcing及原始结果不改动。

## 第四部分：图表与可视化素材（清单 v2）

[图表清单](04_figures/00_figure_catalog_v2.md) 与 [G1/G3/G7/G9 设计稿](04_figures/01_G1_G3_G7_G9_design_briefs.md) 原文归档，按真实历史仿真数据、原创原理示意、待总体实验三类组织。参照 [本地执行说明](04_figures/02_local_figure_generation.md) 先生成 G1：固定 H2 Lake 3101 的真实粒子与已保存代表路线，绘图前核对哈希与双评分器、实际航段和逐ID未发现质量。统一风格输出PDF/SVG/600dpi PNG及来源指纹，G1 已生成，并通过 [数值和版式核验](04_figures/01_data_driven/G1/README.md)。G3/G7/G9 后续按详细设计矢量制图。原研究代码、实验、其他分支不修改。

G1 第三版经复核作为当前正式素材，凝练 [正式中文题注](04_figures/01_data_driven/G1/thesis_caption_zh.md) 独立归档，不修改已校验输出。[G4b 图件与核验记录](04_figures/01_data_driven/G4b/README.md) 已归档，展示同一 G1 路线的四个观测阶段和全时钟未发现质量曲线。

G4b 第三版经独立复核作为当前正式素材，[中文题注](04_figures/01_data_driven/G4b/thesis_caption_zh.md) 独立归档，原图与数据不改。已归档 [G13a 同钟航迹对照](04_figures/01_data_driven/G13a/README.md) 与 [G14a 跨日期对照](04_figures/01_data_driven/G14a/README.md)。H4 主比较保留 2/6 达标及总体筛选未通过的结论。

G13a/G14a 已复核，正式中文题注独立归档。第四批 [G16 典型航迹与概率曲线](04_figures/01_data_driven/G16/README.md) 和 [G15a 资源及机制消融](04_figures/01_data_driven/G15a/README.md) 已通过冻结档案与整栏版式核验。
