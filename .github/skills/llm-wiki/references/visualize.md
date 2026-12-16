# 将 Wiki 主题编译成交互式导读图

收到「可视化：<主题>」时执行。按 SKILL.md 解析 Wiki 根目录 WIKI，SKILL_DIR 指向包含 SKILL.md 的安装目录。两种布局的来源路径均从 WIKI 起算，主题布局可用 wiki/index.md。沿用用户语言。

## 找到材料并决定阅读顺序

1. 读 index.md、已有 visuals/*/topic.json，按标题、短名和主题含义匹配。已有主题沿用原目录与稳定 ID。新主题先读相关知识页，找出读者要回答的问题、步骤和证据。只用已有编译页，单篇可按章节拆解。没有证据时指出缺口，不虚构关系。
2. 新建或修订 `visuals/<英文短名>/topic.json`。这是唯一手写输入。至少两个节点，ID 用小写英文字母开头，只含小写字母、数字和短横线，保留 guide。每一步写一个具体问题、一段导读和两条简短提示。用同一个案例贯穿步骤时明确标为示例。箭头只表达建议阅读顺序。优先引用索引中的路径，若由 Agent 推荐，via 引用说明衔接理由的段落，在 note 中注明推荐依据。不要把候选关联写成事实。
3. 以 `visuals/garden/topic.json` 为例，最小结构如下，替换为实际页面和标题。sources 逐节点必填，从第二步开始 via 逐边必填。heading 匹配完整二级标题到下个同级标题，contains 匹配唯一一行。路径相对于知识库根目录。type、legend 可省略。

```json
{
  "title": "阳台种植指南",
  "steps": [
    {"id":"seed","label":"选种","question":"日照够吗？","note":"记录日照，再选品种。",
     "card":{"dot":"cyan","title":"01 选种","items":["观察日照","核对品种要求"]},
     "sources":[{"path":"concepts/garden.md","heading":"日照"}]},
    {"id":"water","label":"浇水","question":"什么时候补水？","note":"先检查土壤湿度。",
     "card":{"dot":"rose","title":"02 浇水","items":["检查土壤","记录浇水时间"]},
     "via":{"path":"index.md","contains":"阳台种植指南"},
     "sources":[{"path":"concepts/garden.md","heading":"浇水"}]}
  ]
}
```

## 检查、复核和交付

```bash
V="$SKILL_DIR/scripts/visualize.py"
python3 "$V" --wiki "$WIKI" all --check
python3 "$V" --wiki "$WIKI" garden --check
python3 "$V" --wiki "$WIKI" garden
```

脚本接受短名或完整标题。Python 3.9+。首次绘图需 Node.js 18+、Chrome 和 Archify 核心目录，请指定受信任的安装路径，设 `ARCHIFY_HOME` 或传 `--archify`。如需安装，可从 [已验证版本](https://github.com/tt-a1i/archify/tree/694919b8b402137380e97b4f65f0f9ae244cf622/archify) 取核心目录到 Wiki 以外的本地目录，确认有 bin/archify.mjs 及 package.json。无需全局安装。Archify finalize 可能联网检查版本。

- 检查返回 0 表示无变化，1 表示需生成或更新，2 表示证据变化，3 表示来源、配置或执行错误。批量检查返回最高状态，逐主题读输出。首次生成也需人工核对依据。
- 证据改变时，读受影响原文并对照原导读，必要时调整 topic.json，再重新检查。确认文字和关系仍成立后由 Agent 运行 `python3 "$V" --wiki "$WIKI" <短名> --reviewed <检查输出的指纹>`。不要自动复制指纹跳过阅读。来源缺失或歧义时先修正定位，无法判断时保留旧版并说明原因。
- 行号平移会更新映射及相关子页。图表输入或 Archify 版本改变、主图丢失或被改写时重新运行 finalize。仅原文或 note 改变时复用主图。脚本按文件比较内容，在临时目录完成渲染验证后才替换产物。不要手改生成文件。
- 交付 `preview/guide.html`、`guide.workflow.json` 和 `sources.json` 的链接。核验点击节点、原文摘录和回链。原文链接依赖本地目录结构。预览含原文，不外发。使用 Git 时将 `/visuals/*/preview/` 加入知识库 .gitignore，提交配置或映射前检查其中的路径及摘要。新建或实质修改知识页时同步 index、log、lint。只刷新视图无需改动知识正文。
