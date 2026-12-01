# 第三章已复核方法图归档

本轮已核验三张用户确认的方法图原件，共10份文件（3份单页可编辑PPTX、3份单页PDF、3份600dpi PNG及1份用户重新上传的WebP）。PPTX分别含156、176、185个原生对象，无整图位图嵌入。图件均为机制示意，不是实验数据。采用v1.2绘图规范，不重绘已经通过用户复核的版本。

**状态：用户复核通过，原件二进制待补传。** 当前连接支持提交文本和Base64 Git对象，但不能直接读取本地PPTX/PDF/PNG原始字节到提交接口；本次只提交索引和精确的SHA-256/Git blob指纹，不创建虚假占位二进制。原件已经在会话中制作成保留仓库路径的归档包及Git binary patch，补传后须核对实际对象SHA与[manifest.json](manifest.json)。

| 确认图号 | 内容 | 归档目录（原件待补传） | 对应正文旧图号 |
|---|---|---|---|
| 图3-2 | TAPS-SAR自适应概率航迹规划方法总体框架 | `F32_TAPS-SAR_overview/` | 图3-2（3.2） |
| 图3-3 | TPS-SAR概率航迹规划方法总体框架 | `F33_TPS-SAR/` | 图3-3（3.2.2） |
| 图3-4 | TAPS-SAR发现收益时序感知与自适应航迹优化框架 | `F34_TAPS-SAR_adaptive/` | 图3-6（3.2.3） |

## 归档与编号说明

最新图3-4是第二项创新的TAPS-SAR机制框架，原第二版正文3.2.3对应旧图3-6。图3-4此前错位的运动/观测时钟图不作为本轮已确认图归档。以稳定的机制目录名保存原件，等所有图件确定后统一更新正文编号和引用，不在本次提前重排实验图或方法正文。

每组目录保留 `figure.pptx`、`figure.pdf`、`figure_600dpi.png`；F34另外保存用户本次上传的 `uploaded_preview.webp`。原始文件名、尺寸、哈希均见manifest。用户上传的(1).pptx及(1).pdf与此前交付的同名不带(1)文件逐字节一致；不修改任何文件内容，只规范归档名称。

## 补传方式

将会话交付的 `chapter3_reviewed_figures.binary.patch` 下载到本地，切换至paper_writing并拉取最新提交，然后：

```bash
git apply --check chapter3_reviewed_figures.binary.patch
git apply --index chapter3_reviewed_figures.binary.patch
git commit -m "fig: archive reviewed chapter 3 method figures"
git push origin paper_writing
```

补丁在空Git仓库已实际应用并逐文件核对SHA-256。也可解压同轮归档ZIP中的paper_materials目录到仓库根目录后正常提交；两种方式任选其一。正式插图引用待二进制补传并核对后接入；不将本索引提交冒充原件提交。
