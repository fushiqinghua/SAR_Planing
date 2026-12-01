# 第三章3.3实验章节精修与证据复核（非论文正文）

基点：d5d765d74ad346e4479bf2f7c38b2eeb85d90d49。本轮依据研究者要求，按照正式学位论文的结果论证逻辑组织全文：总体性能、核心改进、关键机制与典型航迹为主体，最后集中讨论性能取舍。全部原有表格数据及真实图件保留，不对实验结果做选择性删除，不修改冻结方法或实验记录。

## 1. 资料来源与正文映射

| 正文 | 依据与验证内容 |
|---|---|
| 3.3.1 | [原实验设置](../paper_drafts/chapter_03/3.3.1_experimental_setup.md)、[实验素材第1–2节](../paper_materials/03_experiments/01_experiment_materials_v1.md)；两个场景、固定粒子、评价时钟与模型假设；区分30s算法预算与外层预算，CPU型号原记录缺失，未补造 |
| 3.3.2/3.3.3递进 | [MAIN/WARM原报告](https://github.com/fushiqinghua/SAR_Planing/blob/overall-comparison-20261129/asar_repro/outputs/overall_comparison_20261129/local_r1/FINAL_SUMMARY.md)、[地区统计表](https://github.com/fushiqinghua/SAR_Planing/blob/overall-comparison-20261129/asar_repro/outputs/overall_comparison_20261129/local_r1/reports/20261129T185856589083Z/overall_table.csv)、[实例配对](https://github.com/fushiqinghua/SAR_Planing/blob/overall-comparison-20261129/asar_repro/outputs/overall_comparison_20261129/local_r1/reports/20261129T185856589083Z/paired_seed.csv)、[日期配对](https://github.com/fushiqinghua/SAR_Planing/blob/overall-comparison-20261129/asar_repro/outputs/overall_comparison_20261129/local_r1/reports/20261129T185856589083Z/date_pairs.csv)；只用combined-main地区统计与MAIN配对 |
| 3.3.3（1） | [实验素材第3.3节及第4节](../paper_materials/03_experiments/01_experiment_materials_v1.md)、[H2正式报告](../asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/ANALYSIS.md)、[日期对照](../asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/date_comparison.csv)；4条评分桥接、48项小图验证，6/6主覆盖日期达0.5% |
| 3.3.3（2） | [H4最终总结](../asar_repro/outputs/second_innovation_h4_20261129/FINAL_SUMMARY.md)；完整6日期、2/6达到预设0.1%门槛，总体未达预设标准 |
| 3.3.4 | [五臂完整图件数据](../paper_materials/04_figures/01_data_driven/G15a/local_r1/ablation_all_seeds.csv)、[五臂原配对](../asar_repro/outputs/second_innovation_h4_ablation_20261129/local_r1/reports/20261129T043849325707Z/seed_pairs.csv)；J中位代表路线与同路线Pd，RSS/OPEN各自中位数不混用 |
| 3.3.5 | [G13a题注](../paper_materials/04_figures/01_data_driven/G13a/thesis_caption_zh.md)、[G16报告](../paper_materials/04_figures/01_data_driven/G16/README.md)、[图件索引](figure_index.md)；3301/3302和5401典型事后选例 |

## 2. 数值与统计复核

- MAIN地区指标全部与overall_table.csv的combined-main两地区行一致。TAPS-SAR对A^SAR配对23改善、1退化，12个日期相对改善均值3.0852062%、中位1.4775434%，24实例平均Pd配对增量2.0281753个百分点；3例Pd下降。地区中位数相对改善与日期配对改善不是同一统计量。
- MAIN TPS-SAR-8对TPS-SAR-4为22改善、1持平、1退化；日期均值2.6949346%、中位0.7492032%。TAPS-SAR对TPS-SAR-8为9改善、15持平、0退化；日期均值0.4154852%、中位0.0069051%，2例Pd下降。TPS-SAR-4对A^SAR为12改善、9持平、3退化；不能单独以该组证明所有建模机制独立提分。
- H2保留主覆盖6/6日期达0.5%、12/12实例J改善，轴对齐6/6日期正向（11/12实例正向、1持平）。主覆盖有2例Pd小幅下降。H2最大算法返回超限0.1810s，原协议为预算内评分候选的接纳，不宣称全部进程严格30s内交付。
- H4相对C0仅2/6达到0.1%，预设至少4/6且各地区至少2/3，结论h4_no_transfer保留；相对Lazy仅1/6达0.1%，10月10日−0.1247%，5402及5601相对Lazy有Pd损失。H4采样RSS中位384.91 MiB相对C0 258.59 MiB增加48.85%，相对Lazy 397.41 MiB减少3.14%。不以局部资源收益表述为普遍减耗。
- 五臂全25组质量/资源表与G15a CSV一致。3401动态调度J改善约0.452%，Pd下降0.44315个百分点，资源增加；4501五臂J/Pd持平，GateOnly相对Lazy OPEN/RSS降低96.0%/72.1%；4401 GateOnly相对Lazy Pd下降约0.057个百分点；4402全部交付参考航迹；4601受限续接3/3复现，J改善2.2464%、Pd+6.3809pp。机制消融为已见5实例、75次重复，非三独立因子全组合或独立新日期验证。
- 3.3.5是代表性正例，不承担总体统计。前16/后20观测的贡献比例指全程J改善的分段贡献；首次正预测收益不是实际发现时刻。G16哈德逊湾为救生筏模型，不是落水人员实测。

## 3. 保留边界及后续复核

正文在3.3.5末尾集中说明自适应收益条件性、预设门槛未达、J/Pd取舍、总体计算开销和历史仿真适用边界。全部负值、持平值仍在原表、完整图、原始记录中。本轮未新增正式图号，G15a额外图与现有消融表重复，暂不插入。未将历史120秒扩容诊断或固定工作量诊断混入30秒正式结果。未新增算法、数据、实验，未实测嵌入式平台或重新渲染PDF。CPU型号待本地环境确认；最终论文应核验文献编号、图表跨页及各批次完整配置。
