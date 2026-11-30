# G16 受限续接的两组典型案例

采用 [local_r2](local_r2/) 的四份图。4601 取自已见 H3 输入的五臂消融，5401 取自独立 H4 日期，均使用各自三次运行的中位 J 代表路线。两个案例各有一张完整航迹对照和一张累计发现概率图。

| Seed | 航迹与曲线 | J 改善 | 终点 Pd 变化 | 首次正预测收益 C0 → FullGated |
|---|---|---:|---:|---:|
| 4601 | [航迹](local_r2/G16_4601_routes.pdf) · [曲线](local_r2/G16_4601_pd.pdf) | 2.2464% | +6.3809 个百分点 | 463.0 → 694.5 s |
| 5401 | [航迹](local_r2/G16_5401_routes.pdf) · [曲线](local_r2/G16_5401_pd.pdf) | 4.9260% | +13.8929 个百分点 | 926.0 → 694.5 s |

4601 的前 20 次观测净贡献为 −0.006084，J 改善主要来自后段。5401 的首次正预测收益提前 231.5 秒，最后 20 次观测贡献约 76.44% 的 J 降幅。两图反映历史环境重建仿真中的概率预测。完整 H4 的日期筛选沿用 2/6 达标及总体未通过的结论。

同一 seed 的两幅地图共用 CST 初始格网概率和坐标。标题日期为 LKP 的 UTC 日期。5401 在 CST 的 42.4% 不可搜索质量纳入总概率账本。第二版明确标注 LKP，分隔图例与曲线参考线，并完整绘制星号。 [首版](local_r1/)

4 条航迹共 244 个状态通过双评分器重放和质量账本核验。170 mm PDF、SVG 与 600 dpi PNG 已复核。

[题注](local_r2/caption.md) · [244 状态 CSV](local_r2/timeline.csv) · [案例指标 CSV](local_r2/case_comparison.csv) · [概率重建 NPZ](local_r2/reconstructed_mass.npz) · [QA](local_r2/qa.json) · [指纹](local_r2/provenance.json) · [测试与版式核验](../G16_G15a_validation/local_r2/) · [设计与复跑命令](../G16_G15a_generation.md)
