"""Model risk, worst year and best year for the PCE_ket portfolio, on one colour scale.

Run from the project folder:  python assets/make_year_maps.py [extra_output.png]
Reuses make_map_figure.py. Writes comparison_results/12_risk_worst_best_map.png.
"""

from pathlib import Path
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_map_figure as base  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402

from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OUT = base.ROOT / "comparison_results" / "12_risk_worst_best_map.png"
PCE, GREEDY = "#7c48ba", "#c25b16"


def annual_shortfall(suppliers, deviation, selected):
    """Portfolio shortfall per year (%), the series behind the worst-year and CVaR metrics."""
    chosen = suppliers[suppliers["id"].isin(selected)]
    supply = chosen["expected_supply"].to_numpy(dtype=float)
    dev = deviation.loc[chosen["id"]].to_numpy(dtype=float)
    observed = ~np.isnan(dev)
    expected = (supply[:, None] * observed).sum(axis=0)
    realized = (supply[:, None] * np.where(observed, 1.0 + dev, 0.0)).sum(axis=0)
    return pd.Series(-100.0 * (realized - expected) / expected, index=deviation.columns)


def main(extra=None):
    suppliers, deviation, risk_by_region, micro, pnae, final, _, _ = base.load()
    pce = annual_shortfall(suppliers, deviation, final["PCE_ket"])
    greedy = annual_shortfall(suppliers, deviation, final["Greedy"])
    worst, best = int(pce.idxmax()), int(pce.idxmin())

    def delivered(shortfall):
        """Share of the expected volume the 15 contracts would deliver in that year."""
        return f"{100.0 - shortfall:.0f} % of the expected volume"


    fig = plt.figure(figsize=(19.2, 7.4), dpi=200)
    fig.patch.set_facecolor(base.BG)
    fig.text(0.025, 0.925, "Risk in the model, worst year and best year — one colour scale",
             fontsize=22, fontweight="bold", color=base.INK)
    fig.text(0.025, 0.875,
             "Colour = % of the microregion's harvest vs its trend (mean of its crops): red = shortfall, "
             "green = surplus. The model chooses from map 1, which summarises all 35 years at once.",
             fontsize=12.5, color=base.MUTED)

    panels = [("1 · Model risk: typical shortfall, 1990–2024", risk_by_region, final["PCE_ket"],
               "Circled: the 15 PCE_ket contracts", "√Σ_ii per unit of supply; pairs that fail together "
               "are in the risk-matrix figure"),
              (f"2 · Worst year: {worst} (if it repeated)", None, set(),
               f"PCE_ket contracts: {delivered(pce[worst])}",
               f"Greedy contracts: {delivered(greedy[worst])}"),
              (f"3 · Best year: {best} (if it repeated)", None, set(),
               f"PCE_ket contracts: {delivered(pce[best])}",
               f"Greedy contracts: {delivered(greedy[best])}")]
    for k, (title, values, selected, line1, line2) in enumerate(panels):
        if values is None:
            year = worst if k == 1 else best
            values = (-100.0 * suppliers["id"].map(deviation[year])).groupby(suppliers["code"]).mean()
        x = 0.025 + k * 0.325
        ax = fig.add_axes([x, 0.33, 0.31, 0.47])
        base.draw_map(ax, suppliers, values, micro, pnae, selected, title, PCE if k == 0 else base.INK,
                      norm=base.LOSS_NORM, cmap=base.LOSS_CMAP)
        fig.text(x + 0.004, 0.29, line1, fontsize=11.5, color=PCE, fontweight="bold", va="center")
        fig.text(x + 0.004, 0.25, line2, fontsize=11,
                 color=GREEDY if line2.startswith("Greedy") else base.MUTED,
                 fontweight="bold" if line2.startswith("Greedy") else "normal", va="center")

    handles = [Line2D([], [], marker="o", ls="none", ms=10, mfc=c, mec="white", label=crop)
               for crop, c in base.CROP_COLOR.items()]
    handles += [Line2D([], [], marker="o", ls="none", ms=13, mfc="none", mec=PCE, mew=2.2,
                       label="PCE_ket contract"),
                Line2D([], [], marker="s", ls="none", ms=9, mfc="none", mec=base.CONSUMER,
                       label="school-meal buyer (PNAE 2022)"),
                Patch(facecolor=base.NO_DATA, edgecolor="white", label="no data")]
    fig.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.025, 0.06), ncol=3, frameon=False,
               fontsize=11.5, handletextpad=0.4, columnspacing=1.6)
    bar = fig.add_axes([0.66, 0.12, 0.3, 0.03])
    colorbar = fig.colorbar(plt.cm.ScalarMappable(norm=base.LOSS_NORM, cmap=base.LOSS_CMAP),
                            cax=bar, orientation="horizontal")
    colorbar.set_label("% of the harvest: + shortfall, − surplus (same scale in all three maps)",
                       fontsize=11, color=base.INK)
    fig.text(0.025, 0.018,
             "Maps 2 and 3 are two of the 35 years behind map 1; the model never looks at a single year. "
             "Worst and best years are those of the PCE_ket portfolio. No supplier-to-school allocation is modelled.",
             fontsize=10.5, color=base.MUTED, style="italic")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, facecolor=base.BG)
    plt.close(fig)
    print("wrote", OUT, f"(worst {worst}, best {best})")
    if extra:
        shutil.copy(OUT, extra)
        print("copied to", extra)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
