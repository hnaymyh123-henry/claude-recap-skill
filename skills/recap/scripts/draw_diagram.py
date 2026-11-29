#!/usr/bin/env python3
"""draw_diagram.py: 把一份简单的 JSON 描述画成架构图 PNG（中文正常显示）。

recap 的第三部分要一张当前架构图。内嵌小部件在有些界面不显示，图片在哪都能看，
所以用这个脚本出图，再把 PNG 发给用户。需要 matplotlib；没有的话只用正文里的文字框图。

用法：
  python draw_diagram.py spec.json out.png

spec.json 有两种写法，任选其一。

1）按行自动排版（简单，推荐）：从上到下一行是一层，同一行的框平均分布；箭头用 id 连。
{
  "rows": [
    [{"id": "ext", "title": "外部数据", "sub": "行情接口 · 新闻网站", "color": "gray"}],
    [{"id": "gh", "title": "GitHub 自动任务", "sub": "取行情 · 记账", "color": "teal"},
     {"id": "ai", "title": "主管 agent", "sub": "读账本 · 定组合", "color": "purple"}],
    [{"id": "repo", "title": "私有仓库", "sub": "账本 · 判断", "color": "teal"}]
  ],
  "arrows": [
    {"from": "ext", "to": "gh", "label": "取行情"},
    {"from": "ai", "to": "ext", "label": "上网取数（新）", "dashed": true}
  ],
  "legend": "紫色是 AI，虚线是新加的"
}
同一对框之间的往返箭头会自动左右错开。跨好几行的箭头可能穿过中间的框，那种图用坐标写法。

2）坐标写法（完全控制）：画布宽 680，左右各留 40；框写 x、y、w、h（y 向下增大）。
   "container": true 的框画成外框，标题放在左上角。箭头的 from / to 写 [x, y] 坐标，
   label_at 指定标注位置，label_ha 可选 "left"（默认）或 "right"。可以写 "height" 定画布高度。
   完整例子见 ../references/diagram-example.json。

通用字段：
  color：gray / teal / purple / coral / blue / amber。同类东西用同一种颜色，全图两三种就够。
  dashed：true 画虚线，用来标"最近新加的"。
  both：true 画双向箭头。
  legend：图底部的一行说明，讲清颜色和虚线各代表什么。
"""
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

# 依次尝试各平台常见的中文字体，matplotlib 用第一个装了的
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "PingFang SC", "Heiti SC", "Noto Sans CJK SC",
    "Source Han Sans SC", "WenQuanYi Micro Hei", "SimHei", "DejaVu Sans",
]
plt.rcParams["axes.unicode_minus"] = False

RAMPS = {  # 填充、边框、标题、副标题
    "gray": ("#F1EFE8", "#5F5E5A", "#444441", "#5F5E5A"),
    "teal": ("#E1F5EE", "#0F6E56", "#085041", "#0F6E56"),
    "purple": ("#EEEDFE", "#534AB7", "#3C3489", "#534AB7"),
    "coral": ("#FAECE7", "#993C1D", "#712B13", "#993C1D"),
    "blue": ("#E6F1FB", "#185FA5", "#0C447C", "#185FA5"),
    "amber": ("#FAEEDA", "#854F0B", "#633806", "#854F0B"),
}
LINE, MUTED = "#73726C", "#5F5E5A"
DASH = (0, (4, 3))
WIDTH, MARGIN, BOX_H, ROW_GAP, COL_GAP = 680, 40, 56, 70, 30


def layout_rows(rows):
    """按行排版：每行的框等宽分布。返回带坐标的框列表和内容底边。"""
    boxes, y = [], 30
    for row in rows:
        n = len(row)
        w = (WIDTH - 2 * MARGIN - COL_GAP * (n - 1)) / n
        for i, b in enumerate(row):
            boxes.append({**b, "x": MARGIN + i * (w + COL_GAP), "y": y, "w": w, "h": b.get("h", BOX_H)})
        y += max(b.get("h", BOX_H) for b in row) + ROW_GAP
    return boxes, y - ROW_GAP


def endpoints(a, b):
    """两个框之间箭头的起止点：横向有重叠就在重叠段中间画竖线，否则连上下边的中点。"""
    if a["y"] + a["h"] <= b["y"]:  # a 在 b 上面
        y1, y2 = a["y"] + a["h"] + 2, b["y"] - 2
    elif b["y"] + b["h"] <= a["y"]:  # a 在 b 下面
        y1, y2 = a["y"] - 2, b["y"] + b["h"] + 2
    elif a["x"] < b["x"]:  # 同一行：连左右两边
        return (a["x"] + a["w"] + 2, a["y"] + a["h"] / 2), (b["x"] - 2, b["y"] + b["h"] / 2)
    else:
        return (a["x"] - 2, a["y"] + a["h"] / 2), (b["x"] + b["w"] + 2, b["y"] + b["h"] / 2)
    left, right = max(a["x"], b["x"]), min(a["x"] + a["w"], b["x"] + b["w"])
    if right - left > 20:
        x = (left + right) / 2
        return (x, y1), (x, y2)
    return (a["x"] + a["w"] / 2, y1), (b["x"] + b["w"] / 2, y2)


