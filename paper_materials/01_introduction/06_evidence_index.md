# 论文引言事实—证据—源码索引（冻结结果）

本文件对应其他素材中的 [E0]–[E11]。GitHub 原始实验分支基点为 `38d60b2030cded3334d2062201104d93dd13823d`，当前素材分支为 `paper_writing`。**不要因新素材分支 HEAD 变化而让历史证据失去版本身份**。凡是结果数值都应回到其原始 CSV/JSON 与冻结方法版本复核。

## E0 — 当前“物理一致概率搜索模型”定义与正确性

- [物理模型规范](../../asar_repro/docs/eight_neighbor_physical/MODEL.md)
- [数学前提/几何可行域与反例](../../asar_repro/docs/eight_neighbor_confirmation/THEORY_AND_CLAIMS.md)
- [实际物理状态/更新源码](../../asar_repro/src/asar_repro/physical_model.py)
- [独立枚举/重放相关实现](../../asar_repro/src/asar_repro/physical_search.py)
- [物理搜索加速/粗引导](../../asar_repro/src/asar_repro/physical_accel.py)
- [物理搜索与 J 的求解器](../../asar_repro/src/asar_repro/physical_refinement.py)

**可以陈述**：八邻接允许真实 \(\sqrt2d\) 对角边，飞行时间按欧氏长度/20m/s；同一 \(t_k\) 观测；粒子位置按绝对时间读取；\(\mathbf w\) 不归一化；主 J 为观测后未发现质量之和；末段可按 H 截断，heading_square/axis_square 为代理。

**不可陈述**：真实镜头已实测标定、具有机动学可飞性、严格连续时间 MTTD 优化、恢复了原 A^SAR 的 \(\varepsilon=1.04\) 认证。

## E1 — 第一创新点 H2 六日期实证

- [H2 最终分析（证据链）](../../asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/ANALYSIS.md)
- [六日期、两地区 J 改善](../../asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/date_comparison.csv)
- [最终 J 决策与原始完整结果索引](../../asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/summary.json)
- [H2 预注册](../../asar_repro/docs/eight_neighbor_confirmation/H2_PREREGISTRATION.md)
- [H2 日期锁](../../asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/date_lock.json)
- [H2 12 份粒子归档/来源锁](../../asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/inputs_lock.json)

**范围**：正式6个新日期×2个粒子seed，原 `completion_J` 强求解器，四邻接/八邻接、heading_square 与 axis_square 两个代理；以日期为独立外推单位，不把搜索的三次计时重复当成新天气样本。S30 12/12，H30 144/144有效；`new_date_J_transfer_signal`。

**主 heading_square 六日期相对 J 改善**：
- Hudson d1 (2025-08-15)：+0.8481%；
- Hudson d2 (2025-09-12)：+0.6879%；
- Hudson d3 (2025-09-26)：+1.5749%；
- Lake d1 (2025-08-12)：+0.7293%；
- Lake d2 (2025-09-09)：+0.5846%；
- Lake d3 (2025-09-23)：+12.5614%。

六日期均超过原预注册0.5% J门槛，均无日期级超过0.5%的退化；六日期改善中位数约0.7887%。**显著更大的 Lake d3 是一个日期案例，不应把6日期平均夸大成一般提升**。该工作验证的是固定物理模型内有限预算的质量信号，不是无人机实飞搜索时间减少12.56%。

## E2 — 动作空间关系与不能移植的证书

- [理论命题（可行域包含、斜向转场、J/Pd 不同向）](../../asar_repro/docs/eight_neighbor_confirmation/THEORY_AND_CLAIMS.md)
- [物理搜索实验的路径日志](../../asar_repro/outputs/eight_neighbor_physical_20261127/local_r1/ANALYSIS.md)
- [H2 原方法锁](../../asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/method_lock.json)

**可用主张**：\(\mathcal F_4\subseteq\mathcal F_8\) 在同一物理时间/footprint/约束下成立；正交绕行2d、对角直连√2d，局部约29.3%转场距离差。但**同 H、同地速不停飞时整架次仍为 vH**；不能宣称总飞行时间缩短29.3%。

**证书边界**：原 A^SAR 的 \(\varepsilon\) 保证依赖其原模型/启发式下界与终止条件；本代码是有限预算引导/完整路线补全，guide_weight=1.04并非最优性比率证明。

## E3 — 第二创新点早期探索：固定配额 vs 进展感知

