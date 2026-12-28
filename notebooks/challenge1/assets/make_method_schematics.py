"""Schematic figures for the three quantum methods and for the distance-3 codes.

Run from the project folder:  python assets/make_method_schematics.py
Writes assets/schematics/{pce,qaoa,qadmm,ft_codes}.png. The numbers in the drawings are those of the
86-supplier instance used in the notebooks.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

OUT = Path(__file__).resolve().parent / "schematics"
INK, MUTED = "#14243a", "#526174"
QUANTUM, QUANTUM_EDGE = "#e6eefb", "#2458a3"
CLASSICAL, CLASSICAL_EDGE = "#f1f3f6", "#64748b"
WARN, WARN_EDGE = "#fdecea", "#b42318"
CROP = {"beans": "#9a3412", "maize": "#ca8a04", "cassava": "#15803d"}
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "mathtext.fontset": "dejavusans"})


def box(ax, x, y, w, h, title, body="", kind="quantum", title_size=11.5, body_size=9.5):
    face, edge = {"quantum": (QUANTUM, QUANTUM_EDGE), "classical": (CLASSICAL, CLASSICAL_EDGE),
                  "warn": (WARN, WARN_EDGE)}[kind]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor=face, edgecolor=edge, lw=1.6))
    ax.text(x + w / 2, y + h - 0.13, title, ha="center", va="top", fontsize=title_size, fontweight="bold",
            color=edge if kind != "classical" else INK)
    if body:
        ax.text(x + w / 2, y + h - 0.47, body, ha="center", va="top", fontsize=body_size, color=INK,
                linespacing=1.35)


def arrow(ax, start, end, color=INK, style="-|>", rad=0.0, lw=1.6, ls="-"):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle=style, mutation_scale=14, color=color, lw=lw,
                                 connectionstyle=f"arc3,rad={rad}", linestyle=ls))


def canvas(width, height):
    fig, ax = plt.subplots(figsize=(width, height))
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.axis("off")
    fig.patch.set_facecolor("white")
    return fig, ax


def legend(ax, x, y, vertical=False):
    for k, (label, face, edge) in enumerate((("quantum circuit", QUANTUM, QUANTUM_EDGE),
                                             ("classical computer", CLASSICAL, CLASSICAL_EDGE))):
        bx, by = (x, y - k * 0.32) if vertical else (x + k * 2.2, y)
        ax.add_patch(Rectangle((bx, by), 0.28, 0.2, facecolor=face, edgecolor=edge, lw=1.3))
        ax.text(bx + 0.38, by + 0.1, label, va="center", fontsize=9.5, color=MUTED)


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=160, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print("wrote", OUT / f"{name}.png")


# --------------------------------------------------------------------------------------------- PCE
def pce():
    fig, ax = canvas(12.5, 4.6)
    ax.text(0.1, 4.45, "PCE: 86 suppliers encoded in the correlations of 9 qubits", fontsize=14,
            fontweight="bold", color=INK, va="top")
    # qubit wires and the ansatz block
    for k in range(9):
        y = 3.55 - k * 0.3
        ax.plot([0.25, 4.15], [y, y], color=MUTED, lw=0.9)
        ax.text(0.1, y, f"q{k}", fontsize=8, color=MUTED, va="center", ha="right")
    ax.add_patch(FancyBboxPatch((0.55, 0.95), 3.3, 2.95, boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor=QUANTUM, edgecolor=QUANTUM_EDGE, lw=1.6, alpha=0.92))
    ax.text(2.2, 3.72, "6 layers", ha="center", fontsize=11.5, fontweight="bold", color=QUANTUM_EDGE)
    for layer in range(3):
        x0 = 0.85 + layer * 1.0
        for k in range(9):
            y = 3.55 - k * 0.3
            ax.add_patch(Rectangle((x0, y - 0.09), 0.3, 0.18, facecolor="white", edgecolor=QUANTUM_EDGE, lw=0.8))
        ax.plot([x0 + 0.55, x0 + 0.55], [1.0, 3.62], color=QUANTUM_EDGE, lw=1.0, ls=":")
    ax.text(2.2, 0.72, "each layer: RY, RZ on every qubit + CZ ring", ha="center", fontsize=9, color=INK)
    ax.text(2.2, 0.38, "trainable angles θ (108)", ha="center", fontsize=9.5, color=MUTED)
    box(ax, 4.45, 1.65, 2.2, 1.6, "Measure", "3 bases only:\nZZ · XX · YY\n(any number\nof suppliers)")
    box(ax, 7.0, 1.65, 2.35, 1.6, "Correlators", "3·C(9,2) = 108 ≥ 86\nsupplier i ↔ ⟨P_a P_b⟩\nscore x̃ᵢ = tanh(α⟨·⟩)",
        kind="classical")
    box(ax, 9.7, 1.65, 2.6, 1.6, "Portfolio", "top 5 per crop\n→ 15 contracts\n(+ same-crop swaps)", kind="classical")
    arrow(ax, (4.0, 2.45), (4.45, 2.45))
    arrow(ax, (6.65, 2.45), (7.0, 2.45))
    arrow(ax, (9.35, 2.45), (9.7, 2.45))
    box(ax, 4.45, 0.12, 4.9, 1.05, "Classical optimiser (L-BFGS)",
        "loss J(x̃) + quota penalty → new angles θ", kind="classical", body_size=9.5)
    arrow(ax, (8.2, 1.65), (8.2, 1.18))
    arrow(ax, (4.45, 0.62), (3.6, 0.95), rad=-0.3)
    legend(ax, 9.85, 0.35)
    save(fig, "pce")


# -------------------------------------------------------------------------------------------- QAOA
def qaoa():
    fig, ax = canvas(12.5, 4.6)
    ax.text(0.1, 4.45, "QAOA: one qubit per supplier, quotas kept by Dicke states and XY mixers", fontsize=14,
            fontweight="bold", color=INK, va="top")
    crops = (("beans", 32, 5), ("maize", 32, 5), ("cassava", 22, 5))
    for k, (crop, n, q) in enumerate(crops):
        y = 3.25 - k * 0.95
        ax.add_patch(FancyBboxPatch((0.15, y - 0.32), 1.75, 0.64, boxstyle="round,pad=0.02,rounding_size=0.06",
                                    facecolor="white", edgecolor=CROP[crop], lw=1.6))
        ax.text(1.02, y + 0.08, crop, ha="center", fontsize=10.5, fontweight="bold", color=CROP[crop])
        ax.text(1.02, y - 0.17, f"{n} qubits", ha="center", fontsize=9, color=INK)
        ax.add_patch(FancyBboxPatch((2.25, y - 0.32), 1.6, 0.64, boxstyle="round,pad=0.02,rounding_size=0.06",
                                    facecolor=QUANTUM, edgecolor=QUANTUM_EDGE, lw=1.4))
        ax.text(3.05, y, rf"Dicke $|D^{{{n}}}_{{{q}}}\rangle$", ha="center", va="center", fontsize=10.5, color=INK)
        arrow(ax, (1.9, y), (2.25, y))
        arrow(ax, (3.85, y), (4.35, 2.3), rad=0.0)
    ax.add_patch(FancyBboxPatch((4.35, 1.15), 3.6, 2.6, boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor=QUANTUM, edgecolor=QUANTUM_EDGE, lw=1.6))
    ax.text(6.15, 3.6, "repeat p = 3 times", ha="center", fontsize=11.5, fontweight="bold", color=QUANTUM_EDGE)
    ax.add_patch(Rectangle((4.6, 2.05), 1.45, 1.2, facecolor="white", edgecolor=QUANTUM_EDGE, lw=1.2))
    ax.text(5.32, 2.65, "cost\n" + r"$e^{-i\gamma H_C}$" + "\nZZ for every\npair (3,655)", ha="center",
            va="center", fontsize=8.8, color=INK)
    ax.add_patch(Rectangle((6.25, 2.05), 1.45, 1.2, facecolor="white", edgecolor=QUANTUM_EDGE, lw=1.2))
    ax.text(6.97, 2.65, "mixer\n" + r"$e^{-i\beta H_{XY}}$" + "\nswap 1s within\neach crop", ha="center",
            va="center", fontsize=8.8, color=INK)
    ax.text(6.15, 1.6, "stays inside the 5-5-5\nfeasible set at every step", ha="center", fontsize=9.3, color=INK)
    box(ax, 8.35, 1.65, 1.75, 1.6, "Measure", "bitstring x\n86 bits\nquotas always\nmet")
    box(ax, 10.45, 1.65, 1.9, 1.6, "Best sample", "15 contracts\n(+ same-crop\nswaps)", kind="classical")
    arrow(ax, (7.95, 2.45), (8.35, 2.45))
    arrow(ax, (10.1, 2.45), (10.45, 2.45))
    box(ax, 4.35, 0.08, 5.75, 0.72, "Classical optimiser: tune γ, β", "", kind="classical")
    arrow(ax, (9.2, 1.65), (9.2, 0.8))
    arrow(ax, (6.15, 0.8), (6.15, 1.15))
    legend(ax, 10.45, 1.2, vertical=True)
    save(fig, "qaoa")


# ------------------------------------------------------------------------------------------- QADMM
def qadmm(pitch=False):
    fig, ax = canvas(12.5, 5.6)
    ax.text(0.1, 5.45, "QADMM: the quantum circuit replaces the linear solve inside each ADMM iteration",
            fontsize=14, fontweight="bold", color=INK, va="top")
    box(ax, 0.1, 3.35, 2.1, 1.55, "Right-hand side", "b = μ + ρ(u − λ)\nand quotas q", kind="classical")
    steps = (("Load |b⟩", "amplitude\nencoding", "quantum"),
             ("Eigenbasis", "Householder\nreflections", "quantum"),
             ("P(A) ≈ A⁻¹", "Chebyshev LCU\ndegree 135", "quantum"),
             ("Postselect", "ancilla = |0⟩\np ≈ 0.27 %", "quantum"))
    for k, (title, body, kind) in enumerate(steps):
        x = 2.6 + k * 2.05
        box(ax, x, 3.35, 1.8, 1.55, title, body, kind=kind, title_size=11)
        arrow(ax, (x - 0.4 if k else 2.2, 4.12), (x, 4.12))
    box(ax, 10.85, 3.35, 1.55, 1.55, "Read w", "weights for\nevery supplier" if pitch else "tomography\n~10⁶ shots",
        kind="quantum" if pitch else "warn", title_size=11)
    arrow(ax, (10.45, 4.12), (10.85, 4.12))
    if pitch:
        box(ax, 4.65, 1.75, 3.25, 1.2, "Compiled once per instance", "eigenbasis + Chebyshev\ncoefficients of A⁻¹",
            kind="classical", title_size=10.5)
    else:
        box(ax, 4.65, 1.75, 3.25, 1.2, "Classical eigendecomposition", "np.linalg.eigh(A), O(N³)\nalready solves Aw = b",
            kind="warn", title_size=10.5)
    edge = CLASSICAL_EDGE if pitch else WARN_EDGE
    arrow(ax, (5.9, 2.95), (5.5, 3.35), color=edge, ls="--")
    arrow(ax, (6.9, 2.95), (7.5, 3.35), color=edge, ls="--")
    box(ax, 8.35, 0.75, 4.05, 1.3, "Projection and dual update", "u = clip(w + λ, 0, 1),  λ += w − u\nrepeat 20 times → round + swaps",
        kind="classical", title_size=10.5)
    arrow(ax, (11.6, 3.35), (11.0, 2.05))
    ax.plot([8.35, 1.15], [1.15, 1.15], color=INK, lw=1.6)
    arrow(ax, (1.15, 1.15), (1.15, 3.35))
    ax.text(4.75, 1.27, "next ADMM iteration", fontsize=9, color=MUTED)
    legend(ax, 0.15, 0.25)
    if not pitch:
        ax.add_patch(Rectangle((0.15, 0.62), 0.28, 0.2, facecolor=WARN, edgecolor=WARN_EDGE, lw=1.3))
        ax.text(0.53, 0.72, "bottleneck that removes the advantage", va="center", fontsize=9.5, color=MUTED)
    save(fig, "qadmm_pitch" if pitch else "qadmm")



# ------------------------------------------------------------------------------- QADMM, slide
def qadmm_slide():
    """Wide, low version of the QADMM loop for a 16:9 slide: one row of steps, no title."""
    fig, ax = canvas(13.2, 4.55)
    steps = (("Right-hand side", "b = μ + ρ(u − λ)\nand quotas q", "classical"),
             ("Load |b⟩", "amplitude\nencoding", "quantum"),
             ("Eigenbasis", "Householder\nreflections", "quantum"),
             ("P(A) ≈ A⁻¹", "Chebyshev LCU\n(QSVT)", "quantum"),
             ("Postselect", "ancilla = |0⟩", "quantum"),
             ("Read w", "weights for\nevery supplier", "quantum"))
    for k, (title, body, kind) in enumerate(steps):
        x = 0.05 + k * 2.2
        box(ax, x, 1.75, 1.9, 1.45, title, body, kind=kind, title_size=13, body_size=11.5)
        if k:
            arrow(ax, (x - 0.3, 2.47), (x, 2.47))
    box(ax, 4.45, 3.55, 4.1, 0.95, "Compiled once per instance", "", kind="classical", title_size=12)
    ax.text(6.5, 3.72, "eigenbasis + Chebyshev coefficients of A⁻¹", ha="center", fontsize=11, color=INK)
    arrow(ax, (5.5, 3.55), (5.5, 3.2), color=CLASSICAL_EDGE, ls="--")
    arrow(ax, (7.6, 3.55), (7.6, 3.2), color=CLASSICAL_EDGE, ls="--")
    box(ax, 8.0, 0.05, 5.1, 1.25, "Projection and dual update", "u = clip(w + λ, 0, 1),  λ += w − u\nrepeat 20× → round to quotas + swaps",
        kind="classical", title_size=12.5, body_size=11)
    arrow(ax, (12.1, 1.75), (11.6, 1.3))
    ax.plot([8.0, 1.0], [0.6, 0.6], color=INK, lw=1.8)
    arrow(ax, (1.0, 0.6), (1.0, 1.75))
    ax.text(4.5, 0.72, "next ADMM iteration", fontsize=11, color=MUTED, ha="center")
    for k, (label, face, edge) in enumerate((("quantum circuit (Ket)", QUANTUM, QUANTUM_EDGE),
                                             ("classical computer", CLASSICAL, CLASSICAL_EDGE))):
        ax.add_patch(Rectangle((0.1 + k * 3.1, 0.05), 0.32, 0.24, facecolor=face, edgecolor=edge, lw=1.3))
        ax.text(0.52 + k * 3.1, 0.17, label, va="center", fontsize=11, color=MUTED)
    save(fig, "qadmm_slide")

# ------------------------------------------------------------------------------------------ codes
def ft_codes():
    fig, ax = canvas(11.0, 4.6)
    ax.text(0.1, 4.45, "One logical qubit at code distance 3", fontsize=14, fontweight="bold", color=INK, va="top")
    # rotated surface code, d = 3: 9 data qubits on a 3x3 grid, 8 stabiliser ancillas
    ax.text(2.6, 3.85, "Rotated surface code (neutral atoms)", ha="center", fontsize=11.5, fontweight="bold",
            color=INK)
    x0, y0, s = 1.1, 0.75, 1.0
    faces = [(0, 0, "Z"), (1, 0, "X"), (0, 1, "X"), (1, 1, "Z")]
    for i, j, t in faces:
        ax.add_patch(Rectangle((x0 + i * s, y0 + j * s), s, s, facecolor="#dbe7fb" if t == "X" else "#fde7cf",
                               edgecolor="white", lw=2))
    boundary = [((0, 2), (1, 2), "Z"), ((1, 2), (2, 2), None), ((0, 0), (1, 0), None), ((1, 0), (2, 0), "Z"),
                ((0, 0), (0, 1), "X"), ((2, 1), (2, 2), "X")]
    for (a, b, t) in boundary:
        if t is None:
            continue
        (ax_, ay), (bx, by) = a, b
        mx, my = (ax_ + bx) / 2, (ay + by) / 2
        out = (0, 0.5) if ay == by == 2 else (0, -0.5) if ay == by == 0 else (-0.5, 0) if ax_ == bx == 0 else (0.5, 0)
        tip = (x0 + (mx + out[0]) * s, y0 + (my + out[1]) * s)
        ax.add_patch(Polygon([(x0 + ax_ * s, y0 + ay * s), (x0 + bx * s, y0 + by * s), tip], closed=True,
                             facecolor="#dbe7fb" if t == "X" else "#fde7cf", edgecolor="white", lw=2))
    for i in range(3):
        for j in range(3):
            ax.add_patch(Circle((x0 + i * s, y0 + j * s), 0.15, facecolor=INK, edgecolor="white", lw=1.5, zorder=3))
    for i, j in ((0.5, 0.5), (1.5, 0.5), (0.5, 1.5), (1.5, 1.5), (0.5, 2.25), (1.5, -0.25), (-0.25, 0.5),
                 (2.25, 1.5)):
        ax.add_patch(Rectangle((x0 + i * s - 0.08, y0 + j * s - 0.08), 0.16, 0.16, facecolor="white",
                               edgecolor=MUTED, lw=1.2, zorder=3))
    ax.text(4.0, 2.45, "9 data qubits ●\n8 syndrome qubits □\n(extra)\n\nblue: X checks\norange: Z checks",
            fontsize=9.5, color=INK, va="center", linespacing=1.4)
    # Steane [[7,1,3]] code: 7 data qubits on a triangle with three plaquettes
    ax.text(8.3, 3.85, "Steane [[7,1,3]] code (trapped ions)", ha="center", fontsize=11.5, fontweight="bold",
            color=INK)
    import numpy as np
    A, B, C = np.array([6.6, 0.8]), np.array([10.0, 0.8]), np.array([8.3, 3.55])
    mAB, mBC, mCA = (A + B) / 2, (B + C) / 2, (C + A) / 2
    G = (A + B + C) / 3
    for quad, color in (((A, mAB, G, mCA), "#e8def8"), ((B, mBC, G, mAB), "#d7f0e5"), ((C, mCA, G, mBC), "#fde7cf")):
        ax.add_patch(Polygon(quad, closed=True, facecolor=color, edgecolor="white", lw=2))
    for p in (A, B, C, mAB, mBC, mCA, G):
        ax.add_patch(Circle(tuple(p), 0.15, facecolor=INK, edgecolor="white", lw=1.5, zorder=3))
    ax.text(8.3, 0.35, "7 data qubits; each coloured face is one X check and one Z check\n(3 + 3 stabilisers, "
            "measured with extra ancilla qubits)", ha="center", fontsize=9.3, color=INK, va="center")
    ax.text(2.6, 0.12, "distance 3: corrects any 1 error, detects 2", ha="center", fontsize=9.3, color=MUTED)
    save(fig, "ft_codes")


def ft_codes_slide():
    """Compact version for a slide: the two distance-3 codes, short labels, large fonts."""
    import numpy as np
    fig, ax = canvas(8.2, 4.4)
    x0, y0, s = 0.9, 0.95, 0.95
    faces = [(0, 0, "Z"), (1, 0, "X"), (0, 1, "X"), (1, 1, "Z")]
    for i, j, t in faces:
        ax.add_patch(Rectangle((x0 + i * s, y0 + j * s), s, s, facecolor="#dbe7fb" if t == "X" else "#fde7cf",
                               edgecolor="white", lw=2))
    for (a, b, t, out) in (((0, 2), (1, 2), "Z", (0, 0.5)), ((1, 0), (2, 0), "Z", (0, -0.5)),
                           ((0, 0), (0, 1), "X", (-0.5, 0)), ((2, 1), (2, 2), "X", (0.5, 0))):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        tip = (x0 + (mx + out[0]) * s, y0 + (my + out[1]) * s)
        ax.add_patch(Polygon([(x0 + a[0] * s, y0 + a[1] * s), (x0 + b[0] * s, y0 + b[1] * s), tip], closed=True,
                             facecolor="#dbe7fb" if t == "X" else "#fde7cf", edgecolor="white", lw=2))
    for i in range(3):
        for j in range(3):
            ax.add_patch(Circle((x0 + i * s, y0 + j * s), 0.16, facecolor=INK, edgecolor="white", lw=1.5, zorder=3))
    for i, j in ((0.5, 0.5), (1.5, 0.5), (0.5, 1.5), (1.5, 1.5), (0.5, 2.25), (1.5, -0.25), (-0.25, 0.5), (2.25, 1.5)):
        ax.add_patch(Rectangle((x0 + i * s - 0.09, y0 + j * s - 0.09), 0.18, 0.18, facecolor="white",
                               edgecolor=MUTED, lw=1.3, zorder=3))
    ax.text(x0 + s, 4.15, "Neutral atoms", ha="center", fontsize=17, fontweight="bold", color="#2458a3")
    ax.text(x0 + s, 0.2, "9 data ●  +  8 syndrome □", ha="center", fontsize=13.5, color=INK)
    A, B, C = np.array([4.75, 0.95]), np.array([7.75, 0.95]), np.array([6.25, 3.55])
    mAB, mBC, mCA = (A + B) / 2, (B + C) / 2, (C + A) / 2
    G = (A + B + C) / 3
    for quad, color in (((A, mAB, G, mCA), "#e8def8"), ((B, mBC, G, mAB), "#d7f0e5"), ((C, mCA, G, mBC), "#fde7cf")):
        ax.add_patch(Polygon(quad, closed=True, facecolor=color, edgecolor="white", lw=2))
    for pnt in (A, B, C, mAB, mBC, mCA, G):
        ax.add_patch(Circle(tuple(pnt), 0.16, facecolor=INK, edgecolor="white", lw=1.5, zorder=3))
    ax.text(6.25, 4.15, "Trapped ions", ha="center", fontsize=17, fontweight="bold", color="#c27a2c")
    ax.text(6.25, 0.2, "7 data ●  (+ ancillas)", ha="center", fontsize=13.5, color=INK)
    save(fig, "ft_codes_slide")


if __name__ == "__main__":
    pce()
    qaoa()
    qadmm()
    qadmm(pitch=True)
    qadmm_slide()
    ft_codes()
    ft_codes_slide()
