# 本地论文图表生成与视觉验收说明（首批）

## 0. 范围与版本

本轮先实现 **G1**，并归档全套已确认的图表清单和 G1/G3/G7/G9 详细设计稿。先出真实数据驱动的 G1，复核风格后再批量绘制后续数据图；G3/G7/G9 暂按设计稿在本地制作原创矢量图，不假称已有自动生成程序或成品。历史证据版本为 645340f2e12c2c7d8e2a2bfed9be9d625cef5e8b；G9 协议版本为 2d56a2fd765c2428f1cb92a1920e6afe9e005f51。仅修改 paper_materials/04_figures 与总目录，不触碰研究代码、实验档案或总体实验分支。

## 1. Windows 本地拉取及预检

从仓库根目录执行，不要在正在运行总体性能实验的工作树中强行切换分支。若另一工作树正在运行，优先用 git worktree 隔离，或待其完成后切换。

    git fetch origin
    git switch paper_writing
    git pull --ff-only origin paper_writing
    conda activate maritime-sar

若本地没有该分支，执行 git switch -c paper_writing --track origin/paper_writing。若有未提交修改，先保留，不强制覆盖。

脚本使用原环境中的 numpy、matplotlib、pyproj 和已有 asar_repro 评分器及其依赖。检查：

    python -c "import numpy, matplotlib, pyproj, opendrift; print(numpy.__version__, matplotlib.__version__, pyproj.__version__)"

只有缺少 matplotlib 时，建议在原环境或复制的独立绘图环境中按需安装；不要升级整个已冻结实验环境。图表生成不要与正式计时实验并行。Windows 原环境 DLL 路径按先前实验说明处理。

## 2. 第一张真实数据图 G1

先只执行核验：

    python -X utf8 paper_materials/04_figures/plot_scripts/plot_g1_task_overview.py --check

预期真实档案（不是当前执行结果）：
- H2 Lake Ontario, 2025-08-12 UTC, seed=3101, PIW-2, 500粒子。
- H30_e6c5b03ef7de21f7f318，heading_square，8邻接，completion_J。
- J=14.307066616652799，Pd=0.9491032706688，49次观测，453.74 s，9074.8 m。
- 末段截断，实际末位置 (1376.9673416392275,475.03265836077225) m。

程序先逐字节校验冻结 manifest、NPZ、输入清单、代表路线记录和结果，再调用原 loader、原物理评分器及独立标量回放。还会按固定ID与原命中记录复算整个 survival/最终权重；校验CST质量账本、UTC原生帧、完整航时、实际末点以及绘图用航段和观测位置。不会运行漂移积分或规划搜索。遇到哈希、文件缺失、输入不一致、边界或评分不一致一律阻断，不可修改预期哈希或生成随机数据。特别注意 Windows CRLF、LFS 指针、本地缓存；使用原冻结字节恢复文件，不改历史档案。

通过后生成中文图：

    python -X utf8 paper_materials/04_figures/plot_scripts/plot_g1_task_overview.py

默认目录 01_data_driven/G1/local_r1，已有目录不覆盖。可生成独立英文版或第二版，例如：

    python -X utf8 paper_materials/04_figures/plot_scripts/plot_g1_task_overview.py --lang en --out paper_materials/04_figures/01_data_driven/G1/local_en_r1
    python -X utf8 paper_materials/04_figures/plot_scripts/plot_g1_task_overview.py --lang zh --font SimSun --out paper_materials/04_figures/01_data_driven/G1/local_r2

字体选择真实已安装字体；中文默认依次查找宋体/思源宋体/雅黑等可用字体。英文优先 Times New Roman，相容 Serif 为备选。无相应字体或出现缺字警告时阻断并提示，不能导出方框字。不要上传字体文件。SVG保留文本，可编辑；跨机器查看时须安装相应字体，以嵌入字体的PDF及PNG作为稳定版式参考。

### 2.1 输出与视觉要求

默认图宽170 mm、高119 mm，白底、整栏、双面板；在学校论文版芯缩放后，图内文字应清晰（目标8–10 pt），不加大幅总标题，正式题注放图外。左图以灰色空心圆、青色空心方点、深青粒子表现三时刻漂移，固定ID示例轨迹线低透明度；右图用真实CST每格概率质量、单调青蓝色条、蓝色路线及白描边、橙红末点。坐标统一东/北米制AEQD、等比例、同视野；清楚标注LKP、CSP、实际观测与末点。底部物理时间轴明确非等比例。没有可核实的岸线时，不绘制假海岸/风流箭头。真实图不使用生成式图像。

