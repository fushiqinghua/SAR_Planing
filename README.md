# H4 单堆停滞续接同预算对照

在冻结的 12 个 H4 seed 上用 C0、原 Gated、RescueOnly 和单堆停滞续接完成 144 次对照。每臂每 seed 三次，统一 30 秒预算和 2 秒交付预留。205 项测试及六个实例的 12 个同 OPEN 快照检查点通过。

- **5502 未突破**。四臂共十二次均交付 S30，J 为 20.159504323。
- **5401 仅 1/3 达到历史双指标门槛**。达标路线的 J 为 56.273365920，Pd 为 17.5151808%。
- **Lake 8 月 19 日收益未完全保住**。5202 三次改善，5201 三次与 C0 持平，日期级 J 改善为 0.1443%，原 Gated 为 1.0958%。
- **峰值内存下降**。单堆停滞续接的峰值 RSS 中位数为 273.80 MiB，C0 和原 Gated 分别为 281.46 和 428.12 MiB。

[归档索引](asar_repro/outputs/h4_stagnation_30s/README.md) · [正式报告](asar_repro/outputs/h4_stagnation_30s/results/local_r3/analysis/REPORT.md) · [144 次原始记录](asar_repro/outputs/h4_stagnation_30s/results/local_r3/runs/)

---

# 第二创新点 H4 新日期验证与机制消融

H4 主实验及独立消融均已完成。六个新历史日期通过真实 forcing 资格核验，12 项 S30、108 项 E30 和 75 项消融共 195 项有效。

- **H4 跨日期 J 门槛未通过**。Gated 对 C0 达标 2/6 个日期，Lake 与 Hudson 各 1 日。12 个 seed 相对 C0 的 Pd 护栏全部通过。预注册判定为 `h4_no_transfer`。
- **Hudson 5401** 三次均由限宽续接交付同一路线，J 为 56.273365920，Pd 为 17.5151808%。
- **已见 H3 消融**中，4601 的 RescueOnly 和 FullGated 均复现 J 55.196889792、Pd 23.0175504% 的同一路线。4501 五臂 J/Pd 持平，GateOnly 较 Lazy 的峰值 RSS 和 OPEN 中位数分别低 72.1% 和 96.0%。

[最终核验与归档](asar_repro/outputs/second_innovation_h4_20261129/FINAL_SUMMARY.md) · [Forcing 核验清单](asar_repro/outputs/second_innovation_h4_20261129/local_r1/forcing_inventory.json) · [数据与复跑范围](asar_repro/outputs/second_innovation_h4_20261129/ARCHIVE.md) · [预注册计划](asar_repro/docs/second_innovation_h4/PLAN.md)

---

# 第二创新点下一批：计时稳健性 P1 与新日期 H3 预注册

当前新批状态：**P1 ready_for_local_validation（48 次任务，24 分钟算法预算）；P2/H3 method_and_dates_preregistered_inputs_not_ready（6 个新 forcing 日期，12 个粒子档案，预计42分钟算法预算，不含下载、漂移和审计）。**

请先查看 [下一批实验计划](asar_repro/docs/second_innovation_next/PLAN.md)、[P1 本地执行手册](asar_repro/docs/second_innovation_next/LOCAL_RUNBOOK.md)、[P1 预定判定门槛](asar_repro/docs/second_innovation_next/P1_DECISIONS.md)、[H3 新日期预注册](asar_repro/docs/second_innovation_next/P2_H3_PREREGISTRATION.md) 和 [日期/方法注册表](asar_repro/docs/second_innovation_next/h3_date_registry.json)。

本批不修改已有八邻接、PGPE、Lazy Prefix 的算法实现或原始结果。P1 的 C0 同程序对照是检验 Hudson 4101 截止时间敏感性，P2 尚未完成强迫场资格审计及专属执行器，不能直接运行 H3。

---

# 当前研究：进展感知的早中段前缀搜索（prepared_not_run）

这是第二创新点下一批的**设计与本地实验交付**。本批原代码与数据保持冻结，新方法 C0_PROGRESS 仅根据搜索中已观察到的进展决定是否启用早中段 OPEN 保留配额；同时重新跑 C0、C0_PREFIX、C0_PROGRESS 三组，每组 4 实例×3 次重复、30 秒。**尚未运行任何新测试和正式实验**。

