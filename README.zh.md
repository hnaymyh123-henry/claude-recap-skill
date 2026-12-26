<p align="center">
  <b>简体中文</b> · <a href="./README.md">English</a> &nbsp;
  <a href="#deepseek-harness">DeepSeek Harness</a> · <a href="#用-skills-cli-安装到-picodex-或-cursor">Pi / Codex / Cursor</a> · <a href="#在-claude-code-安装">Claude Code</a> · <a href="./LICENSE">MIT</a>
</p>

# <img src="assets/recap.svg" width="36" alt=""> Recap · 上次做到哪，今天从哪接

**三周后重开项目，AI 回了一大段。你只想知道，今天从哪儿接着做？**

Recap 是给编程助手用的项目回顾技能。它对照聊天记录、交接文档和实际代码，告诉你当初怎么定的、哪些已经做完、下一步做什么。

<p align="center">
  <a href="https://raw.githubusercontent.com/hnaymyh123-henry/claude-recap-skill/main/docs/media/pick-up-zh.mp4"><img src="docs/media/pick-up-zh.webp" width="672" alt="Recap 中文动画。绿书签帮蓝色线圈本从满屏回答里找出上次停下的位置。"></a>
  <br>
  <a href="https://raw.githubusercontent.com/hnaymyh123-henry/claude-recap-skill/main/docs/media/pick-up-zh.mp4">下载中文有声版 · 36 秒 · MP4</a>
</p>

## DeepSeek Harness

确保终端可以运行 `dsh` 和 `pnpm`，在 Web 配置中安装插件，然后重启这个配置。

```bash
dsh plugin --profile web add github:hnaymyh123-henry/claude-recap-skill#v1.2.0
```

直接问「用 recap 帮我核对，上次说的第二个方案是什么？代码做到了哪一步？」插件自带的 `recap_evidence` 只提取当前会话最近的文字，可涵盖上下文压缩前的回合。新会话可以提供交接记录或用项目文件核查。摘录会进入当前模型上下文，请留意敏感信息。[安装、验证与卸载说明](docs/deepseek-harness.md)

## 用 Skills CLI 安装到 Pi、Codex 或 Cursor

在目标项目中运行下方命令，选择所用的助手。命令会安装通用技能。在 DeepSeek Harness 中如需读取会话片段，请改用上面的原生插件。

```bash
npx skills add hnaymyh123-henry/claude-recap-skill --skill recap
```

