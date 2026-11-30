# G13a + G14a 本地绘图、核验和写作交接

**当前状态：已准备冻结配置、绘图程序、专项测试，尚未在本地真实档案环境中执行或验收图件。** G4b local_r3 已确认，其数据和图件不修改。新图沿用黑色宋体、加粗面板标题、统一青蓝概率色阶和低饱和算法色。此次只绘制已有数据，不运行规划或漂移，不依赖未完成的 MAIN/WARM 总体主表。

## 1. G13a：同一物理时刻的四/八邻接对比

采用 H2 Lake Ontario 2025-09-23 UTC 两个 seed 3301、3302。两例来自本批日期级收益最大的一天，是**用于解释机制的典型正例**，不是随机抽取的代表性总体样本；全部日期结果同时在 G14a 公布。

| seed | C0-4 J | C0-8 J | J 相对改善 | 前16次观测贡献 |
|---|---:|---:|---:|---:|
| 3301 | 8.2427131134 | 7.2789308863 | 11.6925% | 74.6548% |
| 3302 | 8.6012768679 | 7.4460946260 | 13.4304% | 83.0798% |

前段贡献定义为 sum(S4[k]-S8[k], k=1..16)/(J4-J8)，与终点 Pd 增幅不同。四条代表 run 和源哈希固定于 g13a_g14a_config.json；均为每seed、每方法三次 J 中位对应的完整路线。相同 seed 两臂共享原S30、heading_square、物理H=453.74s、v=20m/s、49次观测、q=.78；沿用原 H2 H30 有效性（存在少量记录超时，不能说是 H4 严格外层预算）。

### 版式

输出两份同一数据身份的图：G13a_trajectory_k16（首选正文，148.16s）、G13a_trajectory_k49（完整航迹补充）。每图上部 2行×2列，行3301/3302、列C0-4/C0-8；概率背景为各方法对应时刻的**未发现质量**，而非统一静态初始先验。下部并排两条完整累计发现概率对比曲线（每seed一幅），标记 k16。统一局部视野由两seed、两臂全50帧非零可搜索格、实际路径及全部覆盖方形并集确定，避免各图独立放大或遗漏质量。两份图共享线性色标及坐标；k16不画未来路线，k49八邻接末点使用H截断实际位置。橙色虚线为本次观测代理，图内用“不可搜索质量”指代四类特殊状态。

先检查来源和代表运行的文件指纹；调用原 loader、原评分和独立标量评分；逐ID按命中列表恢复所有50帧质量，验证每个时刻路径前缀末点及 v*t；确认前16次积分贡献。输出四路线各50帧的 timeline.csv（200数据行）、reconstructed_mass.npz、case_comparison.csv、QA、题注和 provenance。PDF/SVG/PNG均输出两种时刻，不把重复图当新实验。

## 2. G14a：跨日期相对 J 改善的完整结果

读取冻结 H2 summary、comparison.csv、date_comparison.csv、protocol 和 H4 summary、runs.csv、seed_pairs.csv、date_pairs.csv。对每seed重核三次重复的中位J代表路线，Pd取同一条路线；以两seed相对改善的中位数聚合日期，与原报告逐项校验。H2 24组（12 seed × 2 footprint）；H4 36组（12 seed × 3 pair）；原数据不变。

| 面板 | 画法 | 约束 |
|---|---|---|
| (a) H2全部六日期 | 两组有数值标签的横向点图，heading/axis | 0.5%仅为航向覆盖主门槛，6/6达标 |
| (b) H2局部放大 | 去掉最大日 Lake 09-23 后的其余五日期，共享数据、独立线性轴 | 不隐瞒最大值，不重复计数，不断轴夸大 |
| (c) H4全部六日期 | Gated vs C0、Gated vs Lazy 横向有符号点图 | 0.1%门槛，主2/6未过（要求4/6及每区2/3），相对Lazy1/6且有负值 |

每个点标注真实百分比，H4保留0.0089%及−0.1247%，不把零画成缺失。H2/H4各自独立面板和门槛，不比较绝对J跨地区均值、不将日期当独立同分布统计样本。Lazy vs C0 仍在导出的CSV保留，主图不额外拥挤。输出完整60个seed对照行及30个日期对照行（12 H2 +18 H4）、QA及来源指纹。

## 3. 本地执行（仓库根目录）

```powershell
git switch paper_writing
git pull --ff-only origin paper_writing
conda activate maritime-sar
python -X utf8 -m unittest discover -s paper_materials/04_figures/plot_scripts -p test_g13a_g14a.py -v
python -X utf8 paper_materials/04_figures/plot_scripts/plot_g13a_g14a.py --check
python -X utf8 paper_materials/04_figures/plot_scripts/plot_g13a_g14a.py
```

默认同时执行两张图；若一个失败可独立生成另一个（须先单独 --check），例如 `--figure G14a`。默认新目录分别为 01_data_driven/G13a/local_r1 与 G14a/local_r1。G13a 可通过 --view full 查看全域、--lang en 生成英文（使用 --version local_full_r1 或 local_en_r1 避免覆盖）；如果 G13a 已完成但 G14a 未完成，使用 --figure G14a 继续，不覆写 G13a。所有正式图须先通过测试及真实档案检查，不与计时实验并行。

## 4. 美观度与回传

在论文170mm宽版芯与96/150dpi预览下检查标签、图例、色条、四幅航迹及底部曲线；G14a 特别检查0.5%和0.1%线、负收益、0值、小数标签及局部放大面板，避免文字裁切。图内文字采用黑色，算法色配合不同线型/点形；不改变数据来美化。每次改图使用新 local_rN，保留所有版本与 hash，优先用嵌入字体PDF，SVG可编辑；不得上传字体文件。回传 PDF/SVG/600dpi PNG、QA、CSV/NPZ及 provenance、测试日志。核验历史 report 的 Git blob；文本允许仅LF/CRLF差异并明确记录，实际粒子、manifest、结果、record 按冻结原始字节严格检查。缺失或异常阻断，不重新抽样、伪造概率场、删负例。G13a、G14a 待本地实图复核后才确认正式版本。