执行入口：[LOCAL_RUNBOOK.md](asar_repro/docs/eight_neighbor_progress/LOCAL_RUNBOOK.md) · [PLAN.md](asar_repro/docs/eight_neighbor_progress/PLAN.md) · [DECISIONS.md](asar_repro/docs/eight_neighbor_progress/DECISIONS.md) · [THEORY_AND_CLAIMS.md](asar_repro/docs/eight_neighbor_progress/THEORY_AND_CLAIMS.md) · [源代码](asar_repro/src/asar_repro/physical_progress_prefix.py) · [执行器](asar_repro/scripts/run_eight_neighbor_progress.py)

上一批固定配额具有局部正收益但未通过不退化门槛，原始结果仍完整保留在 [local_r3](asar_repro/outputs/eight_neighbor_prefix_order_20261128/local_r3/REPORT.md)。新方案只做一次预登记策略与三组同预算验证，不做参数扫描或新的漂移生成。

---

# 当前批次：滚动规划的严格状态合并验证

分支：**eight-neighbor-rolling-pilot-20261128**  
开发基点：**6084c7d6528a863709466e1dfbb0930459d95414**  
交付状态：**prepared_not_run；完成实现与静态核查后，由用户在本地执行测试和实验。**

上一轮 24 项滚动实验完整有效，但固定五等分配置没有通过原收益门槛。两例 Lake 约 1.2–1.4 秒就由主搜索得到最终最好解，后续约 88%–92% 展开集中在末两个非终止观测阶段。它们当前路线覆盖充分，属于较早进入平台的实例；没有最优性证书，不能据此判定无改进空间。

本轮只增加一个机制因素：**严格比较物理位置、绝对时间、观测 tick 和逐粒子未发现权重，在未来状态完全等价时保留累计 J 最小的代表。** 先测量精确重复率，再验证是否值得启用合并。末端展开多并不自动证明重复率高。

## 研究入口

| 内容 | 文件 |
|---|---|
| Lake 难度、平台与末端展开诊断 | [DIAGNOSIS.md](asar_repro/docs/eight_neighbor_rolling_merge/DIAGNOSIS.md) · [数值复核](asar_repro/docs/eight_neighbor_rolling_merge/diagnostic_readback.json) |
| 两阶段计划与四组对照 | [PLAN.md](asar_repro/docs/eight_neighbor_rolling_merge/PLAN.md) |
| 预检、测试、冻结与本地执行 | [LOCAL_RUNBOOK.md](asar_repro/docs/eight_neighbor_rolling_merge/LOCAL_RUNBOOK.md) |
| 门槛、停止规则和贡献归因 | [DECISIONS.md](asar_repro/docs/eight_neighbor_rolling_merge/DECISIONS.md) |
| 状态等价证明和论文边界 | [THEORY_AND_CLAIMS.md](asar_repro/docs/eight_neighbor_rolling_merge/THEORY_AND_CLAIMS.md) |
| 结果模板与静态审查 | [RESULTS_TEMPLATE.md](asar_repro/docs/eight_neighbor_rolling_merge/RESULTS_TEMPLATE.md) · [REVIEW.md](asar_repro/docs/eight_neighbor_rolling_merge/REVIEW.md) |
| 来源与交付身份 | [reference_manifest.json](asar_repro/docs/eight_neighbor_rolling_merge/reference_manifest.json) · [delivery_manifest.json](asar_repro/docs/eight_neighbor_rolling_merge/delivery_manifest.json) |
| 配置与执行器 | [配置](asar_repro/configs/eight_neighbor_rolling_merge.json) · [执行器](asar_repro/scripts/run_eight_neighbor_rolling_merge.py) |

## 固定执行范围

| 阶段 | 定义 | 任务数 | 名义算法预算 |
|---|---|---:|---:|
| D0 | 四个原实例，各一次仅统计、不剪枝的 shadow 诊断 | 4 | 120 s |
| F30 | D0 通过后，四例 × C0/C1/C0_M/C1_M × 三次重复 | 48 | 1440 s |
| 上限合计 | 先诊断、后验证 | 52 | 1560 s（26 min） |

D0 要求四项完整有效，并至少一例可安全合并的非终止子状态比例 ≥5%、计数 ≥100。未通过则本轮停止。F30 保留原 0.5% J 改善、实例覆盖、非退化及 Pd 门槛；C1_M 对 C0_M 与 C1_M 对 C0 都通过，才讨论滚动的增量收益。通用合并优化和滚动收益分别判定。