- [固定前缀排序本地 24次筛选](../../asar_repro/outputs/eight_neighbor_prefix_order_20261128/local_r3/REPORT.md)
- [进展感知 PGPE 的 36 次开发配对](../../asar_repro/outputs/eight_neighbor_progress_20261128/local_r2/ANALYSIS.md)
- [延迟分堆 Lazy 36次配对＋等展开/计时测试](../../asar_repro/outputs/eight_neighbor_lazy_prefix_20261128/local_r1/ANALYSIS.md)
- [Lazy 原始算法源码](../../asar_repro/src/asar_repro/physical_lazy_prefix.py)

**支持**：新前缀调度能突破原 C0 在部分 Lake/Hudson 已见实例上的 J 平台，固定配额在 Hudson 4101 存在退化；改用进展感知/延迟分堆在后续开发批次通过局部门槛。

**局限**：这些是已见实例；本阶段 Lazy 相对同时运行 PGPE 的代表 J/Pd 完全持平；不要声称延迟分堆独立获得质量收益或恒定加速。

## E4 — 原 Lazy 在新 H3 的负筛选（必须如实报告）

- [H3 新 forcing 6日期正式报告](../../asar_repro/outputs/second_innovation_h3_20261128/local_r1/reports/20261128T152733015237Z/REPORT.md)
- [每seed三次计时重复的J/Pd结果](../../asar_repro/outputs/second_innovation_h3_20261128/local_r1/reports/20261128T152733015237Z/seeds.csv)
- [日期级结果与来源资格锁](../../asar_repro/outputs/second_innovation_h3_20261128/local_r1/reports/20261128T152733015237Z/summary.json)

**结论**：H3 12/12 S30、72/72 E30有效；`date_J_screen_failed`，6日期中Lake3/3达0.1%、Hudson0/3，全部seed终点Pd无超过0.5pp下降；原Lazy RSS中位比C0高。不要为维护“稳定成功”而遗漏这一批。

## E5 — 完整 Gated 在 H4 新日期的外推结果（证据层级最重要）

- [H4 总结报告](../../asar_repro/outputs/second_innovation_h4_20261129/FINAL_SUMMARY.md)
- [六日期正式对照](../../asar_repro/outputs/second_innovation_h4_20261129/local_r1/reports/20261129T040008278524Z/REPORT.md)
- [日期级配对 CSV](../../asar_repro/outputs/second_innovation_h4_20261129/local_r1/reports/20261129T040008278524Z/date_pairs.csv)
- [正式汇总 JSON](../../asar_repro/outputs/second_innovation_h4_20261129/local_r1/reports/20261129T040008278524Z/summary.json)
- [时序未发现质量差分 CSV](../../asar_repro/outputs/second_innovation_h4_20261129/local_r1/reports/20261129T040008278524Z/survival_differences.csv)
- [预注册门槛](../../asar_repro/docs/second_innovation_h4/DECISION_RULES.md)
- [输入资格/粒子锁及数据来源索引](../../asar_repro/outputs/second_innovation_h4_20261129/ARCHIVE.md)

**主事实**：6个新日期×2seed，S30 12/12、C0/Lazy/Gated E30合计108/108有效，75个已见H3 seed消融另列；`h4_no_transfer`：
- Gated vs C0：日期级0.1%达标 **2/6**（Lake2025-08-19 +1.0958%；Hudson2025-08-22 +2.4630%），地区各1/3，**未达到预注册4/6且各地区2/3**；
- Gated vs Lazy：仅 **1/6** 日期达0.1%；在Hudson2025-10-10日期级 -0.1247%；
- Gated对C0全部12seed的Pd下降护栏均通过；**对Lazy**仍有 seed5402 Pd下降1.50353个百分点以及另一个seed的负收益，应按比较对象分别叙述；
- RSS中位：C0 258.59MiB、Lazy397.41MiB、Gated384.91MiB。Gated 较C0高约48.85%，较Lazy低约3.14%；
- 5401 **单seed** Gated 3/3将 J 从59.1889872降至56.27336592，Pd从3.62232%升至17.51518%。单seed J增益约4.93%，对应**日期级两个seed汇总** J增益2.4630%，不能混淆。

引言可用的最强陈述是“在某些难生成完整路径的海况中出现明显收益，六日期总体筛选未过”；禁止“稳定跨日期大幅提升”措辞。

## E6 — 第二创新点为何需要门控/续接的定性与数量诊断

