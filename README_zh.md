# llm-wiki-skills

[English](README.md) | 中文版

> 构建持久积累的个人知识库，以纯 Markdown 存储 — 支持 Claude Code、Copilot、Codex 及所有兼容 SKILL.md 的 Agent。

[![MIT License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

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

**与 RAG 的区别**：RAG 每次查询从零发现知识。LLM Wiki 随时间积累知识，知识网络持续生长。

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
└── scripts/                   # 维护脚本
    ├── sync-skill-layout.sh  # 同步 skill 到各平台目录
    └── verify-skill-layout.sh # 验证目录结构完整性
```

## 功能说明

安装后，该 skill 支持以下工作流：

| 功能 | 使用示例 | 执行内容 |
|------|----------|----------|
| **初始化 (Initialize)** | `initialize a wiki at ~/mywiki` | 创建 `SCHEMA.md`、`index.md`、`log.md` + 目录结构 |
| **摄取 (Ingest)** | `ingest https://example.com/article` | 抓取内容 → 保存至 `raw/` → 合成链接页面 |
| **查询 (Query)** | `what does my wiki say about transformers?` | 搜索积累的页面，整合答案并标注来源 |
| **检查 (Lint)** | `lint my wiki` | 检查断链、孤页、缺失 frontmatter |
| **定向 (Orient)** | `orient my wiki` | 在任何 Wiki 操作前读取 schema、index 和最近日志 |

设计为可在 Obsidian、VS Code 和纯文本工具中使用，无专有格式锁定。

## 使用方式

与 Agent 对话，直接描述需求：

```text
initialize a personal knowledge base in ~/wiki
ingest these URLs into my wiki: https://example.com/article, https://example.com/paper
what does my wiki say about transformer architectures?
lint my wiki for broken links
what's in my wiki about [topic]?
```

Wiki 根目录解析顺序：`WIKI_PATH` 环境变量 > `~/.llm-wiki` > 包含必要文件的当前目录 > `~/wiki`

## 前置要求

- **Node.js 18+** — 仅用于 `npx` 安装方式
- 任意兼容 SKILL.md 的 Agent：Claude Code、GitHub Copilot、Codex 等

## 参考链接

- [Karpathy's LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) — 灵感来源
- [LLM Wiki 架构详解](https://yugasun.com/post/llm-wiki-architecture) — 详细设计

## 许可证

MIT — 详见 [LICENSE](LICENSE)
