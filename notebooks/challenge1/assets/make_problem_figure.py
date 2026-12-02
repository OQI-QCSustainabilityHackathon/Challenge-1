"""The problem only: candidates, buyers, what the risk contains and what we compute. No method, no selection.

Run from the project folder:  python assets/make_problem_figure.py [extra_output.png]
Reuses make_map_figure.py (same data, same colour scale). Writes comparison_results/13_problem_map.png.
"""

from pathlib import Path
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_map_figure as base  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import ListedColormap, Normalize  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Patch  # noqa: E402
import numpy as np  # noqa: E402

OUT = base.ROOT / "comparison_results" / "13_problem_map.png"
REFERENCE = ("Garanhuns", "beans")  # the largest bean supplier: whose losses do the others share?
CORR_CMAP, CORR_NORM = plt.get_cmap("PuRd"), Normalize(0.0, 1.0)


def main(extra=None):
    suppliers, _, risk_by_region, micro, pnae, _, _, _ = base.load()
    relative = base.model_risk_matrix(mode="relative")
    corr = relative / np.sqrt(np.outer(np.diag(relative), np.diag(relative)))
    ref = suppliers.index[(suppliers["microregion"] == REFERENCE[0]) & (suppliers["crop"] == REFERENCE[1])][0]
    beans = suppliers["crop"] == REFERENCE[1]
    shared = suppliers.loc[beans].assign(c=corr[ref, beans.to_numpy()]).groupby("code")["c"].mean()
    counts = suppliers["crop"].value_counts()

    fig = plt.figure(figsize=(19.2, 7.9), dpi=200)
    fig.patch.set_facecolor(base.BG)
    fig.text(0.025, 0.935, "The problem: 15 school-meal supply contracts from 86 candidate producers",
             fontsize=22, fontweight="bold", color=base.INK)
    fig.text(0.025, 0.885,
             "Paraíba and Pernambuco, IBGE microregions. Each candidate = one crop in one microregion; "
             "harvest history 1990–2024 (IBGE PAM, 35 years).",
             fontsize=12.5, color=base.MUTED)

    top, height, width = 0.475, 0.34, 0.31
    panels = []
    # 1 · what we can buy and who eats it
    ax = fig.add_axes([0.025, top, width, height])
    plain = suppliers.groupby("code")["id"].size() * 0.0
    base.draw_map(ax, suppliers, plain, micro, pnae, set(), "1 · Candidates and school-meal buyers", base.INK,
                  norm=Normalize(0, 1), cmap=ListedColormap(["#fdfdf8"]))
    panels.append(("Dot = candidate (colour = crop, size = expected supply $\\mu_i$)",
                   f"{counts['beans']} beans · {counts['maize']} maize · {counts['cassava']} cassava "
                   "→ contract exactly 5 of each"))
    # 2 · own risk: the diagonal of Σ
    ax = fig.add_axes([0.35, top, width, height])
    base.draw_map(ax, suppliers, risk_by_region, micro, pnae, set(), "2 · Own risk: typical shortfall",
                  base.INK, norm=base.LOSS_NORM, cmap=base.LOSS_CMAP)
    panels.append((r"Diagonal $\Sigma_{ii}$: how much a candidate delivers below",
                   "its trend in bad years (mean of the crops in each region)"))
    # 3 · shared risk: one row of Σ
    ax = fig.add_axes([0.675, top, width, height])
    base.draw_map(ax, suppliers[beans], shared, micro, pnae, set(),
                  f"3 · Shared risk: who loses with {REFERENCE[0]} beans", base.INK,
                  norm=CORR_NORM, cmap=CORR_CMAP)
    star = suppliers.loc[ref]
    ax.scatter([star["lon"]], [star["lat"]], marker="*", s=520, color="#ffd23f", edgecolor=base.INK,
               lw=1.2, zorder=7)
    panels.append((r"Off-diagonal $\Sigma_{ij}$: bean candidates that fail in the",
                   "same years as ★ (correlation of shortfalls)"))
    for k, (line1, line2) in enumerate(panels):
        x = 0.025 + k * 0.325
        fig.text(x + 0.004, 0.44, line1, fontsize=11, color=base.INK, va="center")
        fig.text(x + 0.004, 0.405, line2, fontsize=11, color=base.INK, va="center")

    bar = fig.add_axes([0.355, 0.355, 0.3, 0.016])
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=base.LOSS_NORM, cmap=base.LOSS_CMAP), cax=bar,
                      orientation="horizontal")
    cb.set_label("typical shortfall, % of the harvest (same scale as the year maps)", fontsize=10)
    bar = fig.add_axes([0.68, 0.355, 0.3, 0.016])
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=CORR_NORM, cmap=CORR_CMAP), cax=bar, orientation="horizontal")
    cb.set_label("0 = independent · 1 = always fail together", fontsize=10)

    handles = [Line2D([], [], marker="o", ls="none", ms=10, mfc=c, mec="white", label=crop)
               for crop, c in base.CROP_COLOR.items()]
    handles += [Line2D([], [], marker="s", ls="none", ms=9, mfc="none", mec=base.CONSUMER,
                       label="school-meal buyer (PNAE 2022, size = purchases)"),
                Patch(facecolor=base.NO_DATA, edgecolor="white", label="no candidate / no data")]
    fig.legend(handles=handles, loc="center left", bbox_to_anchor=(0.025, 0.335), ncol=2, frameon=False,
               fontsize=10.5, handletextpad=0.4, columnspacing=1.4)

    # ------------------------------------------------------------ what we compute
    fig.patches.append(FancyBboxPatch((0.025, 0.025), 0.95, 0.255, boxstyle="round,pad=0.004,rounding_size=0.01",
                                      transform=fig.transFigure, facecolor="white", edgecolor="#c3ccd8"))
    fig.text(0.04, 0.235, "What we compute", fontsize=15, fontweight="bold", color=base.INK)
    fig.text(0.04, 0.155, r"choose $x_i\in\{0,1\}$,  5 per crop,  to maximise   "
             r"$J(x)\;=\;\mu^{\top}x\;-\;\frac{\lambda}{2}\,x^{\top}\Sigma\,x$",
             fontsize=20, color=base.INK, va="center")
    terms = [
        (r"$\mu^{\top}x$", "expected food delivered (map 1, dot size)"),
        (r"$\Sigma_{ii}$", "own losses (map 2), weighted by $\\mu_i$: a big contract loses more food"),
        (r"$\Sigma_{ij}$", "losses in the same years (map 3): they stack instead of averaging out"),
        (r"$\lambda=0.5$", "how much expected supply we give up to lower the risk"),
    ]
    for k, (symbol, text) in enumerate(terms):
        y = 0.24 - k * 0.045
        fig.text(0.555, y, symbol, fontsize=13, color=base.INK, va="center")
        fig.text(0.6, y, text, fontsize=11.5, color=base.INK, va="center")
    fig.text(0.04, 0.055,
             "Σ uses only shortfalls (a surplus year never cancels a failure), each candidate's deviation "
             "from its own yield trend,\nover 35 harvests (1990–2024).",
             fontsize=11, color=base.MUTED, style="italic")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, facecolor=base.BG)
    plt.close(fig)
    print("wrote", OUT)
    if extra:
        shutil.copy(OUT, extra)
        print("copied to", extra)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
