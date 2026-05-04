# AgentStore

> **Agent OS needs apps. AgentStore is a public shelf for those apps.**

中文读者：[跳到中文说明](#中文说明)

## What is AgentStore?

I think of agents as a new kind of operating system: **Agent OS**.

Traditional operating systems have software markets: calendars, browsers, clipboard tools, automation tools, design tools, finance tools, writing tools. But as the operating system gradually becomes a stack of language models, tool calls, memory, cron jobs, skills, plugins, MCP servers, and multi-agent workflows, a strange gap appears:

**The app store for Agent OS is still mostly empty.**

AgentStore is a public repository for the “apps” I build for my own agents:

- reusable agent skills
- generic plugins and adapters
- automation workflows
- reflection, memory, wiki, and scheduling layers
- tools for Hermes, OpenClaw, and other agent systems
- small modules that turn one-off operations into durable capabilities

These are not always apps in the old GUI sense. They are closer to organs inside an Agent OS: capabilities that help an agent remember, reflect, schedule, collaborate, and turn repeated needs into reusable software.

## Why AgentStore?

Because the next software market may not only sell interfaces. It may also distribute:

- judgment workflows
- working habits
- memory structures
- automation triggers
- human-agent collaboration protocols
- portable capabilities shaped by personal context

Software is no longer just a window. It is an installable pattern of behavior.

## Curation principle

AgentStore is not meant to be a mirror of third-party skill libraries.

The priority is **original, reusable Agent OS capabilities**: workflows, protocols, judgment patterns, and cognitive/operational systems that grew out of real agent usage. If a skill is just a wrapper around an existing public tool, package, API, or another person's skill, it usually does not belong here unless it has been transformed into a genuinely reusable agent capability with proper attribution.

In short: publish organs, not junk-drawer utilities.

## Current capabilities

- [`capabilities/redo-reflection`](capabilities/redo-reflection) — a lightweight Redo reflection layer that mines agent conversations and action logs for automation, skill, cron, workflow, wiki/archive, and rethink opportunities. v0 is proposal-only and does not execute side effects automatically.
- [`capabilities/llm-wiki-manager`](capabilities/llm-wiki-manager) — a persistent Markdown wiki manager that turns sources, conversations, and questions into an indexed, logged, interlinked knowledge base with `[[wikilinks]]`, citations, and contradiction tracking. Inspired by Karpathy's LLM-Wiki pattern.

## Contributing

PRs are welcome.

You can contribute:

- new skills, plugins, or workflows
- adapters for Hermes, OpenClaw, Claude Code, Codex, MCP, or other agent systems
- better sanitization, safety, tests, and documentation
- sample configs, as long as they do not contain real secrets or private data

A good PR should explain:

1. what repeated need this capability solves;
2. which agent systems it supports;
3. how to install and run it;
4. its safety boundaries;
5. tests or a minimal verification example.

## Sanitization policy

This is a public repository. Before publishing, remove:

- API keys, tokens, passwords, cookies, session dumps
- private conversations, raw transcripts, unauthorized data
- local absolute paths, personal usernames, internal group IDs
- private cron job IDs, config files, and logs

If a capability is not ready to be public, it should stay private until explicitly cleared for release.

## Repository layout

```text
AgentStore/
├── README.md
├── capabilities/
│   ├── README.md
│   ├── redo-reflection/
│   └── llm-wiki-manager/
└── docs/
    └── sanitization.md
```

## License

Unless a subdirectory says otherwise, content in this repository is released under the MIT License.

---

## 中文说明

> **Agent OS 需要自己的软件。AgentStore 就是这些软件的公共货架。**

### AgentStore 是什么？

我把 Agent 视为一种新的操作系统：**Agent OS**。

传统操作系统的软件市场里，有日历、浏览器、剪贴板、自动化工具、设计工具、财务工具、写作工具。可是当操作系统逐渐变成由大语言模型、工具调用、记忆、cron、skills、plugins、MCP 和多 Agent 流程组成的新系统时，一个很奇怪的空白出现了：

**Agent OS 的“应用商店”还没长出来。**

这里收录的是我为自己的 Agent 写的“软件”：

- 可复用的 Agent skills
- 通用插件 / adapters
- 自动化 workflows
- 反思层 / 记忆层 / 维基层 / 调度层能力
- 面向 Hermes、OpenClaw 以及其他 Agent 系统的工具
- 能把一次性操作沉淀成长期能力的小型模块

它们不一定是传统意义上的 App。它们更像是 Agent OS 里的“器官”：让 Agent 更会记忆、更会反思、更会调度、更会协作、更会把重复需求变成能力。

### 为什么叫 AgentStore？

因为我相信下一代软件市场不会只卖“界面”，还会卖：

- 判断流程
- 工作流习惯
- 记忆结构
- 自动化触发器
- 人机协作协议
- 面向个人语境的可移植能力

软件不再只是一个窗口，而是一种可安装的行为模式。

### 收录原则

AgentStore 不是第三方 skill 的镜像站。

这里优先收录的是**原创、可复用的 Agent OS 能力**：从真实 Agent 使用中长出来的 workflow、协议、判断模式、认知系统和操作系统层能力。如果一个 skill 只是对已有公开工具、包、API 或别人 skill 的普通封装，通常不该放进来；除非它已经被改造成真正通用的 Agent 能力，并且做好归因。

一句话：这里发布器官，不堆杂物。

### 当前收录

- [`capabilities/redo-reflection`](capabilities/redo-reflection) — 一个轻量 Redo 反思层：从 Agent 对话和行动记录里发现可自动化、可技能化、可定时化、可归档化的机会。v0 默认只提建议，不自动执行副作用。
- [`capabilities/llm-wiki-manager`](capabilities/llm-wiki-manager) — 一个持久化 Markdown 维基管理能力：把来源、对话和问题沉淀为带 `[[双链]]`、索引、日志、矛盾标记和来源引用的知识库。Inspired by Karpathy's LLM-Wiki pattern.

### 贡献方式

欢迎提交 PR。

如果你也在为自己的 Agent 写能力，可以提交：

- 新的 skill / plugin / workflow
- 对已有能力的 adapter，比如 Hermes / OpenClaw / Claude Code / Codex / MCP
- 更好的脱敏、安全、测试、文档
- 示例配置，但不要提交真实密钥或私人数据

PR 最好包含：

1. 这个能力解决什么重复需求；
2. 支持哪些 Agent 系统；
3. 安装和运行方式；
4. 安全边界；
5. 测试或最小可验证示例。

### 脱敏原则

这是公开仓库。提交前必须清理：

- API keys、tokens、passwords、cookies、session dumps
- 私人聊天记录、原始 transcript、未授权数据
- 本机绝对路径、私人用户名、内部群组 ID
- 不应公开的 cron job ID、配置文件和日志

如果某个能力暂时不适合公开，就应该先保留在私有空间；除非明确标注为可公开，否则不要把私人上下文一起上传。