- [H3 前沿与容量诊断](../../asar_repro/outputs/p2_h3_frontier_diagnostic/results/local_r1/analysis_final/REPORT.md)
- [固定相同展开量的三堆/全局对照](../../asar_repro/outputs/p2_h3_frontier_diagnostic/results/local_r1/analysis_final/fixed_work.csv)
- [高容量延时诊断明细](../../asar_repro/outputs/p2_h3_frontier_diagnostic/results/local_r1/analysis_final/capacity_4601.csv)

**4501**：32768次固定展开，全局三堆 J=55.65590544，OPEN1974，RSS104.51MiB；固定配额 J同值，OPEN44033，RSS352.75MiB。属于“数据驱动的无益展开”证据，不是任意实例必然出现的机制。

**4601**：原10万 OPEN 上限下搜索不够深；20万容量+120秒（2秒交付）发现更优路线 J=55.191382368，Pd=22.72427%。**禁止**将这项120秒诊断成绩并入30秒正式方法排行榜。

## E7 — 完整第二创新点方法源码与正向机制消融

- [Gated 真实代码（完整方法）](../../asar_repro/outputs/p2_h3_gated_30s/gated_solver.py)
- [H3 开发 45次 Gated/C0/Lazy 对照](../../asar_repro/outputs/p2_h3_gated_30s/results/local_r1/analysis/REPORT.md)
- [H4 五方法消融75次](../../asar_repro/outputs/second_innovation_h4_20261129/local_r1/reports/20261129T040008278524Z/summary.json)（正式 H4 JSON 同时引用消融）；[消融自身报告](../../asar_repro/outputs/second_innovation_h4_ablation_20261129/local_r1/reports/20261129T043849325707Z/REPORT.md)
- [消融逐seed对照](../../asar_repro/outputs/second_innovation_h4_ablation_20261129/local_r1/reports/20261129T043849325707Z/seed_pairs.csv)
- [方法模块划分协议](../../asar_repro/docs/second_innovation_h4/ABLATION_PLAN.md)

**真实实现的组成**：S30 早期探测收益比例阈值0.5选择 Lazy/单堆全局；在单堆模式下无主搜索终端且 OPEN 增长时于5s/18s检查，选取真实 OPEN 的不同 tick/顶点前缀，beam宽32，单波至多3秒，完整物理回放和30秒期限内交付。

**H3 seed4601**：C0/Lazy/GateOnly 的 J均为56.465312688，RescueOnly 与 FullGated 皆为55.196889792，Pd从16.63665%至23.01755%（本地结果重复）。这支持将主要收益归因到**限宽续接**，而不是“仅多了一条 Gated 队列”。

**H3 seed4501**：五组J/Pd相同，GateOnly vs Lazy 资源显著减少；峰值RSS从约381.75MiB降至106.37MiB、OPEN从49262降至1987（相关统计按同批消融中位数）。该工作证明“在一个无益前缀扩张实例中节省资源”，不是全部样本的算法加速证书。

## E8 — 既有 A^SAR 论文复现、GA/ACO 对照身份

