# 本地执行指南：总体性能主表补充实验

请先阅读 [实验协议](../../docs/overall_comparison_20261129/PROTOCOL.md)。本目录是新输出前缀，尚无运行成绩。原仓库历史档案保持原位，不需要重新生成粒子或取风流。运行程序为 scripts/run_overall_comparison.py，配置为 configs/overall_comparison_20261129.json。

## 0. 切换分支与环境（Windows PowerShell）

    git fetch origin
    git switch -c overall-comparison-20261129 --track origin/overall-comparison-20261129
    cd asar_repro
    conda activate maritime-sar
    $env:PYTHONPATH="$PWD\src;$PWD\scripts;$PWD\outputs\p2_h3_gated_30s;$PWD\scripts\offline_guard"
    $env:ASAR_OFFLINE="1"
    $env:PROJ_NETWORK="OFF"
    $env:PYTHONHASHSEED="0"
    python -X utf8 scripts/run_overall_comparison.py plan

如已建立本地同名分支则 git switch overall-comparison-20261129。原工作目录有未提交改动时先保留，不强制覆盖。必要时使用原 Conda 环境的 DLL 路径。历史 JSON/NPZ 字节哈希不一致时停下排查 checkout 换行转换、未拉取二进制或本地改动；不能修改冻结 hash 或重生成粒子凑数。

## 1. 局部测试、预检和冻结

    python -X utf8 scripts/run_overall_comparison.py freeze
    python -X utf8 scripts/run_overall_comparison.py status

freeze 自动运行 5 个专项测试文件（新增执行器测试及物理模型、物理搜索、基础补全、Lazy），保存 validation/pytest.xml 与 stdout/stderr/validation.json；测试失败即阻断。随后验证24个历史输入的 SHA、共同PT及S30两代理/离散桥接和独立标量评分，再一次性创建全部任务及版本锁。若失败请先报告错误与对应实例；本轮不新增取数、漂移生成或模型修订。已有失败输出目录不覆盖，修复后用新 local_rN。

## 2. 先完成工程 pilot

    python -X utf8 scripts/run_overall_comparison.py run --stage pilot
    python -X utf8 scripts/run_overall_comparison.py status

22项（5101/5401，main/warm各臂）；它们是已见案例，只检查执行、预算、桥接、方法入口和结果完整性。不得按优劣调参，正式任务全部独立重跑，pilot不并入主表。

## 3. 正式逐阶段执行

    python -X utf8 scripts/run_overall_comparison.py run --stage h4-main
    python -X utf8 scripts/run_overall_comparison.py report
    python -X utf8 scripts/run_overall_comparison.py run --stage h2-main
    python -X utf8 scripts/run_overall_comparison.py report
    python -X utf8 scripts/run_overall_comparison.py run --stage h4-warm
    python -X utf8 scripts/run_overall_comparison.py report
    python -X utf8 scripts/run_overall_comparison.py audit

正式612项（540搜索、72 PT），搜索臂算法预算上限4.5h，另有pilot及进程启动、档案校验、独立审计、写盘等耗时，不代表完整执行时长。可以 Ctrl+C 中断；正常中断保留 attempt，下一次相同 stage 命令继续跳过已经校验的任务。显式失败/超时记录不覆盖；先提交诊断报告和日志，需要修改协议/代码时新建 local_r2 并重新冻结。若硬中断留下 RUNNING，先检查是否仍有对应父/子进程，确认退出后才清除锁。不要同时运行同一目录。可用 --out outputs/overall_comparison_20261129/local_r2 指定独立目录，所有命令使用同一个 out。

## 4. 复核和回传

每次 report 在新时间戳目录生成：
- runs.csv：包括所有计划任务、pending/error/overbudget、逐次资源与指标；
- references.csv：24输入的共享PT与历史S30；
- seed_representatives.csv：三次中位 J 对应同条 Pd，范围和资源；
- paired_seed.csv / date_pairs.csv：与 ASAR、C0-4、C0-8 配对；
- overall_table.csv：按批次/地区/方法生成主表，只有完整阶段进入，H2/H4 main全通过才生成 combined-main；
- summary.json：阶段有效性、完整性、研究身份及主表；
- REPORT.md：可直接查看的阶段/分地区主表；缺失指标用破折号，不填虚构0。
audit 再次独立物理回放每条有效交付。原始 route/观测/生存曲线在各 runs/<id>/attempt_*/result.json，保留原始日志及协议指纹。建议每个阶段完成即上传新实验目录的证据和本地单测日志，再根据完整结果更新论文素材；不要把历史 S30+WARM 当成30秒端到端实验。
