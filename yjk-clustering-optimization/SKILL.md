---
name: yjk-clustering-optimization
description: 从已保存的 YJK 工程及同源内力自动分组，生成梁、墙、柱离散截面库，并向原生 OL 交接变量。也用于独立聚类、建库和离线审阅。
---

# YJK 构件聚类分组

先读工作区流程和[经验索引](experience/INDEX.md)。核定唯一真源、保存状态、文件摘要和独立目录，复用同源缓存。按[聚类流程](references/clustering.md)准备原生内力、几何及截面边界。聚类指标按[任务绑定 JSON](references/yjk-results.md)读取。

1. 复用已核验的分组和截面库，或采用同源几何及内力自动选组、建库。检查塔、自然层和标准层的构件映射。共享模板需要不同尺寸时先处理模板冲突。
2. 输出分组目录及来源回执，包含 `group_run.json`、`result_binding.json`、`geometry.json`、`cluster.json` 和 `section_library.json`。索引 0 逐构件保留原截面。只有组别或建库需求时，交付分组及网页。
3. 用户要求继续优化时，把同源分组目录和本轮目标、约束交给[共享 OL](../yjk-online-learning/SKILL.md)，用 `--groups` 准备或 `bind-groups` 接续。按[经验规则](experience/RULES.md)保存已核验的增量。
