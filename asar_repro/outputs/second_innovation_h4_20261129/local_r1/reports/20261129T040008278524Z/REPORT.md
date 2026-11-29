# H4 新历史天气日期验证

状态为 **h4_no_transfer**。

S30 合格 12/12，E30 合格 108/108。
Gated 对 C0 达到 0.1% J 门槛共 2/6 日期，Lake 1/3，Hudson 1/3。
Gated 对 Lazy 达到 0.1% J 门槛共 1/6 日期，其中 Hudson 1/3。

相较配对 C0 的 Pd 护栏风险 seed 为 无。日期级和 seed 级 J 退化护栏分别为 通过、通过。

| 日期块 | 地区 | 配对 | 日期 J 改善 | 最差 seed Pd 变化（百分点） |
|---|---|---|---:|---:|
| 2025-07-29 | Lake Ontario | Gated_vs_C0 | +0.0000% | +0.00000 |
| 2025-07-29 | Lake Ontario | Gated_vs_Lazy | +0.0000% | +0.00000 |
| 2025-07-29 | Lake Ontario | Lazy_vs_C0 | +0.0000% | +0.00000 |
| 2025-08-19 | Lake Ontario | Gated_vs_C0 | +1.0958% | -0.12826 |
| 2025-08-19 | Lake Ontario | Gated_vs_Lazy | +0.0000% | +0.00000 |
| 2025-08-19 | Lake Ontario | Lazy_vs_C0 | +1.0958% | -0.12826 |
| 2025-10-07 | Lake Ontario | Gated_vs_C0 | +0.0089% | -0.02211 |
| 2025-10-07 | Lake Ontario | Gated_vs_Lazy | +0.0000% | +0.00000 |
| 2025-10-07 | Lake Ontario | Lazy_vs_C0 | +0.0089% | -0.02211 |
| 2025-08-22 | Hudson Bay | Gated_vs_C0 | +2.4630% | +0.00000 |
| 2025-08-22 | Hudson Bay | Gated_vs_Lazy | +2.3458% | -1.50353 |
| 2025-08-22 | Hudson Bay | Lazy_vs_C0 | +0.1169% | +0.00000 |
| 2025-08-29 | Hudson Bay | Gated_vs_C0 | +0.0000% | +0.00000 |
| 2025-08-29 | Hudson Bay | Gated_vs_Lazy | +0.0000% | +0.00000 |
| 2025-08-29 | Hudson Bay | Lazy_vs_C0 | +0.0000% | +0.00000 |
| 2025-10-10 | Hudson Bay | Gated_vs_C0 | +0.0000% | +0.00000 |
| 2025-10-10 | Hudson Bay | Gated_vs_Lazy | -0.1247% | -0.69264 |
| 2025-10-10 | Hudson Bay | Lazy_vs_C0 | +0.1244% | +0.00000 |

## 资源与交付

| 臂 | 有效/计划 | RSS 中位数 MiB | OPEN 中位数 | CPU 合计秒 | 外层耗时中位数秒 | S30 交付 |
|---|---:|---:|---:|---:|---:|---:|
| Gated | 36/36 | 384.91 | 52538 | 980.44 | 28.096 | 3 |
| C0 | 36/36 | 258.59 | 29418 | 985.48 | 28.048 | 6 |
| Lazy | 36/36 | 397.41 | 53678 | 985.94 | 28.101 | 6 |

正式对照采用相同 30 秒外层预算和 2 秒交付预留。历史 nowcast 用于历史强迫场重建。日期为外推单位，seed 和计时重复分别嵌套在日期及 seed 内。结论限于本协议的实例和预算。

[运行证据](runs.csv) · [seed 配对](seed_pairs.csv) · [同钟剩余质量差分](survival_differences.csv) · [J 与资源图](date_gain_memory.png)
