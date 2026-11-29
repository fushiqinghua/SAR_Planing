# 01 / 引言素材（第一批）

本目录**不是通篇论文的“背景技术百科”**，而是服务本项目两项已实现研究贡献、帮助毕业论文形成严密动机的材料库。

## 论证主线

```mermaid
flowchart LR
    A["落水目标：最后已知位置 + 延迟抵达"] --> B["风流驱动的时空不确定性"]
    B --> C["粒子概率场与累积未发现质量"]
    C --> D["难题①：固定步数≠真实飞行时间"]
    C --> E["难题②：搜索前沿昂贵、好路线未必及时形成"]
    D --> F["贡献①：物理时间一致的多方向动作-观测模型"]
    E --> G["贡献②：概率门控 + 进展调度 + 受限前缀续接"]
    F --> H["同物理时钟、同路径评分、同预算实证"]
    G --> H
```

**逻辑区别**：
- 现实问题是海水作用、目标不确定、时限有限等客观约束；
- 科学问题是可检验的状态、动作、时间与信息结构问题；
- 本研究方案是特定模型边界中的一组已实施解法，并非对整个 SAR 领域的首次解决；
- 实验证据分为：正确性/物理一致性、小样本局部收益、跨日期迁移、局限或负结果。

## 阅读顺序与文件责任

1. [01_context_and_problem.md](01_context_and_problem.md)：先确立真实任务—科学问题映射与建模适用边界。
2. [02_research_positioning.md](02_research_positioning.md)：找准 IAMSAR、SAROPS、OpenDrift、A^SAR 以及移动目标规划研究的事实和差异。
3. [03_introduction_draft.md](03_introduction_draft.md)：完整可供进一步修改的正文初稿；使用引用占位 [R#] 和内部证据 [E#]。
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
- **本章安排**：建模→贡献①→贡献②→实验与讨论（第三项留空）。

正文应避免“标书提出、拟开展、首次提出八邻接、保留原 ASAR ε 证书、实时天气无前视、真实H20T性能已验证、H4全日期通过”等不被当前成果支持的措辞。


## 第二版引言（2026-11-29 增补）

- [09_prior_work_and_novelty_audit.md](09_prior_work_and_novelty_audit.md)：能力矩阵，新增 Larsen 等（2025）的近邻海上 A^SAR，与 Mugford/Gammell（2026）明确区分，避免“首次引入物理时间”的过度声称。
- [10_diagnostic_casebook.md](10_diagnostic_casebook.md)：H2 六日期真实对照、H3 4501 OPEN/RSS 空耗、H3 4601 完整路径补全和 H4 5401 正向实例及六日期失败，共同组成“问题确实存在→机制有用→边界条件”的案例册。
- [11_introduction_draft_v2.md](11_introduction_draft_v2.md)：**本阶段推荐优先采用的正式论文风格引言正文底稿**，补充研究现状、两个可检验科学问题、研究内容和关键负结论；原 03 为历史稿保留，不覆盖。
- [12_figures_captions_and_claims.md](12_figures_captions_and_claims.md)：原创引言示意图与定量图的图题、数据级别、版权及使用范围。
- [figures/](figures/)：原创 SVG 矢量图；可直接在 GitHub 预览、供论文插图精修，**概念图不可标成真实实测**。

**文献修正**：07_references.md 新增 [R12] Larsen 等（2025）同名 A^SAR；02_research_positioning.md 新增第7节。历史图示、论文和冻结求解器全部保留原状。第二方法 H4 为 \`h4_no_transfer\`，不因局部正例而更改。