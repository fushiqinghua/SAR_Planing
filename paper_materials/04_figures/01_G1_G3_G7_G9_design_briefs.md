# 第一批论文插图详细设计稿：G1、G3、G7、G9

> 配套目录：`04_航迹规划章节图表素材清单_v2.md`。本文件是可交给科研绘图人员或后续 Codex 的设计说明、分镜、图内文字、数学/算法约束、数据接口与验收要求；其中 Mermaid 和文本线框为可编辑结构草稿，不是最终论文图件。G1为真实历史仿真数据驱动图；G3/G7/G9为原创原理/协议示意。所有图标题、题注可据最终论文格式调整。
>
> 证据锁：历史素材/代码 `645340f2e12c2c7d8e2a2bfed9be9d625cef5e8b`；总体补充对照协议 `2d56a2fd765c2428f1cb92a1920e6afe9e005f51`。已通过 GitHub 核查上述提交及 G1 的实际 `request.json`、`metadata.json`、`manifest.json`、代表 `result.json`；NPZ在仓库存在，尚未在本地读取其字节或正式绘图。

## 0. 第一批的定位与版式

| 图号 | 正式题目候选 | 身份 | 论文位置 | 首要信息 |
|---|---|---|---|---|
| G1 | 真实历史环境下的目标漂移预测与无人机概率搜索任务总览 | 数据驱动 | 引言或任务定义 | LKP 与 CST 分离，外生时变粒子和固定航时完整航迹 |
| G3 | 原离散 A^SAR 与物理时间一致的概率航迹规划模型及基础求解对比 | 原创机制 | 第一项方法开头/运动模型 | 步数、物理耗时、观测时刻解耦，适配A*式求解 |
| G7 | 基于概率收益感知与受限前缀续接的自适应搜索框架 | 原创机制 | 第二项方法总览 | 入口门控选择两条互斥路径；串行侧路复用真实OPEN |
| G9 | 统一计算预算下 MAIN 与 WARM 的总体性能对照协议 | 原创协议 | 实验设置/公平性 | 30s从PT构造起算 vs 外部S30+额外30s；两个面板分离 |

统一风格：白底、二维、低饱和色；清晰网格、真实坐标、简洁边框，避免装饰性照片和大面积背景。建议 G1/G3/G7 采用整栏宽，G9 可为横向短图。输出优先PDF/SVG；PNG预览600dpi（可再按论文模板调整）。本轮先确定构图逻辑；没有生成正式SVG/PDF/PNG。

---

# G1｜真实历史环境下的目标漂移预测与无人机概率搜索任务总览

## G1.1 设计动机及数据身份

参照原 A^SAR 的 Fig.1 / Fig.4(a) 将任务背景与定量仿真环境连起来。原论文Fig.1含现场人偶试验和实际飞行记录，而我们的当前规划研究具有真实历史风流驱动的 Leeway 漂移档案与离线航迹，不能绘制不存在的实际飞行、真实GPS轨迹或成功发现点。采用真实数据图而不是示意海面配图；无人机实体、救援船或人像如后续用于引言，另设概念插图，明确与G1结果区分。

固定首选 **H2 Lake Ontario `lake_h2_d1_s3101`**：按首个Lake主日期及第一预注册seed选取；不是最大J改善案例。对象 `PIW-2`（Leeway元数据：vertical PFD type III conscious）。它是内陆湖泊落水者任务的历史环境重建仿真；Hudson救生筏不作为G1的人体背景。G13a再用3301/3302说明显著时序收益，G17b用Hudson域外难例。

## G1.2 已核实场景参数

| 字段 | 固定值 |
|---|---|
| 日期、seed | 2025-08-12 UTC，3101 |
| LKP经纬度（lon,lat） | (-76.500, 44.210) |
| LKP时刻 | 2025-08-12 14:45:00 UTC |
| CSP经纬度（lon,lat） | (-76.496, 44.215) |
| CST时刻 | 2025-08-12 15:45:00 UTC |
| 搜索结束 UTC | 2025-08-12 15:52:33.740 UTC |
| 环境输入 | HRRR 10m风、LOOFS表层流，历史重建 |
| 目标模型 | OpenDrift Leeway，PIW-2，500固定ID粒子；初始撒布参数100m |
| 漂移/观测时钟 | 原生积分与输出30s；规划Δt=9.26s |
| 网格与平台 | 17×17，d=185.2m；局部正方形域边长3148.4m；v=20m/s |
| 物理时域 | K=49，H=453.74s，完整飞行距离9074.8m |
| 传感代理 | heading_square，边长d，q=0.78（假设，未标定） |
| 示例航迹 | H2 `completion_J`，八邻接，H30，共同S30，重复号1（报告的J中位代表） |
| 示例航迹评分 | J=14.307066616652799，Pd=0.9491032706688 |

