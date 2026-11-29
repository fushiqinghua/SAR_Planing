# 引言文献卡片与参考文献清单（核对版）

**身份**：这不是自动生成的 GB/T 7714 最终文献列表。条目已依据论文 HTML、出版社或机构页面核对关键元数据，后续按学校要求补充文献类型标识、访问日期和引用顺序。不要在论文中把研究者或项目团队的实测性能写成本论文结果。

## 1. 搜救操作背景 / 漂移建模

### [R1] IMO / ICAO — IAMSAR Manual

- 来源：International Maritime Organization (IMO). *IAMSAR Manual*（IMO与ICAO联合出版的国际航空和海上搜救手册；卷I组织管理、卷II任务协调、卷III现场搜救设施）。
- 官方网页：https://www.imo.org/en/ourwork/safety/pages/iamsarmanual.aspx
- **引言用途**：支持“海上搜救组织/搜索计划是现实成熟任务”，以及传统规则搜索策略具有现场执行价值。若要用到特定平行航线/扇形/扩展方形图，需查具体适用卷和版次，不能把网页概述当成操作细则。
- **谨慎**：IMO 2026-11 已讨论2028版草案，不应说2028版已经正式执行。
- 来源类别：国际组织公开说明，不是本项目数据。

### [R2] U.S. Coast Guard — SAROPS

- 来源：U.S. Coast Guard, *Search and Rescue Optimal Planning System (SAROPS)*.
- 官方网页：https://www.dcms.uscg.mil/Our-Organization/Assistant-Commandant-for-Acquisitions-CG-9/International-Acquisition/SAROPS/
- **引言用途**：说明已有实际决策支持系统用蒙特卡洛粒子模拟目标漂移、利用海况数据、考虑此前搜索并分配搜寻资源。这**直接约束“本文首次使用动态粒子搜救概率”的新颖性说法**。
- 来源类别：政府机构关于系统功能的说明。

### [R3] Dagestad 等（2018）— OpenDrift

- Knut-Frode Dagestad, Johannes Röhrs, Øyvind Breivik, Bjørn Ådlandsvik. *OpenDrift v1.0: a generic framework for trajectory modelling*. **Geoscientific Model Development**, 11, 1405–1420, 2018.
- DOI：https://doi.org/10.5194/gmd-11-1405-2018
- 论文 HTML：https://gmd.copernicus.org/articles/11/1405/2018/
- **引言用途**：为从风流强迫场传播漂移粒子的成熟方法、Leeway/拉格朗日框架和我们的环境建模来源提供引用。
- **谨慎**：论文介绍工具通用能力，不证明当前 H4 的实际 forcing 在任务当时可以实时取得；数据资格与我们代码来源锁应另引[E11]。

## 2. 概率搜索目标与直接 baseline

### [R4] Mugford & Gammell — A^SAR（原始直接参照）

- Eric Mugford, Jonathan D. Gammell. *A^SAR: ε-Optimal Graph Search for Minimum Expected-Detection-Time Paths with Path Budget Constraints for Search and Rescue (SAR)*. arXiv:2511.10792v2, **2026-02-27**.
- v2 HTML：https://arxiv.org/html/2511.10792v2
- 摘要版本：https://arxiv.org/abs/2511.10792
- **必须核对位置**：
  - III-A（一般图）允许4/8邻接；
  - III-C（目标）使用截至固定T的累计未发现质量形式；
  - IV-B（具体海上实验）限制4正交动作，理由是 sweep width/下视镜头覆盖；
  - IV-B 的主对照为 PT 与 **ACO**，GA 仅在相关研究中出现；
  - IV-C 的Lake现场150秒定位发生于**原作者实飞**，本项目没有复现；
  - 原论文的 ε 保证**不可自动移植**到本项目变时长物理模型。
- **引言用途**：最重要的学术锚点，明确本文的Q1、Q2相对A^SAR的**特定问题适配**而不是全面否定已有成果。
- **状态**：arXiv预印本；不在本清单冒称其他正式会议期刊已发表。

