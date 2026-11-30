# G1 目标漂移预测与概率搜索任务总览

采用 [local_r3](local_r3/) 作为论文插图。左图展示 Lake Ontario 3101 的三个原生 UTC 帧，每帧 500 个粒子。右图展示 CST 初始格网概率质量、已归档的八邻接航迹和 49 次实际观测位置。橙色叉号是仿真在 453.74 s 截止时的末点，灰色虚线连接到未到达的计划格心。

- [矢量 PDF](local_r3/G1_task_overview.pdf) · [可编辑 SVG](local_r3/G1_task_overview.svg) · [600 dpi PNG](local_r3/G1_task_overview.png)
- **[正式中文论文题注（复核确认版）](thesis_caption_zh.md)** · [原中英文题注](local_r3/caption.md) · [数值核验](local_r3/qa.json) · [来源与文件指纹](local_r3/G1_task_overview.provenance.json)

冻结输入和代表运行的文件指纹匹配。原物理评分器、独立标量重放和逐粒子权重递推一致，J = 14.307066616652799，Pd = 94.91032706688%。CST 初始可搜索质量为 1，陆地、域外、失活和未知质量均为 0。

图宽 170 mm、高 119 mm，中文使用宋体。已检查 PDF 的 180 dpi 和整栏 96 dpi 渲染、原始 600 dpi PNG 以及 Edge 的 SVG 渲染。16 个标题、轴标签、图例和时间轴文本的边界检查通过，三个版本的数值核验文件逐字节一致。首版 [local_r1](local_r1/) 保留底部两处文字重叠，第二版 [local_r2](local_r2/) 记录底部调整后的版式，第三版增大图头与图例间距。

在仓库根目录使用现有 `maritime-sar` 环境复核和重绘。新的输出目录保留所有旧版本。

```powershell
python -X utf8 paper_materials/04_figures/plot_scripts/plot_g1_task_overview.py --check
python -X utf8 paper_materials/04_figures/plot_scripts/plot_g1_task_overview.py --out paper_materials/04_figures/01_data_driven/G1/local_r4
```

上一轮独立复核确认 local_r3 可作为当前论文插图，题注单独归档；不更改 local_r3 原图件、caption.md、QA 或 provenance。后续不再重复生成 G1，优先推进 [G4b](../G4b/README.md)。
