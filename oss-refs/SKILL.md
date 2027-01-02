---
name: oss-refs
description: 查找可借鉴的开源项目并做复用分析：搜索、核实许可证、浅克隆到项目 .oss-refs/、对照需求标出可复用/要改/不要抄。新项目或较大功能、用户要先找开源参考、或 /build「开源参考」步骤时使用。只读分析，不跑仓库脚本。
---

# 开源参考（搜索 + 复用分析）

合并原 `oss-scout` 与 `oss-reuse-analyst`。一份 skill 完成：找得到 → 核得实 → 下得全 → 说清能抄什么。任意 Bot 可执行。

## 调用方需提供

- 需求摘要：目标、核心功能、技术栈
- 产品定位：市场产品 / 个人小工具（影响许可证可否拷代码）
- 克隆目录：默认 `/workspace/projects/<项目>/.oss-refs/`（项目在别处时用 `<项目根>/.oss-refs/`）

缺了哪项按最合理理解做，并在结果里写明假设。用户在对话里直接给了仓库链接的，跳过搜索，直接核实许可证再分析。

## 0. 准备

1. 确认克隆目录存在；建议加入 `.gitignore`（不要擅自改项目文件，提示调用方加）。
2. 优先用 `gh`（已登录时）；否则用 GitHub REST：`https://api.github.com/search/repositories?q=...`。
3. 网络偶发 EOF/超时：同一条命令重试 1–2 次再下结论。

## 1. 搜索

- 关键词：中英文各 3–6 组（同义词、领域术语、`open source alternative to <知名产品>`）；中文词搭配语言/框架/`topic:`，避免泛化 SEO 仓库。
- 热门度补充：WebSearch `awesome-<领域>`、「best open source <领域> <当年>」、HN / Reddit / 技术博客常被推荐的项目，再用 `gh api repos/<owner>/<repo>` 核对。
- 示例：
  ```bash
  gh search repos "<关键词>" --license mit,apache-2.0,bsd-3-clause --stars ">1000" --sort stars -L 30 \
    --json fullName,url,description,stargazersCount,forksCount,pushedAt,license,language,isArchived,size
  ```

### 排序与放宽（够 3 个合格候选就停）

1. **热门档**：stars ≥ 1000，或 awesome / 社区反复推荐；近 12 个月有提交；未 archived  
2. **放宽档**：stars ≥ 100，近 24 个月有提交  
3. **其他来源**：契合度高的小仓；Gitee / GitLab；npm / PyPI 带源码仓的包；大项目里可单独拿出来的模块  
4. 仍没有：如实报告「没找到合适的」，写清搜过的关键词和来源，不要硬凑  

同一档内：功能契合度 > 技术栈匹配 > stars > 活跃度。

## 2. 许可证核实

- 用 `gh api repos/<owner>/<repo>/license` 看 LICENSE 原文，不只信搜索字段。
- 扫 README 附加限制；子目录、素材（图/字体/3D/图标）是否另有许可证。

| 分级 | 例 | 市场产品 | 个人小工具 |
|---|---|---|---|
| 宽松 | MIT、Apache-2.0、BSD、ISC、0BSD、Zlib、Unlicense、CC0 | 可克隆、可拷代码（履行署名等义务） | 同左 |
| 弱 copyleft | MPL-2.0、LGPL、EPL-2.0 | 可克隆；改动文件需注意传染范围 | 可克隆 |
| 强 copyleft | GPL、AGPL | **仅借鉴思路**，不进克隆名单（除非产品本身会以同证开源） | 可克隆 |
| 非开源 / 受限 | 无 LICENSE、BSL、SSPL、Elastic、Commons Clause、CC BY-NC | **仅借鉴思路**，不克隆 | 谨慎；默认不克隆 |

## 3. 下载（只下载、只读）

- 入选前 3 个（调用方另有要求时最多 5 个）：
  ```bash
  git clone --depth 1 <url> <克隆目录>/<owner>__<repo>
  ```
- `size`（KB）> 300000：改用 `git clone --depth 1 --filter=blob:limit=5m`，并注明大文件未下。
- 克隆后记录 `git -C <目录> rev-parse HEAD`。
- **禁止**：运行仓库脚本、`npm install` / `pip install`、`setup.sh`、`Makefile`、启动服务。Bash 仅用于 `ls` / `find` / `wc` / `git log` / 读文件。
- 路径约定：云电脑上统一 `/workspace/projects/<项目>/.oss-refs/<owner>__<repo>`。

## 4. 复用分析（每个已克隆仓库）

大仓先看结构（目录树、入口、依赖清单、README），再只深读与需求相关的部分。结论必须有路径依据。

对每个仓库输出：

- **一句话结论**：适合作底座 / 适合摘模块 / 只值得借鉴思路 / 不推荐 + 理由  
- **可借鉴（直接复用）**：路径 → 用途 → 为何可原样用  
- **要改**：路径 → 改什么、为何、大致改法  
- **不要抄 / 删掉**：路径 → 原因（无关、质量差、许可证不同、过度复杂、可疑安装钩子）  
- **缺口**：需求有、仓库没有、需自写的部分  
- **工作量**：小 / 中 / 大，相对从零省多少  
- **许可证义务**：保留 LICENSE / NOTICE / 文件头、标注修改等  
- **风险**：过时依赖、遥测、硬编码密钥、维护停滞  

再给 **综合建议**：选哪个（或组合）、用法 ①作底座改 ②摘模块 ③只借鉴思路 ④都不用；若作底座，列改造顺序（先删 → 再改 → 再补）。

## 5. 给用户的汇总表

用中文返回：

1. **搜索过程**：关键词、来源、停在哪一档  
2. **候选对比表**：仓库链接 | ⭐ | 最近提交 | 许可证（分级） | 技术栈 | 契合度 | 可借鉴 / 要改 / 不要抄（各一句） | 本地路径 | commit  
3. **只借鉴思路的项目**（许可证不允许拷代码）  
4. **推荐方案 + 理由**  
5. **风险提示**

请用户确认选哪个、怎么用之后，再写进实施计划；执行阶段先按「用了别人的代码」导入并单独提交，再改。

## 红线

- 不跑仓库内任何脚本或安装依赖。  
- 不把 `.oss-refs/` 提交进版本库（提醒调用方 gitignore）。  
- 不编造 star 数、许可证或文件路径；路径要对得上磁盘。  
- 市场产品遇到强 copyleft / 受限证：只标「借鉴思路」，不拷代码。