### [R5] Lanillos 等（2014）— 动态最短时间搜索 / ET-CEO

- Pablo Lanillos, Eva Besada-Portas, Jose Antonio Lopez-Orozco, Jesus Manuel de la Cruz. *Minimum Time Search in Uncertain Dynamic Domains with Complex Sensorial Platforms*. **Sensors**, 14(8), 14131–14179, 2014.
- DOI：https://doi.org/10.3390/s140814131
- 论文 HTML：https://www.mdpi.com/1424-8220/14/8/14131
- **引言用途**：说明动态概率目标、复杂方向相关传感器和期望探测时间优化均有相关成熟研究；其交叉熵搜索为随机优化的相关工作。
- **边界**：论文中的传感器设置、控制时域和优化过程不直接等同本项目固定物理观测时钟与完整任务 J。

### [R6] Pérez-Carabaza 等（2018）— ACO/最短时间搜寻

- Sonia Pérez-Carabaza et al. *Ant colony optimization for multi-UAV minimum time search in uncertain domains*. **Applied Soft Computing**, 62, 789–806, 2018.
- DOI：https://doi.org/10.1016/j.asoc.2017.09.009
- 原文网页：https://www.sciencedirect.com/science/article/pii/S1568494617305483
- **引言用途**：概率搜索中的随机优化方法；A^SAR 使用其 ACO 家族方法为主要相关对照。
- **校正用户关切**：原 A^SAR 的主实验将 ACO 与 PT 作为对照，并不是原文正式“GA 作为主要 baseline”。相关 GA 研究存在，但当前仓库没有完整等协议 GA 对照，不得虚构。
- **证据**：A^SAR 原文 IV-B（[R4]）和本论文相关工作。

## 3. 海上搜救移动目标与路线优化

### [R7] Wen 等（2024）— 动态目标移动的 UAV 海上SAR

- Haolin Wen, Yuhe Shi, Songyi Wang, Tong Chen, Peng Di, Lili Yang. *Route planning for UAVs maritime search and rescue considering the targets moving situation*. **Ocean Engineering**, 310(Part 1), 118623, 2024.
- DOI：https://doi.org/10.1016/j.oceaneng.2024.118623
- 出版平台：https://www.sciencedirect.com/science/article/pii/S0029801824019619
- **引言用途**：表明已有研究明确考虑搜救目标移动及出现位置概率的变化，并开展 UAV 航线规划。不可概括为“此前研究都将落水目标视为静止”。

### [R8] Zhang 等（2025）— 漂移概率 + MILP 无人机覆盖

- Chuxiong Zhang, Ning Huang, Chaoxian Wu. *Autonomous Coverage Path Planning Model for Maritime Search and Rescue with UAV Application*. **Journal of Marine Science and Engineering**, 13(9), 1735, 2025.
- DOI：https://doi.org/10.3390/jmse13091735
- 论文 HTML：https://www.mdpi.com/2077-1312/13/9/1735
- **引言用途**：漂移模型 AP98、粒子概率、MILP 与多机搜索/续航等规划难题，展示现有研究进展和模型差异。
- **边界**：其多机、整数规划与覆盖目标不同于单机时变 J；不能把论文中使用的相对性能数值与本仓库30秒Python代码拼成不公平速度排名。

### [R11] Wang 等（2026）— 船载无人机远程海上搜救协同

- Yixuan Wang, Tianyang Lu, Li Yang, Xingru Qu, Peixiu Han. *Shipborne UAV deployment and search path optimization for long-range maritime search and rescue*. **Ocean Engineering**, 362(Part 3), 126472, 2026.
- DOI：https://doi.org/10.1016/j.oceaneng.2026.126472
- 网页：https://www.sciencedirect.com/science/article/pii/S0029801826023061
- **引言用途**：说明海上搜救规划还有部署、资源、航迹间距、航行性能、返航等多层问题。本研究只处理规划中**单搜索器离线固定物理时域**问题，不声称解决船舶调度和全任务链。

## 4. 第二贡献相关的一般搜索文献（用来准确定位新颖性）

