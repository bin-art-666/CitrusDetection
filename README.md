# 基于 YOLO26 的树上与地面柑橘检测

本课程实验使用 CitDet 果园照片训练 YOLO26。模型为每个可见果实输出边界框、置信度和位置类别（树上或地面），并按图统计两类果实的数量。

## 实验结果

截至 2026-12-03，项目保存了三组尺寸基线和两组单项改进实验的权重及独立测试结果。下表来自 119 张官方测试原图，指标取树上和地面两类的宏平均。各模型的计数阈值在验证集上选定。

| 模型与方法 | 推理方式 | 计数阈值 | F1 | mAP50 | mAP50–95 |
| --- | --- | ---: | ---: | ---: | ---: |
| YOLO26n 基线 | 整图 | 0.30 | 0.8133 | 0.8435 | 0.4533 |
| YOLO26s 基线 | 整图 | 0.44 | 0.8276 | 0.8655 | 0.4819 |
| **YOLO26m 基线** | **整图** | **0.35** | **0.8337** | **0.8741** | **0.4910** |
| YOLO26m + 3×3 切片 | 滑窗 | 0.38 | 0.8148 | 0.8637 | 0.4782 |
| YOLO26m + AFSS 动态采样 | 整图 | 0.43 | 0.8202 | 0.8555 | 0.4624 |

YOLO26m 全图基线的测试 mAP50–95 最高。切片组训练了 30 轮，m 基线训练了 50 轮；AFSS 组与 m 基线的训练参数 `nbs` 也有差异。这些差异限制了对单一改动效果的归因。分项数据见[尺寸对比表](runs/report/table3_size_comparison.csv)和[改进实验对比表](runs/report/table4_full.csv)。代码还提供切片与 AFSS 的组合配置，目前汇总表仅收录上述五组。

## 查看已有成果

- 课程提交材料见[实验报告（Word）](实验报告_基于YOLO的柑橘目标检测_提交版.docx)，实验设计与结果分析见[项目总结报告](项目总结报告.md)。
- 查看 YOLO26m 在真实照片上的效果，可打开[检测对照图](runs/eval/test/yolo26m_baseline_test/comparison_00.jpg)。同目录保存了[逐类指标](runs/eval/test/yolo26m_baseline_test/metrics.csv)和[混淆矩阵](runs/eval/test/yolo26m_baseline_test/confusion_matrix.png)。
- 检测自己的照片、读取计数文件或查阅训练和评估命令，见[使用说明书](docs/使用说明书.md)。正式评估使用的输入尺寸为 1280。

## 数据与评估

| 集合 | 原图数 | 原图框数 | 切片数 | 切片框数 |
| --- | ---: | ---: | ---: | ---: |
| 实际训练 | 367 | 25,279 | 3,303 | 27,519 |
| 验证 | 93 | 7,292 | 837 | 7,973 |
| 官方测试 | 119 | 10,082 | 1,071 | 10,991 |
| 合计 | 579 | 42,653 | 5,211 | 46,483 |

报告表 1 的官方 Train 为训练+验证：460 张、32,571 框；详见 `datasets/citdet/official_statistics.csv`。切片框增加是跨边界框保留片段所致，不代表新增独立果实。小于 1e-5 像素的边界浮点碎片视为数值零而忽略。统计结果来自当前下载版本，可能不同于论文摘要或其他版本表格。

官方训练/测试本身共享 **61 个树 ID**，已保存在 manifest 中，并保留原划分；因此不能宣称测试集完全由未见过的树构成。新增训练/验证之间没有树 ID、原图或相同图片字节泄漏。

评估先在验证集校准阈值，再用同一模型和推理设置评估测试原图。P、R、F1 按选定的置信度阈值和 IoU 0.5 计算。AP 使用置信度至少为 0.001 的候选框，按类别一对一匹配并做 101 点插值。切片模型在滑窗内推理，将框映射回原图后按类别去重，再与原图标注匹配。

## 项目入口

| 路径 | 用途 |
| --- | --- |
| [main.py](main.py) | 数据准备、训练、评估和预测的统一命令行入口 |
| [citrus/](citrus/) | 数据转换、切片、训练器、推理和评估实现 |
| [config/](config/) | 数据配置、训练参数和实验注册表 |
| [runs/train/](runs/train/) | 每组的实际训练参数、逐轮记录和权重 |
| [runs/eval/](runs/eval/) | 验证阈值、测试指标与图片 |
| [AFSS 适配说明](docs/AFSS.md) | 动态选样规则、训练器约束与恢复机制 |

项目迁移后，生成的 `datasets/citdet/dataset.yaml` 和 `datasets/citdet_tiled/dataset.yaml` 可能保留原机器的绝对路径。使用这些文件加载数据时，请先核对 `path`。历史训练环境的依赖版本见 [requirements-lock.txt](requirements-lock.txt)。

## 参考资料

- James et al. CitDet: A Benchmark Dataset for Citrus Fruit Detection. IEEE RA-L, 2024, 9(12):10788–10795. [项目](https://robotic-vision-lab.github.io/citdet/) · [官方代码和数据入口](https://github.com/robotic-vision-lab/CitDet-A-Benchmark-Dataset-For-Citrus-Fruit-Detection)
- Xie et al. Does YOLO Really Need to See Every Training Image in Every Epoch? CVPR 2026. 使用用户提供 PDF 的方法部分，具体实现差异见 AFSS 说明。
- [Ultralytics YOLO26 文档](https://docs.ultralytics.com/models/yolo26/) · [自定义训练器](https://docs.ultralytics.com/usage/engine/) · [训练](https://docs.ultralytics.com/modes/train/) · [验证](https://docs.ultralytics.com/modes/val/)

课程任务与原始实验设计见[实验实施方案](docs/实验实施方案.md)。
