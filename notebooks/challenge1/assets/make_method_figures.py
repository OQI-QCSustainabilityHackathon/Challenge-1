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
                     "The notebook folders follow the same flow: one problem, three classical and "
                     "three quantum methods; the benchmark notebooks sit next to 00.", BENCH)
    card(ax, 3, 3, 22, 32, "1_problem", "3 instances: 12, 26 and\n86 candidate suppliers\n\n"
         "Objective (maximize)\n$J(x)=\\mu^\\top x-\\frac{\\lambda}{2}x^\\top\\Sigma x$\n\n"
         "Exact crop quotas\n$Cx = q,\\ x \\in \\{0,1\\}^N$", PROBLEM)
    card(ax, 30, 19, 40, 16, "2_classical", None, ADMM, fill="#eef3fb", edge="#c9d8ef")
    for i, (name, body, color) in enumerate((
            ("02 Greedy", "largest supply\nper crop", GREEDY),
            ("03 ADMM", "relax + NumPy\nlinear solves", ADMM),
            ("04 Exact MILP", "proven optimum\n(HiGHS)", MILP))):
        card(ax, 31.5 + i * 12.8, 20.5, 11.8, 10, name, body, color, size=10.5, title_size=11.5)
    card(ax, 30, 3, 40, 14.5, "3_quantum", None, QUANTUM, fill="#f3eefa", edge="#ddd0f0")
    for i, (name, body) in enumerate((("05 QADMM_ket", "Ket solve inside\nADMM · log₂N qubits"),
                                      ("06 QAOA_ket", "binary QAOA\n1 qubit/supplier"),
                                      ("07 PCE_ket", "correlator code\n≈ √N qubits"))):
        card(ax, 31.5 + i * 12.8, 4, 11.8, 9.5, name, body, QUANTUM, size=10, title_size=11)
    card(ax, 75, 3, 22, 32, "08–09 · benchmark", "08 Runner\nsame instances, same\nevaluation for every\n"
         "method; gap to the\nproven optimum, before\nand after the polish\n\n"
         "09 Figures\nportfolios, drought\nlosses, circuit size", BENCH)
    arrow(ax, (25, 27), (30, 27))
    arrow(ax, (25, 10), (30, 10))
    arrow(ax, (70, 27), (75, 27))
    arrow(ax, (70, 10), (75, 10))
    ax.text(97, 1.0, "00_full_benchmark runs all of it; every method notebook ends with the same "
            "results table.", fontsize=10.5, color=MUTED, ha="right", va="center", style="italic")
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


def method_qaoa_ket():
    fig, ax = canvas("QAOA_ket: one qubit per supplier, sample whole portfolios",
                     "The quantum alternating operator ansatz keeps every sample inside the crop "
                     "quotas.", QUANTUM)
    card(ax, 3, 5, 58, 30, "Circuit on the 12-candidate instance", None, QUANTUM)
    for c, (crop, quota) in enumerate((("beans", 1), ("maize", 1), ("cassava", 2))):
        top = 28.5 - c * 6.6
        for k in range(4):
            ax.plot([11.5, 59], [top - k * 1.3] * 2, color="#cbbde6", lw=1.0, zorder=1)
        ax.text(11, top - 2.0, f"{crop}\n4 qubits", fontsize=9, color=QUANTUM, ha="right", va="center")
        ax.add_patch(FancyBboxPatch((12.2, top - 4.6), 6.2, 5.2, boxstyle="round,pad=0,rounding_size=0.4",
                                    facecolor="white", edgecolor=QUANTUM, lw=1.3, zorder=2))
        ax.text(15.3, top - 2.0, f"Dicke\nchoose {quota}", fontsize=8.6, ha="center", va="center",
                zorder=3)
        for layer in range(3):
            x = 27.0 + layer * 11.0
            ax.add_patch(FancyBboxPatch((x, top - 4.6), 4.4, 5.2, boxstyle="round,pad=0,rounding_size=0.4",
                                        facecolor="#f7f3fd", edgecolor=QUANTUM, lw=1.1, zorder=2))
            ax.text(x + 2.2, top - 2.0, "XY\nmix", fontsize=8.4, ha="center", va="center", zorder=3)
    for layer in range(3):
        x = 21.0 + layer * 11.0
        ax.add_patch(FancyBboxPatch((x, 10.3), 5.2, 19.2, boxstyle="round,pad=0,rounding_size=0.4",
                                    facecolor="white", edgecolor=QUANTUM, lw=1.3, zorder=2))
        ax.text(x + 2.6, 20.0, f"cost\n$e^{{-i\\gamma_{layer + 1} H_C}}$", fontsize=8.6,
                ha="center", va="center", zorder=3)
    ax.add_patch(FancyBboxPatch((55.0, 10.3), 4.2, 19.2, boxstyle="round,pad=0,rounding_size=0.4",
                                facecolor=QUANTUM, edgecolor=QUANTUM, lw=1.3, zorder=2))
    ax.text(57.1, 20.0, "sample", fontsize=8.6, ha="center", va="center", color="white",
            rotation=90, zorder=3)
    ax.text(4.4, 7.3, "$H_C=-J(x)$ with $B=(1-Z)/2$ · 3 layers · COBYLA tunes 6 angles · "
            "2048 samples", fontsize=10, color=INK, va="center")
    card(ax, 65, 5, 32, 30, "What it buys, what it costs",
         "+ attacks the binary problem itself\n+ every sample meets the quotas\n"
         "+ the optimum appears about 20×\n   more often than a uniform guess\n\n"
         "− one qubit per supplier: 12, 26, 86\n− 26 and 86 qubits are beyond a\n"
         "   state-vector simulator: only the\n   12-candidate instance runs here", QUANTUM, size=11)
    footer(ax, "Ket: qulib.prepare.dicke, Hamiltonians with obs and B, evolve for each layer, "
               "exp_value and sample.")
    save(fig, "method_qaoa_ket.png")


