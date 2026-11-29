# H4 执行器实现规范（交接给本地 Codex）

H4 注册已提供脚本 scripts/h4_registration.py。下面的文件尚未实现，不能报告 S30/E30 已可运行。

## 入口与依赖（必须新增，不能改旧 H3 冻结产物）

1. scripts/h4_protocol.py：读取 docs/second_innovation_h4/h4_date_registry.json 与 outputs/second_innovation_h4_20261129/local_rN/registration_lock.json，严格资格和替补决策。冻结所有源码/数据字节 SHA256，按 date/seed/方法/重复生成全矩阵，不允许 P0 之后改阈值或日期。已有 H3 日期锁只作只读证据。
2. scripts/h4_acquire.py：复用 H3 的 NOAA 和 HYCOM 原始数据请求、解析、重试与收据代码，但作用域移至 data/raw/h4，禁止修改 data/raw/h3。协议预期 Lake HRRR+LOOFS（H2 原生时刻/矢量基准），Hudson GFS+HYCOM hourly (ssu,ssv,sic)，固定冰掩膜资格。每请求至多3次，所有失败保留。
3. src/asar_repro/h4_forcing.py：严格复制 H3 成熟的原生读取、时间/空间/缺测与实际 valid UTC 审计语义，仅支持 H4 的全新源路径；不删除域外/缺测质量，也不把新日期故意映射成 H3 旧输入。
4. scripts/prepare_eight_neighbor_h4.py：先完成所有日期资格审计并冻结 selected=6（主日期/合格替补）；为每日期两个固定 seed 各生成一次500粒子 OpenDrift Leeway 数组，保存 case、档案质量、初始质量/特殊质量与来源SHA。准备 S30 共享路线（见阶段定义）。
5. scripts/run_eight_neighbor_h4.py：工作器必须单进程串行，固定 S30=12×30s 和 E30=12×3arms×3计时重复×30s。C0/Lazy/Gated 方法均从同一S30航点/粒子/模型重新开始；C0/Lazy 使用同样外层2s交付预留，Gated 直接读取已锁定的 outputs/p2_h3_gated_30s/gated_solver.py（不得复制修改它的规则而仍自称原Gated）。保存物理推进、完整 route、原评分器与 independent_replay 的 J、Pd、survival、OPEN峰值、内层/外层实际时钟、超时、Pd护栏及失败记录。
6. scripts/report_eight_neighbor_h4.py：从预注册任务枚举完整108个结果，不得丢掉失败/慢任务。每 seed 每方法按 (J, repetition) 选中位代表运行，再从同条路线读取Pd。汇总 C0、Lazy、Gated 的日期层级相对 J 改善、危险 Pd、RSS/OPEN、成功退出状态和差分生存曲线。按 DECISION_RULES.md 主门槛/增量门槛分别判定。

## 验收前置

- 所有新实现必须先执行有针对性的 toy/Oracle 及全量 pytest，无失败/跳过；与原 H3 报告的 J/Pd 语义一致。
- 必须验证 H4 原始来源与新日期/源字段/数据时钟，不能因为旧 H3 全绿而自动判来源合格。
- 禁止在真实 H4 正式评分前后混用不同算法参数或输出目录；方法源码/forcing/粒子档案/初始路线SHA均由独立锁绑定。
- Gated 原实现的队列观察采用 Python monkeypatch，新增工作器需要专门验证：观察只发生在真实C0 OPEN 上，不改旧评分器/状态生成，不借已知答案筛选 roots；原方法的结果合法性由独立回放支撑。
- 资源与时限须同时保护：最大OPEN=100000、外层30秒、交付预留2秒、RSS watchdog2GiB。存档中任何“已找到但迟到未交付”的内层候选都不能当作最终性能。

## 运行顺序

先在原仓库从 scripts/h4_registration.py plan/preflight/freeze/verify 取得方法锁；再实现 H4 适配并另附代码快照锁；随后：
DATA_AUDIT -> DATE_LOCK -> INPUTS -> S30 -> E30 -> INDEPENDENT_REPLAY -> REPORT。
以上流程是需要实现的要求，不是当前已存在的 CLI 命令。

## 已见数据的消融单列

消融另用 outputs/second_innovation_h4_ablation_20261129/local_rN，不写入正式H4输出。按 ABLATION_PLAN.md 的5种方法，在5个已见H3 seed上进行75次同预算开发消融。完整Gated与GateOnly/RescueOnly是不同方法，不可用历史完整Gated结果冒充同时运行对照。H4主方法不能随消融结果改动；如修改必须重新划分全新未见日期集合。