- [A^SAR 数学/实验复现报告](../../asar_repro/docs/final_reproduction_report.md)
- [原论文 Table I、II 与阶段对照](../../asar_repro/docs/paper_comparison.md)
- [原论文在线 HTML v2](https://arxiv.org/html/2511.10792v2)

**允许**：原论文复现已进行离散时域 J、独立小图枚举、动态反例与启发式适用性审计。旧阶段有 PT/ACO_inspired 路径。**禁止**：称本仓库已经重现原作者整套真forcing、认证规划员PT、原max-min ACO、真实飞行150秒，或者称原文正式用GA与ASAR对照（论文实际比较PT、ACO）。

## E9 — 最新 Stall 停滞续接补充研究（不定为核心方法）

- [144次正式对照](../../asar_repro/outputs/h4_stagnation_30s/results/local_r3/analysis/REPORT.md)
- [按日期改善和原协议边界](../../asar_repro/outputs/h4_stagnation_30s/results/local_r3/analysis/dates.csv)
- [固定工作量与测试](../../asar_repro/outputs/h4_stagnation_30s/results/local_r3/fixed_work.json)

**事实**：144/144有效，Stall date J≥0.1%数3/6；5401 历史优质路线仅1/3、5502严格改善S30为0/3、Lake联合门槛未过；RSS中位低于同批Gated。上述H4资料已被用于机制开发，不是新独立天气。

## E10 — 截止时间影响及计时鲁棒性

- [Lazy P1 48任务计时稳健性分析](../../asar_repro/outputs/second_innovation_p1_20261128/local_r1/ANALYSIS.md)
- [同程序 C0/C0 波动对照](../../asar_repro/outputs/eight_neighbor_lazy_prefix_20261128/local_r1/jitter.json)

**可用**：在已见 Hudson4101 48次 P1 内，C0_A、C0_B、Lazy 都到达同一 J=28.448979882；但先前同算法C0/C0也记录过个别接近30秒截止导致不同路线的现象。注意这种计时不稳定不证明所有场景一样。

## E11 — 数据真实性与历史 nowcast 局限

- [H2 官方数据资格审计](../../asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/availability_audit.json)
- [H3 原始来源与粒子锁](../../asar_repro/outputs/second_innovation_h3_20261128/local_r1/inputs_lock.json)
- [H4 204来源文件审计索引](../../asar_repro/outputs/second_innovation_h4_20261129/ARCHIVE.md)
- [H4 粒子及方法代码锁](../../asar_repro/outputs/second_innovation_h4_20261129/local_r1/inputs_lock.json)

**可用**：真实历史官方风流 forcing、不同日期与seed、质量守恒与档案SHA核对。**不可用**：证明所有这些预测数据在当时的CST前可获得；Lake使用任务开始后的历史 LOOFS nowcast cycle，属于事后重建；也不是实飞寻人成功率。

---

## 论文主要断言的证据等级

| 断言 | 等级 | 可用参考 |
|---|---|---|
| 海流/风造成目标位置时变不确定 | 外部成熟知识 | [R1][R2][R3] |
| 统一动作耗时与观测钟能公平评估4/8 | 模型定义+数学一致性+代码 | E0 E2 |
| 8邻接 H2 6/6 新日期正向 J 信号 | **本仓库新日期实际结果** | E1 |
| 动态目标概率更新属本研究首创 | **不成立** | [R2][R3][R4] |
| 早中段探索总会改善 J | **不成立**：H3/H4失败日期 | E3 E4 E5 |
| Gated 在某些难例可生成明显更优完整路径 | 实测，已见+H4部分外推 | E5 E7 |
| Gated在六个全新日期上稳定达预注册收益门槛 | **不成立**：H4 `h4_no_transfer` | E5 |
| Gated整体更省内存 | **不成立**：H4对C0 RSS仍更高 | E5 |
| 本仓库具有原 A^SAR 的 ε证书 | **未证实** | E0 E2 E8 |
| 原文独立比较 GA 对A^SAR | **不成立**：主对比是 PT/ACO | E8 [R4] |
| 本方法已实现自主搜救全飞行链（真实转弯、返航、实飞） | **未证实/未建模** | E0 E11 |

## E0/E1 补充：第一项“任务模型＋基础 A* 式求解”的源码链

| 论证 | 源码或原始配置 | 核验事项 |
|---|---|---|
| 状态和观测语义 | [physical_model.py](../../asar_repro/src/asar_repro/physical_model.py) | PhysicalState、PhysicalProblem.advance/replay、固定时钟、权重、terminal 与实际末位置 |
| 计算缓存与粗粒度引导 | [physical_accel.py](../../asar_repro/src/asar_repro/physical_accel.py) | CachedPhysicalProblem、_CoarseCellGuide 的排序用途；不当作数学下界 |
| 基础 A* 式求解 | [physical_refinement.py](../../asar_repro/src/asar_repro/physical_refinement.py) | solve_physical_refinement、priority、complete、consider、g-only 剪枝及 OPEN/墙钟停止 |
| H2 正式配置 | [ANALYSIS.md](../../asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/ANALYSIS.md)、[method_lock.json](../../asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/method_lock.json) | completion_J 同条件4/8；guide_weight=1.04、OPEN=100000、每128次展开补全最多32次；两代理同一初始路线 |
| 第二项优化增量 | [gated_solver.py](../../asar_repro/outputs/p2_h3_gated_30s/gated_solver.py) | coverage_ratio/entry_mode、select_prefixes、bounded_completion、solve_gated；与第一项基础贪心补全不同 |

以上为对已有源码的写作映射，并非新实验或新算法。第一项的完整框架与具体新增机制须分层描述；H2 只控制邻接动作变化，不可将相对收益归因于全部模型、引导或剪枝的独立创新。第二项所有正负结果仍以 E3–E7 为准。
