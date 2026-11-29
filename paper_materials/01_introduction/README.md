# 01 / 引言素材（第三版：任务建模与基础求解—搜索优化）

本目录**不是通篇论文的“背景技术百科”**，而是服务本项目两项已实现研究贡献、帮助毕业论文形成严密动机的材料库。

## 论证主线（当前口径）

~~~mermaid
flowchart LR
    A["落水目标未知、持续漂移<br/>有限物理航时"] --> B["科学问题一：任务建模与基础航迹求解"]
    B --> M["概率任务建模<br/>漂移、运动、观测、评价"]
    M --> S["A* 式基础求解<br/>状态、引导、剪枝、补全、回放"]
    S --> D["科学问题二：有限计算预算的求解瓶颈"]
    D --> G["自适应门控、前缀调度、受限续接"]
    G --> E["同物理模型、同评分、同预算验证"]
~~~

第一项是任务模型与基础求解的一体化方法，四/八邻接只是其中的具体物理建模验证；第二项保持第一项模型不变，优化计算组织。漂移粒子、概率目标和 A* 为继承基础。研究结论以 H2 正向结果及 H3/H4 正负证据为准。

## 阅读顺序与文件责任

**首先阅读 [12_contribution_framework.md](12_contribution_framework.md) 和 [13_introduction_draft_v3.md](13_introduction_draft_v3.md)，再查下列专题文件。**

1. [01_context_and_problem.md](01_context_and_problem.md)：先确立真实任务—科学问题映射与建模适用边界。
2. [02_research_positioning.md](02_research_positioning.md)：找准 IAMSAR、SAROPS、OpenDrift、A^SAR 以及移动目标规划研究的事实和差异。
3. [13_introduction_draft_v3.md](13_introduction_draft_v3.md)：当前引言正文底稿；03 与 11 仅保留历史稿。
4. [04_math_and_examples.md](04_math_and_examples.md)：简单推导、反例和实测案例，避免将“末端Pd=J收益”混为一谈。
5. [05_figure_briefs.md](05_figure_briefs.md)：拟绘图的逻辑、分镜与需要的数据；不直接复制他人论文图。
6. [06_evidence_index.md](06_evidence_index.md)：准确 GitHub commit/文件和实验结论对应表。
7. [07_references.md](07_references.md)：已核验外部来源，正式写作时替换为学校规范引用序号。
8. [08_next_session_handoff.md](08_next_session_handoff.md)：写作会话交接，负结论和防误述检查表。

## 当前推荐的引言章节结构

- **研究背景及意义**：海上落水搜救、无人机搜索平台、漂移模型与有限搜救时间；
- **问题特征与研究难点**：目标位置随时间变化、动作/探测异步、搜索预算与概率评价不一致、昂贵搜索前沿；
- **国内外相关研究的逻辑归纳**：传统搜索航线、漂移建模/概率搜索、启发式最小期望探测时间、计算受限的搜索规划；
- **研究目标与主要工作**：已有两项方法，以及客观实验证据和边界；
- **本章安排**：贡献①（任务建模→基础 A* 式求解）→贡献②（搜索优化）→实验与讨论（第三项留空）。

正文应避免“标书提出、拟开展、首次提出八邻接、保留原 ASAR ε 证书、实时天气无前视、真实H20T性能已验证、H4全日期通过”等不被当前成果支持的措辞。


## 第二版引言（2026-11-29 增补）

- [09_prior_work_and_novelty_audit.md](09_prior_work_and_novelty_audit.md)：能力矩阵，新增 Larsen 等（2025）的近邻海上 A^SAR，与 Mugford/Gammell（2026）明确区分，避免“首次引入物理时间”的过度声称。
- [10_diagnostic_casebook.md](10_diagnostic_casebook.md)：H2 六日期真实对照、H3 4501 OPEN/RSS 空耗、H3 4601 完整路径补全和 H4 5401 正向实例及六日期失败，共同组成“问题确实存在→机制有用→边界条件”的案例册。
- [11_introduction_draft_v2.md](11_introduction_draft_v2.md)：第二版历史正文底稿，补充研究现状、两个可检验科学问题、研究内容和关键负结论；原 03 为历史稿保留，不覆盖。
- 原 SVG 矢量成品尚未提交；现有图面任务书见 05。

**文献修正**：07_references.md 新增 [R12] Larsen 等（2025）同名 A^SAR；02_research_positioning.md 新增第7节。历史图示、论文和冻结求解器全部保留原状。第二方法 H4 为 `h4_no_transfer`，不因局部正例而更改。

## 第三版引言（当前推荐）

- [12_contribution_framework.md](12_contribution_framework.md)：两项贡献的统一定位、任务模型/基础求解/自适应优化的模块划分、公式、代码及证据。
- [13_introduction_draft_v3.md](13_introduction_draft_v3.md)：**当前正式论文引言底稿**，重新组织背景、研究现状、科学问题、研究内容及章节安排。
- [14_framework_diagrams.md](14_framework_diagrams.md)：整体研究逻辑、第一项完整求解流程与两类时间轴的 Mermaid 原创图稿；尚未生成新的 SVG/PDF。
- 原 03 与 11 保留作历史稿；后续写作优先读 12、13、14、06、07、08。第二方法 H4 负结论不改变。