所有输入来自同一已见 H2 档案，正式任务仍为八邻接、heading_square、同一 J/Pd、同一动态粒子预测和每任务 30 s 总上限。C0/C1 调用冻结原实现；M 组的索引、键构造和核验均计费。仅保存局部严格等价规则，不输出全局或 ε 最优证书。

新的输出目录为 `asar_repro/outputs/eight_neighbor_rolling_merge_20261128/local_r1/`。旧实验的冻结源码身份包含当时的源码集合；如需重新运行其分析器，应检出原结果提交，而非修改旧协议去接受当前新增文件。

以下保留前轮设计入口和历史说明；本页上方为当前批次。

---

# 前轮：动态粒子场下的一次性／滚动规划最小验证（历史设计）

分支：**eight-neighbor-rolling-pilot-20261128**  
继承参考：**eight-neighbor-physical-study-20261127 @ be048ea2304a25211be546c24cca506e87734049**  
交付状态：**prepared_not_run。仅完成源码、协议和静态核查；测试与实验由用户本地执行。**

本批只回答一个问题：**同一八邻接物理模型、同一动态粒子预测和相同整次任务计算预算下，按执行进展重新规划剩余路线，能否优于当前一次性规划？**

现有模型已在搜索期间使用各未来时刻的粒子位置，并随路径更新未发现质量。此次新增的是分阶段决策及其时间、预算核算；不把动态漂移、负观测或一般滚动规划本身宣称为首次提出，也不预设第二项研究一定有效。

## 两组与固定规模

| 组别 | 规划方式 | 整次任务算法预算 |
|---|---|---:|
| C0 | 冻结的八邻接 `completion_J`，搜索开始前一次规划完整路线 | 30 秒 |
| C1 | 同一搜索规则，初始规划后在任务进度 20%、40%、60%、80% 附近的完整航点触发后续规划；各阶段保留已承诺前缀并优化到原任务截止时刻 | 合计 30 秒，五个名义 6 秒阶段 |

选取 H2 两地区各前两个日期区块、各区块首个粒子 seed：Lake 3101、3201，Hudson 4101、4201。全部属于**已见开发／诊断实例**；不挑选高收益日期，也不把本轮称作独立泛化验证。仅使用主覆盖 `heading_square`、八邻接、原 J／Pd／观测时钟。4 实例 × 2 方法 × 3 次计时重复，共 **24 次 R30，名义算法预算 720 秒（12 分钟）**；本地测试、输入核验、进程启动与外部审计另计。

滚动组重规划时，虚拟无人机沿旧路线的已承诺前缀继续飞行。新后缀须在原评分验证完成、计算预算和承诺航点时限均满足时才可接替；迟到或无改善时继续当前可行路线。不得重置粒子权重、观测时间或任务终点，不新增等待动作。任务时间为仿真时间，无需按真实飞行时长等待；实测计算延迟映射到任务时间轴。

## 本批入口

| 内容 | 文件 |
|---|---|
| 实验问题、固定实例、预算和执行阶段 | [PLAN.md](asar_repro/docs/eight_neighbor_rolling/PLAN.md) |
| 本地拉取、预检、测试、冻结、执行与回传 | [LOCAL_RUNBOOK.md](asar_repro/docs/eight_neighbor_rolling/LOCAL_RUNBOOK.md) |
| 工程门槛、失败处理与停止条件 | [DECISIONS.md](asar_repro/docs/eight_neighbor_rolling/DECISIONS.md) |
| 滚动机制与论文声明范围 | [THEORY_AND_CLAIMS.md](asar_repro/docs/eight_neighbor_rolling/THEORY_AND_CLAIMS.md) |
| 结果说明和证据清单 | [RESULTS_TEMPLATE.md](asar_repro/docs/eight_neighbor_rolling/RESULTS_TEMPLATE.md) |
| 原始代码／输入／共同初始路线锁定 | [reference_manifest.json](asar_repro/docs/eight_neighbor_rolling/reference_manifest.json) |
| 固定配置与实验执行器 | [配置](asar_repro/configs/eight_neighbor_rolling.json) · [执行器](asar_repro/scripts/run_eight_neighbor_rolling.py) |
| 新增滚动调度与前缀求解器 | [physical_rolling.py](asar_repro/src/asar_repro/physical_rolling.py) · [physical_rolling_solver.py](asar_repro/src/asar_repro/physical_rolling_solver.py) |
| 静态审查和交付状态 | [REVIEW.md](asar_repro/docs/eight_neighbor_rolling/REVIEW.md) · [delivery_manifest.json](asar_repro/docs/eight_neighbor_rolling/delivery_manifest.json) |

