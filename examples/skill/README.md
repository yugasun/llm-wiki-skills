# How llm-wiki works

[中文](#中文)

[**Explore the live demo**](https://yugasun.github.io/llm-wiki-skills/) · [中文在线体验](https://yugasun.github.io/llm-wiki-skills/zh/)

[![How llm-wiki works](llm-wiki-light.png)](https://yugasun.github.io/llm-wiki-skills/)

This example uses the repository itself as a small wiki. Follow **Notes & chats → Save sources → Link pages → Visualize** to trace the highlighted path. All eight nodes and seven connections point to sections in the public [Skill](../../skills/llm-wiki/SKILL.md) or its [reference guides](../../skills/llm-wiki/references). The diagram describes the Skill's behavior, not a trace of a particular agent run.

### Rebuild locally (optional)

Use Python 3.9+, Node.js 18+, Chrome and a trusted [Archify installation](https://github.com/tt-a1i/archify/tree/694919b8b402137380e97b4f65f0f9ae244cf622/archify). Set `ARCHIFY_HOME` to the directory containing `bin/archify.mjs`. Run from the repository root.

```bash
python3 skills/llm-wiki/scripts/visualize.py --wiki . llm-wiki
```

Open `visuals/llm-wiki/preview/guide.html`. Select **Ask** to see when the agent writes an answer to disk. Open **Evidence** for the source passages and line numbers. Select **Maintain** to compare weekly and monthly reviews.

The [English view spec](../../visuals/llm-wiki/topic.json) stores relative paths and heading selectors. Run the same command with `--check` after changing a referenced section. The CLI reports which claims need review and preserves the current preview.

## 中文

[**直接打开中文交互图**](https://yugasun.github.io/llm-wiki-skills/zh/) · [English](https://yugasun.github.io/llm-wiki-skills/)

[![llm-wiki 功能导览](llm-wiki-zh-light.png)](https://yugasun.github.io/llm-wiki-skills/zh/)

这张图把公开仓库本身当作知识库。沿着「笔记与对话 → 保留原始资料 → 编译知识页 → 可视化」阅读高亮路径。八个节点和七条连线都能回查[技能定义](../../skills/llm-wiki/SKILL.md)或[参考规范](../../skills/llm-wiki/references)中的章节。箭头表示文档描述的资料流向，不代表某次任务的运行记录。

### 在本地重新生成（可选）

准备 Python 3.9+、Node.js 18+、Chrome 和 [Archify](https://github.com/tt-a1i/archify/tree/694919b8b402137380e97b4f65f0f9ae244cf622/archify)。将 `ARCHIFY_HOME` 设为包含 `bin/archify.mjs` 的可信目录，在仓库根目录运行。

```bash
python3 skills/llm-wiki/scripts/visualize.py --wiki . llm-wiki-zh
```

打开 `visuals/llm-wiki-zh/preview/guide.html`，试着回答三个问题。

- **加入 Wiki 后，原文在哪里？** 点击「保留原始资料」，查看来源存放和重名处理规则。
- **查询会改动知识库吗？** 点击「查询」，核对只读回答与明确要求归档的区别。
- **如何发现知识缺口？** 点击「检查与回顾」，对照断链检查、周回顾和月回顾的职责。

[中文配置](../../visuals/llm-wiki-zh/topic.json)用相对路径和标题定位原文。点击「来源与关系」可查看原文摘录和行号。修改引用章节后，在生成命令后追加 `--check`，查看需要复核的节点和连线。检查不会覆盖已有预览。

## 更新 GitHub Pages

维护者在公开仓库根目录执行以下命令。构建脚本从当前 HEAD 读取已提交的两份配置、编译脚本和公开规范，不会打包当前工作区、其他 Wiki 或已生成的预览。

```bash
BUILD=$(mktemp -d)
python3 scripts/build-demo-site.py --archify "$ARCHIFY_HOME" "$BUILD/site"
python3 -m http.server 8000 --directory "$BUILD/site" --bind 127.0.0.1
```

检查英文首页、`/zh/`、节点详情和来源链接。通过后将 site 目录的内容（包括 `.nojekyll`）发布到独立的 `gh-pages` 分支根目录。保留该分支原有历史。来源链接指向构建时的 Git 提交。更新 main 后需要重新构建和发布才能改变线上示例。
