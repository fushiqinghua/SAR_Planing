# 海上搜救无人机概率路径规划：毕业论文素材工作区

**写作分支**：paper_writing（从 `eight-neighbor-rolling-pilot-20261128` 提交 `38d60b2030cded3334d2062201104d93dd13823d` 分出）。本分支用于**整理和撰写**，不得在素材提交中修改冻结求解器、原始结果或来源数据。

**已完成主题**：`01_introduction/` —— 海上落水目标搜救规划章节的引言素材，按“现实任务→研究痛点→科学问题→现有研究定位→两项创新点→实验依据”的结构收集。本分支内文稿均为可进一步修改的**素材/初稿**，不表示真实实飞、最优性认证或跨所有日期性能已得到验证。第三创新点尚未确定，不在当前文稿中虚构。

## 文件组织

| 路径 | 作用 | 使用建议 |
|---|---|---|
| `01_introduction/README.md` | 第一部分总览与写作路线 | 新 session 首先读 |
| `01_introduction/01_context_and_problem.md` | 场景、约束、现实难题、科学问题 | 组建研究背景和动机 |
| `01_introduction/02_research_positioning.md` | 文献脉络及与 A^SAR 的准确区别 | 整理国内外研究现状 |
| `01_introduction/03_introduction_draft.md` | 正式中文学位论文风格初稿 | 作为写作底稿 |
| `01_introduction/04_math_and_examples.md` | 引言层面的关键公式、思维实验和解释 | 图文互补，后续方法章可扩展 |
| `01_introduction/05_figure_briefs.md` | 问题示意图、机制图、证据图的学术风格设计稿 | 后续再正式绘制 |
| `01_introduction/06_evidence_index.md` | 代码/实验/结果/负结论/证据等级索引 | 引言中的每个事实都可回查 |
| `01_introduction/07_references.md` | 经原始来源核对的参考文献、链接与用途 | 后续统一参考文献格式 |
| `01_introduction/08_next_session_handoff.md` | 写作边界、正文改写流程及下一 session 交接 | 新 session 直接复用 |

**尚未动笔**：`02_methods/`、`03_experiments/`、`04_figures/`。本次只创建第一部分，不将素材提前写成未经审查的“全部定稿”。

## 两项既定研究贡献的暂定技术名称

1. **面向时变目标概率场的物理时间一致性多方向路径规划**：在规则网格与给定传感器覆盖代理上，使用真实航段长度/固定地速计算时长，按共同物理观测时钟读取 OpenDrift 固定粒子轨迹和更新未发现质量，比较四邻接、八邻接可行路线。**八邻接概念本身不是本研究首创**；改进侧重一致的动作-时间-观测-评价耦合。
2. **面向时变目标概率场的自适应门控与受限前缀续接搜索**：沿用上述模型，在每次30秒等预算下，利用初始路线的探测收益时序和搜索 OPEN 进展，选择全局搜索/进展感知前缀搜索，并对困难前沿执行受限后缀构造。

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
“请先读取当前 GitHub `fushiqinghua/SAR_Planing` 的 `paper_writing` 分支，依次阅读 `paper_materials/README.md`、`paper_materials/01_introduction/08_next_session_handoff.md` 和 `03_introduction_draft.md`。仅从现有证据撰写毕业论文规划章节引言，不追加实验、不编造第三创新点。”

最后一次检查/素材建立：2026-11-29；原实验固定起点：`38d60b2030cded3334d2062201104d93dd13823d`。


## 引言第二版补充

2026-11-29 在原文件基础上新增 [引言文献差异审查](01_introduction/09_prior_work_and_novelty_audit.md)、[原始问题诊断案例册](01_introduction/10_diagnostic_casebook.md)、[正式文体第二版底稿](01_introduction/11_introduction_draft_v2.md)，以及 [矢量插图和图注](01_introduction/12_figures_captions_and_claims.md)。**优先以11为当前可修改的正文**，03仅作最初版本归档。另将 Larsen 等（2025）[R12] 海上 A^SAR 纳入相关研究，用以校准第一项创新点的学术定位。所有新增素材只涉及文字与原创示意图，不修改 \`asar_repro\` 代码、冻结测试、forcing与历史指标。