筛选要求：全部正式记录有效；至少 3/4 实例的 J 中位数改善不低于 0.5%，且两个地区都有通过实例；全部实例 J 无超容差退化；终点 Pd 的下降不超过预声明的 0.5 个百分点。该门槛只用于本轮工程决策，不是显著性检验或新颖性证明。未通过则保存负结果并停止本轮，不自动扩展时域、参数、数据或新信息反馈机制。

八邻接历史结果保留在父提交。H2 的主覆盖六个日期区块均获得正向 J 差异，日期改善中位数约 0.7887%；这是所测试历史重建场景下的实证结果。当前批次进一步与八邻接强版本比较，不能仅凭优于旧四邻接就判为第二项增益。[H2 结果](asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/ANALYSIS.md)

以下保留原分支的历史交付说明；其中“待执行”“H2 尚未启用”等文字描述当时的交付状态，不能覆盖本页当前入口或父提交中的已上传结果。

---

# 下一批：八邻接收益确认、完整路线与发现概率护栏（历史交付说明）

分支：**eight-neighbor-physical-study-20261127**  
固定研究参考：**physical_cached_V2_0 / b3ca640de25c1d5b9d1a7449b5ed6053d9e3f3f1**  
新批交付状态：**prepared_not_run；仅静态核查，测试及实验由用户本地执行。**

上一批已完成：253项测试，8项有限前缀审计，D5 48项、S30 4项、H30 48项有效记录。缓存候选通过原采用门槛；四个同forcing预留实例的主覆盖J均改善，两地区均有收益。但Hudson early的13.49%包含四邻接未找到新完整路线的影响，Lake late的J改善伴随终点Pd下降。下一步专门补强这两处证据，再准备新日期数据验证。

**本轮旧H1全部作为已见开发／诊断数据。**内部参考V2.0绑定上述不可变提交和已有路线；它是论文研究参照，外部baseline身份仍分别记录。新代码以新增文件实现，不修改旧评分器、旧缓存搜索或已上传结果。

## 当前研究入口

| 内容 | 文件 |
|---|---|
| 本地拉取、逐步执行、恢复与回传 | [LOCAL_RUNBOOK.md](asar_repro/docs/eight_neighbor_confirmation/LOCAL_RUNBOOK.md) |
| 固定矩阵、计费和停止范围 | [PLAN.md](asar_repro/docs/eight_neighbor_confirmation/PLAN.md) |
| 方法采用、图收益与Pd约束的分开判定 | [DECISIONS.md](asar_repro/docs/eight_neighbor_confirmation/DECISIONS.md) |
| 上一批结果及其解释边界 | [REVIEW_R2.md](asar_repro/docs/eight_neighbor_confirmation/REVIEW_R2.md) |
| 数学命题、下界后续任务与论文声明边界 | [THEORY_AND_CLAIMS.md](asar_repro/docs/eight_neighbor_confirmation/THEORY_AND_CLAIMS.md) |
| 新天气日期、数据准入与后续H2预注册 | [H2_PREREGISTRATION.md](asar_repro/docs/eight_neighbor_confirmation/H2_PREREGISTRATION.md) |
| 固定输入和共同路线来源 | [reference_manifest.json](asar_repro/docs/eight_neighbor_confirmation/reference_manifest.json) |
| 执行配置与本地入口 | [配置](asar_repro/configs/eight_neighbor_confirmation.json) · [执行器](asar_repro/scripts/run_eight_neighbor_confirmation.py) |
| 唯一完整路线候选与诊断 | [physical_refinement.py](asar_repro/src/asar_repro/physical_refinement.py) |
| 回传说明与交付身份 | [RESULTS_TEMPLATE.md](asar_repro/docs/eight_neighbor_confirmation/RESULTS_TEMPLATE.md) · [delivery_manifest.json](asar_repro/docs/eight_neighbor_confirmation/delivery_manifest.json) |

## 本批执行范围