def method_pce_ket():
    fig, ax = canvas("PCE_ket: each supplier is a two-qubit correlator · 9 qubits for 86 suppliers",
                     "Pauli-correlation encoding: supplier i is chosen when its correlator "
                     "⟨P_a P_b⟩ is large, P ∈ {Z, X, Y}.", QUANTUM)
    card(ax, 3, 5, 27, 30, "1 · Encode", None, QUANTUM)
    labels = ["Z0Z1", "Z0Z2", "Z0Z3", "Z1Z2", "Z1Z3", "Z2Z3",
              "X0X1", "X0X2", "X0X3", "X1X2", "X1X3", "X2X3"]
    for k, label in enumerate(labels):
        row, col = divmod(k, 3)
        x, y = 4.4 + col * 8.4, 26.6 - row * 4.4
        ax.add_patch(FancyBboxPatch((x, y), 7.6, 3.4, boxstyle="round,pad=0,rounding_size=0.4",
                                    facecolor="#f3eefa", edgecolor="none"))
        ax.text(x + 3.8, y + 1.7, f"s{k + 1} ↔ {label}", fontsize=9, ha="center", va="center", color=INK)
    ax.text(4.4, 7.6, "12 suppliers on 4 qubits:\n$3\\binom{n}{2}$ correlators on $n$ qubits",
            fontsize=10, color=INK, va="center")
    card(ax, 33, 5, 30, 30, "2 · Train in Ket",
         "Layers of $R_Y$, $R_Z$ and a $CZ$ ring\n\n"
         "$x_i = \\frac{1}{2}\\,(1 + \\tanh \\alpha\\langle\\Pi_i\\rangle)$\n"
         "loss $= -J(x)$ + quota penalty\n\n"
         "Exact gradient from one observable\n$H_w = \\Sigma_i\\, w_i \\Pi_i$ in a\n"
         "Process(gradient=True)\n\nRound to the quotas → portfolio", QUANTUM, size=10.5)
    card(ax, 66, 5, 31, 30, "3 · Qubits needed", None, QUANTUM)
    for r, (n, pce) in enumerate(((12, 4), (26, 5), (86, 9))):
        y = 25.5 - r * 6.8
        ax.text(67.5, y + 2.0, f"{n} suppliers", fontsize=10.5, color=INK, va="center")
        ax.add_patch(FancyBboxPatch((67.5, y - 1.0), 17 * n / 86, 1.6,
                                    boxstyle="round,pad=0,rounding_size=0.3", facecolor="#d5dbe3",
                                    edgecolor="none"))
        ax.add_patch(FancyBboxPatch((67.5, y - 3.0), 17 * pce / 86, 1.6,
                                    boxstyle="round,pad=0,rounding_size=0.3", facecolor=QUANTUM,
                                    edgecolor="none"))
        ax.text(68.2 + 17 * n / 86, y - 0.2, f"{n} one per supplier", fontsize=8.6, color=MUTED,
                va="center")
        ax.text(68.2 + 17 * pce / 86, y - 2.2, f"{pce} PCE", fontsize=8.6, color=QUANTUM,
                va="center", fontweight="bold")
    footer(ax, "Sciorilli et al., 2024 · presented at the ICTP-SAIFR NISQ school, 2026. "
               "Optimum before any polish on the 12- and 26-candidate instances.")
    save(fig, "method_pce_ket.png")


if __name__ == "__main__":
    pipeline_overview()
    method_problem()
    method_greedy()
    method_admm()
    method_exact_milp()
    method_qadmm_ket()
    method_qaoa_ket()
    method_pce_ket()
