# H4 本地执行与证据

H4 源于提交 42b8cd5945602d93397febdfdb5facd3b08c25f7。六个新日期资格、正式试验和五个 H3 已见 seed 的消融分别保存在各自目录。真实场景使用原始 NOAA/HYCOM 历史 forcing，模型为原八邻接物理时钟与 heading_square 探测。S30 采用原四邻接 axis_square 的 PT 与 paper_greedy 初始化桥接，再用原 heading_square 重放。正式试验从同一 S30 航点和粒子出发。目标仍为整条物理路线的累计未发现质量 J，终点 Pd 使用对应同一条路线。

## 同机复跑

在项目根目录激活原 maritime-sar 环境。Windows 直接调用解释器时，也需加载该环境的 Library/bin 等 DLL 搜索路径。设置 PYTHONPATH 包含 scripts、src、outputs/p2_h3_gated_30s、outputs/p2_h3_frontier_diagnostic。除下载阶段外设置 ASAR_OFFLINE=1 和 PROJ_NETWORK=OFF。求解器子进程固定数值库线程为 1，PYTHONHASHSEED=0。

下列命令表示顺序。独立复跑应使用新的同类 local_rN 输出，先核对原始 forcing 或重取相同源。已有 local_r1 只读复核。

    python scripts/h4_registration.py plan
    python scripts/h4_registration.py preflight
    python scripts/h4_registration.py freeze
    python scripts/h4_registration.py verify
    python scripts/h4_acquire.py lock
    python scripts/h4_acquire.py acquire
    python scripts/prepare_eight_neighbor_h4.py qualify
    python scripts/prepare_eight_neighbor_h4.py prepare
    python scripts/prepare_eight_neighbor_h4.py verify-inputs
    python scripts/run_eight_neighbor_h4.py validate
    python scripts/run_eight_neighbor_h4.py ablation-freeze
    python scripts/run_eight_neighbor_h4.py freeze
    python scripts/run_eight_neighbor_h4.py s30
    python scripts/run_eight_neighbor_h4.py e30
    python scripts/report_eight_neighbor_h4.py formal
    python scripts/run_eight_neighbor_h4.py abl
    python scripts/report_eight_neighbor_h4.py ablation

官方 NCSS 和 DAP2 都对应同一 HYCOM ESPC-D-V02 原生年归档。仅在原生传输无法确认时尝试另一官方入口；全部收据和原始文件保留。确定不合格的日期按冻结注册顺序启用候补。传输未核实的日期保留为 blocked。资格不足时生成 qualification 报告，并且不生成 H4 规划分数。

S30 与 E30 的初始化成本分别记录。E30 与消融使用同样的 30 秒外层预算和 2 秒交付预留。输入加载、独立复核与记录写入另计。每次结果保存 route、J/Pd、同钟剩余质量、OPEN、算法 CPU、外层耗时、峰值 RSS 和进程状态。旧 H3 源库存逐文件复核，H4 新文件不写入 H2/H3 的原方法与实验目录。