| 阶段 | 主要问题 | 任务数 | 算法预算 |
|---|---|---:|---:|
| P0 | 旧输入校验、实际本地测试、代码／环境／路线冻结 | 不计正式搜索任务 | 另计 |
| D5 | 两个问题实例的短预算与固定目标达成时间 | 24 | 120秒 |
| D30 | 四例主覆盖与两例axis：诊断缓存控制对照固定补全候选 | 72 | 2160秒 |
| G30 | Lake late在终点Pd不低于共同参考时是否仍有J收益 | 12 | 360秒 |
| R120 | Hudson early四／八邻接对称延长预算，各一项重复 | 4 | 480秒 |
| 合计 | 各阶段独立从共同参考重启 | **112** | **3120秒，52分钟** |

初始化固定为旧H30 repetition 0四邻接最终路线；本次复制和原评分重放计时，历史获得该路线的成本统一单列。所有新候选的构建、缓存、诊断、归档和内部原评分重放均在同一次预算内。保留共同J、同路线Pd、共同观测时钟、20m/s地速、两种方形覆盖代理和四／八邻接同预算对照。

仅测试一个完整路线补全策略及其Pd约束版本。原缓存控制增加诊断，因此不声称与旧墙钟结果逐位复现；新候选包含补全与候选归档，消融归因限于这个固定组合。只返回共同参考不算联合收益，最好的有限预算四邻接路线也不等于其全局最优解。

方法采用需D30全部12组J非退化、至少一个主覆盖组改善≥0.5%、D5目标命中数不下降。未通过就保留冻结参考，保存负结果，不在本批继续搜索参数。H2只完成设计预注册：六个新日期块、每块两个固定seed；数据获取、读取器和覆盖核验尚待准备，**不由当前执行器启动**。

原论文的一般图定义已经允许四／八邻接。因此论文贡献候选集中于物理时间、观测位置和概率更新的一致性、多方向完整路线优化及其受控证据；八邻接本身不作为首次提出的算法，也不自动继承旧ε或STDC最优性保证。

以下保留历史交付说明，其中“待执行”指各自交付时的状态；最新结果以本页当前入口和固定提交为准。

---

# 八邻接后续实验：加速与同 forcing 预留实例（历史交付说明）

分支：**eight-neighbor-physical-study-20261127**  
本批基点：上一批结果提交 **97dd989a488da8604b97fd287162e1b625310501**  
本批交付状态：**prepared_not_run；实现、配置、测试和协议已准备，仅静态检查。**

本批回答两个问题：**保持评分和搜索语义一致的缓存实现，能否把已有好路线更稳定地推进到 5 秒预算内；固定实现之后，八邻接的收益能否迁移到同一 forcing 范围内的新任务时段和新粒子 seed？**

## 当前入口

| 内容 | 文件 |
|---|---|
| 本地逐条命令、输入恢复、冻结、失败处理和回传 | [LOCAL_RUNBOOK.md](asar_repro/docs/eight_neighbor_followup/LOCAL_RUNBOOK.md) |
| 上一批结果及本批设计理由 | [REVIEW_R1.md](asar_repro/docs/eight_neighbor_followup/REVIEW_R1.md) |
| 固定矩阵与计算成本 | [PLAN.md](asar_repro/docs/eight_neighbor_followup/PLAN.md) |
| 后端采用、预留实例与停止门槛 | [DECISIONS.md](asar_repro/docs/eight_neighbor_followup/DECISIONS.md) |
| 结果分析模板 | [RESULTS_TEMPLATE.md](asar_repro/docs/eight_neighbor_followup/RESULTS_TEMPLATE.md) |
| 预注册配置与分阶段执行器 | [配置](asar_repro/configs/eight_neighbor_followup.json) · [执行器](asar_repro/scripts/run_eight_neighbor_followup.py) |
| 唯一缓存候选与新实例准备器 | [physical_accel.py](asar_repro/src/asar_repro/physical_accel.py) · [physical_followup_data.py](asar_repro/src/asar_repro/physical_followup_data.py) |
| 交付身份与静态核验 | [delivery_manifest.json](asar_repro/docs/eight_neighbor_followup/delivery_manifest.json) |

## 本批固定规模与执行顺序

