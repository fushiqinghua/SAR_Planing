# G4b：真实历史仿真概率质量与搜索航迹的时序演化

**状态：绘图方案、脚本和小型单元测试已准备；尚未在本地真实档案上运行或验收图件。** 延续 G1 的数据身份与视觉风格，参考 A^SAR Fig.2 的概率状态演化表达；本图用真实历史输入和已保存路线，不是原论文 toy 或新搜索结果。

## 1. 固定案例及科学含义

与 G1 local_r3 完全同源：H2 Lake Ontario 2025-08-12 UTC，PIW-2，seed 3101，500粒子，17×17，d=185.2m，v=20m/s，q=.78，heading_square，8邻接，H=453.74s，K=49，run H30_e6c5b03ef7de21f7f318。使用 [G1固定配置](../../plot_scripts/g1_config.json) 和已通过本地核验的 G1 loader，不复制或修改原始NPZ和路线。计算预算为历史H2 H30（共同S30另计）。

四个面板的时刻固定为原清单 k=0,5,19,49，不按结果挑选：

| 面板 | k | 相对CST物理秒 | S (%) | Pd (%) |
|---|---:|---:|---:|---:|
| a | 0 | 0 | 100.0000 | 0.0000 |
| b | 5 | 46.30 | 85.2674 | 14.7326 |
| c | 19 | 175.94 | 26.0777 | 73.9223 |
| d | 49 | 453.74 | 5.0897 | 94.9103 |

上述为原始保存曲线的数值，而非本轮运行结果。k19 观测在斜边内部（约(695.863,-140.263)m）；k49 在末截断段实际末点。k0不探测，无覆盖方形、无未来航迹。

## 2. 关键实现与科学检查

对同一固定粒子ID递推：

```text
w[i,0] = initial_weights[i]
w[i,k] = w[i,k-1] * (1-q)  if i belongs to saved observed hit IDs at k
         w[i,k-1]          otherwise
mass[c,k] = sum(w[i,k] for current cell_ids[k,i]==c)
S[k] = sum(w[:,k]); Pd[k] = 1-S[k]; J = sum(S[1:])
```

必须用当前时刻的格号和对应路线的命中记录。图是无条件未发现质量（不是归一化条件后验、KDE或未搜索先验）。特殊箱 land/outside/inactive/unknown 不可探测，始终纳入 S；单列其质量。原 mass_audit.json 后续帧有另一审计路线，只可用其初始质量核对，不可当本航迹的后验。

先调用原 G1 loader 验证文件字节、同一代表路线、原物理评分器和独立标量回放、每个真实命中ID；再对50帧（CST+49次）重建逐ID权重与格质量。逐帧核验总质量、观测前后质量、J/Pd/最终权重与原记录。截取实际航段的 start_xy/actual_end_xy 和物理秒，核验每一时刻末点与 aircraft_xy、路径长度 v*t 一致。不将未来航点或末段计划格心画成已执行前缀。

## 3. 论文版式

主图 G4b 为170×216mm整栏白底矢量组合图（版式首稿，高度比G1增加是为容纳四幅数据图和曲线）。上方2×2图展示当前概率场、截至观测时刻的规划前缀、观测位置、CSP、当前点及当次航向覆盖方形代理；底部完整 S_k 曲线及四个标记。共享青蓝线性色标（每格未发现质量 %，上限为四个面板最大值），不能每幅自动归一或用不同色条掩盖质量下降。宋体、字号和路线色延续G1。所有四幅图坐标相同、等比例；边界用灰色虚线、蓝色路线、橙色当前点/末点，观测方形为橙色细虚线。曲线的连线只辅助阅读，不解释为连续时间精确面积。题注中明确所有概率均为模型预测。

默认 focus 视野由全部50帧非零可搜索格的并集、整条路线和所有观测代理共同确定，加边距；不按各图单独裁剪，不遗漏任何有质量的格。该视野可省略纯空白域边缘，标注“统一局部视野”。另提供 full 视野完整显示原17×17规划域；两种都保持全部非零格和轨迹。建议先生成 focus 版，若局部放大影响读者理解，再生成 full 对照版本；不能通过删除点或改变原权重美化。

## 4. 本地执行

在仓库根目录，已激活 maritime-sar 且不存在同目录并行计时实验：

```powershell
git fetch origin
git switch paper_writing
git pull --ff-only origin paper_writing
conda activate maritime-sar
python -X utf8 -m unittest discover -s paper_materials/04_figures/plot_scripts -p test_g4b_replay.py -v
python -X utf8 paper_materials/04_figures/plot_scripts/plot_g4b_probability_evolution.py --check
python -X utf8 paper_materials/04_figures/plot_scripts/plot_g4b_probability_evolution.py
```

仅在测试及 --check 均通过后渲染。默认输出 G4b/local_r1，不覆盖；英文及全域版可选：

```powershell
python -X utf8 paper_materials/04_figures/plot_scripts/plot_g4b_probability_evolution.py --view full --out paper_materials/04_figures/01_data_driven/G4b/local_full_r1
python -X utf8 paper_materials/04_figures/plot_scripts/plot_g4b_probability_evolution.py --lang en --out paper_materials/04_figures/01_data_driven/G4b/local_en_r1
```

## 5. 输出及验收

- G4b_probability_evolution.pdf/.svg/.png（600dpi）
- timeline.csv（50帧、UTC/物理秒/S/Pd/累计J/可搜索及各特殊质量/观测位置）
- reconstructed_mass.npz（逐ID权重、含特殊箱的逐格质量、S及时间）
- qa.json（完整G1核验、四个固定快照、全50帧路径及质量检查、视野与色标）
- caption.md，G4b_probability_evolution.provenance.json（冻结证据、原始字节哈希；文本额外记录LF归一哈希，吸收Windows换行转换）

在170mm实际版芯、96dpi与高分辨率预览下检查文字、图例、色条、四面板间距及曲线，尤其注意第19次的边内观测和末次截断，不误画完整未来路径。若默认focus与full版式需调整，可改绘图版式而不改数据、时刻、质量归一规则；使用新 local_rN。旧文件不可覆盖。生成后回传图件、qa/provenance、CSV/NPZ和本地测试记录，先复核后确认论文采用版本。

不运行新漂移或搜索；不改G1、原算法、历史H2/H4或总体实验分支。G3/G7/G9及其他真实数据图仍按目录继续。
