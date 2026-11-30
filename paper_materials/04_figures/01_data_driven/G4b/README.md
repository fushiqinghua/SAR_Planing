# G4b 未发现概率质量与规划前缀演化

采用 [local_r3](local_r3/) 作为论文插图。图件复用 G1 的 Lake Ontario 3101 冻结粒子和八邻接代表航迹。四幅快照采用统一局部坐标与 **0–15%** 线性色标，覆盖 50 个状态中所有具有可搜索质量的格。底部展示全部观测时钟的未发现概率质量。

| 状态 | 相对 CST 时间（s） | 未发现质量 S | 累计发现概率 Pd |
|---|---:|---:|---:|
| k = 0 | 0.00 | 100.0000% | 0.0000% |
| k = 5 | 46.30 | 85.2674% | 14.7326% |
| k = 19 | 175.94 | 26.0777% | 73.9223% |
| k = 49 | 453.74 | 5.0897% | 94.9103% |

第 19 次观测位于对角航段内部，第 49 次使用仿真截断末点。终点总未发现质量中，0.4000 个百分点来自域外粒子。50 个状态通过逐粒子质量和物理航迹前缀核验，J = 14.3070666166528。

- [矢量 PDF](local_r3/G4b_probability_evolution.pdf) · [可编辑 SVG](local_r3/G4b_probability_evolution.svg) · [600 dpi PNG](local_r3/G4b_probability_evolution.png)
- **[正式中文论文题注](thesis_caption_zh.md)** · [原中英文题注](local_r3/caption.md) · [50 状态 CSV](local_r3/timeline.csv) · [逐粒子与格质量 NPZ](local_r3/reconstructed_mass.npz)
- [数值核验](local_r3/qa.json) · [来源与输出指纹](local_r3/G4b_probability_evolution.provenance.json) · [测试和制图验证](validation/local_r3/)

170 × 216 mm 版式的正文、坐标和图例使用黑色宋体，面板标题、曲线标题和 J 值使用微软雅黑粗体。已核查整栏 96 dpi 和 150 dpi PDF 渲染、SVG 浏览器渲染及 600 dpi PNG 尺寸。3 项专项单测与 `--check` 均通过。[首版](local_r1/) 和 [第二版](local_r2/) 保留，三版的 CSV、重建数据和数值核验一致。

[详细设计与复跑命令](02_G4b_generation.md)。重绘时用 `--out` 指定新的 `local_rN` 目录。

复核确认 local_r3 为当前正式素材。图中的特殊质量即当前不可搜索概率质量，后续图内统一用“不可搜索质量”。原图及原题注、QA、provenance 不变。下一批 [G13a/G14a 本地生成](../G13a_G14a_generation.md)。