| 阶段 | 内容 | 任务数 | 算法预算合计 |
|---|---|---:|---:|
| P0 | 8 个测试文件；8 项共同前缀严格数值审计 | 不计正式性能任务 | 另计 |
| D5 | 2 旧档案 × 2 覆盖 × 2 邻接 × 2 后端 × 3 次，各 5 秒 | 48 | 240 秒 |
| 锁定后端／准备 H1 | 先按 D5 选择，再生成四份固定时窗和 seed 的档案 | 漂移准备另计 | 另计 |
| S30 | 每份新档案生成一条共同初始路线，各 30 秒 | 4 | 120 秒 |
| 冻结 H1／H30 | 4 新实例 × 2 覆盖 × 2 邻接 × 3 次，各 30 秒，只用一个后端 | 48 | 1440 秒 |
| 正式合计 | 不含 P0、漂移、启动、输入与外部审计 | **100** | **1800 秒，30 分钟** |

沿用原 J、Pd、20 m/s 地速和共同观测时钟。两种方形覆盖仍是未标定的几何代理。四／八邻接和原／缓存后端严格同预算；完整路线重放及缓存建造计入算法时间。S30 生成成本另列，H30 计入同一初始路线的复制与重新评分。

D5 未达到加速采用条件而正确性通过时，H1 回退原后端继续。H1 固定为 Lake 的 ±1 小时时窗及 seed 1041/1042，Hudson 的 ±2 小时时窗及 seed 2041/2042；数据层级为 **same_forcing_shifted_window_new_seed**。这只能检验同 forcing 条件下的新实例迁移，不能写成独立天气或跨海区泛化。原始 forcing 不在 Git 中，必须恢复既有本地 B1 包；执行器不下载或替换数据。

主覆盖至少 2/4 新实例改善 ≥0.5%，四例均不退化，并通过预定 axis 敏感性门槛，才保留有限迁移信号。赢家只来自一个场景时单独标记。H2 新天气、300 秒、Fundy、任意角度与新 STDC 机制没有自动启用。

## 上一批已经执行的结果

上一批已上传：120 项测试通过，A48、B5 24、B30 24 项完整。Lake 在主覆盖下 J 改善约 2.97%；30 秒 axis 改善约 3.17%。Hudson 的主覆盖 30 秒改善约 0.335%，axis 没有改善。正式 B5 状态仍为 `sensor_sensitive`，B30 为 `longer_budget_signal_pending_followup`。新批次尚未运行，不能沿用这些通过数。

[上一批原始分析](asar_repro/outputs/eight_neighbor_physical_20261127/local_r1/ANALYSIS.md) · [结构化汇总](asar_repro/outputs/eight_neighbor_physical_20261127/local_r1/summary.json) · [本批对旧证据的解释](asar_repro/docs/eight_neighbor_followup/REVIEW_R1.md)

以下保留旧批次交付说明原文，其中“待执行”和 `not_run` 是各自最初交付状态；当前已上传结果以上述入口为准。

---

# 四／八邻接物理一致性实验（待本地执行）

分支：**eight-neighbor-physical-study-20261127**  
基点：上一批结果提交 **3399015cdf2e20dabe5895e30e3ae812bb68b049**  
交付状态：**源码、协议、配置和测试已准备；仅静态检查，测试与实验均 `not_run`。**

本批推进一个明确的问题：**同一条历史强路线起步，在相同地速、飞行时长、观测时钟与覆盖假设下，开放对角运动能否改善 SAR 搜索质量？** 请先按本地说明验证，再执行预定矩阵；不会自动启动长预算或生成新漂移档案。

## 本批入口

| 内容 | 文件 |
|---|---|
| 逐条本地命令、预检、测试、冻结与回传 | [LOCAL_RUNBOOK.md](asar_repro/docs/eight_neighbor_physical/LOCAL_RUNBOOK.md) |
| 有限实验矩阵与成本范围 | [PLAN.md](asar_repro/docs/eight_neighbor_physical/PLAN.md) |
| 恒速运动、共同观测时钟与概率评分 | [MODEL.md](asar_repro/docs/eight_neighbor_physical/MODEL.md) |
| 同预算判断门槛、负结果与停止规则 | [DECISIONS.md](asar_repro/docs/eight_neighbor_physical/DECISIONS.md) |
| 结果填写与证据清单 | [RESULTS_TEMPLATE.md](asar_repro/docs/eight_neighbor_physical/RESULTS_TEMPLATE.md) |
| 原论文、any-angle 与状态格的适用边界 | [LITERATURE.md](asar_repro/docs/eight_neighbor_physical/LITERATURE.md) |
| 固定配置 / 执行器 | [配置](asar_repro/configs/eight_neighbor_physical.json) · [执行器](asar_repro/scripts/run_eight_neighbor_physical.py) |
| 物理评分 / 搜索与独立 toy 枚举 | [physical_model.py](asar_repro/src/asar_repro/physical_model.py) · [physical_search.py](asar_repro/src/asar_repro/physical_search.py) |
| 交付状态与静态核验清单 | [delivery_manifest.json](asar_repro/docs/eight_neighbor_physical/delivery_manifest.json) |

