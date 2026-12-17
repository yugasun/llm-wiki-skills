# From field notes to a birding wiki

[中文](#中文)

The [fictional observation note](concepts/guide.md) describes a birdwatcher and an editor. Follow the two inputs into one verified page, then compare how a cited answer and a field guide reuse it. Each of the six nodes and five transfers has a source.

From the repository root, set `ARCHIFY_HOME` to a trusted [Archify installation](https://github.com/tt-a1i/archify/tree/694919b8b402137380e97b4f65f0f9ae244cf622/archify) containing `bin/archify.mjs`. Rendering requires Python 3.9+, Node.js 18+ and Chrome.

```bash
python3 skills/llm-wiki/scripts/visualize.py --wiki examples/notes birding
```

Open `examples/notes/visuals/birding/preview/guide.html` in a browser. Select **Wiki page** to read the supporting excerpt, then **Evidence** to inspect the transfers. The [view spec](visuals/birding/topic.json) is the input. The README screenshots show the actual render in both themes.

Try editing the **Reuse** paragraph, then run the same command with `--check`. Review the affected claims and the old preview before accepting changes. The [update guide](../../skills/llm-wiki/references/visualize.md) explains the review fingerprint.

## 中文

[虚构的观鸟笔记](concepts/guide.md#观察记录)记录了从两份资料到一篇知识页的过程。编辑核对现场记录和物种手册后，同一条知识可用于回答问题，也可以编入辨识指南。六个节点和五条连线都有依据。

从仓库根目录运行。需要 Python 3.9+、Node.js 18+ 和 Chrome。将 `ARCHIFY_HOME` 设为包含 `bin/archify.mjs` 的可信 Archify 安装目录。

```bash
python3 skills/llm-wiki/scripts/visualize.py --wiki examples/notes birding-zh
```

打开 `examples/notes/visuals/birding-zh/preview/guide.html`，点击「知识页」查看摘录，再选「来源与关系」逐条核对依据。可修改[中文配置](visuals/birding-zh/topic.json)重新编译。README 截图取自实际生成的页面。

试着修改「复用知识」段落，在同一命令后加 `--check`。脚本会列出受影响的节点和连线，保留原有预览。复核后再按[更新流程](../../skills/llm-wiki/references/visualize.md)确认。