使用 Pi 时可以在命令末尾加 `-a pi`。安装后问「用 recap 对照代码和交接文档，告诉我上次约定了什么、还有什么没做」。[支持的助手](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) · [CLI 数据收集说明](https://skills.sh/docs/faq)

## 试试「第二个方案」的例子

三天前，你对 AI 说「按第二个方案做」。现在打开虚构书店 ShelfMind 的项目，交接记录只说「评论采集已上线」。第二个方案是什么，补货程序真的用上评论了吗？

<details>
<summary><b>看 Codex 英文操作示例</b> · 从一句回复到一份简报，五步动图</summary>

![Codex 示例。核对交接记录和程序，单独交换评分验证排序，最后得到下一步建议。](docs/media/preview-codex.gif)

</details>

[查看示例简报](docs/shelfmind/BRIEF.md) · [下载 Codex 英文操作演示 · 32 秒](https://raw.githubusercontent.com/hnaymyh123-henry/claude-recap-skill/main/docs/media/recap-codex.mp4)

| 你想知道 | Recap 找到的答案 |
| --- | --- |
| 第二个方案是什么？ | [原始对话](docs/shelfmind/HANDOFF.md)里，店主选了同时参考销量和顾客评论。 |
| 实际做到哪了？ | [夜间任务](docs/shelfmind/jobs.py#L4-L6)已经保存评论。[早上的补货程序](docs/shelfmind/jobs.py#L9-L16)仍然只读销量和库存账本，按销量排序。 |
| 今天从哪接？ | 新开分支，先写一个评分应当改变补货顺序的测试。今晚的演练照常跑。 |

<details>
<summary><b>自己验证一下</b> · 把两本书的评分对调会怎样？</summary>

在这个仓库的根目录运行下面的命令。示例只用 Python 标准库，在内存中处理虚构数据。

```bash
python docs/shelfmind/check.py
```

| Atlas 评分 | Fern 评分 | 补货顺序 |
| --- | --- | --- |
| 1 | 5 | Atlas、Fern |
| 5 | 1 | Atlas、Fern |

销量和库存保持不变，两本书的评分互换后，补货顺序也没变。结合源码就能看出原因。这个检查是演示中单独运行的步骤，Recap 回顾时默认只读取材料。

</details>

## 在 Codex 或 Cursor 使用

**试用上面的例子**　用 Codex 或 Cursor 打开本仓库，发送以下提示词。只提供交接记录和程序，让助手独立核对。

```text
请按 skills/recap/SKILL.md 回顾虚构书店 ShelfMind。
项目证据只用 docs/shelfmind/HANDOFF.md 和 docs/shelfmind/jobs.py。
第二个方案是什么？实际做到哪了？给我一份简报，推荐一个下一步。
```

**用在自己的项目**　将 [skills/recap](skills/recap/) 整个目录复制到目标项目的 `skills/recap/`，保留子目录。提供相关交接文档或聊天导出，再问一句。

```text
请按 skills/recap/SKILL.md 回顾这个项目。
把上次的决定与实际改动对一遍。哪些已经做成？今天先接哪一步？
```

只有项目文件也可以开始。缺少原始讨论时，Recap 会把无法核实的决策原因标为「待确认」。

## 在 Claude Code 安装

在 Claude Code 中依次输入以下两条命令。

```text
/plugin marketplace add hnaymyh123-henry/claude-recap-skill
/plugin install project-recap@recap-skill
```

安装后直接说「帮我回顾一下项目」，或输入 `/project-recap:recap`。

## 还可以这样问

| 你说 | Recap 会怎么答 |
| --- | --- |
| 上次做到哪了？ | 交代项目目标、当初的约定、当前架构、未完的工作和下一步。 |
| 现在有什么需要我拍板？ | 先说哪件事需要你决定，再补上判断所需的背景。 |
| 帮我梳理一下架构。 | 展开数据流，解释最近改了哪里、为什么改。 |
| 写份交接给 Codex。 | 除了简报，还提供一段可交给下一位助手的提示词。 |
| 隔了很久，回来只说「继续」。 | 先用三行交代期间变化、当前进度和下一步，再接着做。 |

<details>
<summary>展开 ShelfMind 完整案例的架构图</summary>

完整案例还包括选书、定价和模拟账本。简报正文默认附文字架构图。需要 PNG 时，可以另外安装 `matplotlib`。

![ShelfMind 架构图。夜间采集订单和评论，早上由店长决定补货与定价。](docs/example-architecture.zh.png)

</details>

## 回顾依据和隐私

Recap 先读项目的决策与交接记录，再从当前可用的会话或你提供的聊天导出中，找出当时的问题、选项和回复，最后核对项目文件和 Git 变更。不同会话分别注明来源。缺少上文的「同意」会保留为待确认。

Claude Code 可以用[可选的本地脚本](skills/recap/scripts/session_digest.py)读取本机对应项目的历史会话。它需要 Python 3.8 或更高版本，默认从最近一次间隔至少四小时的离开点回顾，摘要写入系统临时目录。Codex 和 Cursor 使用你提供或允许访问的材料。

首次建立长期回顾记录 `docs/RECAP.md` 前，Recap 会先征得同意。

[技能说明](skills/recap/SKILL.md) · [完整流程](skills/recap/references/workflow.md) · [简报与交接模板](skills/recap/assets/templates/) · [完整案例](skills/recap/references/example.md) · [MIT 许可证](LICENSE)
