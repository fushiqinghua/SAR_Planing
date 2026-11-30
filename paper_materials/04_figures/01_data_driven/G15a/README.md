# G15a 资源与机制消融

采用 [local_r1](local_r1/) 的四份单面板图。按各自的预设协议比较，右侧列出对应的原单位数值。

| 图件 | 对照口径 | 读图结论 |
|---|---|---|
| [4501 五臂资源消融](local_r1/G15a_4501_ablation_resources.pdf) | 30 秒，各三次资源中位，Lazy = 100% | 五臂 J/Pd 等值。GateOnly 相对 Lazy 的峰值 OPEN 和 RSS 分别下降约 96.0% 和 72.1%。 |
| [4601 五臂质量消融](local_r1/G15a_4601_ablation_quality.pdf) | 30 秒，各三次中位 J 对应同一路线 Pd | RescueOnly 与 FullGated 均三次交付限宽续接路线，得到相同的 2.2464% J 改善及 +6.3809 个百分点 Pd。 |
| [4501 固定工作量诊断](local_r1/G15a_4501_fixed_work.pdf) | 32,768 次展开，前 1,024 次共享，各三次资源中位 | 三堆全局与三堆配额的 J/Pd 等值，峰值 OPEN 分别为 1,974 和 44,033。 |
| [完整 H4 资源对照](local_r1/G15a_H4_resources.pdf) | 108 次 E30，各方法 36 次，C0 = 100% | Gated 的峰值 RSS 中位数为 384.91 MiB，C0 为 258.59 MiB。 |

4601 的两次 120 秒尝试归入独立的 [容量诊断 CSV](local_r1/capacity_4601.csv)。首轮记录为 `returned_after_deadline`，复跑在 118.221343 秒交付。30 秒图件均采用各自的冻结对照档案。

4 项专项测试及 75 次消融、108 次 H4 E30、45 次固定工作量和两次容量尝试的档案核验通过。170 mm PDF、SVG 与 600 dpi PNG 已复核。

[题注](local_r1/caption.md) · [五臂全实例 CSV](local_r1/ablation_all_seeds.csv) · [H4 资源 CSV](local_r1/H4_resource_summary.csv) · [固定工作量 CSV](local_r1/fixed_work_4501.csv) · [QA](local_r1/qa.json) · [指纹](local_r1/provenance.json) · [测试与版式核验](../G16_G15a_validation/local_r1/) · [设计与复跑命令](../G16_G15a_generation.md)
