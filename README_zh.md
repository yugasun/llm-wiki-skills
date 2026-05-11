# llm-wiki-skills

[English](README.md) | 中文版

`llm-wiki-skills` 是一个跨平台的 skill 仓库，用于将 `llm-wiki` skill 安装到 Claude Code、GitHub Copilot、Codex 等支持 `SKILL.md` 格式的 AI Agent 中。

## 功能特性

- **多平台支持**：支持 Claude Code、GitHub Copilot、Codex 及其他兼容 SKILL.md 的 Agent
- **单一源头维护**：Skill 逻辑在一处维护，自动同步到各平台清单
- **个人知识库**：构建持久积累的 Wiki，以纯 Markdown 文件存储，支持跨链接、来源追踪和不确定性标记

## 架构：三层分离

LLM Wiki 不是软件，而是一种工作范式，采用三层分离设计：

```
┌─────────────────────────────────────────────────────────────┐
│  第三层：行为规范层 (SCHEMA.md)                              │
│  告诉 LLM 如何维护 wiki                                     │
├─────────────────────────────────────────────────────────────┤
│  第二层：持久化知识层                                        │
│  (entities/ concepts/ synthesis/ comparisons/ queries/)       │
│  LLM 拥有并维护 — 主要工作区                                │
├─────────────────────────────────────────────────────────────┤
│  第一层：原始数据层 (raw/)                                  │
│  不可变的真实来源 — LLM 只读，永久保留可重新摄取            │
└─────────────────────────────────────────────────────────────┘
```

**与 RAG 的区别**：RAG 每次查询从零发现知识。LLM Wiki = 知识随时间积累，知识网络持续生长。

**Wiki 路径解析**：`WIKI_PATH` 环境变量 > `~/.llm-wiki` > 包含 `SCHEMA.md`+`index.md`+`log.md` 的当前目录 > `~/wiki`

## 快速安装

### 通过对话安装（推荐）

```text
install skill https://github.com/yugasun/llm-wiki-skills
```

### Claude Code

```bash
/plugin marketplace add yugasun/llm-wiki-skills
/plugin install llm-wiki-skills@llm-wiki
```

### GitHub Copilot / 其他 Agent

```bash
npx skills install yugasun/llm-wiki-skills llm-wiki
```

## 仓库结构

```
llm-wiki-skills/
├── skills/llm-wiki/           # 规范 skill 源码
│   ├── SKILL.md               # 主 skill 定义
│   └── scripts/               # 辅助脚本
├── .claude-plugin/            # Claude Code 插件清单
├── .github/                   # GitHub Copilot 插件 + 镜像 skill
├── .agents/                   # Codex/open-agent 镜像 skill
└── scripts/                   # 维护脚本
    ├── sync-skill-layout.sh  # 同步 skill 到各平台目录
    └── verify-skill-layout.sh # 验证目录结构完整性
```

## 功能说明

安装后，该 skill 支持以下工作流：

| 功能 | 说明 |
|------|------|
| **初始化 (Initialize)** | 创建新的 Markdown Wiki，包含 `SCHEMA.md`、`index.md`、`log.md` 和目录结构 |
| **摄取 (Ingest)** | 捕获来源（URL、PDF、笔记、转录）到 `raw/`，并合成链接页面 |
| **查询 (Query)** | 搜索并整理 wiki 中积累的知识 |
| **检查 (Lint)** | 审计断链、孤页、缺失 frontmatter 和过时内容 |
| **定向 (Orient)** | 在任何 Wiki 操作前读取 schema、index 和最近日志 |

该 Wiki 设计为可在 Obsidian、VS Code 和纯文本工具中使用，无专有格式锁定。

## 使用方式

通过描述需求来调用 skill：

```text
/initialize a personal knowledge base in ~/wiki
/ingest these URLs into my wiki: https://example.com/article, https://example.com/paper
/query my wiki about transformer architectures
/lint my wiki for broken links
/check my wiki health
/what's in my wiki about [topic]
```

Skill 会自动解析 wiki 根目录（默认 `~/wiki`）。

## 前置要求

- Node.js 18+（用于 `npx` 安装方式）
- 对应的 Agent 平台（Claude Code、Copilot、Codex 等）

## 维护

将规范 skill 同步到所有平台目录：

```bash
./scripts/sync-skill-layout.sh
```

验证目录结构完整性：

```bash
./scripts/verify-skill-layout.sh
```

## 参考链接

- [Karpathy's LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)
- [LLM Wiki 架构详解](https://yugasun.com/post/llm-wiki-architecture)

## 许可证

MIT License - 详见 [LICENSE](LICENSE)。