输出文件：
- G1_task_overview.pdf：矢量论文原件。
- G1_task_overview.svg：可编辑文字与线条。
- G1_task_overview.png：600 dpi 高清预览。
- caption.md：中英文题注及质量账本说明。
- qa.json：输入/回放/末边核验结果。
- G1_task_overview.provenance.json：输入文件、脚本、配置、字体、证据提交、输出指纹。

首次生成后请用PNG在正常尺寸、论文整栏尺寸两种尺度观察；检查左右留白、标题、字体缺字、图例、色条、坐标单位、路线与网格的可辨识度。图面若出现标注拥挤，优先调整画布尺寸、字体、图例排布和线宽；不得为好看移动实际坐标、删粒子、平滑成非法路线、把域外质量归一化。PDF/SVG在本机打开检查没有裁切，PNG不可用缩放低分辨率截图替代。若调整脚本或样式，另建 local_rN 并保留旧图及provenance。脚本核验通过只是数值正确，不代表最终学术排版已验收。

## 3. G3、G7、G9 原创机制图的本地制图任务（后续）

详见 [01_G1_G3_G7_G9_design_briefs.md](01_G1_G3_G7_G9_design_briefs.md) 的逐图构图及Mermaid源。建议后续用 Matplotlib patches/Graphviz/SVG 或 Inkscape 等可编辑矢量手段制作；不要将Mermaid截图当最终图。使用 figure_style.py 的方法色及字体约定，图内中文不写大段解释，题注区补全。

| 图 | 推荐版式 | 必须核对 |
|---|---|---|
| G3 | 整栏，上方相同2个观测的四/八邻接几何对比，下方原离散状态/启发式和物理C0流程 | 原论文一般图允许8邻接，实验为4邻接；相同v/H，t1对角边内，H截断；粗格guide仅排序，g与可行上界剪枝；不宣称ε认证 |
| G7 | 总览分支+局部放大两联，颜色区分Lazy/全局续接，主OPEN保留 | 门控比例来自初始路线；两个入口互斥；Lazy先单堆后条件迁移；真实OPEN±3 tick、每tick最多6根、最多42根；后续层Top32；5/18s为内层名义检查点、单波3s协作截止、串行计费；侧路候选不直接注入主队列；完整回放与按时交付 |
| G9 | 上下两个预算泳道，30秒括号、外部初始化与审计用虚线 | MAIN计PT构造及评分，WARM历史S30生成成本外部、复制重放计费；剩余求解时钟减2秒交付预留；PT单独结束；示意非实测宽度，过期结果不得计入正式成绩；432+180正式任务分开 |

G3/G7/G9 分别将可编辑源与 PDF/SVG/PNG、caption、来源commit归档在 02_schematic/G3、G7、G9 下。原理图标注“示意”，不要将构造示例等同真实历史结果。原G7参数必须参照冻结 gated_solver.py、physical_lazy_prefix.py，不任意简化成并行或强制续接。G9若总体协议实际改版，须更新协议来源再绘制，而非无提示改历史设计稿。

## 4. 后续数据图准备顺序

G1确认后，复用同一配色/AEQD/数据核验方法制作 G4b（逐时刻未发现质量）、G13a（H2 3301/3302 同钟四/八对比）、G16（4601/5401）、G17（真实负例及域外质量），然后绘制 G14a、G15a 的日期/计算资源图。真实路线按 actual_end_xy 和实际物理时刻截断；按原观测命中逐ID复算后验、不重新归一化；每张图保留真实来源、正负结果及适用边界。T1/T2等表格按清单整理。

MAIN/WARM 的 G10/11/12/13b/14b/15b 只能在完整有效实验完成后生成，先保留待办；不拼接旧批次分数，不填估计值。每张图同组数据统一坐标、颜色及统计单位，H2/H4原门槛/负结果不改写。

## 5. 回传与后续复核

本地首次完成G1后，将 qa.json、provenance、caption、PDF/SVG和PNG提交到 paper_writing 新的输出目录；如果首次渲染存在问题，保留报错和预览图，修订布局后再生成新版本。建议先完成G1质量复核再展开下一批。原始粒子、历史结果、研究求解器与总体实验分支一律只读。

**交付状态：** 本轮根据已核验的冻结源码接口及原始记录准备脚本和说明，未在用户本地真实NPZ环境中执行、未实际检查渲染效果，不能保证首版无需版式调整；必须先通过 --check 再查看实图。G3/G7/G9为设计任务，不是已经生成的图件。
