# H4 单堆停滞续接

本批用冻结的 12 个 H4 历史粒子档案和 S30 航点做四臂同预算机制对照。C0、原 Gated、RescueOnly 沿用原实现。Stall 的主队列、优先级、剪枝、原贪心补全和交付评分沿用 C0。只从当前 OPEN 借用前缀，状态携带原位置、绝对时钟、累计 J 和未发现权重。侧路结果完成原评分器重放后才可按 J 进入外层交付。Pd 在交付后对照同路线。

Stall 保留 5/18 秒检查点、2 秒 OPEN 增长窗口和原无原生终点续接。在同一检查点，已有原生终点且连续 2 秒无严格 J 改善时，从尚未续接过的前中段根中分层选取。每 tick 最多 6 个不同顶点，总根数最多 42、beam 32、每波至多 3 秒。所有侧路工作由原外层 30 秒支付，2 秒用于交付。主 OPEN 上限 100,000。每个子进程使用相同线程限制和 H4 资源监测。

## 顺序

从 asar_repro 目录激活历史 maritime-sar 环境，设置 ASAR_OFFLINE=1、PROJ_NETWORK=OFF、PYTHONHASHSEED=0 与各数值库线程为 1。Windows 直接运行解释器时加载对应 Conda DLL 搜索路径。PYTHONPATH 包含 scripts、src、outputs/p2_h3_gated_30s、outputs/h4_stagnation_30s 以及原 Gated 诊断目录 outputs/p2_h3_frontier_diagnostic。

    python outputs/h4_stagnation_30s/run_study.py validate
    python outputs/h4_stagnation_30s/run_study.py freeze
    python outputs/h4_stagnation_30s/run_study.py fixed
    python outputs/h4_stagnation_30s/run_study.py run
    python outputs/h4_stagnation_30s/report_study.py

固定校验先以原 H4 C0 的第 0 次记录把 3/5 和 16/18 秒映射到主展开数量。原始 C0 与观察版走过同一投影的完整主展开和出队迹线。每个检查点，两类取根使用同一实时 OPEN，并按较短的实际侧路展开数进行配对；无根的检查点单独记录。该诊断使用固定工作量，保存强制探测和运行时触发的区别。早先波次的路线不被注入，两个快照也各自独立。

正式使用四臂×12 seed×3 次串行等时对照。固定种子用于四臂组内交错。门槛分别检查 5401 同路线 J/Pd、5502 优于 S30 并通过配对 Pd 护栏，以及 5201/5202 与 H4 旧结果的 J 和本批配对 Pd。日级统计按两个 seed 等权，不把三次计时重复视为独立天气。所有计划任务、RSS 采样、外层处置和独立重放存于 results/local_r3。本批定位为已见 H4 资料上的机制验证。

本次正式批为 results/local_r3。上面的命令用 --out outputs/h4_stagnation_30s/results/local_r3 指定本批。results/local_r1 保留首轮 toy 计数器失败的日志；results/local_r2 保留注册清单 JSON 往返核验失败的日志。两批均在真实粒子搜索前停止。独立复跑使用新结果目录。


## 本批交付

[正式报告](results/local_r3/analysis/REPORT.md) · [逐次结果](results/local_r3/analysis/runs.csv) · [对照图](results/local_r3/analysis/comparison.png) · [固定工作量核验](results/local_r3/fixed_work.json) · [205 项测试日志](results/local_r3/validation/stdout.log) · [最终独立核验](results/local_r3/commands/final_check.json) · [144 次原始记录](results/local_r3/runs/)

策略实现在 stall_solver.py。study_protocol.py 固定输入、阈值和组内运行次序，check_fixed.py 复核同一 OPEN 与相等工作量，run_study.py 执行和归档，report_study.py 重新重放并统计，test_stall.py 保存 toy/Oracle 回归。

最终独立核验中，5401 中两次回退到首波改进的 18 秒短名单均缺少达标那次的获胜根。5502 的 Stall 六波合计生成 3,340 个完全终点候选。所有结果沿用历史 H4 评分、forcing、粒子与 S30。
