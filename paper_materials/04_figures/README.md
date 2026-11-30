# 04 / 论文图表与可视化素材

本目录保存学位论文规划章节的图表目录、详细设计与可复现绘图入口；不修改任何冻结规划器、原始实验或历史 forcing。

- [图表素材清单 v2](00_figure_catalog_v2.md)：G1–G17、T1–T6，D（已有真实数据仿真）、S（原创机制示意）、P（待实验）分类。
- [G1/G3/G7/G9 详细设计稿](01_G1_G3_G7_G9_design_briefs.md)：原文归档，保留全部构图、题注、证据来源；其中“未同步仓库”指原文生成阶段。
- [本地生成与视觉验收说明](02_local_figure_generation.md)：本轮执行入口、统一风格、核验、输出和回传要求。
- [plot_scripts/plot_g1_task_overview.py](plot_scripts/plot_g1_task_overview.py)：G1 真实数据绘图入口，先用 `--check` 核验。
- [plot_scripts/g1_config.json](plot_scripts/g1_config.json)、[plot_scripts/figure_style.py](plot_scripts/figure_style.py)：冻结案例和统一视觉设置。

## 进度
G1 已生成并通过数值和版式核验，见 [G1 成品与复跑说明](01_data_driven/G1/README.md) 及 [正式中文题注](01_data_driven/G1/thesis_caption_zh.md)。G4b 已生成并通过 50 状态的数值核验及整栏视觉检查，见 [成品与数据](01_data_driven/G4b/README.md)。G3、G7、G9 已有原创矢量详细设计稿及后续绘制规范，尚无最终图件或自动渲染器。D类其他图沿用统一数据读取与审计思想逐项推进；P类等待总体对照的有效完整结果。不要将未生成图件、模拟点或设计草稿当实验结果。

G1 图件输出到 01_data_driven/G1/local_rN/；原始 PDF/SVG/PNG、caption、qa、provenance 在通过本地核验后再归档。先查看高清PNG，并按论文版芯核验缩放效果。无需为本次绘图重新运行搜索或生成粒子。

## G4b 第二张真实数据图

参见 [G4b 设计与执行说明](01_data_driven/G4b/02_G4b_generation.md)；[配置](plot_scripts/g4b_config.json)、[逐ID重建与时钟截取](plot_scripts/figure_replay.py)、[绘图入口](plot_scripts/plot_g4b_probability_evolution.py)、[专项单元测试](plot_scripts/test_g4b_replay.py)。先核验原G1数据与全部50个状态，再生成四个快照及完整未发现质量曲线。已归档的论文图件为 [local_r3](01_data_driven/G4b/local_r3/)，文字统一为黑色，面板标题和 J 值加粗。

## G13a 与 G14a 第三批数据图

[G4b正式中文题注](01_data_driven/G4b/thesis_caption_zh.md) 单独归档，修正推荐版本为local_r3。后续新图统一用“不可搜索质量”。[G13a/G14a 联合生成与验收说明](01_data_driven/G13a_G14a_generation.md) 已准备；[共同配置](plot_scripts/g13a_g14a_config.json)、[绘图入口](plot_scripts/plot_g13a_g14a.py)、[测试](plot_scripts/test_g13a_g14a.py)。[G13a 的 k16 与 k49 航迹图](01_data_driven/G13a/README.md) 和 [G14a 正文单面板和附录图](01_data_driven/G14a/README.md) 已生成并通过数值和整栏版式检查。

G14a 版式更新：在完整六日期图之外，增加正文精选组合图、独立H4优势案例图（Lake 08-19、Hudson 08-22）和独立H4局限性图（其余四日期及5402/5601的Pd风险）。分区仅影响展示，不改变完整数据与原判定；各自题注及本地执行说明见 [G13a/G14a联合生成](01_data_driven/G13a_G14a_generation.md)。

## G16 与 G15a：第四批真实数据图

G13a、G14a 已完成独立复核，正式题注见各目录。按用户确认的紧凑独立版式，[G16/G15a 生成说明](01_data_driven/G16_G15a_generation.md) 与 [联合绘图入口](plot_scripts/plot_g16_g15a.py)、[固定配置](plot_scripts/g16_g15a_config.json)、[测试](plot_scripts/test_g16_g15a.py) 已准备。[G16](01_data_driven/G16/README.md) 的两组航迹和累计发现概率曲线及 [G15a](01_data_driven/G15a/README.md) 的四份独立资源与消融图已归档。完整 H4 主比较 2/6 达标，总体筛选未通过。
