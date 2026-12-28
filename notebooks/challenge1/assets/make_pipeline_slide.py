"""Slide figure: the whole Q-ADMM pipeline, classical lane on top, quantum (Ket) lane below.

Run from the project folder:  python assets/make_pipeline_slide.py [output_dir]
"""
from pathlib import Path
import shutil
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

INK, MUTED = "#14243a", "#526174"
CL, CL_EDGE = "#f1f3f6", "#64748b"
QU, QU_EDGE = "#e6eefb", "#2458a3"
OUT_FACE, OUT_EDGE = "#efe6f8", "#5d158e"
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"]})


def box(ax, x, y, w, h, title, body, face, edge, title_color=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.1",
                                facecolor=face, edgecolor=edge, lw=1.8, zorder=2))
    ax.text(x + w / 2, y + h - 0.2, title, ha="center", va="top", fontsize=14, fontweight="bold",
            color=title_color or INK, zorder=3)
    ax.text(x + w / 2, y + h - 0.62, body, ha="center", va="top", fontsize=11.5, color=INK, linespacing=1.3,
            zorder=3)


def arrow(ax, a, b, rad=0.0, color=INK, ls="-"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=16, color=color, lw=2,
                                 connectionstyle=f"arc3,rad={rad}", linestyle=ls, zorder=4))


def main(extra_dir=None):
    fig, ax = plt.subplots(figsize=(14, 5.1))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 5.1)
    ax.axis("off")
    # lanes
    ax.add_patch(FancyBboxPatch((0.05, 2.45), 13.9, 2.0, boxstyle="round,pad=0,rounding_size=0.12",
                                facecolor="#f8f9fb", edgecolor="none", zorder=0))
    ax.add_patch(FancyBboxPatch((0.05, 0.15), 13.9, 2.1, boxstyle="round,pad=0,rounding_size=0.12",
                                facecolor="#f3f7fe", edgecolor="none", zorder=0))
    ax.text(0.2, 4.3, "CLASSICAL", fontsize=11, fontweight="bold", color=CL_EDGE, va="center")
    ax.text(0.2, 0.32, "QUANTUM · Ket", fontsize=11, fontweight="bold", color=QU_EDGE, va="center")
    # classical stages
    y, h, w = 2.65, 1.5, 1.95
    stages = [(0.25, "Data", "IBGE harvests\n1990–2024"),
              (2.45, "Risk model", "supply μ\nshortfalls Σ"),
              (4.65, "ADMM", "linear system\nA w = b"),
              (7.65, "Update", "project to [0,1]\nduals"),
              (9.85, "Round", "5 per crop\n+ swaps")]
    for x, title, body in stages:
        box(ax, x, y, w, h, title, body, CL, CL_EDGE)
    box(ax, 12.05, y, 1.75, h, "Output", "15\ncontracts", OUT_FACE, OUT_EDGE, OUT_EDGE)
    for (x0, *_), (x1, *_) in zip(stages[:2], stages[1:3]):
        arrow(ax, (x0 + w, y + h / 2), (x1, y + h / 2))
    arrow(ax, (7.65 + w, y + h / 2), (9.85, y + h / 2))
    arrow(ax, (9.85 + w, y + h / 2), (12.05, y + h / 2))
    # quantum lane: the linear solve
    ax.add_patch(FancyBboxPatch((4.65, 0.45), 4.95, 1.6, boxstyle="round,pad=0.02,rounding_size=0.1",
                                facecolor=QU, edgecolor=QU_EDGE, lw=1.8, zorder=2))
    ax.text(7.12, 1.88, "Quantum linear solve", ha="center", va="top", fontsize=14, fontweight="bold",
            color=QU_EDGE, zorder=3)
    for k, label in enumerate(("load |b⟩", "P(A) ≈ A⁻¹\n(QSVT)", "read w")):
        x0 = 4.85 + k * 1.6
        ax.add_patch(FancyBboxPatch((x0, 0.6), 1.35, 0.85, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    facecolor="white", edgecolor=QU_EDGE, lw=1.2, zorder=3))
        ax.text(x0 + 0.675, 1.025, label, ha="center", va="center", fontsize=11.5, color=INK, zorder=4)
        if k:
            arrow(ax, (x0 - 0.25, 1.025), (x0, 1.025))
    arrow(ax, (5.6, y), (5.6, 2.05))
    arrow(ax, (8.6, 2.05), (8.6, y))
    # ADMM loop
    arrow(ax, (8.4, y + h), (5.85, y + h), rad=0.45)
    ax.text(7.12, 4.88, "repeat 20×", ha="center", fontsize=11.5, color=MUTED, fontstyle="italic")
    out = Path(__file__).resolve().parent / "schematics"
    out.mkdir(exist_ok=True)
    fig.savefig(out / "pipeline_slide.png", dpi=220, bbox_inches="tight", pad_inches=0.05)
    fig.savefig(out / "pipeline_slide.pdf", bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    if extra_dir:
        for suffix in (".png", ".pdf"):
            shutil.copy(out / f"pipeline_slide{suffix}", Path(extra_dir) / f"pipeline_slide{suffix}")
    print("wrote", out / "pipeline_slide.png")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
