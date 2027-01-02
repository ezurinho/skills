---
name: public-skill-finder
description: 当用户在询问类似"我该怎么做到 X"、"帮我找一个能做 X 的技能"、"有没有能……的技能"或者表达想要扩展能力的意愿时，帮助用户从外部/开源注册中心发现并安装可公开获取的智能体技能。
---

# 公共技能发现器

为用户描述的任务查找匹配的可公开安装的智能体技能。

## 何时使用此技能

当用户出现以下情况时使用此技能：

- 询问类似"我该怎么做 X"的问题，而 X 可能是一个已有现成技能的常见任务
- 说"帮我找一个用于 X 的技能"或"有没有能做 X 的技能"
- 询问"你能做 X 吗"，而 X 是一种专项能力
- 表达想要扩展智能体能力的意愿
- 想要搜索工具、模板或工作流
- 提到希望有某个特定领域的帮助（设计、测试、部署等）

## 如何帮助用户查找技能

### 步骤 1：提取搜索关键词（关键）

公共技能注册中心的搜索支持传统关键词搜索，不理解自然语言或语义查询。在执行查找命令之前，将用户的意图转化为简洁的、以空格分隔的关键词。

关键词提取规则：

1. 移除无实际意义的虚词（how、do、I、can、you、help、me、want、need 等）
2. 保留领域专用术语（react、go、kafka、docker、kubernetes 等）
3. 保留描述任务的动作动词（deploy、test、monitor、review、lint 等）
4. 使用小写
5. 目标以 2-4 个关键词为最佳

### 步骤 2：搜索技能

使用提取的关键词运行查找命令：

```bash
python scripts/find_public_skills.py "resume generator" --extra-query "cv resume" --limit 6
```

等效的手动 CLI 方式：

```bash
npx -y skills@latest find resume generator --source external -y
```

如果结果不理想，尝试替代查询：

- 使用近义词：`resume`、`cv`、`career`、`job application`。
- 组合领域 + 动作：`react testing`、`seo audit`、`pdf extraction`。
- 尝试更窄或更宽泛的术语。

### 步骤 3：解读结果

CLI 输出将公开注册中心的结果分组显示在诸如 `EXTERNAL SKILLS` 的标题下。辅助脚本解析该输出，忽略出现的非公开部分（如有），对包标识符去重，并将匹配项渲染为 `[Public]` 候选。

### 步骤 4：在推荐前验证质量

不要仅凭搜索结果就推荐某个技能。务必验证：

- 安装量/星标数：优先选择采纳率更高的技能。对非常低的安装量保持谨慎。
- 来源声誉：对于公开技能，官方或知名来源如 `vercel-labs`、`anthropic` 和 `microsoft` 更值得信赖。
- 相关性：确保该技能确实匹配用户的需求，而不仅是关键词重叠。

在判断质量或相关性时，阅读 `references/search-and-evaluation.md`。如需检查包信息，在可用时打开 `skills.sh` 或公开 GitHub 链接。

### 步骤 5：向用户呈现选项

找到相关技能后，清晰呈现并标注来源：

```markdown
**[Public]** `owner/repo@skill-name`
来源：https://skills.sh/owner/repo/skill-name
最适合：[具体用例]
注意事项：[无 / 需要 API 密钥 / 低采用率 / 验证文档]
安装：`npx -y skills@latest add "owner/repo@skill-name" -g -y`
```

### 步骤 6：提供安装服务

如果用户希望继续，为他们安装技能：

```bash
npx -y skills@latest add "owner/repo@skill-name" -g -y
```

## 手动回退方案

如果辅助脚本无法运行，直接调用 skills CLI：

```bash
npx -y skills@latest find resume generator --source external -y
```

当没有找到相关技能时，说明尝试了哪些搜索，建议替代关键词，并主动提出直接帮忙或创建新技能。

## 发布参考

当用户询问如何发布、打包或从 GitHub 仓库安装此技能时，阅读 `references/github-publishing.md`。
