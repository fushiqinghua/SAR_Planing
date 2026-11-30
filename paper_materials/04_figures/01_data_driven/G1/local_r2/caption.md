# G1 题注及数据说明

中文：真实历史环境下的目标漂移预测与无人机概率搜索任务总览。
(a) 基于2025年8月12日Lake Ontario历史HRRR风场及LOOFS水流、Leeway PIW-2模型生成的500粒子漂移预测；细线为按固定ID规则选择的10条示例粒子轨迹。
(b) CST时刻初始格网概率质量及物理八邻接代表规划航迹（C0 / completion_J，H2 H30，seed 3101）。
物理搜索航时453.74 s，观测49次，规划算法预算30 s（共同S30初始化另计）。
末点为物理时域截止的实际末位置，虚线为未执行的计划末段。
该图为真实历史环境重建仿真，不是实际飞行或目标GPS记录；覆盖与探测概率为未标定代理。

English: Target-drift prediction and UAV probabilistic search in a reconstructed historical environment.
(a) Leeway particle ensemble for the Lake Ontario PIW-2 case (12 August 2025, seed 3101).
(b) Initial cell probability mass at CST and the representative eight-connected planned trajectory over the fixed horizon.
The dashed tail, if present, is unflown. This is simulation, not a field-flight record.

核验附注（写作参考，不必全部放在正式图注中）：
- J=14.307066617，Pd=94.910327%，同一代表路线。
- CST可搜索质量=1.000000000；特殊状态质量={"land": 0.0, "outside": 0.0, "inactive": 0.0, "unknown": 0.0}。
- 三个原生帧缺少有限坐标的粒子数（不造点）=0, 0, 0。
- 面板(b)是CST初始质量与整条规划路线的叠加，不是搜索后的概率场。
- 原H2协议下核验有效，非H4严格外层30秒协议；不据此推断严格实时外层保证。
- 未绘制海岸线、未核验风流箭头、真实人员轨迹或实际目标发现点。
