# H4 归档范围

本分支保存 H4 代码、正式实验与机制消融、测试日志、报告图表、全部 195 次原始运行记录和 12 份 H4 粒子档案。195 次包括 H4 的 12 项 S30、108 项 E30，以及独立消融的 75 项。

[最终核验](FINAL_SUMMARY.md) · [本地复跑](README.md) · [正式运行记录](local_r1/runs/) · [消融运行记录](../second_innovation_h4_ablation_20261129/local_r1/runs/)

## Forcing 核验

[清单](local_r1/forcing_inventory.json) 衔接资格审计、日期锁和各日期的原始来源清单。发布前逐文件复核了 204 份官方数据及收据的字节数和 SHA-256，归档包含其中 132 份原始下载收据、索引和产品元数据。[收据归档](local_r1/forcing_receipts/)

GRIB2、NetCDF 和 DAP2 原始数据文件保存在实验机的 data/raw/h4，清单保留其原始路径与哈希。消融使用已冻结的 H3 粒子与 S30 路线。其本地原输入位置与指纹见[消融协议](../second_innovation_h4_ablation_20261129/local_r1/protocol.json)。

## 复核和复跑

报告、配对 CSV 和原始 JSON 可直接查看。完整的原始输入复跑使用登记的 Windows Conda 环境、相同源码字节和数据指纹。日志及协议中的绝对路径记录了原实验机位置。

[辅助脚本](repro_support/) 保存运行命令记录器、H3 已见路线的验证工具和发布前使用的最终归档复核脚本。发布时新增的 Markdown 与来源清单引用既有证据。实验原始日志、已冻结源码与结果保持原始字节。
