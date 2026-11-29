# recap：Claude Code 的项目回顾 skill

[English](./README.md) | 简体中文

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-compatible-blue)](https://claude.com/claude-code)
[![Agent Skill](https://img.shields.io/badge/type-Agent%20Skill-purple)](https://code.claude.com/docs/en/skills)

隔一两天回到项目，你已经记不清之前和 Claude 一起做了哪些决定、架构为什么是现在这样、工作有没有偏离当初定的方向。**recap** 用一屏左右回答这些问题：先给大图，再落到最近的变化和下一步。

在任何 Claude Code 会话里说一句 **"帮我 recap 一下项目"**（或 **"recap the project"**）就行。

---

## 为什么需要 recap

Claude Code 的长会话常常持续好几天、被压缩很多次。recap 是从这类会话的几百条真实提问里总结出来的，专门对付普通进度汇报的几个毛病：

| 普通的进度汇报 | recap |
|---|---|
| 一上来就是进度和内部代号（`run-12`、`D-07`） | 先讲清项目是什么、为什么要做 |
| "按推荐来"这类几个字的拍板，过后还原不出来 | 每个短回复都和 AI 当时问的问题对上 |
| 偏离了约定，要等你自己发现 | 每份简报的"下一步"都先对照理念做偏航检查 |
| 架构讲成一段历史 | 当前架构画成图，最近改动的部分标出来 |
| 写满两屏 | 一屏左右，说人话 |

## 你会得到什么

固定五部分：

1. **这是个什么项目**：有哪些角色、各干什么、跑在哪。
2. **理念**：一段话，引用你自己的原话，它是判断有没有跑偏的尺子。
3. **现在的架构**：一张自上而下的文字框图（在哪都能看到），可以另附一张 PNG。
4. **你离开前在做的事**：两到四件，状态如实写。
5. **下一步**：先做偏航检查，再给两三个方向，各写代价，标出推荐的。

它会按你的问法调整详略："梳理一下架构"会把同样的五部分写得更细；"写个交接给 Codex"会在简报后附一段可以直接复制的 prompt；隔了很久回来只说"继续"，会先用三行交代清楚再接着干。

<details>
<summary>示例简报（虚构项目）</summary>

> *截至 03-13 20:40。你上次在这里是 03-12 22:10，之后 AI 把评论采集接上了线，演练也走到了第 9 天。*
>
> **这是个什么项目。** ShelfMind 让 AI 替一家小网上书店管补货和定价，用一本模拟账本记盈亏，不动真实库存。选书员 agent 从销售数据里找值得补货的书；店长 agent 每天早上看账本，决定订多少、标什么价，并写下当天的判断（这周哪些书会卖得好）。数据靠夜间任务拉取，agent 每天早上在云端醒来，你的电脑不用开着。
>
> **理念。** 让 agent 每天根据真实的销售反馈自己调整，而不是拿去年的数据反复模拟。用你 03-11 的话说："让它从每天真实卖掉的书里学，别再靠模拟"。所以进步只看实时成绩；我们给事实和工具，不替店长做决定。
>
> **现在的架构。**
>
> ```
> 外部数据：店铺后台订单、顾客评论（新）、搜索关键词（新）
>   │ 夜间自动任务拉订单、采评论、结算账本
>   ▼
> 私有仓库：订单、评论、账本、每日判断
>   │ 每天早上 8:00，云端 agent 醒来
>   ▼
> 店长 ⇄ 选书员（评论还读不到，待接）
>   │ 交回订单和价格
>   ▼
> 夜间任务按真实销量记账
> ```
>
> 一天转一圈：夜里拉数据、记账，早上店长读账本、做决定。标"新"的是 03-12 你说"什么数据都可以拿来用"之后加的采集。演练是转实时之前，先拿上个月的数据按同样的流程走 14 天，确认不出错。
>
> **你离开前在做的事。**
> - 评论和搜索词采集：03-12 上线，每天在采，但店长还读不到。
> - 演练：14 天走完 9 天，今晚走完后自动转成每天实时运行；演练的数字不拿来做决定。
>
> **下一步。** 离理念还差一块：评论在采，店长却读不到，它每天的判断其实只看销量数字。而且这一天的重心都在演练这些支线上，实时那条主线没动。
> 1. 把评论接进店长的输入（推荐）：在单独的分支上做，不影响今晚的演练。
> 2. 先让实时裸跑一周看基线，但这一周的判断只基于销量。
>
> 下一步走哪个？

</details>

同一个项目的 PNG 架构图：

![示例架构图](docs/example-architecture.zh.png)

## 工作原理

```
"帮我 recap 一下项目"
  │
  ├─ 1. 读项目自己的记录（DECISIONS、TAKEOVER、README 等）和 git log
  ├─ 2. scripts/session_digest.py 读本机的 Claude Code 会话记录（~/.claude/projects）：
  │      • 你离开了多久，这期间 AI 做了什么
  │      • 每个决定，以及它回答的是 AI 当时的哪个问题
  │      • 你明确提过的方向和纠偏、最近一次上下文压缩的总结、还在进行的工作
  ├─ 3. 动笔前先想清楚：理念 → 当前架构 → 进行中的事 → 偏航检查
  └─ 4. 写五部分简报；需要时用 scripts/draw_diagram.py 出一张架构图
```

recap 只读：回顾时不会改你的项目。它可以在 `docs/RECAP.md` 维护一份小台账，但只在第一次问你，你同意了才建。

## 安装

### 方式 A：Claude Code 插件

```text
/plugin marketplace add hnaymyh123-henry/claude-recap-skill
/plugin install project-recap@recap-skill
```

也可以一步完成（需要 Claude Code 2.1.275 或更新版本）：

```text
/plugin install project-recap --marketplace hnaymyh123-henry/claude-recap-skill
```

以插件安装时，这个 skill 在列表里显示为 `/project-recap:recap`，照样会被自然语言触发。

### 方式 B：个人 skill（手动安装）

macOS / Linux：

```bash
git clone https://github.com/hnaymyh123-henry/claude-recap-skill.git
cp -r claude-recap-skill/skills/recap ~/.claude/skills/recap
```

Windows（PowerShell）：

```powershell
git clone https://github.com/hnaymyh123-henry/claude-recap-skill.git
Copy-Item -Recurse claude-recap-skill\skills\recap "$HOME\.claude\skills\recap"
```

只复制 `skills/recap` 这个文件夹，不要复制整个仓库。两种方式选一种就好，都装会出现两份。

### 可选：让触发更稳定

在 `~/.claude/CLAUDE.md` 里加一行，所有会话都会在你开口时用上 recap：

```markdown
当我说"帮我 recap 一下项目"（或 "recap the project"）时，使用 recap skill，按它的五部分简报回答。
```

## 用法

| 你说 | 你得到 |
|---|---|
| "帮我 recap 一下项目""回顾一下进度""现在项目到哪了" | 五部分简报 |
| "有哪些需要我决定的？" | 先一句话正面回答，再给简报 |
| "梳理一下架构" | 同样的五部分，写得更细 |
| "写个交接给 Codex" | 简报，加一段给接手方的可复制 prompt |
| 隔了很久回来只说"继续" | 三行回顾，然后接着干 |

如果当前会话不在某个项目目录里，recap 会列出最近活跃的项目，问你要回顾哪一个。

## 环境要求

- Claude Code（命令行或桌面 app 的 Code 标签页）。recap 要读本机的会话记录，所以 claude.ai 网页聊天里用不了。
- Python 3.8 或更新版本。会话摘要脚本只用标准库。
- 可选：用 `matplotlib` 出 PNG 架构图（`pip install matplotlib`）。中文标签会自动选用第一个找到的字体，比如微软雅黑、苹方、Noto Sans CJK SC。

## 隐私

所有处理都在你的电脑上完成。摘要脚本读取 `~/.claude/projects`，结果写进系统临时目录。这个 skill 不会上传任何东西。

## 仓库结构

```
.claude-plugin/
  marketplace.json     # 让这个仓库成为一个插件市场
  plugin.json          # 插件信息
skills/recap/
  SKILL.md             # skill 本体：流程和写作规则
  assets/templates/    # 简报、展开版、交接、RECAP 台账模板
  scripts/
    session_digest.py  # 会话摘要、决策还原、--list-projects
    draw_diagram.py    # 按 JSON 画出 PNG 架构图
  references/          # 一个完整案例（虚构项目）和一份画图示例
docs/                  # README 用的图片，以及中文版画图示例
```

## 说明与局限

- skill 的指令用英文写成，内置了中文触发词和中文写作要求。你用中文问，它就用中文答。
- 决策还原在较新的 Claude Code 记录上效果最好，桌面版每轮的收尾和选择题都能识别；旧记录会退回到"每轮回复里的最后一个问题"。

## 许可证

[MIT](LICENSE)