## 本批固定矩阵

| 阶段 | 内容 | 任务数 | 算法预算 |
|---|---|---:|---:|
| P0 | 原始代码与输入保护、评分桥接、实际本地测试、冻结 | 不计性能任务 | 另计 |
| A | 六个 toy × 两种覆盖 × 四／八邻接 × 研究搜索／独立枚举 | 48 | 288 秒 |
| B5 | Lake / Hudson × 两种覆盖 × 四／八邻接 × 三次重复，各 5 秒 | 24 | 120 秒 |
| B30 | 同矩阵重新起步，各 30 秒 | 24 | 720 秒 |
| 合计 | 不包含 P0 与进程/I/O/审计开销 | **96** | **1128 秒（18 分 48 秒）** |

正交边长为 d，对角边长为 sqrt(2)d，两组保持 20 m/s 和原观测时刻。航段与探测时刻分开，允许在边内观测；末边在 H 截断仍要评满 H。固定飞行时长意味着两组实际航程均为 vH。保留原粒子身份、特殊箱质量、无等待、自由终点和原 J/Pd 公式。

主要覆盖 `heading_square` 随飞行方向转动；同预算 `axis_square` 保持世界轴方向，用于敏感性分析和旧四邻评分桥接。两者均是**未校准几何代理**。平方边长采用一个原网格宽度，不把 sweep width 当作已知实机视场。

四／八邻接共用新增的 paper-guided anytime 研究适配器，仅动作图不同。它不是原论文求解器逐位复现，没有继承旧 STDC 或 epsilon 证书。初始化使用相同的历史强四邻接路线并按新模型重放；原路线离线生成成本统一不计，复制、评分、内部预处理和候选重放均计时。

**正式比较是在新模型内部的四／八邻接之间进行。** 旧模型 J 的绝对值只做桥接核验；保持指标公式，不等于跨模型直接归因。B5 质量门槛与覆盖敏感性均通过，才标记待独立验证的筛选信号；B30 独立判断，不能改写 B5。Fundy、300 秒、any-angle、状态格与独立档案均未启用。

以下保留上一批的结果、研究入口和复现说明。

---

# 同一模型下的完整路线求解实验

分支：**solver-paradigm-study-20261127**  
基点：STDC 最终评估提交 **12b16441fbc5cae8539dcd247d46f7c27d5b8f12**  
本地执行状态：**P0、A、B5、B30 已完成，C300 未触发。** 冻结源码为 `a349daf`。A 阶段 9 个 tiny 实例的 count 与独立 DFS 一致。Lake 与 Hudson 的 5 秒筛选中，ILS 和 CEM 均未通过质量或时间门槛。

[结果分析与逐次证据](asar_repro/outputs/solver_paradigm_study_20261127/local_r1/ANALYSIS.md) · [逐次指标 CSV](asar_repro/outputs/solver_paradigm_study_20261127/local_r1/comparison.csv) · [C300 筛选记录](asar_repro/outputs/solver_paradigm_study_20261127/local_r1/C300_selection.json)

本批回答两个问题：保持原来的粒子、探测、运动与 J 指标，改换完整路线求解机制能否找到更好的路线；在可控制的小中规模实例上，已有解到底离最优还有多远。

## 从这里开始

1. 阅读[本地运行说明](asar_repro/docs/solver_paradigm_study/LOCAL_RUNBOOK.md)，在已有 maritime-sar 环境执行 P0。
2. 按[实验协议](asar_repro/docs/solver_paradigm_study/plan.md)依次执行 A、B5、B30。
3. 仅在自动筛选触发时运行 C300；按[判断与停止规则](asar_repro/docs/solver_paradigm_study/decisions.md)解释结果。
4. 汇总原始记录，填写[结果分析模板](asar_repro/docs/solver_paradigm_study/results_template.md)，将结果推回本分支。

