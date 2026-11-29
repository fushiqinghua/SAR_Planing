# 02 / 方法论点—源码—证据快捷索引

配合 [完整方法素材 v2](01_methods_materials_v2.md) §A、§1–6、§10 使用。此表是导航，不替代原始报告和完整方法推导。链接固定到已核对的历史提交，避免分支移动改变证据身份；内部编号 [B#]、[E#]、[R#] 见主文档与 [引言证据库](../01_introduction/06_evidence_index.md)。

## A. 基线、继承与改进关系

| 论点/写作任务 | 直接证据 | 使用边界 |
|---|---|---|
| 原 A^SAR 已有动态信念、累计未发现质量、启发式路径前缀搜索 | [原论文 R4](https://arxiv.org/html/2511.10792v2)、[论文与实现对照 B2](https://github.com/fushiqinghua/SAR_Planing/blob/81b9be9b51625ed9012a69f9cb90e296bf2ec5c2/asar_repro/docs/paper_comparison.md) | 不称本文首次使用动态概率搜索/A* 或八邻接；原文实验 PT/ACO，不是 GA |
| 本地离散 Baseline v1.1 | [B7 最终报告 B1](https://github.com/fushiqinghua/SAR_Planing/blob/81b9be9b51625ed9012a69f9cb90e296bf2ec5c2/asar_repro/docs/baseline_v1.1/final_validation_report.md)、[初始复现报告](https://github.com/fushiqinghua/SAR_Planing/blob/81b9be9b51625ed9012a69f9cb90e296bf2ec5c2/asar_repro/docs/final_reproduction_report.md) | 234 项测试与 11/11 门槛属于基线报告；历史数据重建并非作者原实验逐点复现 |
| 原离散模型与启发式 | [motion.py](https://github.com/fushiqinghua/SAR_Planing/blob/81b9be9b51625ed9012a69f9cb90e296bf2ec5c2/asar_repro/src/asar_repro/motion.py)、[belief.py](https://github.com/fushiqinghua/SAR_Planing/blob/81b9be9b51625ed9012a69f9cb90e296bf2ec5c2/asar_repro/src/asar_repro/belief.py)、[objective.py](https://github.com/fushiqinghua/SAR_Planing/blob/81b9be9b51625ed9012a69f9cb90e296bf2ec5c2/asar_repro/src/asar_repro/objective.py)、[heuristic.py](https://github.com/fushiqinghua/SAR_Planing/blob/81b9be9b51625ed9012a69f9cb90e296bf2ec5c2/asar_repro/src/asar_repro/heuristic.py)、[search.py](https://github.com/fushiqinghua/SAR_Planing/blob/81b9be9b51625ed9012a69f9cb90e296bf2ec5c2/asar_repro/src/asar_repro/search.py) | 本地 paper_greedy 动态反例已记录，不宣称获原论文 ε 认证 |
| 物理化模型桥接与理论 | [MODEL.md](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/docs/eight_neighbor_physical/MODEL.md)、[THEORY_AND_CLAIMS.md](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/docs/eight_neighbor_confirmation/THEORY_AND_CLAIMS.md) | 四邻接/axis_square 同输入、同边界与时钟时的评分桥接；可行域包含关系不保证固定墙钟输出必然更优 |

## B. 第一项：任务建模与基础求解

| 模块 | 源码/实际验证 | 对应科学问题与说明 |
|---|---|---|
| 风流、粒子轨迹与 UTC | [historical_drift.py](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/src/asar_repro/historical_drift.py)、[opendrift_adapter.py](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/src/asar_repro/opendrift_adapter.py)、[h2_inputs.py](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/src/asar_repro/h2_inputs.py) | 目标漂移、初始不确定、外生粒子预测；历史 nowcast 不保证任务当时可得 |
| 米制坐标及状态质量 | [gridding.py](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/src/asar_repro/gridding.py)、[physical_followup_data.py](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/src/asar_repro/physical_followup_data.py) | AEQD、固定 ID、land/outside/inactive/unknown 质量不删除 |
| 物理运动及观测 | [physical_model.py](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/src/asar_repro/physical_model.py) | 真实边长/固定地速、边内观测、航向覆盖代理、末边截断、统一 J/Pd |
| 粗格引导与精确缓存 | [physical_search.py](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/src/asar_repro/physical_search.py)、[physical_accel.py](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/src/asar_repro/physical_accel.py) | 引导仅用于排序；不是已证明下界，缓存不改变精确转移 |
| 基础求解与补全 | [physical_refinement.py](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/src/asar_repro/physical_refinement.py) | C0 的 g-only 剪枝、完整可行 incumbent、贪心补全与回放 |
| H2 六日期四/八邻接比较 | [H2 ANALYSIS](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/ANALYSIS.md)、[日期 CSV](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/date_comparison.csv) | 6/6 日期达主 J 门槛，两个 footprint 同协议；只验证动作空间切面，不能视作整套框架相对原版独立消融 |
| 场景对象与参数 | [Lake 3101](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/inputs/lake_h2_d1_s3101/request.json)、[Hudson 4101](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/inputs/hudson_h2_d1_s4101/request.json) | PIW-2 与 LIFE-RAFT-DB-10 分别为落水者及救生筏对象；Lake Ontario 是内陆湖泊验证场景 |

## C. 第二项：自适应求解优化

| 模块 | 源码/报告 | 对应科学问题与说明 |
|---|---|---|
| 入口概率收益门控 | [gated_solver.py](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/outputs/p2_h3_gated_30s/gated_solver.py) coverage_ratio、entry_mode | 使用共同 S30 早期发现贡献比例；阈值为已冻结经验参数 |
| 进展感知前缀调度 | [physical_progress_prefix.py](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/src/asar_repro/physical_progress_prefix.py)、[physical_lazy_prefix.py](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/src/asar_repro/physical_lazy_prefix.py) | 先单堆、符合资格与进展条件才分堆/保留配额；没有持续必然三堆 |
| 真实 OPEN 限宽续接 | [gated_solver.py](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/outputs/p2_h3_gated_30s/gated_solver.py) rescue_eligible、select_prefixes、bounded_completion、solve_gated | 全局分支检查点触发，从真实 OPEN 选根；原队列保留，侧路候选按原模型回放 |
| 无益扩张与深层完整解困难 | [H3 前沿诊断](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/outputs/p2_h3_frontier_diagnostic/results/local_r1/analysis_final/REPORT.md) | 4501 同展开数同 J 的资源差异；4601 延长预算只作诊断，不当作 30 秒成绩 |
| 30 秒机制验证 | [H3 Gated 报告](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/outputs/p2_h3_gated_30s/results/local_r1/analysis/REPORT.md)、[H4 最终总结](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/outputs/second_innovation_h4_20261129/FINAL_SUMMARY.md)、[五臂消融协议](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/docs/second_innovation_h4/ABLATION_PLAN.md) | 区分 C0/Lazy/GateOnly/RescueOnly/FullGated，4501 资源、4601 质量归因；已见实例不是独立迁移 |
| 独立 H4 六日期 | [最终报告](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/outputs/second_innovation_h4_20261129/FINAL_SUMMARY.md)、[判定规则](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/docs/second_innovation_h4/DECISION_RULES.md)、[冻结协议](https://github.com/fushiqinghua/SAR_Planing/blob/5f64283267687b738a10293e98bea5ab0ac0e603/asar_repro/outputs/second_innovation_h4_20261129/local_r1/protocol.json) | 2/6 达预设 0.1% J 门槛，h4_no_transfer；Gated 对 C0 RSS 中位更高，必须保留局限 |

## D. 不得混淆的比较层级

原始离散 A^SAR 与本地 Baseline v1.1 是研究来源；C0 为物理化基础求解器；FullGated 为进一步计算组织改进。H2 对应相同物理求解器内四/八邻接，H3/H4 对应八邻接同模型的 C0、Lazy、Gated 和消融。各批次环境、输入、预算不同，不能拼接成一张声称原 A^SAR 到 FullGated 的同协议总体提升表。真实转弯/返航、传感器标定、实飞及严格 ε 证书均未验证。详细原始数值和理论推导以主文档及冻结证据为准。
