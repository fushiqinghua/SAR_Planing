# G14a H2 与 H4 跨日期 J 改善

正文候选采用 [local_r3](local_r3/) 中的两张 **170 × 90 mm 单面板图**。H2 与 H4 各列出全部六个日期，按地区分组。点位共用各自的线性横轴，右侧两列给出与点位对应的精确数值。H2 的较小收益可以直接读数。

| 正文候选 | 图件 | 题注 |
|---|---|---|
| H2 八邻接相对四邻接 | [单面板 PDF](local_r3/G14a_H2_single_panel.pdf) · [SVG](local_r3/G14a_H2_single_panel.svg) | [H2 题注](local_r3/caption_H2_single.md) |
| H4 FullGated 日期级收益 | [单面板 PDF](local_r3/G14a_H4_single_panel.pdf) · [SVG](local_r3/G14a_H4_single_panel.svg) | [H4 题注](local_r3/caption_H4_single.md) |

两张图通过 96/150 dpi PDF、SVG 浏览器与 600 dpi PNG 复核。数值配对和核验文件与第二版逐字节一致。 [版式核验与日志](../G13a_G14a_validation/local_r3/)

```powershell
python -X utf8 paper_materials/04_figures/plot_scripts/plot_g13a_g14a.py --figure G14a --g14a-layout single --version local_r4
```

## 附录与机制分析图

[local_r2](local_r2/) 保留四份完整版式。H2 航向覆盖的 **6/6** 个日期达到 0.5% 门槛。H4 的 Gated 相对 C0 有 **2/6** 个日期达到 0.1%，两个地区各 1/3，预注册总体筛选未通过。相对 Lazy 有 **1/6** 个日期达到 0.1%，Hudson 10 月 10 日为 **−0.1247%**。

| 版式 | 图件 | 题注 |
|---|---|---|
| H2 全部日期 + H4 典型收益案例 | [精选组合 PDF](local_r2/G14a_selected_cases.pdf) | [精选组合](local_r2/caption_selected.md) |
| H4 典型收益案例 | [独立优势 PDF](local_r2/G14a_H4_positive.pdf) | [独立优势](local_r2/caption_positive.md) |
| H4 四个低收益日期与 Pd 风险 | [独立局限性 PDF](local_r2/G14a_H4_limitations.pdf) | [独立局限性](local_r2/caption_limitations.md) |
| H2/H4 全部日期 | [完整归档 PDF](local_r2/G14a_date_level_gain.pdf) | [完整归档](local_r2/caption.md) |

H4 正例为 Lake 08-19 和 Hudson 08-22，按预设门槛在看到结果后分组。独立局限性图还展示 Gated 相对 Lazy 的终点 Pd 变化，seed 5402 为 −1.5035 个百分点，seed 5601 为 −0.6926 个百分点。5402 属于 Hudson 08-22 日期区块，反映日期级 J 改善与单实例 Pd 风险可以同时出现。

[60 个 seed 配对 CSV](local_r3/seed_pairs.csv) · [30 个日期配对 CSV](local_r3/date_comparison.csv) · [数值核验](local_r3/qa.json) · [来源与指纹](local_r3/provenance.json) · [测试日志及制图复核](../G13a_G14a_validation/) · [设计与复跑命令](../G13a_G14a_generation.md)

[首版](local_r1/) 保留。第二版把相近点的数值标签错开，增强门槛线与网格的区分。两个版本的统计数据与题注一致。四份成品在 170 mm 整栏下通过 PDF 96/150 dpi 与 SVG 浏览器检查，均提供 PDF、SVG 和 600 dpi PNG。

复核后采用 [正式中文题注](thesis_caption_zh.md)，正文优先H2单面板、H4独立优势及局限性，完整H4单面板供总览；原图及核验记录不变。