初始撒布100m是模型参数，不画成“100m置信区间”或绝对边界。若增加风/流箭头，只能从实际冻结forcing读取相应位置时刻的方向/量值；当前首选仅标注“HRRR/LOOFS”，不凭感觉画实测风向。

## G1.3 推荐图面（整栏横向双面板 + 底部时间轴）

建议约165×100mm，两个主面板等宽，底部约15–20%为时间轴；具体以最终版芯为准。下图是布局线框，方括号内为后续真实数据填充区，不是实际点云。

```text
┌──────────────────────────────┬───────────────────────────────┐
│ (a) 风流驱动的目标漂移预测   │ (b) 搜索区域与完整规划航迹    │
│ N↑        [原生粒子云]        │ N↑    [CST每格概率质量]        │
│  LKP + 14:45                  │  CSP ◆ ···[真实观测点与路径]  │
│  ○ LKP / □ +30min / ● CST     │  17×17规划域 / 实际末点 ×     │
│  CSP ◆ 15:45                 │  [末边未飞部分用虚线]          │
│  [局部米制轴、尺度、同域边界]│  [统一坐标、时间/概率色标]    │
├──────────────────────────────┴───────────────────────────────┤
│ LKP 14:45 ───── 预漂移 60min ───── CST 15:45 ─ 搜索 H=453.74s │
│                                      t1…t49 ───── 15:52:33.740│
└──────────────────────────────────────────────────────────────┘
```

(a) 使用原生粒子位置展示 LKP、14:45+30min、CST；推荐不同标记/边线，透明度及颜色一致可读。可选少量由确定ID规则选出的真实轨迹线（如按ID排序取等间隔10条），标注“示例粒子轨迹”，完整500粒子云仍须展示。不得画人造漂移中心线。CST与LKP点标不同符号；两面板共享覆盖全粒子位置的局部范围（有域外点时不得无说明裁掉）。地图背景默认无底图局部米制坐标；若本地确有可复核岸线数据，另加真实岸线并记录许可，不造海岸形状。

(b) 用 CST 未搜索初始每格概率质量作为背景，覆盖一条已经完成的真实历史仿真规划路线。明确这是一张“CST初始概率场 + 全时域规划路线叠加”，并非整个任务概率场静止，也不是H时刻后验。路线色深蓝，按飞行时段加少量时间刻度标识，不用彩虹掩盖概率色条。绘制全部真实 `segments`，观察点在实际 `aircraft_xy`；起点与末点不同标记。H2 3101 的代表路线确有末边截断：末航段 448.0430286384729s 开始，计划抵达 461.13864622604774s，实际 H=453.74s 截止，实际末位置约 (1376.97,475.03)m；未飞完部分用浅灰虚线或直接省略并注释。不要把未抵达的格心当终点。

底部时间轴用标注明确 LKP 与 CST 分别是目标最后已知位置/时间及无人机开始搜索的点/时间。预漂移60min与搜索约7.56min可用断轴/等宽示意段，标“时间轴非等比例”；不要把30s规划墙钟插进物理飞行时间轴，规划时钟另在角标写“算法计算预算30s，初值生成另计（H2 H30）”。

可选增加一个 k=19（175.94s）时刻的小插图，后验须按实际观测命中复算，若版面不足移至G4b。避免在G1上放满全部性能指标；J与Pd可在(b)角标写14.3071 / 94.9103%，图注注明为示例路线而非总体均值。

## G1.4 数据与脚本设计（待正式制图时实现）

冻结链接：

