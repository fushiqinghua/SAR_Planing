# G4b 题注草稿

真实历史环境重建仿真中同一搜索航迹的未发现概率质量演化。
（a）搜索开始（CST，k=0）；（b）第5次观测后（46.30 s）；
（c）第19次观测后（175.94 s）；（d）第49次观测后（453.74 s，任务截止）。
四幅图均使用与G1相同的Lake Ontario 3101粒子档案和八邻接代表航迹，展示当前时刻每格未发现概率质量和截至该时刻的规划前缀。橙色虚线方形仅表示该时刻的航向方形探测代理；并非累计扫掠区域。特殊状态未发现质量保留于总质量S中，未在网格中强行归一化。（e）为全部公共观测时刻的未发现概率质量曲线，连线仅用于辅助阅读。该结果为历史环境驱动的仿真，不是实飞或实际发现事件。

English: Evolution of unconditional undetected probability mass along one planned trajectory in a reconstructed historical environment. Panels (a–d) show the initial state and the post-observation states at ticks 5, 19 and 49 on the same Lake Ontario seed-3101 route. The outlined square represents the geometric observation proxy at the displayed event, not cumulative coverage. Panel (e) shows the common-clock undetected mass. Special-state mass is retained; no renormalization is applied. The connected points are not an exact continuous-time MTTD integral.

核验附注：第19次观测发生于对角航段内部，末次观测位置为H截断实际末点。每个面板均只绘制对应时刻之前的规划前缀；0时刻无观测、无当前覆盖方形。各面板统一线性色标，色值为每格无条件未发现概率质量百分比。详细数值见 timeline.csv、qa.json。
