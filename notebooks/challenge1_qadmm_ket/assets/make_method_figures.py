"""Draw the "at a glance" figure shown at the top of each notebook.

Run from the project folder:  python assets/make_method_figures.py
Writes assets/pipeline_overview.png and assets/method_*.png with matplotlib.
The Greedy and problem figures read data/instance_small.xlsx.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import pandas as pd

OUT = Path(__file__).resolve().parent
DATA = OUT.parent / "data" / "instance_small.xlsx"

INK, MUTED, LINE, CARD, BG = "#14243a", "#526174", "#c7d2e0", "#ffffff", "#f5f8fc"
PROBLEM, GREEDY, ADMM, MILP, QUANTUM, BENCH = (
    "#086d68", "#c25b16", "#2563a8", "#0f766e", "#7c48ba", "#334155")
CROPS = ("beans", "maize", "cassava")

plt.rcParams.update({"font.family": "DejaVu Sans", "mathtext.fontset": "dejavusans"})


# ---------------------------------------------------------------- drawing helpers
def canvas(title, subtitle, color):
    fig = plt.figure(figsize=(14, 6.4), dpi=150)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, 100), ylim=(0, 46))
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((3, 43.3), 4, 0.55, boxstyle="round,pad=0,rounding_size=0.25",
                                color=color, lw=0))
    ax.text(3, 41.2, title, fontsize=21, fontweight="bold", color=INK, va="center")
    ax.text(3, 38.0, subtitle, fontsize=12.5, color=MUTED, va="center")
    return fig, ax


def card(ax, x, y, w, h, title=None, body=None, color=INK, size=11.5, fill=CARD, edge=LINE, lw=1.3,
         title_size=13):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.9",
                                facecolor=fill, edgecolor=edge, linewidth=lw))
    if title:
        ax.text(x + 1.4, y + h - 2.0, title, fontsize=title_size, fontweight="bold", color=color, va="top")
    if body:
        ax.text(x + 1.4, y + h - (5.0 if title else 1.8), body, fontsize=size, color=INK,
                va="top", linespacing=1.55)


def arrow(ax, start, end, color=MUTED, rad=0.0, lw=1.8):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=16, color=color,
                                 lw=lw, connectionstyle=f"arc3,rad={rad}"))


def footer(ax, text):
    ax.text(3, 1.8, text, fontsize=11, color=MUTED, va="center", style="italic")


def save(fig, name):
    fig.savefig(OUT / name, facecolor=BG)
    plt.close(fig)
    print("wrote", OUT / name)


def small_instance():
    info = pd.read_excel(DATA, sheet_name="info", header=None)
    quotas = {str(k).strip(): int(v) for k, v in zip(info[0], info[1]) if str(k).strip() in CROPS}
    suppliers = pd.read_excel(DATA, sheet_name="suppliers")
    return suppliers, quotas


def admm_loop(ax, solve_title, solve_body, solve_color, solve_fill=CARD, others_muted=False):
    """The three ADMM updates as a loop; the first box is the linear solve."""
    text = MUTED if others_muted else INK
    card(ax, 3, 13, 30, 20, solve_title, solve_body, solve_color, size=11.5, fill=solve_fill,
         edge=solve_color, lw=2.2)
    card(ax, 39, 19.5, 22, 13.5, "2 · Keep weights in [0, 1]",
         "$u = \\mathrm{clip}(w + y,\\ 0,\\ 1)$", text)
    card(ax, 39, 3.5, 22, 13.5, "3 · Dual update",
         "$y \\leftarrow y + (w - u)$\nmeasures how far $w$\nis from the box", text)
    arrow(ax, (33, 27), (39, 27))
    arrow(ax, (50, 19.5), (50, 17))
    arrow(ax, (39, 9), (18, 13), rad=-0.25)
    ax.text(26.5, 6.2, "repeat 20 times", fontsize=11, color=MUTED, ha="center", style="italic")
    arrow(ax, (61, 10), (67, 10), color=solve_color)
    ax.text(64, 11.4, "after the\nlast iteration", fontsize=9.5, color=MUTED, ha="center", va="bottom")


# ---------------------------------------------------------------- figures
def pipeline_overview():
    fig, ax = canvas("How the benchmark is organised",
                     "The notebook folders follow the same flow: one problem, four methods, "
                     "one evaluation.", BENCH)
    card(ax, 3, 6, 22, 29, "1_problem", "3 instances: 12, 26 and\n86 candidate suppliers\n\n"
         "Objective (maximize)\n$J(x)=\\mu^\\top x-\\frac{\\lambda}{2}x^\\top\\Sigma x$\n\n"
         "Exact crop quotas\n$Cx = q,\\ x \\in \\{0,1\\}^N$", PROBLEM)
    card(ax, 30, 19, 40, 16, "2_classical", None, ADMM, fill="#eef3fb", edge="#c9d8ef")
    for i, (name, body, color) in enumerate((
            ("02 Greedy", "largest supply\nper crop", GREEDY),
            ("03 ADMM", "relax + NumPy\nlinear solves", ADMM),
            ("04 Exact MILP", "proven optimum\n(HiGHS)", MILP))):
        card(ax, 31.5 + i * 12.8, 20.5, 11.8, 10, name, body, color, size=10.5, title_size=11.5)
    card(ax, 30, 6, 40, 11, "3_quantum", None, QUANTUM, fill="#f3eefa", edge="#ddd0f0")
    card(ax, 44.3, 6.9, 11.8, 7.2, None, None)
    ax.text(45.7, 12.6, "05 QADMM_ket", fontsize=11.5, fontweight="bold", color=QUANTUM, va="top")
    ax.text(45.7, 9.9, "ADMM with a Ket\ncircuit as the solve", fontsize=10.5, color=INK, va="top")
    card(ax, 75, 6, 22, 29, "4_benchmark", "06 Runner\nsame instances, same\nevaluation for every\n"
         "method; gap to the\nproven optimum\n\n07 Figures\nportfolios, drought\nlosses, circuit size",
         BENCH)
    arrow(ax, (25, 27), (30, 27))
    arrow(ax, (25, 12), (30, 12))
    arrow(ax, (70, 27), (75, 27))
    arrow(ax, (70, 12), (75, 12))
    footer(ax, "00_full_benchmark runs all of it. Each numbered notebook explains one box "
               "and ends with the same results table.")
    save(fig, "pipeline_overview.png")


def method_problem():
    suppliers, quotas = small_instance()
    fig, ax = canvas("The problem: meet every crop quota with suppliers that rarely fail together",
                     "12-candidate instance: 4 microregions of Pernambuco × 3 crops. "
                     "Expected supply in R$ 10k per year.", PROBLEM)
    for col, crop in enumerate(CROPS):
        x0 = 3 + col * 19.5
        card(ax, x0, 5, 18, 30, f"{crop} · quota {quotas[crop]}", None, PROBLEM)
        rows = suppliers[suppliers["crop"] == crop].reset_index(drop=True)
        for r, row in rows.iterrows():
            y = 25 - r * 5.2
            ax.add_patch(FancyBboxPatch((x0 + 1.2, y), 15.6, 4.2, boxstyle="round,pad=0,rounding_size=0.5",
                                        facecolor="#f1f5f9", edgecolor="none"))
            ax.text(x0 + 2.0, y + 2.1, row["microregion"], fontsize=10.5, color=INK, va="center")
            ax.text(x0 + 16.0, y + 2.1, f"{row['expected_supply']:,}", fontsize=10.5,
                    color=INK, va="center", ha="right", fontweight="bold")
    card(ax, 63, 5, 34, 30, "What the methods optimize",
         "Choose $x_i \\in \\{0, 1\\}$ for each supplier to maximize\n\n"
         "$J(x)=\\mu^\\top x-\\frac{\\lambda}{2}\\,x^\\top\\Sigma_{\\mathrm{down}}\\,x$\n\n"
         "$\\mu$: expected supply (higher is better)\n"
         "$\\Sigma_{\\mathrm{down}}$: shortfalls in the same\n   drought years (lower is better)\n"
         "$Cx=q$: exactly $q_c$ suppliers per crop", PROBLEM, size=11.5)
    footer(ax, "Risk comes from 35 harvest years (1990–2024): suppliers that fall short in the "
               "same years add risk together.")
    save(fig, "method_problem.png")


def method_greedy():
    suppliers, quotas = small_instance()
    fig, ax = canvas("Greedy: fill each quota with the largest expected offers",
                     "It never looks at the risk matrix. Same 12-candidate instance; "
                     "highlighted bars are the suppliers it picks.", GREEDY)
    top = suppliers["expected_supply"].max()
    for col, crop in enumerate(CROPS):
        x0 = 3 + col * 21
        card(ax, x0, 5, 19.5, 30, f"{crop} · pick top {quotas[crop]}", None, GREEDY)
        rows = suppliers[suppliers["crop"] == crop].sort_values("expected_supply", ascending=False)
        for r, (_, row) in enumerate(rows.iterrows()):
            y = 25 - r * 5.2
            picked = r < quotas[crop]
            width = 0.8 + 6.4 * row["expected_supply"] / top
            ax.add_patch(FancyBboxPatch((x0 + 9.4, y + 0.6), width, 3.0,
                                        boxstyle="round,pad=0,rounding_size=0.4",
                                        facecolor=GREEDY if picked else "#d5dbe3", edgecolor="none"))
            ax.text(x0 + 8.9, y + 2.1, row["microregion"], fontsize=9.6, color=INK,
                    va="center", ha="right", fontweight="bold" if picked else "normal")
            ax.text(x0 + 9.7 + width, y + 2.1, f"{row['expected_supply']}", fontsize=9.6,
                    color=INK, va="center")
    card(ax, 67, 5, 30, 30, "Why it is the baseline",
         "Fast and simple: sort, take\nthe top $q_c$ of each crop.\n\n"
         "It ignores $\\Sigma_{\\mathrm{down}}$, so it can\npick suppliers that fail in\n"
         "the same drought years.\n\nOn 86 candidates its\nobjective is 36.7 % below\nthe proven optimum.",
         GREEDY)
    footer(ax, "On the 12- and 26-candidate instances Greedy happens to reach the optimum; "
               "the gap appears on the full database.")
    save(fig, "method_naive_greedy.png")


def method_admm():
    fig, ax = canvas("Classical ADMM: relax, solve one linear system per iteration, then round",
                     "Weights w ∈ [0, 1] replace the binary choice; three updates repeat with the "
                     "same KKT matrix.", ADMM)
    admm_loop(ax, "1 · Solve the KKT system",
              "$(\\lambda\\Sigma+\\rho I)\\,w + C^\\top\\nu = \\mu+\\rho\\,(u-y)$\n"
              "$C\\,w = q$   (exact crop totals)\n\n"
              "$\\nu$: one multiplier per crop quota\n"
              "np.linalg.solve on the KKT matrix\n"
              "The matrix is fixed; only the right\nside changes each iteration.", ADMM)
    card(ax, 67, 5, 30, 28, "4 · Recover suppliers",
         "Round $u$ to exactly $q_c$\nsuppliers per crop (top-$q_c$).\n\n"
         "Then swap pairs inside a crop\nwhile the objective improves.\n\n"
         "Result: a binary portfolio\nthat meets every quota.", ADMM)
    footer(ax, "ρ = 1.5 makes the KKT matrix well conditioned (κ ≈ 3 to 13). "
               "05 QADMM_ket replaces only box 1.")
    save(fig, "method_admm.png")


def method_exact_milp():
    fig, ax = canvas("Exact MILP: linearize the risk term and let HiGHS prove the optimum",
                     "The classical reference: every gap in the results table is measured "
                     "against this value.", MILP)
    card(ax, 3, 5, 30, 30, "1 · One variable per pair",
         "The risk term has products $x_i x_j$.\nFor binary $x$ each becomes\n"
         "$z_{ij} \\in [0, 1]$ with:\n\n"
         "$z_{ij} \\geq x_i + x_j - 1$  if $\\Sigma_{ij} > 0$\n"
         "$z_{ij} \\leq x_i,\\ z_{ij} \\leq x_j$  if $\\Sigma_{ij} < 0$\n\n"
         "The model becomes linear and\nstays exact (McCormick).", MILP)
    card(ax, 37, 5, 26, 30, "2 · Branch and bound",
         "HiGHS, called through\nscipy.optimize.milp, branches\n"
         "on the binary $x_i$ and bounds\neach branch.\n\nIt stops when the best\nportfolio equals the bound:\n"
         "the optimum is proven.", MILP)
    card(ax, 67, 5, 30, 30, "3 · Size of the problem", None, MILP)
    for r, (cands, pairs) in enumerate(((12, 66), (26, 325), (86, 3655))):
        y = 23 - r * 5.5
        ax.text(69, y, f"{cands} candidates", fontsize=11.5, color=INK, va="center")
        ax.text(95, y, f"{pairs:,} pairs", fontsize=11.5, color=INK, va="center", ha="right",
                fontweight="bold")
    ax.text(69, 8.5, "86 candidates close in about 1 s.", fontsize=11, color=MUTED, va="center")
    arrow(ax, (33, 20), (37, 20))
    arrow(ax, (63, 20), (67, 20))
    footer(ax, "Pairs grow with the square of the candidates, which is why the exact method "
               "is a reference and not a scalable solver.")
    save(fig, "method_exact_milp.png")


def method_qadmm_ket():
    fig, ax = canvas("QADMM_ket: the same ADMM loop, the linear solve runs as a Ket circuit",
                     "Boxes 2 and 3 and the recovery are unchanged from 03 Classical ADMM.", QUANTUM)
    admm_loop(ax, "1 · Solve with a circuit", None, QUANTUM, solve_fill="#f7f3fd", others_muted=True)
    lanes = (("selector", 27.6), ("ancilla", 24.0), ("system", 20.4))
    for name, y in lanes:
        ax.plot([10.2, 32], [y, y], color="#b9a6d9", lw=1.2, zorder=1)
        ax.text(9.8, y, name, fontsize=9, color=QUANTUM, ha="right", va="center")
    steps = (("b", 10.8, 2.5, ("system",)), ("$V^\\top$", 13.8, 3.0, ("system",)),
             ("PREP", 17.3, 3.2, ("selector",)), ("SELECT", 21.0, 4.4, ("selector", "ancilla", "system")),
             ("PREP$^\\dagger$", 25.9, 3.6, ("selector",)), ("$V$", 29.9, 2.0, ("system",)))
    for label, x, w, regs in steps:
        ys = [y for name, y in lanes if name in regs]
        ax.add_patch(FancyBboxPatch((x, min(ys) - 1.3), w, max(ys) - min(ys) + 2.6,
                                    boxstyle="round,pad=0,rounding_size=0.4",
                                    facecolor="white", edgecolor=QUANTUM, lw=1.3, zorder=2))
        ax.text(x + w / 2, (min(ys) + max(ys)) / 2, label, fontsize=9, color=INK,
                ha="center", va="center", fontweight="bold", zorder=3)
    ax.text(4.4, 17.6, "Output (read with dump): $\\Sigma_j\\, c_j T_{2j+1}(A)\\, b \\approx A^{-1} b$\n"
            "rescaled so the weights sum to the total quota", fontsize=10,
            color=INK, va="top", linespacing=1.5)
    card(ax, 67, 5, 30, 28, "4 · Recover suppliers, then compare",
         "Same rounding and swaps as 03.\n\n"
         "Ket constructions in box 1:\n"
         "prepare.state · encode $b$\n"
         "around + adj · reflections $V^\\top$\n"
         "obs + evolve · SELECT\n"
         "control · powers of the walk\n\n"
         "10 / 11 / 15 qubits for\n12 / 26 / 86 candidates", QUANTUM, size=11)
    footer(ax, "Same portfolios as classical ADMM on all three instances; "
               "state fidelity with NumPy ≈ 0.9999999982.")
    save(fig, "method_qadmm_ket.png")


if __name__ == "__main__":
    pipeline_overview()
    method_problem()
    method_greedy()
    method_admm()
    method_exact_milp()
    method_qadmm_ket()
