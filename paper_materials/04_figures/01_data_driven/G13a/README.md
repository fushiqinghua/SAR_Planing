# G13a 同一物理时刻的四邻接与八邻接航迹

采用 [local_r1](local_r1/) 的两份插图。第 16 次观测（148.16 s）用于正文，任务截止的第 49 次观测（453.74 s）用于完整航迹补充。两图共享局部视野和 0–2.2572% 线性色标。概率图来自各自航迹在对应时刻的未发现质量。

| H2 Lake Ontario 2025-09-23 | 八邻接相对四邻接的 J 改善 | 前 16 次观测贡献的全程 J 降幅 |
|---|---:|---:|
| Seed 3301 | 11.6925% | 74.6548% |
| Seed 3302 | 13.4304% | 83.0798% |

两例来自该批 H2 日期级收益最大的一天，用于解释搜索收益出现的时段。每个 seed 的两条路线沿用同一个 S30、观测时钟和固定航时。两例八邻接末点均使用回放确认的实际截断位置。沿用原 H2 H30 有效性和预算处置口径。全部日期汇总见 [G14a](../G14a/README.md)。

[正文 PDF](local_r1/G13a_trajectory_k16.pdf) · [完整航迹 PDF](local_r1/G13a_trajectory_k49.pdf) · [题注](local_r1/caption.md) · [200 状态 CSV](local_r1/timeline.csv) · [重建质量 NPZ](local_r1/reconstructed_mass.npz) · [数值核验](local_r1/qa.json) · [来源与指纹](local_r1/provenance.json)

通过 4 项专项测试、四条路线的双评分器和 200 个状态的质量与航迹前缀核验。已检查 170 mm 整栏 PDF 的 96 和 150 dpi 渲染及 SVG 浏览器渲染。PDF、SVG、600 dpi PNG 均随对应图件保存。 [测试日志及制图复核](../G13a_G14a_validation/) · [设计与复跑命令](../G13a_G14a_generation.md)

复核后采用 local_r1 的 [正式中文题注](thesis_caption_zh.md)，原图及核验记录不变。
