# H4 与机制消融最终核验

实验基于分支 eight-neighbor-rolling-pilot-20261128 的预注册提交 42b8cd5945602d93397febdfdb5facd3b08c25f7。H4 主实验结论为 **h4_no_transfer**。12 项 S30、108 项 E30 和独立消融的 75 项试验全部有效，全部交付路线均从冻结粒子档案重新进行原模型与独立标量重放。

## 新日期正式对照

| 新日期 | 地区 | Gated 对 C0 的日期级 J 改善 | Gated 对 Lazy 的日期级 J 改善 |
|---|---|---:|---:|
| 2025-07-29 | Lake Ontario | 0.0000% | 0.0000% |
| 2025-08-19 | Lake Ontario | +1.0958% | 0.0000% |
| 2025-10-07 | Lake Ontario | +0.0089% | 0.0000% |
| 2025-08-22 | Hudson Bay | +2.4630% | +2.3458% |
| 2025-08-29 | Hudson Bay | 0.0000% | 0.0000% |
| 2025-10-10 | Hudson Bay | 0.0000% | −0.1247% |

Gated 对 C0 达到 0.1% J 门槛的日期为 2/6，Lake 与 Hudson 各 1/3，低于预注册的 4/6 和每区域 2/3。日期级和 seed 级 J 退化护栏均通过，12 个 seed 相对 C0 的 Pd 也都通过护栏。Gated 对 Lazy 只有 1/6 个日期达到 0.1% 门槛。在这一日期的 5402 上，Gated 对 Lazy 的 Pd 低 1.50353 个百分点。

Hudson 的 5401 在 3/3 次 Gated 正式试验中均由限宽续接交付同一条完整路线。J 从 C0 的 59.188987200 降至 56.273365920，Pd 从 3.6223200% 增至 17.5151808%。同日的 5402 在 Gated 与 C0 间 J/Pd 持平。

| 方法 | 交付改进次数 | 峰值 RSS 中位数（MiB） | 峰值 OPEN 中位数 | 外层耗时中位数（秒） |
|---|---:|---:|---:|---:|
| C0 | 30/36 | 258.59 | 29,418 | 28.048 |
| Lazy | 30/36 | 397.41 | 53,678 | 28.101 |
| Gated | 33/36 | 384.91 | 52,538 | 28.096 |

Gated 的峰值 RSS 中位数较 Lazy 低 3.14%，较 C0 高 48.85%。E30 最长外层耗时 28.16827 秒。原始记录区分内层时限停止、OPEN 上限、按时改进与 S30 交付。

[主实验报告](local_r1/reports/20261129T040008278524Z/REPORT.md) · [逐次结果](local_r1/reports/20261129T040008278524Z/runs.csv) · [日期级与资源图](local_r1/reports/20261129T040008278524Z/date_gain_memory.png) · [120 项原始记录](local_r1/runs/)

## 五个已见 H3 实例的消融

- **4601** 的 RescueOnly 和 FullGated 各 3/3 次交付同一条限宽续接路线，J 为 55.196889792，Pd 为 23.0175504%。GateOnly、Lazy 和 C0 均为 J 56.465312688、Pd 16.6366512%。这组同预算对照把可复现的路线收益定位到限宽续接。
- **4501** 五臂保持 J 55.655905440、Pd 19.1407008%。GateOnly 对 Lazy 的峰值 RSS 中位数从 381.75 MiB 降到 106.37 MiB，OPEN 从 49,262 降到 1,987，降幅分别为 72.1% 和 96.0%。该实例上入口门控选择全局队列，质量保持的资源收益可在 GateOnly 复现。
- **3401** 的 GateOnly、Lazy 和 FullGated 都保留 J 11.343163824 与 Pd 96.01276384%，相对 C0 的 Pd 降幅为 0.44315 个百分点。RescueOnly 与 C0 的 J/Pd 相同。
- **4401** 的 GateOnly 和 FullGated 均复现 C0 的 J/Pd，峰值 OPEN 中位数从原 Lazy 的 46,302 降为 451。**4402** 五臂全部交付共同 S30。

[消融报告](../second_innovation_h4_ablation_20261129/local_r1/reports/20261129T043849325707Z/REPORT.md) · [消融配对](../second_innovation_h4_ablation_20261129/local_r1/reports/20261129T043849325707Z/seed_pairs.csv) · [消融对照图](../second_innovation_h4_ablation_20261129/local_r1/reports/20261129T043849325707Z/date_gain_memory.png) · [75 项原始记录](../second_innovation_h4_ablation_20261129/local_r1/runs/)

## 数据、实现与测试

六个主日期均通过官方原生数据资格审计。Lake 每日期使用 5 个 HRRR 和 5 个 LOOFS 有效帧，Hudson 每日期使用 11 个 GFS 和 31 个 HYCOM 有效帧。HYCOM 使用官方 DAP2 原生切片。原始字节与收据存在 data/raw/h4。每个固定 seed 在 Python 3.11.18 和 OpenDrift 1.14.12 下只生成一次 500 粒子档案，质量守恒最大误差约 6.66e−16，陆地、域外和未知状态的质量按原模型保存。历史 nowcast 用于历史强迫场重建。

专项 279 项、全量 1,884 项及 29 个 subtests 均通过。日志保留了先前 Windows DLL 和硬链接环境失败及完整复跑证据。265 个冻结 H3 源文件逐个核验，正式 Gated 直接调用原 Git blob 所绑定的实现。

新增实施代码为 scripts/h4_protocol.py、scripts/h4_acquire.py、scripts/h4_hycom.py、src/asar_repro/h4_forcing.py、scripts/prepare_eight_neighbor_h4.py、scripts/h4_ablation.py、scripts/run_eight_neighbor_h4.py、scripts/report_eight_neighbor_h4.py。新增测试为 tests/test_h4_forcing.py 和 tests/test_h4_execution.py。

[日期与来源核验](local_r1/qualification/20261129T030208726024Z.json) · [粒子锁](local_r1/inputs_lock.json) · [正式协议](local_r1/protocol.json) · [测试日志](local_r1/validation/20261129T025158240126Z/full.stdout.log) · [最终指纹核验](local_r1/commands/final_verification.json) · [复跑说明](README.md)
