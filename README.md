# recap · AI Agent 项目回顾助手

**隔了三天再打开项目，你还记得自己为什么对 Agent 说「按第二个方案做」吗？**

说一句「帮我回顾一下这个项目」，recap 会找回当时的选项和你的决定，对照项目里实际做出的改动，用一屏告诉你：**当初怎么定的、现在做到哪了、下一步从哪接手。** 换一个 Agent，这份简报也能带走。

[快速开始](#快速开始) · [常用问法](#常用问法) · [回顾依据](#回顾依据) · [English](README.en.md)

![虚构书店 ShelfMind 的回顾节选。上次约定补货时参考顾客评论。核对后发现，评论已入库，但补货助手仍只读销量。下一步是接通评论，再验证一次补货决定。](docs/recap-preview.zh.png)

<details>
<summary><strong>展开书店案例，看完整的五部分简报和架构图</strong></summary>

**项目目标**　书店让选书助手找出值得补货的书，由店长决定订多少、卖什么价，再用模拟账本检验这些判断。

**当初的约定**　店长每天根据真实的销售反馈调整判断。你后来又提出，补货也要参考顾客评论。

**当前架构**　夜间任务把订单、评论和搜索词写进仓库。第二天早上，店长读取销量和账本，做出补货决定。

![ShelfMind 架构图，展示夜间采集、早间决策及尚未接通的评论数据](docs/example-architecture.zh.png)

**手头的工作**　评论采集已上线，店长的输入还没接好。上线前的演练走到了第 9 天，共 14 天。

**下一步**　建议在单独的分支接入评论，今晚的演练可以照常跑。如果更想知道评论究竟有没有帮助，也可以先记录一周只看销量时的表现，留作比较。

</details>

## 快速开始

将 [recap 技能目录](skills/recap/) 放进 Agent 的技能目录。也可以放在项目的 `skills/recap/` 下，让能读文件的 Agent 直接照着执行。打开项目，把下面这句发给它：

```text
请按 skills/recap/SKILL.md 回顾这个项目。上次我们为什么这么定？哪些改动已经验证，下一步从哪接手？
```

用 Codex、Cursor 或其他 Agent 时，可以附上前一个会话的聊天导出或交接文档。只提供项目文件也能回顾进度，缺少依据的决策原因会标为「待确认」。

<details>
<summary><strong>在 Claude Code 中安装插件</strong></summary>

在 Claude Code 中依次输入：

```text
/plugin marketplace add hnaymyh123-henry/claude-recap-skill
/plugin install project-recap@recap-skill
```

安装后，直接说「帮我回顾一下项目」，或输入 `/project-recap:recap`。可选的本机会话提取功能需要 Python 3.8+。

</details>

## 常用问法

| 你想知道什么 | 可以直接这样问 |
| --- | --- |
| 接上次的进度 | 「上次做到哪了？哪些已经验证？」 |
| 找回决策依据 | 「当时为什么选第二个方案？现在有什么需要我拍板？」 |
| 理清当前架构 | 「帮我画出现在的架构，标出最近改了哪里。」 |
| 换一个 Agent 接手 | 「写段交接给 Codex，让它知道从哪里继续。」 |

隔了很久回来只说「继续」，recap 会先用三行交代期间的变化、当前进度和下一步，再接着做。

## 回顾依据

recap 从当前会话、聊天导出和交接记录里找出提议与回复，只在同一段对话中配对。它再用项目文件和 Git 变更核对结果，把「已经写好」和「已经跑通」分开说明。

Claude Code 可以用[会话摘要脚本](skills/recap/scripts/session_digest.py)自动读取本机记录，结果写入系统临时目录。你也可以指定时间范围，例如「只看最近三天」。如果希望持续记录关键决定，recap 会在首次创建 `docs/RECAP.md` 前征得你的同意。

[执行流程](skills/recap/references/workflow.md) · [简报与交接模板](skills/recap/assets/templates/) · [完整示例](skills/recap/references/example.md) · [MIT 许可证](LICENSE)
