"""The risk input of the model on the 86-candidate instance, and how it decides Greedy vs PCE_ket.

Run from the project folder:  python assets/make_risk_figure.py [extra_output.png]
Uses the model's own functions (code cells of notebook 01) and
comparison_results/selected_suppliers.csv. Writes comparison_results/11_risk_model_input.png.
"""

import json
from pathlib import Path
import shutil
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "comparison_results" / "11_risk_model_input.png"
INK, MUTED, BG = "#14243a", "#526174", "#f5f8fc"
CROPS = ("beans", "maize", "cassava")
CROP_COLOR = {"beans": "#9a3412", "maize": "#ca8a04", "cassava": "#15803d"}
GREEDY, PCE = "#c25b16", "#7c48ba"
LAM = 0.5  # same value as the benchmark

plt.rcParams.update({"font.family": "DejaVu Sans"})


def model():
    """Instance and Σ_down built by the benchmark's own code (notebook 01)."""
    namespace = {}
    notebook = json.loads((ROOT / "1_problem" / "01_data_and_risk_model.ipynb").read_text())
    for cell in notebook["cells"]:
        if cell["cell_type"] == "code" and not {"demo", "project-setup", "standalone-setup",
                                                "method-visual"} & set(cell["metadata"].get("tags", [])):
            exec("".join(cell["source"]), namespace)
    instance = namespace["load_instance"](ROOT / "data" / "full_database.xlsx")
    absolute, _ = namespace["build_downside_semicovariance"](instance, mode="absolute")
    relative, _ = namespace["build_downside_semicovariance"](instance, mode="relative")
    return instance, absolute, relative


