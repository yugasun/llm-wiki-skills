# llm-wiki-skills

[English](README.md) | 中文版

> 构建持久积累的个人知识库，以纯 Markdown 存储 — 支持 Claude Code、Copilot、Codex 及所有兼容 SKILL.md 的 Agent。

[![MIT License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

### 同一篇知识页，两种读法

> 可视化：一条观鸟记录如何变成带出处的回答和辨识指南？

<a href="examples/notes/README.md#中文">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="examples/notes/birding-zh-dark.png">
    <img src="examples/notes/birding-zh-light.png" alt="野外笔记和物种手册经编辑核实后写入知识页，再复用为有出处的回答和辨识指南。" width="100%">
  </picture>
</a>

[查看示例笔记](examples/notes/concepts/guide.md#观察记录) · [图表配置](examples/notes/visuals/birding-zh/topic.json) · [在本地打开交互版](examples/notes/README.md#中文)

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
│   ├── SKILL.md               # 主 skill 定义（v1.3+）
│   ├── references/            # 模板、摄取适配、运营闭环
│   └── scripts/               # init / lint / new-raw / rehash
├── .claude-plugin/            # Claude Code 插件清单
├── .github/                   # Copilot 插件 + 镜像 skill
└── scripts/                   # 维护脚本
    ├── sync-skill-layout.sh  # 同步 skill 到各平台目录
    └── verify-skill-layout.sh # 验证目录结构完整性
```

## 功能说明

安装后，该 skill 支持以下工作流：

| 功能 | 使用示例 | 执行内容 |
|------|----------|----------|
| **初始化** | `initialize a wiki at ~/mywiki` | 创建 `SCHEMA.md`、`index.md`、`log.md` + 目录结构 |
| **摄取** | `加入 wiki：https://example.com/article` | 抓取内容 → 保存至 `raw/` → 合成链接页面 |
| **查询** | `关于 transformers 我知道什么` | 搜索积累的页面，整合答案并标注来源 |
| **检查** | `lint wiki` | 运行 `lint-wiki.sh` + 启发式检查 |
| **可视化** | `可视化：温度数据流向哪里？` | [生成可追溯、可增量更新的交互视图](skills/llm-wiki/references/visualize.md)。按需使用 Archify、Python 3.9+、Node.js 18+ 和 Chrome。 |
| **周回顾** | `本周回顾` | 冲突、开放问题、高频未建页概念 |
| **定向** | `orient my wiki` | 在任何 Wiki 操作前读取 schema、index 和最近日志 |

分通道摄取见 `skills/llm-wiki/references/source-adapters.md`。

设计为可在 Obsidian、VS Code 和纯文本工具中使用，无专有格式锁定。

## 使用方式

与 Agent 对话，直接描述需求：

```text
initialize a personal knowledge base in ~/wiki
加入 wiki：https://example.com/article
关于 transformer architectures 我知道什么
lint wiki
本周回顾
```

确定性脚本：

```bash
bash skills/llm-wiki/scripts/init-wiki.sh ~/wiki "领域描述"
bash skills/llm-wiki/scripts/new-raw.sh ~/wiki inbox "随手记标题"
bash skills/llm-wiki/scripts/lint-wiki.sh ~/wiki
```

Wiki 根目录解析顺序：显式路径 > `WIKI_PATH` > `~/.llm-wiki` > 包含必要文件的当前目录 > `~/wiki`

## 一份资料，五种视图

从仓库根目录试用[虚构的校园气象站](examples/weather)。同一篇笔记可按阅读顺序导览（read），追踪读数流向（flow），了解设备归属（tree），复盘缺测演练（history），或解释为什么缺测不能填零（answer）。

Agent 根据问题和证据选择视图并编写主题配置。CLI 按关键词推荐起点，编译已有配置并检查来源变化。渲染前将 `ARCHIFY_HOME` 设为包含 `bin/archify.mjs` 的可信 Archify 核心目录。

```bash
V=skills/llm-wiki/scripts/visualize.py
python3 "$V" --suggest "温度数据流向哪里？"
python3 "$V" --wiki examples/weather flow
python3 "$V" --wiki examples/weather flow --check
```

打开 `examples/weather/visuals/flow/preview/guide.html` 查看成品，打开同目录的 `_sources.html` 核对来源。预览包含原文，默认仅本地使用。

## 前置要求

- **Node.js 18+** — 用于 `npx` 安装或可选的 Archify 渲染
- 任意兼容 SKILL.md 的 Agent：Claude Code、GitHub Copilot、Codex 等

## 参考链接

- [Karpathy's LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) — 灵感来源
- [LLM Wiki 架构详解](https://yugasun.com/post/llm-wiki-architecture) — 详细设计

## 许可证

MIT — 详见 [LICENSE](LICENSE)
