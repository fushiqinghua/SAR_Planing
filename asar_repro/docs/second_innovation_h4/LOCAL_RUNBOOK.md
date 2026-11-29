# H4 本地研究交接：先冻结，再获取新 forcing

分支：eight-neighbor-rolling-pilot-20261128。当前交付为 H4 注册/预检和实验说明，未包含完全可执行的 H4 forcing / OpenDrift / S30 / E30 运行适配；不应把新增目录视为已经开始正式跑图。

## 当前可以执行

在仓库根目录：

    git fetch origin
    git switch eight-neighbor-rolling-pilot-20261128
    git pull --ff-only origin eight-neighbor-rolling-pilot-20261128
    conda activate maritime-sar
    cd asar_repro

先查看注册和方法身份：

    python scripts/h4_registration.py plan
    python scripts/h4_registration.py preflight

确认 H2/H3 原始来源的日期锁与源码哈希都匹配，再独立冻结新批（会创建新 local_rN）：

    python scripts/h4_registration.py freeze

新目录默认为 outputs/second_innovation_h4_20261129/local_r1；若已有运行数据，用 --out outputs/second_innovation_h4_20261129/local_r2 等新路径，不覆盖冻结协议。可再次核对：

    python scripts/h4_registration.py verify

预检不下载 forcing、不调用 OpenDrift、不搜索路径、不把未知的 H4 来源当作可用。

## Codex 本地后续实现任务（在任何 H4 新评分前完成）

1. 新建 h4_protocol/prepare_h4/h4_acquire/h4_forcing/h4_hycom 入口，复用 H3 严格来源鉴定代码而不修改 H3 的冻结文件；新来源必须写在 data/raw/h4 与 outputs/second_innovation_h4_20261129 下。校验原产品、真实有效时间、掩膜、流速方向、冰状态、原始字节和收据。
2. 来源资格不合格时按 h4_date_registry.json 的顺序启用预先登记候补；错误、网络不可达应留证，不允许以便捷数据源、零场或历史粒子代替。所有主日期/候补需保留资格记录，最终六块日期在漂移和评分前冻结。
3. 每日期每seed仅生成一次500粒子、保留特殊质量；冻结 H4 inputs_lock，并按 H3 同一算法生成双方共享 S30 初始化（12任务）。
4. 新建 run_eight_neighbor_h4.py：将原始 Gated 求解器作为第三独立 arm，仍然使用共同初始化、同一30秒外层时钟和2秒交付预留。为 C0/Lazy/Gated 记录内层路径和分段续接候选、最终路线、完整survival、CPU/OPEN/RSS、失败和时间余量；请勿通过修改现有 H3 runner 的硬编码锁直接复用。
5. 开展针对性toy/Oracle与全量pytest，冻结完整来源和任务SHA后按配置生成 108项交错实验并逐项独立重放。出现任何不合格记录必须保存、不能事后修改本批方法/日期/阈值。
6. 生成日期/seed三级表和分析报告，按照 DECISION_RULES.md 先计算 Gated vs C0 和 Gated vs Lazy，再报告Pd和资源。原5seed消融必须在另一输出目录，不得算作H4新天气测试。

原历史 nowcast 的发行时间与实际任务开始时间并不匹配，研究定位仍为历史强迫场重建，不是实时风流无前视验证。