def main(extra=None):
    instance, sigma, relative = model()
    suppliers = instance.suppliers.reset_index(drop=True)
    chosen = pd.read_csv(ROOT / "comparison_results" / "selected_suppliers.csv")
    chosen = chosen[chosen["instance"] == "full_database"]
    picks = {m: suppliers["id"].isin(set(g["supplier_id"])).to_numpy().astype(float)
             for m, g in chosen.groupby("method")}

    # Order: crop, then state, then expected supply (largest first).
    order = suppliers.assign(rank=suppliers["crop"].map({c: k for k, c in enumerate(CROPS)})) \
        .sort_values(["rank", "state", "expected_supply"], ascending=[True, True, False]).index.to_numpy()

    fig = plt.figure(figsize=(19.2, 9.6), dpi=200)
    fig.patch.set_facecolor(BG)
    fig.text(0.025, 0.95, "The risk the model sees: Σ_down from 35 harvests (1990–2024)",
             fontsize=22, fontweight="bold", color=INK)
    fig.text(0.025, 0.912,
             "Σ_ij = mean over the years of (μ_i · loss_i,t) × (μ_j · loss_j,t), losses only, weighted by expected "
             "supply μ. Diagonal: a supplier's own risk. Off-diagonal: two suppliers losing in the same years.",
             fontsize=12.5, color=MUTED)

    # ------------------------------------------------------------ the matrix itself
    ax = fig.add_axes([0.03, 0.08, 0.45, 0.78])
    matrix = sigma[np.ix_(order, order)]
    floor = 1e-4
    image = ax.imshow(np.clip(matrix, floor, None), cmap="magma_r", norm=LogNorm(floor, matrix.max()),
                      interpolation="nearest")
    bounds = np.cumsum([0] + [int((suppliers["crop"] == c).sum()) for c in CROPS])
    for b in bounds[1:-1]:
        ax.axhline(b - 0.5, color="white", lw=1.6)
        ax.axvline(b - 0.5, color="white", lw=1.6)
    centers = (bounds[:-1] + bounds[1:]) / 2 - 0.5
    ax.set_xticks(centers, [f"{c}\n({b - a})" for c, a, b in zip(CROPS, bounds[:-1], bounds[1:])],
                  fontsize=11)
    ax.set_yticks(centers, CROPS, fontsize=11, rotation=90, va="center")
    for label, crop in zip(ax.get_xticklabels(), CROPS):
        label.set_color(CROP_COLOR[crop])
    for label, crop in zip(ax.get_yticklabels(), CROPS):
        label.set_color(CROP_COLOR[crop])
    ax.tick_params(length=0)
    position = {supplier: k for k, supplier in enumerate(order)}
    for method, color, offset in (("Greedy", GREEDY, -2.4), ("PCE_ket", PCE, -1.2)):
        rows = [position[i] for i in np.flatnonzero(picks[method])]
        ax.scatter(rows, [offset] * len(rows), marker="v", s=36, color=color, clip_on=False)
        ax.scatter([offset] * len(rows), rows, marker=">", s=36, color=color, clip_on=False)
    ax.set_xlim(-3, len(order) - 0.5)
    ax.set_ylim(len(order) - 0.5, -3)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_title("Model input: 86 × 86 downside risk matrix (log colour)", fontsize=14, color=INK,
                 loc="left", fontweight="bold", pad=10)
    fig.text(0.03, 0.025, "▼ ▶ Greedy contracts", fontsize=11, color=GREEDY, fontweight="bold")
    fig.text(0.16, 0.025, "▼ ▶ PCE_ket contracts", fontsize=11, color=PCE, fontweight="bold")
    bar = fig.add_axes([0.485, 0.08, 0.008, 0.78])
    colorbar = fig.colorbar(image, cax=bar)
    colorbar.set_label("Σ_ij (absolute, supply² units)", fontsize=10.5, color=INK)

    # ------------------------------------------------------------ objective decomposition
    right = fig.add_axes([0.58, 0.50, 0.39, 0.34])
    rows = []
    for method, label in (("Greedy", "Greedy"), ("PCE_ket", "PCE_ket")):
        x = picks[method]
        supply = float(instance.mu_normalized @ x)
        own = float((x * np.diag(sigma)) @ x)
        total = float(x @ sigma @ x)
        rows.append((label, supply, LAM / 2 * own, LAM / 2 * (total - own)))
    y = np.arange(len(rows))[::-1]
    for k, (label, supply, own, pairs) in zip(y, rows):
        right.barh(k + 0.18, supply, 0.32, color="#94a3b8")
        right.barh(k - 0.18, own, 0.32, color="#f59e0b")
        right.barh(k - 0.18, pairs, 0.32, left=own, color="#b91c1c")
        right.text(supply + 0.4, k + 0.18, f"supply term μᵀx = {supply:.1f}", va="center", fontsize=10.5,
                   color=INK)
        right.text(own + pairs + 0.4, k - 0.18,
                   f"risk term (λ/2)·xᵀΣx = {own:.1f} own + {pairs:.1f} pairs", va="center",
                   fontsize=10.5, color=INK)
        right.text(-0.8, k, f"{label}\nJ = {supply - own - pairs:.2f}", ha="right", va="center",
                   fontsize=12, fontweight="bold", color=GREEDY if label == "Greedy" else PCE)
    right.set_yticks([])
    right.set_xlim(0, max(r[1] for r in rows) * 1.55)
    right.set_xlabel("contribution to J(x) = μᵀx − (λ/2)·xᵀΣx,  λ = 0.5", fontsize=10.5, color=INK)
    for spine in ("top", "right", "left"):
        right.spines[spine].set_visible(False)
    right.set_title("Why PCE_ket wins: Greedy's suppliers lose in the same years", fontsize=14,
                    color=INK, loc="left", fontweight="bold", pad=10)

    # ------------------------------------------------------------ facts behind the matrix
    corr = relative / np.sqrt(np.outer(np.diag(relative), np.diag(relative)))
    code, crop = suppliers["ibge_code"].to_numpy(), suppliers["crop"].to_numpy()

    def mean_corr(rule):
        values = [corr[i, j] for i in range(len(code)) for j in range(i + 1, len(code)) if rule(i, j)]
        return np.mean(values)

    volatility = pd.Series(100 * np.sqrt(np.diag(relative))).groupby(crop).median()
    facts = [
        "Risk depends on the crop (typical shortfall in bad years):",
        f"   cassava {volatility['cassava']:.0f} %   ·   beans {volatility['beans']:.0f} %   ·   "
        f"maize {volatility['maize']:.0f} %",
        "",
        "How often two suppliers lose together (correlation of shortfalls):",
        f"   same microregion, other crop   {mean_corr(lambda i, j: code[i] == code[j] and crop[i] != crop[j]):.2f}",
        f"   same crop, other microregion   {mean_corr(lambda i, j: code[i] != code[j] and crop[i] == crop[j]):.2f}",
        f"   other crop and microregion     {mean_corr(lambda i, j: code[i] != code[j] and crop[i] != crop[j]):.2f}",
        "",
        "Risk is absolute: the same % loss on a big contract is more missing food,",
        "so large producers carry large Σ_ii (Garanhuns beans: 684 supply units).",
    ]
    fig.text(0.58, 0.40, "\n".join(facts), fontsize=12, color=INK, va="top", linespacing=1.55,
             family="DejaVu Sans")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, facecolor=BG)
    plt.close(fig)
    print("wrote", OUT)
    if extra:
        shutil.copy(OUT, extra)
        print("copied to", extra)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