### [R9] Aine 等（2014）— Multi-Heuristic A*

- Sandip Aine, Siddharth Swaminathan, Venkatraman Narayanan, Victor Hwang, Maxim Likhachev. Multi-Heuristic A*. **Robotics: Science and Systems X**, 2014.
- DOI：https://doi.org/10.15607/RSS.2014.X.056
- 作者/会议网页：https://roboticsproceedings.org/rss10/p56.html
- **引言用途**：多启发式、搜索计算的组织和组合思想；提醒“多堆/不同优先级并非本章首次”。

### [R10] Phillips 等（2015）— 计算资源按搜索进度调度

- Mike Phillips, Venkatraman Narayanan, Sandip Aine, Maxim Likhachev. *Efficient Search with an Ensemble of Heuristics*. **IJCAI 2015**, 784–790.
- 正式论文页面：https://ijcai.org/proceedings/2015/116
- **引言用途**：round-robin 分配的代价及基于进展动态调度的既有方法；第二创新点的具体区别需落在**固定粒子时序收益、OPEN 前缀续接与完整物理概率评分**，不能用“首次自适应调度”作为未经查证的新颖性声明。

## 5. 需进一步正式编排的文献任务（不作为本次实验任务）

1. 按学校要求统一中文/英文作者格式、刊名缩写、DOI 和访问日期，研究生论文最终建议采用Zotero/BibTeX或文献管理器。
2. 适度补充“概率搜寻/目标探测时间/规划路径预算”的经典搜索理论引用，但必须在写正文前核验出处，不可凭记忆补年份和页码。
3. 对原作者 A^SAR 的“ACO in IV-B、GA in Related Work”和“4/8定义允许、具体实验4”的定位应保留到引言最末稿。
4. 图像著作权：上述期刊插图只可用于参考版式/事实结构，最终学位论文优先使用本仓库生成图和自主绘制的矢量图，并规范标注数据与出处。

## 6. 建议使用的文献组织和引用顺序

引言使用 [R1]、[R2]、[R3] 建立“现实海上SAR+不确定漂移”背景；接着 [R5]、[R6]、[R7]、[R8]、[R4] 建立“动态概率搜索→A^SAR模型”的研究现状；最后 [R9]、[R10] 引出“有限时间资源分配”问题。正式顺序可根据段落调整，但**不能省去 [R4] 的一般八邻接事实**。


## 7. 新增必须纳入的近邻研究（2026-11-29 再检索）

### [R12] Larsen 等（2025）— 海上动态概率 A* 与运动耗时（名称同为 A^SAR，请区分）

- Andreas Kühne Larsen, Kemal Ihsan Kilic, Magnus Berg Ladefoged, Inkyung Sung. *A novel path-finding approach for maritime search-and-rescue missions incorporating dynamic probability of a target location*. **Engineering Optimization**, 57(11), 3521–3540, 2025（2025-03-06在线刊出）。
- DOI：https://doi.org/10.1080/0305215X.2024.2446590
- 出版社全文：https://www.tandfonline.com/doi/full/10.1080/0305215X.2024.2446590
- 作者公开代码：https://github.com/LarsenAndreas/ASAR
- **重要事实**：文中第3.4节允许搜索时间与漂移模拟时间解耦；第4节的移动时间表达包含欧氏长度、巡航速度和转弯惩罚；其主要目标是达到给定成功概率条件下的路径耗时。这比“所有既有海上 A* 都一格一秒”更强，不能忽视。
- **本文区别（受约束表述）**：本文研究的是固定总物理航时和**共同定时观测**下多方向航段的边内物理覆盖与离散累计未发现质量评分，以及在30秒计算预算内从实际OPEN组织候选续接。不能因目标函数不同而直接宣称优越性，更不能说已有研究均没有处理动作耗时。
- **提醒**：这篇 Larsen 2025 A^SAR 与 [R4] Mugford–Gammell 2026 A^SAR 为**不同作者与不同模型**，正文引用时先写作者及年份，避免缩写歧义。