- [request.json](https://github.com/fushiqinghua/SAR_Planing/blob/645340f2e12c2c7d8e2a2bfed9be9d625cef5e8b/asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/inputs/lake_h2_d1_s3101/request.json)
- [metadata.json](https://github.com/fushiqinghua/SAR_Planing/blob/645340f2e12c2c7d8e2a2bfed9be9d625cef5e8b/asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/inputs/lake_h2_d1_s3101/metadata.json)
- [manifest.json](https://github.com/fushiqinghua/SAR_Planing/blob/645340f2e12c2c7d8e2a2bfed9be9d625cef5e8b/asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/inputs/lake_h2_d1_s3101/manifest.json)
- [particles.npz 所在目录](https://github.com/fushiqinghua/SAR_Planing/tree/645340f2e12c2c7d8e2a2bfed9be9d625cef5e8b/asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/inputs/lake_h2_d1_s3101)，Git目录报告文件447410字节；预期 SHA-256 `c8dd0df61e761c2efd4491a6474ae29019a5bbcbdf8ba3f028513e687c3e8c96`；实际绘图必须读取并验证。
- [八邻接代表 result.json](https://github.com/fushiqinghua/SAR_Planing/blob/645340f2e12c2c7d8e2a2bfed9be9d625cef5e8b/asar_repro/outputs/eight_neighbor_h2_20261127/local_r2/runs/H30_e6c5b03ef7de21f7f318/result.json)：注意 H2 外层为 `{task, result}`，评分数据在 `result.physical_replay`，不是顶层 `score`。
- 同目录 `record.json`、`mass_audit.json`、H2 `summary.json`、`survival.csv`；辅助代码 [`physical_followup_data.py`](https://github.com/fushiqinghua/SAR_Planing/blob/645340f2e12c2c7d8e2a2bfed9be9d625cef5e8b/asar_repro/src/asar_repro/physical_followup_data.py)、[`gridding.py`](https://github.com/fushiqinghua/SAR_Planing/blob/645340f2e12c2c7d8e2a2bfed9be9d625cef5e8b/asar_repro/src/asar_repro/gridding.py)、[`physical_model.py`](https://github.com/fushiqinghua/SAR_Planing/blob/645340f2e12c2c7d8e2a2bfed9be9d625cef5e8b/asar_repro/src/asar_repro/physical_model.py)。

字段与算法：

| 数据域 | 原字段/处理 |
|---|---|
| 原生轨迹 | `trajectory_id`, `raw_time_utc`, `raw_lon`, `raw_lat`, `raw_status`, `raw_land_binary_mask`, `raw_cell_ids`；精确时间查询 |
| 搜索帧 | `time_utc`, `lon`, `lat`, `cell_ids`, `initial_weights`, `special_bins_json`；t=0即CST，维度50×500 |
| 米制坐标 | 复用 `ParticleGrid` 的 AEQD；中心CSP，东向x北向y；按原格心和row0北侧定义 |
| 概率网格 | 在t0对合法 `cell_ids` 用 `bincount(weights=w0)`，reshape 17×17；特殊质量单列，不补齐或归一化 |
| 实际路径 | `result.physical_replay.segments` 的 start_xy/actual_end_xy；`observations` 的 tick/time_s/aircraft_xy；final_xy、last_edge_partial |
| 核验 | `waypoints`, `survival`, `J`, `pd_final`, `observation_count`, `physical_duration_s`, `distance_m` 与原记录一致 |

用于G4b/G13a/G16的通用逐ID质量复算：

\[
w_{i,k}=w_{i,k-1}(1-q a_{ik}),\quad S_k=\sum_i w_{i,k},\quad
m_{c,k}=\sum_{i:c_i(k)=c}w_{i,k}.
\]

其中 $a_{ik}$ 从同一路线实际观测记录提取并用原模型复核；不要把空间点落入图画出的方形就直接算命中。校验 $\sum_c m_{c,k}+m_{\mathrm{special},k}=S_k$，$J=\sum_{k=1}^K S_k$，$P_d=1-S_K$。若画观测前概率场，用 $w_{i,k-1}$，标题明确“观测前”；若画观测后则使用 $w_{i,k}$。CST初始质量与后验质量不混。

建议后续脚本：`plot_scripts/plot_g1_task_overview.py`；输出 `G1_task_overview.pdf/.svg/.png`、`G1_task_overview.provenance.json`。此名称为计划，不代表已经存在。禁止因NPZ缺失改用随机粒子；本地hash核验失败先阻断。

## G1.5 题注草稿与验收

**中文题注：** 真实历史环境下的目标漂移预测与无人机概率搜索任务总览。（a）基于2025年8月12日Lake Ontario历史HRRR风场及LOOFS水流、Leeway PIW-2模型生成的500粒子漂移预测；（b）CST时刻初始格网概率质量及物理八邻接代表搜索航迹。粒子seed为3101，固定物理航时453.74s。航迹为历史环境重建仿真，不是实飞记录；传感覆盖及q为受控代理。

**English working caption:** Target-drift prediction and UAV probabilistic search in a reconstructed historical environment. (a) Leeway particle ensemble for the Lake Ontario PIW-2 case (12 August 2025, seed 3101). (b) Initial probability mass at CST with the representative eight-connected planned trajectory over the fixed search horizon. These are simulation data, not a field-flight record.

验收：源文件与原记录匹配；500 ID及三个UTC帧真实；地图比例/投影一致；实际末点不被拉到计划格心；域外质量如实标注；图注不是实海搜寻成功案例；图中没有未经读取的风流向量/真值轨迹/照片或虚假发现点。

---

# G3｜原离散 A^SAR 与物理时间一致的改进模型及基础求解对比

## G3.1 设计目的

解释第一项创新为何同时涉及任务模型与基础A*式求解，而非仅从四邻接改成八邻接。原 A^SAR 已定义一般邻接图（包括四、八邻接）、动态目标信念、离散累计未发现质量和启发式搜索；原实验为四个正交方向、按格心访问观测。本文扩展的是具有真实边长/耗时和共同物理观测时钟的多方向模型，以及适配新状态的基础求解。不是首次引入八邻接、漂移预测或A*；也不能把不合法的“对角边仍耗时d/v”归因于原论文实际做法。

## G3.2 图面构成（左右对照 + 底部求解衔接）

建议约165×105mm。顶栏为“继承：动态目标概率 / 累计未发现质量目标 / 路径前缀搜索”；主体左右各一张几何图和公共时钟；底部两个对应求解流程，箭头连接模型输入与求解。图例统一：空心方为计划格心，实心小点为真实观测位置，末点×为H实际停止，虚线为计划未飞部分。灰色原模型、深蓝本文模型，橙色表示关键观测位置。

```text
┌───────────────── 继承：动态概率、J目标、路径前缀搜索 ─────────────────┐
│ (a) 原论文四邻接实验离散模型  │ (b) 物理时间一致的多方向运动模型      │
│ 同长正交边，抵达格心后探测    │ 正交d/v，对角√2d/v；边内观测          │
│ P0 → P1 → P2（2步）           │ P0 ↗ D → Q（末段可截断）             │
│ t0 ── Δt ── 2Δt              │ t0 ── Δt ── √2Δt ── 2Δt (=H)         │
│ t1/t2均在格心                  │ t1在对角边内，t2在下一边内             │
├───────────────────────────────┴──────────────────────────────────────┤
│ (c) 基础求解语义比较                                                  │
│ 旧：n=(vertex,depth,belief,g) → g+εh → 全局OPEN                        │
│ 新：n=(vertex,time,tick,w,J) → g+λhguide → g-only剪枝 → 补全→完整回放    │
└──────────────────────────────────────────────────────────────────────┘
```

图中的连续几何是构造示意，不从真实航迹中挑选。建议一张图只解释共同物理时钟与模型/求解桥接，避免将完整第一项环境流程重复塞进来（G6负责全流程）。G5如另绘，使用此几何的放大版，而非两张同义图。

## G3.3 几何精确构造（给矢量绘图者）

使用同一个至少3×3格心示意坐标系，格宽d，地速v，$\Delta t=d/v$，任务 $H=2\Delta t$，不在$t_0$探测。起点 $P_0=(0,0)$，目标高概率区域位于 $(d,d)$ 附近，只作示意。

- (a) 旧四邻接示例：$P_0\to(d,0)\to(d,d)$。两条正交边长度均d，各用时Δt；观测位置 $(d,0)$ 与 $(d,d)$。
- (b) 新八邻接示例：$P_0\to D=(d,d)\to Q=(2d,d)$。第一边长$\sqrt2d$，在 $t_1=\Delta t$ 实际位置 $(d/\sqrt2,d/\sqrt2)$；在 $\sqrt2\Delta t$ 到达D但此时不是共同观测tick；沿东向继续，在 $H=t_2=2\Delta t$ 实际位置 $((3-\sqrt2)d,d)$，Q只是未到达的命令终点。第二边只飞了 $(2-\sqrt2)d$，剩余用虚线。观测次数两边都是2，实际航程都为2d。不能把对角抵达时刻标成Δt，也不能在D加一次额外观测。
- 在第一观测位置绘制边长d的半透明 `heading_square`：旧路径随正交航向对齐坐标轴；新路径随45度入边旋转，且以边内位置为中心。如果用 `axis_square` 对照，另标代理身份。图中覆盖面积只是几何代理，不能写“相机真实FOV”。
- 右下角写“相同地速、固定航时、共同观测次数”；可附 $\mathcal F_4\subseteq\mathcal F_8$，但不写“任何30秒运行必定更优”。局部对角转场比$1/\sqrt2$，不把29.3%写成总体航程/J降幅。

## G3.4 数学与求解器图内标注

统一使用物理时间、观测序号、计算时间不同符号（此图不画算法30s时钟）。可保留以下公式：

\[
\ell(u,v)=\|\mathbf x_v-\mathbf x_u\|_2,\quad \tau(u,v)=\ell(u,v)/v,\quad t_k=k\Delta t,\ H=K\Delta t.
\]
\[
S_k=\sum_i w_{i,k},\quad J=\sum_{k=1}^K S_k,\quad P_d=1-S_K.
\]

下部并列流程小框：

| 项目 | 左：原离散复现基线 | 右：第一项C0 |
|---|---|---|
| 前缀 | 格点、离散深度、信念、g | 计划格点、真实物理时刻t、tick k、粒子未发现权重、g、路径 |
| 运动与传感 | 离散传播后到访问格探测 | 变时长真实航段，处理每个跨过的共同观测tick |
| OPEN排序 | $g+\varepsilon h$；本地 `paper_greedy` | $g+\lambda h_{guide}$，粗格可达概率收益引导，λ=1.04 |
| 剪枝 | 本地ASAR复现用加权评价值与可行上界 | 以非负未来目标允许的累计g与可行上界保守剪枝 |
| 完整候选 | 原离散预算T的终点候选 | 固定H完整航迹，根/每128次展开贪心补全（最多32次），完整回放 |

论文方法中须保留本地原启发式的动态反例/证书边界；图中可写“排序参数≠最优性证书”。G3为建模与求解差异示意，不是性能实测；右侧不宣称真实动力学、返航或相机校准。四邻接+axis_square同输入、同边界时旧评分桥接，heading_square额外核对；只在条件成立时J相同。

## G3.5 来源与题注

- [A^SAR 原论文v2 III-A、III-D/E、IV-B](https://arxiv.org/html/2511.10792v2)
- [本地原离散求解器（baseline-v1.1冻结提交）](https://github.com/fushiqinghua/SAR_Planing/blob/81b9be9b51625ed9012a69f9cb90e296bf2ec5c2/asar_repro/src/asar_repro/search.py)
- [物理模型规范](https://github.com/fushiqinghua/SAR_Planing/blob/645340f2e12c2c7d8e2a2bfed9be9d625cef5e8b/asar_repro/docs/eight_neighbor_physical/MODEL.md)、[基础求解器](https://github.com/fushiqinghua/SAR_Planing/blob/645340f2e12c2c7d8e2a2bfed9be9d625cef5e8b/asar_repro/src/asar_repro/physical_refinement.py)

**中文题注：** 原离散 A^SAR 与本文物理时间一致性改进的模型及求解机制对比示意。（a）原论文实验采用正交格间移动，探测与离散步对应；（b）本文依据航段真实长度确定运动耗时，以公共物理时钟触发观测并截断末段；（c）在继承概率目标与A*式路径前缀搜索的基础上，适配状态、引导、剪枝和完整航迹生成。几何轨迹为构造示意。

**验收：** 同H同速度同2次观测；对角t1正确、抵达D不额外探测、H终点在Q前；原文一般图含八邻接这一事实不被误写；新guide仅排序；不出现“恢复ε最优”“实测相机覆盖”“全局航程节省29.3%”等表述。绘图计划 `G3_model_comparison.svg/.pdf/.png` 及可编辑矢量源。

---

# G7｜FullGated 自适应搜索框架（第二项创新核心图）

## G7.1 一图表达的科学问题

相同物理任务和J下，有限计算预算究竟应该用于更广的前缀探索还是更快构造完整候选？本图将三项机制组织成“入口门控 + 两条互斥搜索模式 + 共同输出”，而不是串联的三层网络。Lazy模式可条件激活分段配额；仅全局C0模式监控真实OPEN并尝试侧路续接。侧路串行共享时间预算，不是并行线程，不能删除主堆，不把侧路局部状态反馈成主搜索的新剪枝条件。

## G7.2 版式与详细流程稿

建议整栏宽，横向约165×120mm（实际需要可拆为(a)总览、(b)侧路选根），左列入口和门控，中部上/下或左右互斥分支，右列完整候选比较与交付。两分支的统一模型和J放在外框/顶栏；主流程使用实线，旁路/监控信号使用细虚线。蓝灰主搜索，青色Lazy调度，橙色续接，灰色回退。所有判断节点都写清是/否。

以下 Mermaid 为可编辑的结构草稿（正式矢量版需按学术版式精绘，不能把图内代码和长参数列表全部塞入图中）：

```mermaid
flowchart TB
    A[固定粒子与共同物理模型] --> B[初始完整航迹 sigma0 / S30]
    B --> C[原模型完整回放: S0...SK, J, Pd]
    C --> D{早期发现贡献 R >= 0.5?}
    D -->|是| L[Lazy: 原生单一 OPEN]
    D -->|否| G[全局 C0: 原始优先队列]
    L --> E{早期改进资格 + 末端集中 + 停滞?}
    E -->|满足| L2[一次性分堆: 早 / 中 / 尾; 动态配额]
    E -->|不满足| L3[保持单堆 / 不启用配额]
    L2 --> L4[沿原 C0 状态转移继续搜索]
    L3 --> L4
    G --> Q{5/18s检查: 无主搜索终端且 OPEN增长?}
    Q -->|否| G2[继续主搜索]
    Q -->|是| X[按tick与vertex从真实OPEN复制多根]
    X --> Y[受限后缀续接: 每层宽32 / 单波最多3s]
    Y --> Z[按原模型完整回放侧路候选]
    Z --> G2
    G2 -. 未改动原主OPEN与主求解 .-> Q
    G2 --> M[主/侧完整候选比较]
    Z --> M
    L4 --> N[Lazy完整候选]
    N --> V[共同的完整回放与外层截止检查]
    M --> V
    V --> W{完整可行 且按时 且严格降低J?}
    W -->|是| F[交付改进路线]
    W -->|否| R[交付已核验初始路线]
```

说明：上面 Q→G2→Q 的虚线是仅在后续未执行检查点且尚无主终端时监控的逻辑，不是无限循环；第二次检查或主搜索生成终端后解除监控。正式图可以用“继续搜索至停止”的框替代回环，使逻辑清楚。

## G7.3 入口门控模块（框内必须有的量）

对初始完整路线 $\sigma_0$ 的回放结果，令 $k_q=\lfloor K/4\rfloor$：

\[
R_{early}=\begin{cases}
\frac{1-S_{k_q}}{1-S_K}, &1-S_K>10^{-8},\\
0, &1-S_K\le 10^{-8}.
\end{cases}
\]

- $R_{early}\ge 0.5$ → Lazy 分支；否则 → 单全局C0及监控。
- 这里是初始路线**预测累计发现概率的早期份额**，不是前25%面积覆盖率，不是传感器实测召回率，也不是实时风流更新。
- H3/H4/WARM 初值是历史共同 S30；MAIN 使用共同PT，因此图内通用写“初始完整可行航迹 $\sigma_0$”，角注列 S30/PT，而不是写死所有实验都是S30。

## G7.4 Lazy 分支（局部放大框）

主要画面：原生单堆 → 满足资格与激活条件后的一次性三段划分 → 动态配额启/停。三堆不表示三个独立并行求解器。分段按已完成观测tick，不按航点数：早段 $4k<K$，中段 $K\le 4k<3K$，尾段 $3K\le4k$。每4次有效展开的保留轮次交替从早/中段取队首；为空则全局取最优；其他轮次全局比较三堆队首。原键值与插入序号保留，未丢弃主搜索状态。

可放在边栏或图注的精确参数：

- 原 `solve_original_lazy` 使用固定控制时长29.75s的20%资格截止，即5.95s（不是外层30s×20%重新计算）。首次严格主搜索改善必须在该截止前发生。
- 最近512次有效展开中，`tick >= K-2` 占比至少0.80，且距离上次在手解改善至少2s，才激活配额。注意这个近终端窗口与“三段堆的尾段”不是同一个条件。
- 激活后占比低于0.55，或最近改善距今不足1s，暂停配额；不把“暂停配额”画成自动重新合并成单堆。未激活前才保持原生单堆，满足首次激活才迁移。
- Lazy分支没有右侧5/18s受限续接波次，不画 Lazy→rescue 的连接。

## G7.5 全局监控与多根续接（重点子图）

全局C0沿原优先级搜索，监控内层求解器墙钟。名义检查时刻5s、18s；在到达检查点前约2s开始记录OPEN锚值（实际在弹堆边界采样，不把5/18画成精确实测触发时刻）。资格条件：

\[
\text{first main terminal} = \varnothing,\qquad M_{now}>M_{anchor}>0.
\]

这里“主搜索终端”不同于贪心补全终端/已有S30完整路线；有初始完整路线并不阻止侧路尝试。主搜索生成终端或两个检查点结束后解除监控。

可采用以下侧路局部线框（为机制示意，节点数仅象征，不是实际OPEN）：

```text
 原主 OPEN：  [n1] [n2] [n3] [n4] ...  （保留，不删除）
                          │ 复制真实前缀状态与路径
                  按 tick 带宽 ±3 分组
                  同 tick 内按 vertex 去重并择优
                  每tick最多6根，合计最多42根
                          ↓
               根A       根B       根C ...
              / | \      / \       / | \
             精确 advance / 合法动作 / g上界判断
                          ↓
                按(child.tick, child.vertex)分组
                以 g+λhguide 排序，保留 Top32
                          ↓ 逐层重复 / 时间限制
                  完整航迹候选原模型回放
                          ↓
                  与主完整候选按J比较
```

- 选根基准 $k^*$ 为已弹出状态的最大tick；从当前真实OPEN选 $|k-k^*|\le3$ 的状态。同tick同vertex择较优 `(key,serial)`，每tick最多6个不同顶点；按组内名次交错、tick从大到小。42是理论最大初始根数，不是每次固定42。
- 续接调用原精确物理转移和同一粗格引导。层内按 `(child.tick,child.vertex)` 保留较优引导项是启发式筛选，不是状态相等或严格支配关系。Top32指后续每层保留数，初始根/中间生成节点可超过32；不能写“所有时刻内存≤32状态”。
- 单波预算 `min(全局内层deadline−0.05s, 开始时刻+3s)`；实际选根/处理耗时占同一搜索总时钟。侧路为同步执行，主搜索期间暂时停下，结束后继续，绝非并发计算。
- 原主OPEN不删除，主求解器不以未回放侧路状态作剪枝。侧路独立保留可行上界；最后仅比较经过原模型完整回放的主、侧候选。相同J时保持原规则，不发明按Pd二次优选。

## G7.6 共同评价、外层截止与证据边界

图右端写“按时完整回放 + J严格改善；否则保留已验证初始路线/当前可行最佳”。终点Pd记录并分析，不画成主优化目标或强制护栏（现有完整Gated主任务是J-only）。整个算法无全局最优性证书；启发式仅排序。H4已见消融4501、4601与新日期5401能提供机制证据；独立H4六日期总体筛选2/6达标，`h4_no_transfer`。机制图不放夸张收益百分比，不宣称稳定普适节省内存。算法意义与真实数值分图由G15a、G16、G17a验证。

来源：[`gated_solver.py`](https://github.com/fushiqinghua/SAR_Planing/blob/645340f2e12c2c7d8e2a2bfed9be9d625cef5e8b/asar_repro/outputs/p2_h3_gated_30s/gated_solver.py) 的 coverage_ratio/entry_mode/rescue_eligible/select_prefixes/bounded_completion/solve_original_lazy/solve_gated；[`physical_lazy_prefix.py`](https://github.com/fushiqinghua/SAR_Planing/blob/645340f2e12c2c7d8e2a2bfed9be9d625cef5e8b/asar_repro/src/asar_repro/physical_lazy_prefix.py)；[`physical_progress_prefix.py`](https://github.com/fushiqinghua/SAR_Planing/blob/645340f2e12c2c7d8e2a2bfed9be9d625cef5e8b/asar_repro/src/asar_repro/physical_progress_prefix.py)；[H4总结](https://github.com/fushiqinghua/SAR_Planing/blob/645340f2e12c2c7d8e2a2bfed9be9d625cef5e8b/asar_repro/outputs/second_innovation_h4_20261129/FINAL_SUMMARY.md)。

**中文题注：** 概率收益感知的自适应门控与受限前缀续接搜索机制示意。根据初始完整航迹的早期预测发现收益，在Lazy进展感知调度和全局C0监控之间选择；后者在检查点满足无主搜索终端与OPEN增长条件时，复用真实前缀开展共享时限内的限宽续接。采用原物理模型完整回放和统一J进行候选选择与交付。

**验收：** 门控方向正确、Pd≈0分支正确；Lazy与续接互斥；5/18s以求解器内部时钟计；没有并行假象；近终端统计与尾堆分段区分；主堆保持、Top32含义准确；完整航迹回放及按时接纳；不画错误的Pd硬约束或ε认证。计划输出 `G7_fullgated_framework.svg/.pdf/.png` 及可编辑源。

---

# G9｜MAIN 与 WARM 两种总体性能比较协议

## G9.1 图的目的与采用版本

避免读者将原A^SAR初始化 S30 和后续 C0/Gated 的额外30s误认为同一端到端预算。本图是新总体补充实验的**协议图，不是运行结果图**；依据 `overall-comparison-20261129` 冻结方案。需明确原Gated在S30上设计，PT-start是冻结方法在新初始化条件下的行为比较。两种面板独立生成表，不能与旧H2/H4运行直接拼接排名。

## G9.2 推荐图面与文字

建议165×75mm横向双行图，左列输入/历史步骤，中间大括号标明30s计费区间，右列交付/审计。计费区用蓝色淡底、预算外用灰色虚框；每个面板用同样的相对宽度表达预算上限，但内部阶段宽度仅示意，不暗示真实耗时。两个面板独立；图中不要绘制未取得的性能曲线。

```text
             预算外（单列）              本次规划墙钟预算 B = 30s                  单列
(a) MAIN     冻结粒子/输入加载       ┌──────────────────────────────────┐    独立标量审计/写盘
             ─────────────────────→│ PT构造+桥接 │ 各自求解 │ 交付回放 │───→
                                     └──────────────────────────────────┘
                                      PT方法可直接结束；其余5臂同初值/预算

(b) WARM     已归档 S30（历史生成成本）┌──────────────────────────────────┐    独立标量审计/写盘
             冻结粒子/输入加载 ─────→│ S30复制回放│ 各自增量求解│交付回放│───→
                                     └──────────────────────────────────┘
                                      仅5个优化方法；另给S30自身评分
```

图内写清：

- MAIN：每个方法**独立计入同一个动态PT构造与原模型评分**。六臂 PT、ASAR_paper、ACO-inspired-4、C0-4、C0-8、FullGated-8。PT只完成规则构造/核验，直接结束并计真实耗时，不强制占满30s。其余五臂在实际初值花费后，用剩余计算时间求解。
- WARM：所有五个优化方法从同一历史 S30 开始，历史生成成本单列；30s计入复制、评分、优化、交付。ASAR_paper同样享有本次额外求解时间，不能只把历史S30分数当其成绩。不重新运行独立PT臂，S30评分作为参照。
- 两个面板均使用同一冻结粒子、物理H、共同观测钟、v=20m/s、q=.78、共同 `heading_square` 评分。四邻接对照额外桥接 `axis_square` 与离散评分，桥接失败阻断。
- 统一交付封装使用2s预留；图内标注“为最终交付预留2s”。实际求解时限 $B_{solver}=30-c_{init}-2$（还应扣除已发生的其他计费准备开销）。2秒不是实际回放耗时，也不保证每种算法恰好运行28秒。墙钟超限为overbudget，不进入有效主表；按时但没有严格更低J则回退初值。
- 漂移生成/数据解码、进程启动、外部独立标量审计、写盘不计规划墙钟，另记录；候选本身的模型回放/接受检查计费，不能把两种回放混在一起或都排除。
- MAIN 24例（H2+H4各12），6臂×3=432项；WARM H4 12例，5臂×3=180项；22项Pilot只作工程验收不入主表。正式612项是计划，不是已完成结果，两个面板均为已见档案补充比较。

## G9.3 与算法实际结构的衔接

图的右端可统一写“完整物理时域路线、J/Pd、墙钟、峰值RSS、OPEN、交付来源”；没有实际搜索OPEN意义的PT/ACO不要用0填充。对照算法使用同一外层交付逻辑，不给某组免费初始化或晚到候选。右下方标“MAIN与WARM独立汇总；原H4结论保持不变”。图内不列“提升x%”或假定FullGated胜出。

来源：[总体对照协议（冻结版本）](https://github.com/fushiqinghua/SAR_Planing/blob/2d56a2fd765c2428f1cb92a1920e6afe9e005f51/asar_repro/docs/overall_comparison_20261129/PROTOCOL.md)、[配置](https://github.com/fushiqinghua/SAR_Planing/blob/2d56a2fd765c2428f1cb92a1920e6afe9e005f51/asar_repro/configs/overall_comparison_20261129.json)、[执行入口](https://github.com/fushiqinghua/SAR_Planing/blob/2d56a2fd765c2428f1cb92a1920e6afe9e005f51/asar_repro/scripts/run_overall_comparison.py)。本地运行若发生正式协议修订，以新冻结版本校正G9及主表，不能静默沿用旧图。

**中文题注：** 总体性能补充实验的统一计算预算协议示意。（a）MAIN：给定冻结粒子预测后，从共同PT的构造和验证开始计入30s端到端规划预算；（b）WARM：从历史共同S30路线开始，历史初始化成本单列，另给各优化方法30s增量预算。两个面板均将候选回放及交付纳入规划墙钟，并单列输入加载和外部独立审计。图中时间段长度仅为示意。

**验收：** MAIN每个方法都支付PT成本且PT可提前结束；WARM不宣称端到端30s；交付预留与实际耗时分开；两个面板均有相同外层期限和候选接纳规则；绘制计划矩阵而非已完成数据；PLOT脚本暂不依赖不存在的overall_table.csv。计划输出 `G9_comparison_protocol.svg/.pdf/.png` 及可编辑源。

---

## 5. 首批后续正式制图交付检查单

| 任务 | 可执行内容 | 当前状态 |
|---|---|---|
| G1 | 本地读取真实NPZ/JSON→校验→数据图→来源JSON→PDF/SVG/PNG | 已锁定实例和数据入口；尚未正式读NPZ并绘制 |
| G3 | 依据精确归一化坐标构造矢量几何图→标注公式与两级求解对照 | 设计稿完成；待正式矢量化 |
| G7 | 矢量流程图/侧路放大框→源码逐箭头核对→导出 | 设计稿及Mermaid源完成；待正式矢量化 |
| G9 | 两种预算协议线框→配置/执行入口核验→导出 | 设计稿完成；不依赖总体成绩 |

后续可先将两份Markdown纳入 `paper_materials/04_figures/`，再以本次四张图为第一批正式制图任务。所有源文件在本轮保持不变。最终论文图号、版面宽度、字体以学校模板实际版芯为准，本轮给定尺寸与配色均为建议设计选择。