def draw_box(ax, b):
    fill, stroke, tcol, scol = RAMPS.get(b.get("color", "gray"), RAMPS["gray"])
    container = b.get("container", False)
    ax.add_patch(FancyBboxPatch(
        (b["x"], b["y"]), b["w"], b["h"],
        boxstyle=f"round,pad=0,rounding_size={16 if container else 8}",
        facecolor=fill, edgecolor=stroke, linewidth=0.8,
        linestyle=DASH if b.get("dashed") else "solid",
    ))
    if container:
        ax.text(b["x"] + 20, b["y"] + 22, b["title"], ha="left", va="center",
                fontsize=10, color=tcol, fontweight="bold")
        return
    sub = b.get("sub")
    cx, cy = b["x"] + b["w"] / 2, b["y"] + b["h"] / 2
    ax.text(cx, cy - (9 if sub else 0), b["title"], ha="center", va="center",
            fontsize=10, color=tcol, fontweight="bold")
    if sub:
        ax.text(cx, cy + 10, sub, ha="center", va="center", fontsize=8.5, color=scol)


def draw_arrow(ax, p1, p2, a, label_side="right"):
    ax.annotate("", xy=p2, xytext=p1, arrowprops=dict(
        arrowstyle="<|-|>" if a.get("both") else "-|>", color=LINE, lw=1,
        linestyle=DASH if a.get("dashed") else "solid",
        shrinkA=0, shrinkB=0, mutation_scale=10,
    ))
    if not a.get("label"):
        return
    if a.get("label_at"):
        (lx, ly), ha = a["label_at"], a.get("label_ha", "left")
    else:
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        lx, ha = (mx - 8, "right") if label_side == "left" else (mx + 8, "left")
        ly = my
    ax.text(lx, ly, a["label"], ha=ha, va="center", fontsize=8.5, color=MUTED)


def main():
    if len(sys.argv) != 3:
        sys.exit("用法：python draw_diagram.py spec.json out.png")
    with open(sys.argv[1], encoding="utf-8") as fh:
        spec = json.load(fh)
    if "rows" in spec:
        boxes, bottom = layout_rows(spec["rows"])
    else:
        boxes = spec["boxes"]
        bottom = max(b["y"] + b["h"] for b in boxes)
    legend = spec.get("legend")
    height = spec.get("height") or bottom + (70 if legend else 30)
    by_id = {b["id"]: b for b in boxes if "id" in b}

    fig = plt.figure(figsize=(WIDTH / 100, height / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, WIDTH)
    ax.set_ylim(height, 0)  # y 向下增大，和坐标写法一致
    ax.axis("off")
    for b in sorted(boxes, key=lambda b: not b.get("container", False)):  # 先画外框
        draw_box(ax, b)

    arrows = spec.get("arrows", [])
    pairs = {}
    for a in arrows:
        if isinstance(a["from"], str):
            pairs.setdefault(frozenset((a["from"], a["to"])), []).append(a)
    for a in arrows:
        side = "right"
        if isinstance(a["from"], str) and isinstance(a["to"], str):
            p1, p2 = endpoints(by_id[a["from"]], by_id[a["to"]])
            group = pairs[frozenset((a["from"], a["to"]))]
            if len(group) > 1 and p1[0] == p2[0]:  # 同一对框之间的往返箭头：左右错开
                shift = (group.index(a) - (len(group) - 1) / 2) * 40
                p1, p2 = (p1[0] + shift, p1[1]), (p2[0] + shift, p2[1])
                side = "left" if shift < 0 else "right"
        elif isinstance(a["from"], list) and isinstance(a["to"], list):
            p1, p2 = tuple(a["from"]), tuple(a["to"])
        else:
            sys.exit(f"箭头的 from 和 to 要么都写框的 id，要么都写 [x, y] 坐标：{a}")
        draw_arrow(ax, p1, p2, a, side)

    if legend:
        ax.text(WIDTH / 2, height - 26, legend, ha="center", va="center", fontsize=8.5, color=MUTED)
    fig.savefig(sys.argv[2], dpi=220, facecolor="white")
    print(f"diagram written: {sys.argv[2]}")


if __name__ == "__main__":
    main()
