# -*- coding: utf-8 -*-
"""series 配图单一来源：一图一函数（当前 31 张）。

用法：
    .venv/bin/python series/tools/generate_figures.py            # 全部（当前 31 张）
    .venv/bin/python series/tools/generate_figures.py 0-2 T4-2   # 单张重建

产出：
    series/figures/<file>.png      图件
    series/figures/manifest.json   图号 → {file, func}（build_site 渲染与门禁读它）

规范：图内文字中文；标题短句；解释归正文图注；颜色一律取 fig_common 语义色板。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon
from matplotlib.path import Path as MplPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fig_common import (  # noqa: E402
    FIGDIR, INK, BLUE, RED, GREEN, ORANGE, PURPLE, GRAY,
    ROLE_PRIMARY, ROLE_DANGER, ROLE_SUCCESS, ROLE_WARNING, ROLE_PURPLE,
    setup_rc, save_fig,
)

FIGURES: dict[str, tuple[str, object]] = {}


def figure(fid: str, file: str):
    """注册一张图：图号（与正文〔图 X：…〕一致）→ 文件名 + 函数。"""
    def deco(fn):
        FIGURES[fid] = (file, fn)
        return fn
    return deco


# ---------------------------------------------------------------- 画布小工具

def _box(ax, x, y, w, h, text, fc, ec, fs=9, weight=None, radius=0.06):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                 boxstyle=f"round,pad=0.02,rounding_size={radius}",
                 fc=fc, ec=ec, lw=1.4))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, color=INK, fontweight=weight, linespacing=1.4)


def _arr(ax, p1, p2, color=None, lw=1.4, style="-|>", rad=0.0, ms=11, ls=None):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=ms,
                 lw=lw, color=color or GRAY["d"], linestyle=ls,
                 connectionstyle=f"arc3,rad={rad}",
                 shrinkA=1, shrinkB=1))


# ---------------------------------------------------------------- 图 0-2 四级火箭

@figure("0-2", "fig_0_2_rocket.png")
def fig_0_2_rocket():
    fig, ax = plt.subplots(figsize=(9.4, 4.9))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    cx, w = 3.0, 1.9

    stages = [
        ("一级｜表示", "切成 token、变成向量（§1）", GRAY["l"], GRAY["d"], 0.7, 2.5),
        ("二级｜预训练", "吃数据，练通用能力（§6）", BLUE["l"], BLUE["d"], 2.5, 4.3),
        ("三级｜后训练", "练指令遵循（§7）", BLUE["xl"], BLUE["d"], 4.3, 6.1),
    ]
    for name, desc, fc, ec, y0, y1 in stages:
        _box(ax, cx - w / 2, y0, w, y1 - y0, name, fc, ec, fs=10)
        ax.text(cx + w / 2 + 0.35, (y0 + y1) / 2, desc, ha="left", va="center",
                fontsize=8.5, color=INK)
    # 顶段：推理与生成（本级 + 整流罩）
    _box(ax, cx - w / 2, 6.1, w, 1.2, "四级｜推理与生成", GREEN["l"], GREEN["d"], fs=10)
    ax.add_patch(Polygon([(cx - w / 2, 7.3), (cx + w / 2, 7.3), (cx, 8.9)],
                 closed=True, fc=GREEN["l"], ec=GREEN["d"], lw=1.4))
    ax.text(cx + w / 2 + 0.35, 6.7, "写上下文、出内容（§9）", ha="left", va="center",
            fontsize=8.5, color=INK)

    # 读法箭头（自下而上）
    _arr(ax, (1.25, 1.0), (1.25, 8.3), color=GRAY["d"], lw=1.6)
    ax.text(0.85, 4.6, "读法自下而上", rotation=90, ha="center", va="center",
            fontsize=8.5, color=GRAY["d"])

    # 训练括号（只占中间两级）
    bx = 8.65
    ax.plot([bx, bx], [2.5, 6.1], color=ROLE_WARNING, lw=1.6)
    for yy in (2.5, 6.1):
        ax.plot([bx - 0.12, bx + 0.12], [yy, yy], color=ROLE_WARNING, lw=1.6)
    ax.text(bx + 0.22, 4.3, "训练：只占中间两级", rotation=90, ha="center", va="center",
            fontsize=8.5, color=ROLE_WARNING)

    ax.text(cx, 0.35, "原料装舱", ha="center", va="center", fontsize=8, color=GRAY["d"])
    ax.text(cx, 9.25, "载荷入轨", ha="center", va="center", fontsize=8, color=GREEN["d"])
    return save_fig(fig, "fig_0_2_rocket.png")


# ---------------------------------------------------------------- 图 T1-2 前向加噪

def _cat_image(n: int = 96) -> np.ndarray:
    """程序化“一张图”：简笔猫（单位方差归一，兑现 T1 的演示前提）。"""
    y, x = np.mgrid[0:1:n * 1j, 0:1:n * 1j]
    pts = np.column_stack([x.ravel(), y.ravel()])

    def circ(cx, cy, r):
        return ((x - cx) ** 2 + (y - cy) ** 2 <= r * r)

    def tri(p1, p2, p3):
        return MplPath([p1, p2, p3]).contains_points(pts).reshape(n, n)

    head = circ(0.5, 0.46, 0.27)
    earL = tri((0.30, 0.60), (0.45, 0.62), (0.32, 0.88))
    earR = tri((0.55, 0.62), (0.70, 0.60), (0.68, 0.88))
    eyes = circ(0.42, 0.48, 0.045) | circ(0.58, 0.48, 0.045)
    body = head | earL | earR
    img = np.where(body, 1.0, -0.6)
    img = np.where(eyes, -0.6, img)
    img = (img - img.mean()) / img.std()  # 单位方差：T1 演示前提
    return img


@figure("T1-2", "fig_t1_2_noising.png")
def fig_t1_2_noising():
    img = _cat_image()
    a = lambda t: np.exp(-t / 2.0)
    s = lambda t: np.sqrt(1.0 - np.exp(-t))
    ts = [0, 1, 2, 4, 1000]
    rng = np.random.default_rng(7)

    fig = plt.figure(figsize=(11.4, 5.4))
    gs = fig.add_gridspec(2, 5, height_ratios=[1.0, 0.92], hspace=0.42, wspace=0.06)
    for i, t in enumerate(ts):
        eps = rng.normal(size=img.shape)
        xt = a(t) * img + s(t) * eps
        ax = fig.add_subplot(gs[0, i])
        ax.imshow(xt, cmap="gray", vmin=-2.6, vmax=2.6, origin="lower")
        ax.set_title(f"t = {t}", fontsize=9, color=INK)
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_color(GRAY["line"])

    ax2 = fig.add_subplot(gs[1, :])
    tt = np.linspace(0, 7, 400)
    ax2.plot(tt, a(tt), color=ROLE_PRIMARY, lw=2.0, label="信号 a_t（原图还剩多少）")
    ax2.plot(tt, s(tt), color=ROLE_WARNING, lw=2.0, label="噪声 σ_t（噪声涨到多少）")
    for t, txt, off in [(1, "t=1：0.61／0.79", (10, 30)), (5, "t=5：0.08／0.996", (-96, 20))]:
        ax2.plot([t], [a(t)], "o", color=ROLE_PRIMARY, ms=5)
        ax2.plot([t], [s(t)], "o", color=ROLE_WARNING, ms=5)
        ax2.annotate(txt, (t, a(t)), textcoords="offset points",
                     xytext=off, fontsize=8.5, color=INK)
    ax2.set_xlabel("加噪步数 t", fontsize=9)
    ax2.set_ylabel("幅度", fontsize=9)
    ax2.set_ylim(0, 1.18)
    ax2.grid(color=GRAY["line"], lw=0.6, alpha=0.7)
    ax2.legend(loc="center right", fontsize=8.5, frameon=False)
    ax2.text(0.02, 0.95, "演示调度：a_t = e^(−t/2)，σ_t = √(1−e^(−t))，a_t² + σ_t² = 1",
             transform=ax2.transAxes, fontsize=8.5, color=GRAY["d"], va="top")
    return save_fig(fig, "fig_t1_2_noising.png")


# ---------------------------------------------------------------- 图 T4-2 ControlNet vs CFG

@figure("T4-2", "fig_t4_2_controlnet_vs_cfg.png")
def fig_t4_2_controlnet_vs_cfg():
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(11.6, 4.9))
    for ax in (axL, axR):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")

    # 左：ControlNet —— 改输入结构
    axL.text(5, 9.5, "ControlNet：改的是输入结构", ha="center", va="center",
             fontsize=11, color=INK, fontweight="bold")
    _box(axL, 5.2, 1.8, 3.1, 6.0, "U-Net 主干\n（冻结，不重训）", BLUE["l"], BLUE["d"], fs=9.5)
    _box(axL, 0.9, 7.0, 2.9, 1.0, "条件图（草图／深度图）", GRAY["l"], GRAY["d"], fs=8)
    _box(axL, 0.9, 5.0, 2.9, 1.1, "零卷积\n（初始输出 = 0）", ORANGE["l"], ORANGE["d"], fs=8.5)
    _arr(axL, (2.35, 7.0), (2.35, 6.1))
    for yy in (2.9, 4.8, 6.7):
        _arr(axL, (3.85, 5.5), (5.2, yy), color=ROLE_WARNING, rad=0.12)
    axL.text(5, 0.7, "条件从输入侧接进来；主干只加不重训", ha="center", va="center",
             fontsize=8.5, color=GRAY["d"])

    # 右：CFG —— 改采样方向
    axR.text(5, 9.5, "CFG：改的是采样方向", ha="center", va="center",
             fontsize=11, color=INK, fontweight="bold")
    _box(axR, 3.9, 3.9, 2.9, 2.6, "同一张 U-Net\n（跑两次）", BLUE["l"], BLUE["d"], fs=9.5)
    _box(axR, 0.5, 6.9, 2.6, 0.9, "带条件 c", GREEN["l"], GREEN["d"], fs=8.5)
    _box(axR, 0.5, 4.6, 2.6, 0.9, "空条件 ∅", GRAY["l"], GRAY["d"], fs=8.5)
    _arr(axR, (3.1, 7.35), (3.9, 6.0))
    _arr(axR, (3.1, 5.05), (3.9, 4.8))
    _box(axR, 7.2, 6.6, 2.3, 0.9, "ε_cond", BLUE["l"], BLUE["d"], fs=8.5)
    _box(axR, 7.2, 4.6, 2.3, 0.9, "ε_unc", GRAY["l"], GRAY["d"], fs=8.5)
    _arr(axR, (6.8, 5.8), (7.2, 6.9))
    _arr(axR, (6.8, 4.6), (7.2, 5.0))
    _box(axR, 6.9, 2.1, 2.9, 1.1, "差向量 × w\n（放大条件方向）", PURPLE["l"], PURPLE["d"], fs=8.5)
    _arr(axR, (8.35, 6.6), (8.35, 3.2), color=ROLE_PURPLE)
    _arr(axR, (9.5, 4.6), (9.6, 3.2), color=ROLE_PURPLE, rad=-0.35)
    _arr(axR, (6.9, 2.65), (5.6, 2.2), color=ROLE_PURPLE, rad=0.15)
    axR.text(4.4, 1.9, "融进采样方向", ha="center", va="center", fontsize=8.5, color=ROLE_PURPLE)
    axR.text(5, 0.7, "同一网络两用；条件融进方向里", ha="center", va="center",
             fontsize=8.5, color=GRAY["d"])

    fig.subplots_adjust(wspace=0.08)
    return save_fig(fig, "fig_t4_2_controlnet_vs_cfg.png")



# ---------------------------------------------------------------- 批次 A：结构/流程（7 张）

@figure("0-1", "fig_0_1_loop.png")
def fig_0_1_loop():
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(11.0, 4.4),
                                   gridspec_kw={"width_ratios": [1.1, 1.0]})
    # 左：训练回路（预测→比对→调整→再预测）
    axL.set_xlim(0, 10); axL.set_ylim(0, 10); axL.axis("off")
    axL.text(5, 9.5, "训练回路", ha="center", fontsize=11, fontweight="bold", color=INK)
    _box(axL, 3.4, 6.6, 2.6, 1.3, "预测", BLUE["l"], BLUE["d"], fs=10)
    _box(axL, 6.4, 4.0, 3.0, 1.3, "比对（损失）", GREEN["l"], GREEN["d"], fs=10)
    _box(axL, 3.4, 1.4, 2.6, 1.3, "调整（参数）", ORANGE["l"], ORANGE["d"], fs=10)
    _arr(axL, (6.0, 7.1), (6.6, 5.3), color=GRAY["d"], rad=-0.15)
    _arr(axL, (7.6, 4.0), (6.0, 2.4), color=GRAY["d"], rad=-0.15)
    _arr(axL, (4.4, 2.7), (3.9, 6.6), color=GRAY["d"], rad=-0.2)
    axL.text(7.7, 8.0, "再预测", fontsize=8.5, color=GRAY["d"])
    axL.text(1.9, 6.9, "一: 猜", fontsize=8.5, color=GRAY["d"])
    axL.text(8.6, 3.2, "二: 算错多大", fontsize=8.5, color=GRAY["d"])
    axL.text(0.3, 2.9, "三: 改一点", fontsize=8.5, color=GRAY["d"])
    # 右：单参数损失曲线与参数更新轨迹
    axR.set_xlim(-3.2, 3.4); axR.set_ylim(-0.4, 9.6); axR.axis("off")
    axR.text(0, 9.5, "单参数：损失曲线与参数更新", ha="center", fontsize=11,
             fontweight="bold", color=INK)
    w = np.linspace(-3.0, 3.0, 200)
    axR.plot(w, w * w, color=ROLE_PRIMARY, lw=2.0)
    ws = [2.6]; x = 2.6
    for _ in range(4):
        x = x - 0.3 * 2 * x  # 学习率 0.3 的梯度下降
        ws.append(x)
    for i, wx in enumerate(ws):
        axR.plot([wx], [wx * wx], "o", color=ROLE_WARNING, ms=5)
        if i < len(ws) - 1:
            axR.annotate("", xy=(ws[i + 1], ws[i + 1] ** 2),
                         xytext=(wx, wx * wx),
                         arrowprops=dict(arrowstyle="-|>", color=ROLE_WARNING,
                                         lw=1.2, connectionstyle="arc3,rad=0.25",
                                         shrinkA=2, shrinkB=2))
    axR.text(2.7, 8.2, "损失", fontsize=8.5, color=ROLE_PRIMARY, rotation=72)
    axR.text(-2.4, -0.1, "参数 w", fontsize=8.5, color=INK)
    axR.annotate("一路降到最低点", (0.15, 0.5), xytext=(-2.9, 4.6), fontsize=8.5,
                 color=GRAY["d"], arrowprops=dict(arrowstyle="-|>", color=GRAY["d"], lw=1.0))
    axR.annotate("步子偏大：\n越过最低点再回调", xy=(0.9, 1.2), xytext=(0.4, 5.8),
                 fontsize=8.2, color=ROLE_WARNING, ha="left",
                 arrowprops=dict(arrowstyle="-|>", color=ROLE_WARNING, lw=1.0,
                                 connectionstyle="arc3,rad=-0.2"))
    fig.subplots_adjust(wspace=0.05)
    return save_fig(fig, "fig_0_1_loop.png")


@figure("15-1", "fig_15_1_pomdp.png")
def fig_15_1_pomdp():
    fig, ax = plt.subplots(figsize=(9.8, 5.2))
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.text(5, 9.6, "部分可观测：状态看不全，靠信念 $b_t$ 猜", ha="center",
            fontsize=11, fontweight="bold", color=INK)
    _box(ax, 0.5, 4.6, 2.4, 1.7, "环境·状态 s\n（看不全）", GRAY["l"], GRAY["d"], fs=9)
    _box(ax, 3.7, 4.6, 2.8, 1.7, "信念 $b_t$\n（可能性分配表）", BLUE["l"], BLUE["d"], fs=9.5)
    _arr(ax, (2.9, 5.8), (3.7, 5.5), color=ROLE_PRIMARY)
    ax.text(3.3, 6.7, "观测 $o_t$\n（观测模型 Z）", ha="center", fontsize=8, color=ROLE_PRIMARY)
    _arr(ax, (5.1, 4.6), (5.1, 2.6), color=ROLE_WARNING)
    ax.text(5.75, 3.6, "动作 $a_t$\n（动作空间 A）", ha="left", fontsize=8, color=ROLE_WARNING)
    _arr(ax, (5.1, 2.6), (1.7, 2.6), color=ROLE_WARNING, style="-")
    _arr(ax, (1.7, 2.6), (1.7, 4.6), color=ROLE_WARNING)
    ax.text(3.4, 2.15, "状态转移 T：世界怎么变", fontsize=8, color=ROLE_WARNING)
    chips = [
        "状态空间：世界可能处于的全部情形",
        "动作空间：能做的全部动作",
        "观测空间：能看到的信息",
        "状态转移：做完动作，世界怎么变",
        "观测模型：状态与观测的概率关系",
    ]
    for i, txt in enumerate(chips):
        ax.text(7.0, 8.55 - i * 1.05, "· " + txt, fontsize=8, color=INK, va="center")
    # 奖励与折扣：回报计算的两个入口
    _box(ax, 2.7, 0.55, 2.4, 0.85, "奖励 $r_t$\n这一步好不好",
         ORANGE["l"], ORANGE["d"], fs=8)
    _box(ax, 5.5, 0.55, 2.4, 0.85, "折扣 $\\gamma$\n未来回报打折",
         ORANGE["l"], ORANGE["d"], fs=8)
    ax.plot([2.7, 7.9], [1.55, 1.55], color=ORANGE["m"], lw=1.0, ls=(0, (3, 2)))
    ax.plot([3.4, 3.4], [2.6, 1.55], color=ORANGE["m"], lw=1.0, ls=(0, (3, 2)))
    ax.text(8.15, 0.95, r"$G_t=r_t+\gamma r_{t+1}+\cdots$", fontsize=8.5,
            color=ORANGE["d"], va="center")
    ax.text(0.5, 0.12, "观察、推断、行动、反馈：一轮又是一轮", fontsize=8.5, color=GRAY["d"])
    return save_fig(fig, "fig_15_1_pomdp.png")


@figure("16-1", "fig_16_1_harness.png")
def fig_16_1_harness():
    fig, ax = plt.subplots(figsize=(11.4, 6.2))
    ax.set_xlim(0, 12.6); ax.set_ylim(0, 10); ax.axis("off")
    ax.text(6.3, 9.55, "Agent 的最小形状：一个循环，六件事（分工，不是层级）",
            ha="center", fontsize=11, fontweight="bold", color=INK)
    # 横切带：评估与观测、护栏与权限
    _box(ax, 0.6, 7.95, 11.4, 0.95,
         "评估与观测：判断这一步、这一轮做对没有——横切每一步",
         GREEN["l"], GREEN["d"], fs=9)
    _box(ax, 0.6, 0.45, 11.4, 0.95,
         "护栏与权限：决定动作能不能生效——横切每一步",
         RED["l"], RED["d"], fs=9)
    # 编排：包住整个循环的虚线框
    ax.add_patch(FancyBboxPatch((1.5, 2.3), 10.4, 4.8,
                 boxstyle="round,pad=0.05,rounding_size=0.12",
                 fc="none", ec=ROLE_PURPLE, lw=1.5, ls="--"))
    ax.text(6.7, 6.72, "编排：循环怎么走、何时停、何时升级给人",
            ha="center", fontsize=9.5, color=ROLE_PURPLE)
    # 循环三盒：上下文与记忆 → 模型调用 → 工具与协议
    _box(ax, 2.0, 4.75, 2.7, 1.5, "上下文与记忆\n决定模型看到什么",
         BLUE["l"], BLUE["d"], fs=9)
    _box(ax, 5.55, 4.75, 2.7, 1.5, "模型调用\n读上下文，选动作",
         BLUE["xl"], BLUE["d"], fs=9)
    _box(ax, 9.1, 4.75, 2.7, 1.5, "工具与协议\n执行动作，接外部世界",
         BLUE["l"], BLUE["d"], fs=9)
    _arr(ax, (4.7, 5.5), (5.55, 5.5), color=GRAY["d"])
    _arr(ax, (8.25, 5.5), (9.1, 5.5), color=GRAY["d"])
    # 观测回写：工具结果沿底线写回上下文
    _arr(ax, (10.45, 4.75), (10.45, 3.6), color=GRAY["m"], style="-")
    _arr(ax, (10.45, 3.6), (3.35, 3.6), color=GRAY["m"], style="-")
    _arr(ax, (3.35, 3.6), (3.35, 4.75), color=GRAY["m"])
    ax.text(6.9, 3.15, "观测写回上下文（下一轮从这里开始）",
            ha="center", fontsize=8.5, color=GRAY["d"])
    return save_fig(fig, "fig_16_1_harness.png")


@figure("16-2", "fig_16_2_agent_loop.png")
def fig_16_2_agent_loop():
    fig, ax = plt.subplots(figsize=(11.0, 4.8))
    ax.set_xlim(0, 11); ax.set_ylim(0, 10); ax.axis("off")
    # 编排虚线框
    ax.add_patch(FancyBboxPatch((0.6, 3.3), 9.8, 5.4,
                 boxstyle="round,pad=0.05,rounding_size=0.12",
                 fc="none", ec=ROLE_PURPLE, lw=1.5, ls="--"))
    ax.text(5.5, 9.1, "编排：何时调用模型／重试／中断／升级给人",
            ha="center", fontsize=9.5, color=ROLE_PURPLE)
    boxes = [("$o_t$\n观测", 1.1), ("$b_t$\n信念", 3.6), ("$a_t$\n动作", 6.1), ("$o_{t+1}$\n新观测", 8.6)]
    for txt, x in boxes:
        _box(ax, x, 5.4, 1.7, 1.5, txt, BLUE["l"], BLUE["d"], fs=9.5)
    for x, lab in [(3.25, "上下文与记忆"), (5.75, "模型调用"), (8.25, "工具")]:
        _arr(ax, (x - 0.5, 6.15), (x + 0.4, 6.15), color=GRAY["d"])
        ax.text(x, 7.2, lab, ha="center", fontsize=8, color=GRAY["d"])
    _arr(ax, (9.45, 5.4), (9.45, 3.95), color=GRAY["m"], style="-")
    _arr(ax, (9.45, 3.95), (1.95, 3.95), color=GRAY["m"], style="-")
    _arr(ax, (1.95, 3.95), (1.95, 5.4), color=GRAY["m"])
    ax.text(5.7, 4.3, "下一轮（输出接回输入）", ha="center", fontsize=8.5, color=GRAY["d"])
    # 三种停车信号
    sigs = [("end_turn", "模型判断任务完成"), ("max_turns", "步数上限"),
            ("error_budget", "连续失败超阈值")]
    for i, (k, v) in enumerate(sigs):
        x = 0.9 + i * 3.35
        _box(ax, x, 0.8, 3.0, 1.1, f"{k}\n{v}", RED["l"], RED["d"], fs=8)
    ax.text(5.5, 0.25, "三种停车信号（stopReason）：防死循环与防失控的两道刹车",
            ha="center", fontsize=8.5, color=ROLE_DANGER)
    return save_fig(fig, "fig_16_2_agent_loop.png")


@figure("T4-3", "fig_t4_3_clip_path.png")
def fig_t4_3_clip_path():
    fig, ax = plt.subplots(figsize=(10.6, 5.0))
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.text(5, 9.6, "CLIP 条件通路：条件在各级交叉注意力块反复注入", ha="center",
            fontsize=11, fontweight="bold", color=INK)
    _box(ax, 0.4, 6.4, 2.2, 1.2, "提示词", GRAY["l"], GRAY["d"], fs=9)
    _box(ax, 3.0, 6.4, 2.6, 1.2, "CLIP 文本塔\n（冻结）", GREEN["l"], GREEN["d"], fs=9)
    _arr(ax, (2.6, 7.0), (3.0, 7.0), color=GRAY["d"])
    _box(ax, 0.4, 3.6, 5.2, 1.6, "c：77 个 token × 768 维\n（文字意图向量）",
         BLUE["l"], BLUE["d"], fs=9)
    _arr(ax, (4.3, 6.4), (3.6, 5.2), color=ROLE_PRIMARY)
    for i, (y, lname) in enumerate([(7.2, "浅层"), (4.6, "中间层"), (2.0, "深层")]):
        _box(ax, 6.6, y, 3.0, 1.9, f"U-Net {lname}\n交叉注意力：\nQ 来自图像，K／V 来自 c",
             BLUE["l"], BLUE["d"], fs=8)
        _arr(ax, (5.6, 4.4), (6.6, y + 0.95), color=ROLE_PRIMARY, rad=0.12)
    ax.text(5.0, 0.9, "条件不只在起点；图像每一步都在“看”文本意图", ha="center",
            fontsize=8.5, color=GRAY["d"])
    return save_fig(fig, "fig_t4_3_clip_path.png")


@figure("T4-6", "fig_t4_6_open_closed.png")
def fig_t4_6_open_closed():
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(11.2, 4.4))
    for ax in (axL, axR):
        ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    axL.text(5, 9.4, "开环：放电影", ha="center", fontsize=11,
             fontweight="bold", color=INK)
    for i in range(4):
        _box(axL, 0.8 + i * 2.25, 5.6, 1.75, 1.5, f"画面 {i + 1}", GRAY["l"], GRAY["d"], fs=9)
        if i < 3:
            _arr(axL, (2.55 + i * 2.25, 6.35), (2.85 + i * 2.25, 6.35),
                 color=GRAY["d"])
    axL.text(5, 4.4, "一路播下去；观众不能干预", ha="center", fontsize=9, color=GRAY["d"])
    axL.text(5, 2.6, "误差按步数平方根累积", ha="center", fontsize=8.5, color=ROLE_WARNING)
    axL.text(5, 1.6, "（轨迹越长，漂得越远）", ha="center", fontsize=8, color=GRAY["m"])
    axR.text(5, 9.4, "闭环：玩游戏", ha="center", fontsize=11,
             fontweight="bold", color=INK)
    _box(axR, 3.4, 6.4, 3.2, 1.4, "世界画面 $o_t$", BLUE["l"], BLUE["d"], fs=9.5)
    _box(axR, 3.4, 3.2, 3.2, 1.4, "玩家操作 $a_t$", GREEN["l"], GREEN["d"], fs=9.5)
    _arr(axR, (6.6, 7.0), (7.6, 6.0), color=GRAY["d"], rad=-0.25)
    _arr(axR, (7.6, 6.0), (7.6, 4.5), color=GRAY["d"], style="-")
    _arr(axR, (7.6, 4.5), (6.6, 5.2), color=GRAY["d"], rad=-0.25)
    axR.text(8.35, 5.5, "操作改变\n后续画面", fontsize=8.5, color=GRAY["d"], va="center")
    _arr(axR, (5.0, 6.4), (5.0, 4.6), color=ROLE_PRIMARY)
    axR.text(4.85, 5.5, "看到画面", ha="right", fontsize=8.5, color=ROLE_PRIMARY)
    axR.text(5, 1.9, "要建模动作条件与反馈；状态在环里", ha="center",
             fontsize=8.5, color=GRAY["d"])
    fig.subplots_adjust(wspace=0.05)
    return save_fig(fig, "fig_t4_6_open_closed.png")


@figure("T4-4", "fig_t4_4_studio.png")
def fig_t4_4_studio():
    fig, ax = plt.subplots(figsize=(11.0, 5.2))
    ax.set_xlim(0, 10); ax.set_ylim(-1.2, 10.2); ax.axis("off")
    ax.text(5, 9.6, "技法×工具挂架：四类技法 × 三把工具", ha="center",
            fontsize=11, fontweight="bold", color=INK)
    cols = ["大板刷\n（Transformer）", "勾线笔\n（U-Net）", "海绵滚轮\n（Mamba 一系）"]
    rows = ["去噪（扩散 SDE）", "直线（流匹配）", "逐词（自回归）", "填空（离散扩散）"]
    cells = [
        ["DiT、Sora", "原始 SD", "—"],
        ["SD3", "—", "—"],
        ["LlamaGen、GPT-4", "—", "—"],
        ["MDLM", "—", "—"],
    ]
    x0, y0, cw, ch = 2.6, 1.0, 2.3, 1.55
    for j, cname in enumerate(cols):
        _box(ax, x0 + j * cw, 7.1, cw - 0.15, 1.4, cname, PURPLE["l"], PURPLE["d"], fs=8.5)
    for i, rname in enumerate(rows):
        y = y0 + (3 - i) * ch
        _box(ax, 0.4, y, 2.0, ch - 0.2, rname, BLUE["l"], BLUE["d"], fs=8.5)
        for j in range(3):
            txt = cells[i][j]
            fc = GRAY["xlight"] if txt == "—" else GREEN["l"]
            ec = GRAY["line"] if txt == "—" else GREEN["d"]
            _box(ax, x0 + j * cw, y, cw - 0.15, ch - 0.2, txt, fc, ec, fs=8)
    ax.text(0.4, -0.9, "技法与工具互不绑定；交叉处是代表模型。\n"
            "— = 暂无代表模型，不等于组合不可行；海绵滚轮为补记、未进主表。",
            fontsize=8.2, color=GRAY["d"], linespacing=1.5)
    return save_fig(fig, "fig_t4_4_studio.png")



# ---------------------------------------------------------------- 批次 B：数据/几何（8 张）

def _gauss_mix_score(x, y, centers, sig, weights=None):
    """混合高斯密度 p 的 score 场：Σ_i 后验_i · (c_i − x)/var_i。"""
    if weights is None:
        weights = np.ones(len(centers))
    weights = np.asarray(weights, dtype=float)
    logits = []
    for (cx, cy), w in zip(centers, weights):
        var = sig ** 2
        logits.append(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * var) + np.log(w))
    L = np.stack(logits)
    L -= L.max(axis=0, keepdims=True)
    post = np.exp(L)
    post /= post.sum(axis=0, keepdims=True)
    ux = np.zeros_like(x); uy = np.zeros_like(y)
    for (cx, cy), p in zip(centers, post):
        ux += p * (cx - x) / sig ** 2
        uy += p * (cy - y) / sig ** 2
    return ux, uy


@figure("10-2", "fig_10_2_double_descent.png")
def fig_10_2_double_descent():
    """双下降曲线：与 assets/§10-体验实验/double_descent.py 同配方（seed 0）重算。"""
    PS = [10, 20, 40, 60, 80, 90, 95, 100, 105, 110, 120, 150, 200, 400, 800]

    def sweep(noise):
        r = np.random.default_rng(0)
        X, Xt = r.normal(0, 1, (100, 800)), r.normal(0, 1, (5000, 800))
        w = np.zeros(800); w[:3] = 1.0
        y = X @ w + noise * r.normal(size=100)
        yt = Xt @ w + noise * r.normal(size=5000)
        out = []
        for p in PS:
            A = X[:, :p]
            b = np.linalg.solve(A.T @ A + 1e-8 * np.eye(p), A.T @ y)
            out.append(float(np.mean((Xt[:, :p] @ b - yt) ** 2)))
        return out

    mse, ctl = sweep(0.3), sweep(0.01)
    assert abs(mse[7] - 35.202) < 0.01 and abs(mse[-1] - 2.713) < 0.01, "与脚本酒方不一致"
    fig, ax = plt.subplots(figsize=(9.0, 5.0))
    ax.plot(PS, mse, "o-", color=ROLE_PRIMARY, lw=1.8, ms=5, label="噪声 0.3（主实验，15 个实测点）")
    ax.plot(PS, ctl, "s--", color=ROLE_WARNING, lw=1.6, ms=4.5, label="噪声 0.01（对照组，尖峰消失）")
    ax.axvline(100, color=GRAY["m"], ls=":", lw=1.2)
    ax.text(103, 30, "维度 = 样本数 100", fontsize=8.5, color=GRAY["d"])
    ax.set_xscale("log")
    ax.set_xlabel("特征维度（容量轴，对数刻度）", fontsize=9.5)
    ax.set_ylabel("测试 MSE", fontsize=9.5)
    ax.grid(color=GRAY["line"], lw=0.6, alpha=0.7)
    ax.legend(fontsize=8.5, frameon=False)
    return save_fig(fig, "fig_10_2_double_descent.png")


def _droplet_image(n=96):
    y, x = np.mgrid[0:1:n * 1j, 0:1:n * 1j]
    pts = np.column_stack([x.ravel(), y.ravel()])
    body = ((x - 0.5) ** 2 + (y - 0.42) ** 2 <= 0.28 ** 2)
    tip = MplPath([(0.5, 0.96), (0.24, 0.44), (0.76, 0.44)]).contains_points(pts).reshape(n, n)
    img = np.where(body | tip, 1.0, -0.6)
    return (img - img.mean()) / img.std()


@figure("T1-1", "fig_t1_1_ink.png")
def fig_t1_1_ink():
    img = _droplet_image()
    ks = [0.0, 0.30, 0.55, 1.0]
    labels = ["第 0 步：清晰", "第 1 步：泛起细颗粒", "第 100 步：勉强看出轮廓", "第 1000 步：只剩雪花点"]
    rng = np.random.default_rng(11)
    fig, axes = plt.subplots(1, 4, figsize=(11.4, 3.6))
    for ax, k, lab in zip(axes, ks, labels):
        eps = rng.normal(size=img.shape)
        xt = (1 - k) * img + k * eps
        ax.imshow(xt, cmap="gray", vmin=-2.6, vmax=2.6, origin="lower")
        ax.set_title(lab, fontsize=9, color=INK)
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_color(GRAY["line"])
    fig.text(0.5, 0.02, "加噪不是模糊（模糊是卷积）；是一勺勺撒随机数（示意）",
             ha="center", fontsize=9, color=GRAY["d"])
    fig.subplots_adjust(wspace=0.06, bottom=0.14)
    return save_fig(fig, "fig_t1_1_ink.png")


@figure("T1-4", "fig_t1_4_peaks.png")
def fig_t1_4_peaks():
    rng = np.random.default_rng(3)
    n = 260
    half = rng.normal(0, 0.5, (n // 2, 2))
    pts = np.vstack([half + [2, 2], -half - [2, 2]])
    schedule = [(0, 1.0, 0.0), (1, 0.61, 0.79), (5, 0.08, 0.996), (50, 0.0, 1.0)]
    fig, axes = plt.subplots(1, 4, figsize=(11.6, 3.4))
    for ax, (t, a, s) in zip(axes, schedule):
        eps = rng.normal(size=pts.shape)
        p = a * pts + s * eps
        ax.scatter(p[:, 0], p[:, 1], s=12, color=ROLE_PRIMARY, alpha=0.55, lw=0)
        ax.set_xlim(-4.6, 4.6); ax.set_ylim(-4.6, 4.6)
        ax.set_aspect("equal")
        ax.set_title(f"t = {t}", fontsize=9, color=INK)
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_color(GRAY["line"])
    fig.text(0.5, 0.03, "同一设定（两簇、标准差 0.5）：两峰被抹成一个圆斑（与正文玩具同设定）",
             ha="center", fontsize=9, color=GRAY["d"])
    fig.subplots_adjust(wspace=0.08, bottom=0.16)
    return save_fig(fig, "fig_t1_4_peaks.png")


@figure("T1-5", "fig_t1_5_manifold.png")
def fig_t1_5_manifold():
    fig, ax = plt.subplots(figsize=(9.6, 4.6))
    x = np.linspace(0.4, 9.6, 300)
    yc = 2.4 + 1.1 * np.sin(0.75 * x)
    ax.fill_between(x, yc - 0.55, yc + 0.55, color=BLUE["l"], edgecolor=BLUE["d"], lw=1.2)
    rng = np.random.default_rng(5)
    xi = np.linspace(0.8, 9.2, 26)
    ax.scatter(xi, 2.4 + 1.1 * np.sin(0.75 * xi) + rng.normal(0, 0.16, xi.size),
               s=16, color=ROLE_PRIMARY, alpha=0.75, lw=0)
    ax.plot([2.4, 3.05], [6.0, 3.35], color=ROLE_DANGER, lw=1.6)
    ax.plot([2.4], [6.0], "o", color=ROLE_DANGER, ms=6)
    ax.text(2.15, 6.35, "不在带上的随机点", fontsize=8.5, color=ROLE_DANGER)
    ax.text(6.3, 4.35, "真实图片只占一小条带（数据流形）", fontsize=9, color=BLUE["d"])
    ax.text(6.3, 0.9, "箭头只要在带附近指得对，就够把噪声引回家", fontsize=8.5, color=GRAY["d"])
    ax.set_xlim(0, 10); ax.set_ylim(0, 7.2); ax.axis("off")
    return save_fig(fig, "fig_t1_5_manifold.png")


@figure("T1-6", "fig_t1_6_field.png")
def fig_t1_6_field():
    centers = [(2.6, 2.6), (-2.2, -2.2)]
    weights = [0.7, 0.3]
    gx, gy = np.meshgrid(np.linspace(-5, 5, 22), np.linspace(-5, 5, 22))
    sx, sy = _gauss_mix_score(gx, gy, centers, 0.9, weights)
    fx = np.linspace(-5, 5, 240)
    FY, FX = np.meshgrid(np.linspace(-5, 5, 240), fx)
    dens = np.zeros_like(FX)
    for (cx, cy), wt in zip(centers, weights):
        dens += wt * np.exp(-((FX - cx) ** 2 + (FY - cy) ** 2) / (2 * 0.9 ** 2))
    fig, ax = plt.subplots(figsize=(6.6, 5.6))
    ax.contour(FX, FY, dens, levels=8, colors=GRAY["m"], linewidths=0.8)
    ax.quiver(gx, gy, sx, sy, color=ROLE_PRIMARY, alpha=0.9)
    for i, (cx, cy) in enumerate(centers, 1):
        ax.plot([cx], [cy], "o", color=ROLE_WARNING, ms=6)
        ax.text(cx + 0.25, cy + 0.25, f"峰 {i}", fontsize=8, color=ROLE_WARNING)
    ax.set_xlabel("第一维", fontsize=9); ax.set_ylabel("第二维", fontsize=9)
    ax.set_title("密度分数：等高线与向量场（双峰玩具）", fontsize=10)
    ax.set_aspect("equal")
    for sp in ax.spines.values():
        sp.set_color(GRAY["line"])
    return save_fig(fig, "fig_t1_6_field.png")


@figure("T1-7", "fig_t1_7_two_sigmas.png")
def fig_t1_7_two_sigmas():
    # 非对称权重（0.7／0.3）让“重心 ≠ 任何一峰”，方向差才读得出来；箭头单位化后对比方向。
    centers = [(2.6, 2.6), (-2.2, -2.2)]
    weights = [0.7, 0.3]
    com = (weights[0] * centers[0][0] + weights[1] * centers[1][0],
           weights[0] * centers[0][1] + weights[1] * centers[1][1])
    gx, gy = np.meshgrid(np.linspace(-5, 5, 16), np.linspace(-5, 5, 16))
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 5.2))
    for ax, sig, title in [(axes[0], 3.0, "σ = 3.0：方向≈指向整体重心（粗略）"),
                           (axes[1], 0.3, "σ = 0.3：方向≈指向最近的数据峰（精细）")]:
        sx, sy = _gauss_mix_score(gx, gy, centers, sig, weights)
        n = np.hypot(sx, sy); n[n == 0] = 1
        ax.quiver(gx, gy, sx / n, sy / n, color=ROLE_PRIMARY, alpha=0.9)
        for idx, ((cx, cy), w) in enumerate(zip(centers, weights), 1):
            ax.plot([cx], [cy], "o", color=ROLE_WARNING, ms=7 + 4 * w)
            ax.text(cx + 0.2, cy + 0.2, f"峰 {idx}", fontsize=8, color=ROLE_WARNING)
        ax.plot([com[0]], [com[1]], "*", color=ROLE_PURPLE, ms=14)
        ax.text(com[0] + 0.25, com[1] + 0.15, "整体重心", fontsize=8, color=ROLE_PURPLE)
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(title, fontsize=10)
        ax.set_aspect("equal")
        for sp in ax.spines.values():
            sp.set_color(GRAY["line"])
    fig.subplots_adjust(wspace=0.08)
    return save_fig(fig, "fig_t1_7_two_sigmas.png")


@figure("T1-8", "fig_t1_8_arrows.png")
def fig_t1_8_arrows():
    fig, ax = plt.subplots(figsize=(8.6, 5.0))
    rng = np.random.default_rng(9)
    x = np.linspace(0.6, 7.4, 160)
    yc = 2.2 + 0.9 * np.sin(0.8 * x)
    ax.plot(x, yc, color=BLUE["m"], lw=1.2, alpha=0.8)
    ax.scatter(x[::5] + rng.normal(0, 0.05, x[::5].size), yc[::5] + rng.normal(0, 0.12, x[::5].size),
               s=14, color=ROLE_PRIMARY, alpha=0.55, lw=0)
    xi, yi = 3.0, 5.4
    xh, yh = 3.0, 2.85
    ax.plot([xi], [yi], "o", color=ROLE_DANGER, ms=7)
    ax.plot([xh], [yh], "o", color=ROLE_SUCCESS, ms=7)
    _arr(ax, (xi, yi), (xh, yh), color=ROLE_PRIMARY, lw=2.6)
    _arr(ax, (xi, yi), (xi, 0.25), color=ROLE_PURPLE, lw=2.2, ls=(0, (5, 3)))
    ax.text(3.2, 5.6, "噪声观测 x_t", fontsize=9, color=ROLE_DANGER)
    ax.text(3.2, 2.5, "去噪估计（后验均值）", fontsize=9, color=ROLE_SUCCESS)
    ax.text(1.1, 4.3, "去噪方向", fontsize=8.5, color=ROLE_PRIMARY)
    ax.text(0.55, 0.5, "密度分数方向（更长，差 1/σ_t²）", fontsize=8.5, color=ROLE_PURPLE)
    ax.set_xlim(0, 8); ax.set_ylim(-0.6, 6.8); ax.axis("off")
    return save_fig(fig, "fig_t1_8_arrows.png")


@figure("T1-9", "fig_t1_9_noise_vs_score.png")
def fig_t1_9_noise_vs_score():
    centers = [(2.0, 2.0), (-2.0, -2.0)]
    gx, gy = np.meshgrid(np.linspace(-4.5, 4.5, 15), np.linspace(-4.5, 4.5, 15))
    sx, sy = _gauss_mix_score(gx, gy, centers, 1.0)
    st = 0.7
    fig, ax = plt.subplots(figsize=(6.8, 5.6))
    ax.quiver(gx, gy, sx, sy, color=ROLE_PRIMARY, alpha=0.9, label="密度分数 s_θ")
    ax.quiver(gx, gy, -st * sx, -st * sy, color=ROLE_WARNING, alpha=0.55, label="预测噪声 ε_θ = −σ_t·s_θ")
    for cx, cy in centers:
        ax.plot([cx], [cy], "o", color=GRAY["d"], ms=6)
    ax.set_title("预测噪声与预测密度分数：同一信息，差一个缩放", fontsize=10)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_aspect("equal")
    ax.legend(fontsize=8.5, frameon=False, loc="upper right")
    for sp in ax.spines.values():
        sp.set_color(GRAY["line"])
    return save_fig(fig, "fig_t1_9_noise_vs_score.png")


# ---------------------------------------------------------------- 批次 C：对比/序列（3 张）

@figure("T1-3", "fig_t1_3_gauss.png")
def fig_t1_3_gauss():
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(11.0, 4.3))
    x = np.linspace(-6, 7, 500)
    g1 = np.exp(-((x - 0.4) ** 2) / (2 * 1.0 ** 2))
    g2 = np.exp(-((x - 2.8) ** 2) / (2 * 0.6 ** 2))
    gs = np.exp(-((x - 1.36) ** 2) / (2 * (1.0 ** 2 + 0.6 ** 2)))
    axL.plot(x, g1 / g1.max(), color=ROLE_PRIMARY, lw=1.6, label="两个独立高斯")
    axL.plot(x, g2 / g2.max(), color=ROLE_PRIMARY, lw=1.6)
    axL.plot(x, gs / gs.max(), color=ROLE_WARNING, lw=2.2, label="相加之后：还是高斯")
    axL.set_title("理由一：可处理性（闭式跳步全靠它）", fontsize=10)
    axL.legend(fontsize=8.5, frameon=False)
    axL.set_yticks([]); axL.set_xticks([])
    for sp in axL.spines.values():
        sp.set_color(GRAY["line"])
    x2 = np.linspace(-4, 4, 500)
    gauss = np.exp(-x2 ** 2 / 2)
    b = np.sqrt(0.5)
    lap = np.exp(-np.abs(x2) / b)
    axR.plot(x2, gauss / gauss.max(), color=ROLE_PRIMARY, lw=2.0, label="高斯（方差 = 1）")
    axR.plot(x2, lap / lap.max(), color=GRAY["m"], lw=1.6, ls="--", label="更尖的分布（同方差）")
    axR.set_title("理由二：最大熵（约束下最“不偏心”）", fontsize=10)
    axR.legend(fontsize=8.5, frameon=False)
    axR.set_yticks([]); axR.set_xticks([])
    for sp in axR.spines.values():
        sp.set_color(GRAY["line"])
    fig.subplots_adjust(wspace=0.08)
    return save_fig(fig, "fig_t1_3_gauss.png")


@figure("T4-1", "fig_t4_1_cfg_extrapolation.png")
def fig_t4_1_cfg_extrapolation():
    fig, ax = plt.subplots(figsize=(8.8, 5.4))
    ax.add_patch(FancyBboxPatch((-0.35, -0.5), 2.0, 2.2, boxstyle="round,pad=0.06",
                 fc=GRAY["l"], ec=GRAY["line"], lw=1.2, zorder=0))
    ax.text(0.65, 2.4, "训练分布典型区", fontsize=8.5, color=GRAY["d"], ha="center")
    u = (1.0, 0.0)
    for w, col in [(1, ROLE_SUCCESS), (3, ROLE_PRIMARY), (7.5, ROLE_PRIMARY), (10, ROLE_DANGER)]:
        tip = (u[0], w)
        _arr(ax, (0, 0), tip, color=col, lw=1.8)
        ax.text(u[0] + 0.12, w, f"w = {w}", fontsize=9, color=col)
    ax.plot([u[0]], [u[1]], "o", color=INK, ms=6)
    ax.text(u[0], u[1] - 0.42, "ε_unc（无条件预测）", fontsize=8.5, color=INK, ha="center")
    ax.text(-0.7, 1.45, "w=1 的终点即 ε_cond（不是“无引导”）；w>1 是外推", fontsize=8.5, color=ROLE_SUCCESS)
    ax.set_xlim(-0.8, 2.6); ax.set_ylim(-0.8, 11.0)
    ax.set_xlabel("第一维：无条件预测方向 ε_unc", fontsize=9)
    ax.set_ylabel("第二维：条件修正方向（ε_cond − ε_unc 的倍数）", fontsize=9)
    ax.set_title("CFG 外推：w 调大 = 沿条件方向走出去", fontsize=10)
    ax.grid(color=GRAY["line"], lw=0.6, alpha=0.6)
    return save_fig(fig, "fig_t4_1_cfg_extrapolation.png")


@figure("T4-5", "fig_t4_5_mask.png")
def fig_t4_5_mask():
    words = ["猫", "坐", "在", "窗台", "上"]
    steps = [
        ("第 0 步：全文完好", [True] * 5),
        ("第 1 步：两个词被遮", [True, False, True, False, True]),
        ("第 2 步：只剩骨架", [False] * 5),
        ("第 3 步：反向填回第一个词", [True, False, False, False, False]),
    ]
    fig, axes = plt.subplots(1, 4, figsize=(11.6, 3.0))
    for ax, (title, vis) in zip(axes, steps):
        ax.set_xlim(0, 5); ax.set_ylim(0, 3); ax.axis("off")
        ax.set_title(title, fontsize=9, color=INK)
        for i, wtxt in enumerate(words):
            x = 0.15 + i * 0.95
            if vis[i]:
                _box(ax, x, 1.0, 0.8, 1.0, wtxt, BLUE["l"], BLUE["d"], fs=10)
            else:
                _box(ax, x, 1.0, 0.8, 1.0, "▢", GRAY["l"], GRAY["l"], fs=10)
    fig.text(0.5, 0.04, "前向：越遮越多；反向：一步步填回来（先填最确定的空）",
             ha="center", fontsize=8.5, color=GRAY["d"])
    fig.subplots_adjust(wspace=0.05, bottom=0.2)
    return save_fig(fig, "fig_t4_5_mask.png")



# ---------------------------------------------------------------- 增量三张（2026-10-14）

@figure("7-1", "fig_7_1_rag_chain.png")
def fig_7_1_rag_chain():
    steps = [
        ("① 切块入库", "文档切成小块\n编码进向量库"),
        ("② 向量检索", "问题变向量\n比余弦远近"),
        ("③ 重排", "初检一批候选\n精排留最相关"),
        ("④ 写进检索内容格", "片段按顺序装好\n连出处一起"),
        ("⑤ 带引用作答", "答案附出处\n查不到就明说"),
    ]
    fig, ax = plt.subplots(figsize=(11.8, 4.0))
    ax.set_xlim(0, 11.8); ax.set_ylim(0, 6.2); ax.axis("off")
    w, gap = 2.02, 0.36
    for i, (name, sub) in enumerate(steps):
        x = 0.25 + i * (w + gap)
        _box(ax, x, 3.4, w, 1.5, name, BLUE["l"] if i % 2 == 0 else BLUE["xl"],
             BLUE["d"], fs=9)
        ax.text(x + w / 2, 2.75, sub, ha="center", va="top", fontsize=8, color=GRAY["d"])
        if i < 4:
            _arr(ax, (x + w + 0.03, 4.15), (x + w + gap - 0.03, 4.15), color=GRAY["d"])
    ax.text(5.9, 5.6, "先检索，再作答：把“装不下、装不起”的部分移出上下文",
            ha="center", fontsize=10, fontweight="bold", color=INK)
    ax.text(5.9, 0.9, "索引更新、权限、召回评估是这条链的工程账（§16）；引用可核查的价值在 §14",
            ha="center", fontsize=8.5, color=GRAY["d"])
    return save_fig(fig, "fig_7_1_rag_chain.png")


@figure("10-1", "fig_10_1_map.png")
def fig_10_1_map():
    qs = [("反常", "§10"), ("凭什么", "§11"), ("可预测", "§12"), ("内部", "§13"), ("边界", "§14")]
    fig, ax = plt.subplots(figsize=(11.2, 4.6))
    ax.set_xlim(0, 11.2); ax.set_ylim(0, 7.0); ax.axis("off")
    ax.text(5.6, 6.5, "规律篇五问：先从反常开始", ha="center", fontsize=11,
            fontweight="bold", color=INK)
    w, gap = 1.85, 0.42
    for i, (name, sec) in enumerate(qs):
        x = 0.35 + i * (w + gap)
        fc = GREEN["l"] if i == 0 else BLUE["l"]
        ec = GREEN["d"] if i == 0 else BLUE["d"]
        _box(ax, x, 3.3, w, 1.2, name, fc, ec, fs=10)
        ax.text(x + w / 2, 2.95, sec, ha="center", va="top", fontsize=8.5, color=GRAY["d"])
        if i < 4:
            _arr(ax, (x + w + 0.04, 3.9), (x + w + gap - 0.04, 3.9), color=GRAY["d"])
    subs = ["双下降", "grokking", "涌现"]
    for j, sx in enumerate(subs):
        _box(ax, 0.35 + j * 0.86, 0.9, 0.8, 0.75, sx, ORANGE["l"], ORANGE["d"], fs=7)
    _arr(ax, (0.35 + 1.95 / 2, 3.3), (0.35 + 1.95 / 2, 1.68), color=ROLE_WARNING)
    ax.text(0.35 + 1.95 / 2, 0.35, "第一问下挂三个“不该发生却发生”的现象",
            ha="center", fontsize=8.5, color=GRAY["d"])
    ax.text(7.2, 0.95, "本章只答第一问；其余四问，一章一问", fontsize=8.5, color=GRAY["d"])
    return save_fig(fig, "fig_10_1_map.png")


@figure("13-1", "fig_13_1_tests.png")
def fig_13_1_tests():
    fig, ax = plt.subplots(figsize=(11.4, 4.6))
    ax.set_xlim(0, 11.4); ax.set_ylim(0, 7.0); ax.axis("off")
    ax.text(5.7, 6.5, "解释的三道检验：全过才算解释", ha="center", fontsize=11,
            fontweight="bold", color=INK)
    _box(ax, 0.3, 3.6, 1.7, 1.5, "观测到线索", GRAY["l"], GRAY["d"], fs=9.5)
    gates = [("① 独立数据复现", "换数据、换模型，它还在吗"),
             ("② 干预看行为", "改变特征，行为是否按预测变"),
             ("③ 声明失效条件", "把工具的假设与边界说清楚")]
    w, gap = 2.15, 0.45
    for i, (name, sub) in enumerate(gates):
        x = 2.4 + i * (w + gap)
        _box(ax, x, 3.6, w, 1.5, name, BLUE["l"], BLUE["d"], fs=8.5)
        ax.text(x + w / 2, 3.15, sub, ha="center", va="top", fontsize=7.5, color=GRAY["d"])
        if i == 0:
            _arr(ax, (2.0, 4.35), (x, 4.35), color=GRAY["d"])
        if i < 2:
            _arr(ax, (x + w + 0.04, 4.35), (x + w + gap - 0.04, 4.35), color=GRAY["d"])
    _box(ax, 10.1, 3.6, 1.05, 1.5, "解释", GREEN["l"], GREEN["d"], fs=10)
    _arr(ax, (2.4 + 2 * (w + gap) + w + 0.04, 4.35), (10.1, 4.35), color=ROLE_SUCCESS)
    gate_centers = [2.4 + i * (w + gap) + w / 2 for i in range(3)]
    rail_y = 2.15
    for cx in gate_centers:
        _arr(ax, (cx, 3.6), (cx, rail_y), color=ROLE_DANGER, lw=1.2,
             style="-", ls=(0, (4, 3)))
    _arr(ax, (gate_centers[-1], rail_y), (1.15, rail_y), color=ROLE_DANGER, style="-")
    _arr(ax, (1.15, rail_y), (1.15, 3.6), color=ROLE_DANGER)
    ax.text(3.3, 1.55, "任一道断了 → 退回标“线索”", fontsize=9, color=ROLE_DANGER)
    ax.text(0.3, 0.7, "起点不是“找到了什么”，而是“观测到线索”；解释要用证据换。",
            fontsize=8.5, color=GRAY["d"])
    return save_fig(fig, "fig_13_1_tests.png")



# ---------------------------------------------------------------- 新增 P0/P1：机制与曲线

@figure("4-1", "fig_4_1_backprop.png")
def fig_4_1_backprop():
    fig, ax = plt.subplots(figsize=(12.0, 6.2))
    ax.set_xlim(0, 12); ax.set_ylim(0, 7); ax.axis("off")
    ax.text(6.0, 6.7, "反向传播：前向装数据，反向装责任", ha="center",
            fontsize=11, fontweight="bold", color=INK)
    ax.text(0.2, 5.95, "前向：数据 →", fontsize=8.5, color=GRAY["d"])
    ax.text(0.2, 3.25, "反向：责任 ←", fontsize=8.5, color=GRAY["d"])
    # 前向
    _box(ax, 0.2, 4.6, 1.3, 1.0, "x\n[2, 3]", GRAY["l"], GRAY["d"], fs=9)
    _box(ax, 1.9, 4.6, 2.2, 1.0, "z = Wx + b\n[9, 19, 29]", BLUE["l"], BLUE["d"], fs=8.5)
    _box(ax, 4.5, 4.6, 2.0, 1.0, "h = ReLU(z)\n[9, 19, 29]", GREEN["l"], GREEN["d"], fs=8.5)
    _box(ax, 6.9, 4.6, 2.1, 1.0, r"$\hat{y}$ = W_out·h + c" "\n135", BLUE["l"], BLUE["d"], fs=8.5)
    _box(ax, 9.4, 4.6, 1.8, 1.0, "损失\n½(135−10)²", RED["l"], RED["d"], fs=8.5)
    for x1, x2, lab in [(1.5, 1.9, "W, b"), (4.1, 4.5, "ReLU"),
                        (6.5, 6.9, "W_out, c"), (9.0, 9.4, "MSE")]:
        _arr(ax, (x1, 5.1), (x2, 5.1), color=GRAY["d"])
        ax.text((x1 + x2) / 2, 5.78, lab, ha="center", fontsize=7.5, color=GRAY["d"])
    # 反向
    _box(ax, 9.3, 1.7, 2.0, 1.0, r"dL/d$\hat{y}$ = 125", ORANGE["l"], ORANGE["d"], fs=8.5)
    _box(ax, 6.8, 1.7, 2.0, 1.0, "dL/dh\n[125, 250, 375]", ORANGE["l"], ORANGE["d"], fs=8)
    _box(ax, 4.4, 1.7, 2.0, 1.0, "dL/dz\n[125, 250, 375]", ORANGE["l"], ORANGE["d"], fs=8)
    _box(ax, 0.3, 1.5, 3.4, 1.5, "dW = x^T · dL/dz\n[[250, 375],\n [500, 750],\n [750, 1125]]",
         ORANGE["l"], ORANGE["d"], fs=7.5)
    _arr(ax, (10.3, 4.6), (10.3, 2.7), color=ROLE_WARNING, lw=1.4)
    ax.text(10.45, 3.55, r"$\delta\hat{y}$=125", fontsize=7.5, color=ROLE_WARNING)
    _arr(ax, (7.95, 4.6), (7.8, 2.7), color=ROLE_WARNING, lw=1.4)
    ax.text(8.05, 3.7, "×W_out", fontsize=7.5, color=ROLE_WARNING)
    _arr(ax, (5.5, 4.6), (5.4, 2.7), color=ROLE_WARNING, lw=1.4)
    ax.text(5.55, 3.7, "×ReLU′", fontsize=7.5, color=ROLE_WARNING)
    _arr(ax, (4.4, 1.95), (3.7, 2.45), color=ROLE_WARNING, lw=1.4, rad=-0.1)
    ax.text(3.95, 2.8, "×x → 外积", fontsize=7.5, color=ROLE_WARNING)
    ax.text(5.4, 0.45, "375 = 125 × 3 × 1：责任看输出权重 W_out，不看 h3=29 的大小",
            ha="center", fontsize=8.8, color=ROLE_DANGER)
    return save_fig(fig, "fig_4_1_backprop.png")


@figure("5-1", "fig_5_1_attention.png")
def fig_5_1_attention():
    fig, ax = plt.subplots(figsize=(12.0, 5.8))
    ax.set_xlim(0, 12); ax.set_ylim(0, 7); ax.axis("off")
    ax.text(6.0, 6.6, "注意力：投影—打分—归一—取回", ha="center",
            fontsize=11, fontweight="bold", color=INK)
    _box(ax, 0.2, 3.0, 1.6, 1.2, "X\n3×4", GRAY["l"], GRAY["d"], fs=10)
    _box(ax, 2.4, 4.8, 1.7, 0.9, "Q = XW_Q\n3×2", BLUE["l"], BLUE["d"], fs=8.5)
    _box(ax, 2.4, 3.4, 1.7, 0.9, "K = XW_K\n3×2", GREEN["l"], GREEN["d"], fs=8.5)
    _box(ax, 2.4, 2.0, 1.7, 0.9, "V = XW_V\n3×2", ORANGE["l"], ORANGE["d"], fs=8.5)
    for y, lab in [(5.25, "×W_Q"), (3.85, "×W_K"), (2.45, "×W_V")]:
        _arr(ax, (1.8, 3.6), (2.4, y), color=GRAY["d"])
        ax.text(2.05, (3.6 + y) / 2 + 0.12, lab, fontsize=7.2, color=GRAY["d"], ha="right")
    _box(ax, 4.7, 3.8, 2.0, 0.9, "S = QK^T/√d\n3×3", GRAY["l"], GRAY["d"], fs=8.5)
    _arr(ax, (4.1, 5.25), (4.7, 4.45), color=BLUE["d"])
    _arr(ax, (4.1, 3.85), (4.7, 4.1), color=GREEN["d"])
    ax.text(4.42, 4.95, "打分", fontsize=7.2, color=GRAY["d"])
    _box(ax, 7.1, 3.8, 2.0, 0.9, "A = softmax(S)\n每行和 = 1", PURPLE["l"], PURPLE["d"], fs=8.5)
    _arr(ax, (6.7, 4.25), (7.1, 4.25), color=GRAY["d"])
    ax.text(8.1, 3.5, "第一行：0.134 / 0.281 / 0.585", ha="center",
            fontsize=7.2, color=PURPLE["d"])
    _box(ax, 9.7, 1.9, 2.0, 0.9, "O = AV\n3×2", BLUE["l"], BLUE["d"], fs=9)
    _arr(ax, (8.1, 3.8), (10.2, 2.8), color=PURPLE["d"], rad=-0.1)
    _arr(ax, (4.1, 2.45), (9.7, 2.35), color=ORANGE["d"], rad=0.0)
    ax.text(6.9, 2.05, "加权取回", fontsize=7.2, color=ORANGE["d"])
    ax.text(10.7, 1.55, "第一行：1.761 / 1.561", ha="center", fontsize=7.2, color=BLUE["d"])
    ax.text(0.3, 0.7, "Q 负责提问；K 负责报专长；V 负责给建议", fontsize=8.5, color=GRAY["d"])
    return save_fig(fig, "fig_5_1_attention.png")


@figure("8-1", "fig_8_1_svd_lora.png")
def fig_8_1_svd_lora():
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(12.0, 5.2))
    for ax in (axL, axR):
        ax.set_xlim(0, 6.5); ax.set_ylim(0, 5.6); ax.axis("off")
    axL.text(3.25, 5.15, "SVD：旋转—拉伸—旋转", ha="center", fontsize=11,
             fontweight="bold", color=INK)
    _box(axL, 0.2, 3.5, 1.2, 1.0, "A\n2×3", GRAY["l"], GRAY["d"], fs=9)
    axL.text(1.55, 4.0, "=", fontsize=12, color=INK, va="center")
    _box(axL, 1.8, 3.5, 1.1, 1.0, "U\n2×2", BLUE["l"], BLUE["d"], fs=9)
    axL.text(3.05, 4.0, "×", fontsize=12, color=INK, va="center")
    _box(axL, 3.3, 3.5, 1.2, 1.0, "Σ\n2×3", GREEN["l"], GREEN["d"], fs=9)
    axL.text(4.65, 4.0, "×", fontsize=12, color=INK, va="center")
    _box(axL, 4.9, 3.5, 1.3, 1.0, "V^T\n3×3", PURPLE["l"], PURPLE["d"], fs=9)
    axL.text(0.3, 2.55, "只留 σ1 → A1；丢掉 σ2，相对误差 56.6%", fontsize=8.8, color=GRAY["d"])
    axL.text(0.3, 1.95, "3.193 与 2.193 挨得近，截断本来就亏；\n自然矩阵的谱衰减更快，三五项就能占九成能量。",
             fontsize=8.3, color=GRAY["d"], linespacing=1.5)
    axL.add_patch(plt.Rectangle((0.4, 0.2), 0.45, 1.2, color=BLUE["m"]))
    axL.add_patch(plt.Rectangle((1.05, 0.2), 0.45, 0.82, color=GRAY["m"]))
    axL.text(0.62, 1.5, "σ1 3.193", ha="center", fontsize=8.0, color=BLUE["d"])
    axL.text(1.27, 1.12, "σ2 2.193", ha="center", fontsize=8.0, color=GRAY["d"])
    axL.text(1.8, 0.7, "截断 k=1：留 68% 能量", fontsize=8.5, color=GRAY["d"])
    axR.text(3.25, 5.15, "LoRA：冻结 W0，只训 BA", ha="center", fontsize=11,
             fontweight="bold", color=INK)
    _box(axR, 0.2, 2.9, 1.8, 1.2, "W0\nd×d\n冻结", GRAY["l"], GRAY["d"], fs=8.5)
    _box(axR, 2.6, 3.5, 1.3, 0.8, "B\nd×r", BLUE["l"], BLUE["d"], fs=8.5)
    _box(axR, 4.2, 3.5, 1.3, 0.8, "A\nr×d", GREEN["l"], GREEN["d"], fs=8.5)
    axR.text(4.0, 3.9, "×", fontsize=12, color=INK, va="center")
    _box(axR, 3.2, 2.2, 1.5, 0.8, "BA\nd×d", ORANGE["l"], ORANGE["d"], fs=8.5)
    _box(axR, 3.0, 0.8, 1.9, 0.9, "W = W0 + BA\nd×d", PURPLE["l"], PURPLE["d"], fs=8.5)
    _arr(axR, (2.0, 3.1), (3.05, 1.7), color=GRAY["d"], rad=-0.2)
    _arr(axR, (3.95, 3.5), (3.95, 3.0), color=ROLE_WARNING)
    _arr(axR, (4.0, 2.2), (4.0, 1.7), color=ROLE_WARNING)
    axR.text(0.3, 1.75, "参数 d² → 2dr", fontsize=8.8, color=GRAY["d"])
    axR.text(0.3, 1.35, "d=4096, r=4：512×", fontsize=8.8, color=GRAY["d"])
    axR.text(0.3, 0.95, "训练只动 B/A；\n推理可合并回 W0", fontsize=8.3, color=GRAY["d"],
             linespacing=1.4)
    fig.subplots_adjust(wspace=0.08)
    return save_fig(fig, "fig_8_1_svd_lora.png")


@figure("12-1", "fig_12_1_scaling.png")
def fig_12_1_scaling():
    params = np.array([8, 16, 32, 64, 128, 256, 512, 1024], dtype=float)
    loss = np.array([0.538, 0.379, 0.274, 0.212, 0.169, 0.139, 0.120, 0.111])
    floor = 0.09
    coef = np.polyfit(np.log10(params[:4]), np.log10(loss[:4] - floor), 1)
    xx = np.logspace(np.log10(8), np.log10(1024), 100)
    yy = 10 ** coef[1] * xx ** coef[0] + floor
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(12.0, 4.6))
    axL.plot(params, loss, "o", color=ROLE_PRIMARY, ms=5, label="实测")
    axL.plot(xx, yy, "-", color=ROLE_PRIMARY, lw=1.6,
             label=f"前四点拟合：α={-coef[0]:.2f}")
    axL.axhline(floor, color=GRAY["m"], ls="--", lw=1.0, label="不可约损失 0.09")
    axL.set_xscale("log"); axL.set_yscale("log")
    axL.set_xlabel("参数量（对数）"); axL.set_ylabel("测试损失（对数）")
    axL.set_title("幂律：前四点拟合，后四点外推", fontsize=10)
    axL.legend(fontsize=8, loc="upper right")
    axL.grid(alpha=0.25, lw=0.6)
    axL.annotate("外推误差 ≤2.4%", xy=(512, 0.12), xytext=(180, 0.28),
                 fontsize=8, color=ROLE_DANGER,
                 arrowprops=dict(arrowstyle="-|>", color=ROLE_DANGER, lw=0.9))
    p2 = np.array([32, 64, 128, 192, 256, 512])
    l2 = np.array([0.297, 0.236, 0.205, 0.202, 0.222, 0.351])
    axR.plot(p2, l2, "o-", color=ROLE_WARNING, lw=1.6, ms=5)
    axR.axvspan(128, 192, color=GREEN["l"], alpha=0.7)
    axR.annotate("最低点 128–192", xy=(160, 0.202), xytext=(245, 0.27),
                 fontsize=8, color=GREEN["d"],
                 arrowprops=dict(arrowstyle="-|>", color=GREEN["d"], lw=0.9))
    axR.text(34, 0.315, "太小：欠拟合", fontsize=7.5, color=GRAY["d"])
    axR.text(505, 0.325, "太大：连噪声一起学", fontsize=7.5, color=GRAY["d"], ha="right")
    axR.set_xlabel("参数量"); axR.set_ylabel("测试损失")
    axR.set_title("Chinchilla：固定 800 样本的 U 形", fontsize=10)
    axR.grid(alpha=0.25, lw=0.6)
    fig.subplots_adjust(wspace=0.25)
    return save_fig(fig, "fig_12_1_scaling.png")


@figure("T2-1", "fig_t2_1_reverse_sde.png")
def fig_t2_1_reverse_sde():
    t = np.linspace(0, 1, 90)

    def wavy(start, end, amp, phase):
        base = start + (end - start) * t[:, None]
        dev = np.stack([np.sin(2 * np.pi * t + phase),
                        np.cos(2 * np.pi * t + phase)], axis=1)
        return base + amp * np.sin(np.pi * t)[:, None] * dev

    fig, (axL, axR) = plt.subplots(1, 2, figsize=(9.8, 3.6))
    for ax in (axL, axR):
        ax.set_xlim(0, 8); ax.set_ylim(1.4, 4.8); ax.axis("off")
    data = np.array([1.2, 3.0]); noise = np.array([6.8, 3.0])
    axL.text(4.0, 4.55, "前向：数据 → 噪声", ha="center", fontsize=10.5,
             fontweight="bold", color=INK)
    for phase in np.linspace(0, 2 * np.pi, 5, endpoint=False):
        path = wavy(data, noise, 0.32, phase)
        axL.plot(path[:, 0], path[:, 1], color=GRAY["m"], lw=1.0, alpha=0.55)
    axL.scatter([data[0]], [data[1]], color=ROLE_SUCCESS, s=50, zorder=4)
    axL.scatter([noise[0]], [noise[1]], color=GRAY["d"], s=50, zorder=4)
    axL.text(data[0], data[1] - 0.45, "数据", ha="center", fontsize=8, color=ROLE_SUCCESS)
    axL.text(noise[0], noise[1] - 0.45, "噪声", ha="center", fontsize=8, color=GRAY["d"])
    axL.text(4.0, 1.6, "多次加噪：同一个起点也走出不同路径", ha="center",
             fontsize=8, color=GRAY["d"])
    axR.text(4.0, 4.55, "反向：噪声 → 数据", ha="center", fontsize=10.5,
             fontweight="bold", color=INK)
    for phase in np.linspace(0, 2 * np.pi, 4, endpoint=False):
        path = wavy(noise, data, 0.32, phase)
        axR.plot(path[:, 0], path[:, 1], color=ROLE_WARNING, lw=1.0, alpha=0.55)
    ode = noise + (data - noise) * t[:, None]
    ode[:, 1] += 0.42 * np.sin(np.pi * t)
    axR.plot(ode[:, 0], ode[:, 1], color=ROLE_PRIMARY, lw=2.2)
    axR.scatter([noise[0]], [noise[1]], color=GRAY["d"], s=50, zorder=4)
    axR.scatter([data[0]], [data[1]], color=ROLE_SUCCESS, s=50, zorder=4)
    axR.text(noise[0], noise[1] - 0.45, "同一起点", ha="center", fontsize=8, color=GRAY["d"])
    axR.text(data[0], data[1] - 0.45, "数据", ha="center", fontsize=8, color=ROLE_SUCCESS)
    axR.text(4.0, 1.6, "橙色：反向 SDE（有分支）　蓝色：概率流 ODE（确定）",
             ha="center", fontsize=8, color=GRAY["d"])
    fig.subplots_adjust(wspace=0.05)
    return save_fig(fig, "fig_t2_1_reverse_sde.png")


@figure("19-1", "fig_19_1_topologies.png")
def fig_19_1_topologies():
    fig, axes = plt.subplots(1, 3, figsize=(12.0, 4.0))
    for ax in axes:
        ax.set_xlim(0, 6); ax.set_ylim(0, 6); ax.axis("off")
    # Supervisor
    ax = axes[0]
    ax.set_title("Supervisor：中心委派", fontsize=10.5)
    _box(ax, 2.0, 4.4, 2.0, 0.8, "主 Agent", BLUE["l"], BLUE["d"], fs=8.5)
    for i, x in enumerate([0.2, 2.2, 4.2]):
        _box(ax, x, 2.2, 1.6, 0.8, f"子 {i+1}", BLUE["l"], BLUE["d"], fs=8)
        _arr(ax, (3.0, 4.4), (x + 0.8, 3.0), color=GRAY["d"])
    _arr(ax, (2.2 + 0.8, 3.0), (3.0, 4.4), color=ROLE_WARNING, rad=0.2)
    ax.text(3.0, 1.1, "主上下文被中间结果淹没", ha="center", fontsize=8, color=ROLE_DANGER)
    # Pipeline
    ax = axes[1]
    ax.set_title("Pipeline：顺序链", fontsize=10.5)
    for i, (x, name) in enumerate([(0.2, "A"), (2.2, "B"), (4.2, "C")]):
        _box(ax, x, 3.0, 1.5, 0.9, name, BLUE["l"], BLUE["d"], fs=9)
        if i < 2:
            _arr(ax, (x + 1.5, 3.45), (x + 2.0, 3.45), color=GRAY["d"])
    ax.text(3.0, 1.1, "上游错误沿管道放大", ha="center", fontsize=8, color=ROLE_DANGER)
    # Fan-out
    ax = axes[2]
    ax.set_title("Fan-out：并行分发", fontsize=10.5)
    _box(ax, 2.1, 4.6, 1.8, 0.7, "分发", BLUE["l"], BLUE["d"], fs=8.5)
    for i, x in enumerate([0.2, 2.1, 4.0]):
        _box(ax, x, 2.8, 1.7, 0.8, f"子 {i+1}", BLUE["l"], BLUE["d"], fs=8)
        _arr(ax, (3.0, 4.6), (x + 0.85, 3.6), color=GRAY["d"])
        _arr(ax, (x + 0.85, 2.8), (3.0, 1.8), color=GRAY["d"])
    _box(ax, 2.1, 1.0, 1.8, 0.7, "聚合", GREEN["l"], GREEN["d"], fs=8.5)
    ax.text(3.0, 0.35, "聚合缺校验时结论互相打架", ha="center", fontsize=8, color=ROLE_DANGER)
    fig.text(0.5, 0.01, "常用三种；Debate 与 Swarm 见正文表。", ha="center",
             fontsize=8, color=GRAY["d"])
    fig.subplots_adjust(wspace=0.08, bottom=0.12)
    return save_fig(fig, "fig_19_1_topologies.png")


@figure("21-1", "fig_21_1_world_model_uses.png")
def fig_21_1_world_model_uses():
    fig, ax = plt.subplots(figsize=(10.6, 5.8))
    ax.set_xlim(0, 10.6); ax.set_ylim(0, 7.2); ax.axis("off")
    ax.text(5.3, 6.8, "世界模型的五种用法：瓶颈各不相同", ha="center",
            fontsize=11, fontweight="bold", color=INK)
    boxes = [
        (0.3, 4.2, 3.2, "规划与控制\nV-JEPA 2-AC / Dreamer\n瓶颈：动作空间、评估器", BLUE, 8.0),
        (3.7, 4.2, 3.2, "训练环境\nGenie 3\n瓶颈：动作空间、一致性", GREEN, 8.0),
        (7.1, 4.2, 3.2, "合成数据与 sim-to-real\nCosmos Transfer/Predict\n瓶颈：物理真实度", ORANGE, 8.0),
        (0.3, 1.3, 4.7, "评估\n可重复的测试环境\n瓶颈：覆盖度", PURPLE, 8.5),
        (5.4, 1.3, 4.7, "训练信号\nBridge-WAM / Next-WAM\n瓶颈：预测怎么转成控制收益", GRAY, 8.5),
    ]
    for x, y, w, text, color, fs in boxes:
        _box(ax, x, y, w, 2.2, text, color["l"], color["d"], fs=fs)
    ax.text(5.3, 0.45, "生成一帧可以实时；把模型放进规划器反复采样，才是分钟级。",
            ha="center", fontsize=8.5, color=GRAY["d"])
    return save_fig(fig, "fig_21_1_world_model_uses.png")


# ---------------------------------------------------------------- 入口

def main(argv: list[str]) -> int:
    setup_rc()
    want = argv[1:] or list(FIGURES)
    bad = [f for f in want if f not in FIGURES]
    if bad:
        print(f"未知图号：{bad}", file=sys.stderr)
        return 2
    for fid in want:
        _, fn = FIGURES[fid]
        fn()
        print(f"✓ 图 {fid} -> {FIGURES[fid][0]}")
    man = {fid: {"file": f, "func": FIGURES[fid][1].__name__}
           for fid, (f, _) in FIGURES.items()}
    FIGDIR.mkdir(parents=True, exist_ok=True)
    (FIGDIR / "manifest.json").write_text(
        json.dumps(man, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"✓ manifest.json（{len(man)} 图）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