**不要把本次静态检查、上一批测试成绩或历史最好值写成新算法已验证的结果。** 本地 validate 和 A 阶段会检查原评分一致性、完整路线合法性和 count 模型数值结果；失败时后续正式阶段被阻断。

## 已准备的内容

| 内容 | 入口 |
|---|---|
| 有限实验协议、预算和顺序 | [plan.md](asar_repro/docs/solver_paradigm_study/plan.md) |
| Windows / Linux 本地命令、失败处理与回传 | [LOCAL_RUNBOOK.md](asar_repro/docs/solver_paradigm_study/LOCAL_RUNBOOK.md) |
| ILS 与完整时域 CEM 的实际机制、参数 | [route_methods.md](asar_repro/docs/solver_paradigm_study/route_methods.md) |
| 完整单位流、命中次数与整数割线数学模型 | [count_model.md](asar_repro/docs/solver_paradigm_study/count_model.md) |
| 质量、时间、延长诊断与停止门槛 | [decisions.md](asar_repro/docs/solver_paradigm_study/decisions.md) |
| 原始论文与适用边界 | [literature.md](asar_repro/docs/solver_paradigm_study/literature.md) |
| 冻结配置与输入指纹 | [solver_paradigm_study.json](asar_repro/configs/solver_paradigm_study.json) |
| 独立本地执行器 | [run_solver_paradigm_study.py](asar_repro/scripts/run_solver_paradigm_study.py) |
| ILS / CEM 源码 | [route_optimizers.py](asar_repro/src/asar_repro/route_optimizers.py) |
| 小中规模数值标尺 | [count_oracle.py](asar_repro/src/asar_repro/count_oracle.py) |

## 固定的实验规模

| 阶段 | 内容 | 任务数 | 算法预算合计 |
|---|---|---:|---:|
| P0 | 本地依赖、输入、测试与冻结 | 不作为性能实验 | 取决于本地验证 |
| A | 18 个诊断实例；五种路径方法、count；tiny 加独立 DFS | 117 | 1125 秒 |
| B5 | Lake / Hudson，5 秒，确定性各 3 次、随机各 5 seeds | 38 | 190 秒 |
| B30 | 同矩阵独立运行 30 秒 | 38 | 1140 秒 |
| C300 | B30 信号触发的有限延长诊断 | 最多 8 | 最多 2400 秒 |
| H | 独立档案验证 | 未设计、未启用 | 不自动执行 |

A+B5+B30 的算法上限合计 **2455 秒（40 分 55 秒）**。这不是总运行时间承诺：进程启动、输入与哈希检查、测试、结果审计、I/O、报告及 watchdog 余量另计。某些方法会提前完成；失败会停止阶段。

## 方法与共同契约

主要对照为 paper_baseline、anytime_zero、anytime_mass；新候选为 ILS 和完整 T 步 CEM。count 模型仅在诊断实例运行，没有自动对 500 粒子真实场景启动完整 MILP。

所有方法保持四邻移动、无等待、固定起点、自由终点、t=0 不探测、原粒子身份与特殊 bins、未发现质量不归一化；最小化原 J，Pd 使用同一路线单列。正式比较均由冻结共同 PT 起步，计时包含路径复制和原评分复算；共同 PT 的原离线生成成本统一不计。历史参考只用于重放核验与目标阈值，不交给新方法热启动。

Fundy 的物理方向未验证标签继续保留，本批不进入主要矩阵。Frank–Wolfe、ALNS 自适应权重、学习方法、新场景和独立档案属于后续候选，未自动启用。

## 继承的研究结论

上一批结论仍是：暂停以 STDC 性能微调为中心的投入，保留其数学下界和审计价值。两个主场景同 5 秒预算的 zero/mass/STDC 最终质量相同，STDC 达到同质量更慢；该结论没有证明全局近最优，也未检验完不同路线求解范式。

- [上一批完整报告与原始记录](asar_repro/outputs/stdc_final_assessment_20261125_r1/FINAL_REPORT.md)
- [历史研究交接](asar_repro/RESEARCH_HANDOFF_20261125.md)
- [原论文阶段 0–8 复现入口](asar_repro/README.md)

本地验证证据和原始运行记录见上方结果入口。初次交付时的 `not_run` 状态保留在设计文档中。

