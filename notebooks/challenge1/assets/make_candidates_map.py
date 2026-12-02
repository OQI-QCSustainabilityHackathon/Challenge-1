"""Slide figure: the 86 candidate producers and the school-meal buyers. No risk, no method, no selection.

Run from the project folder:  python assets/make_candidates_map.py [extra_output.pdf ...]
Reuses make_map_figure.py (same data and map style). Legends sit inside the map; all comments
and equations belong on the slide. Writes comparison_results/13_candidates_map.pdf (and .png).
"""

from pathlib import Path
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_map_figure as base  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import ListedColormap, Normalize  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
import numpy as np  # noqa: E402

OUT = base.ROOT / "comparison_results" / "13_candidates_map"
LAND = "#fdfdf8"
SOUTH = -10.25  # extra strip below Pernambuco for the legends
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"]})


def main(extras=()):
    suppliers, _, _, micro, pnae, _, _, _ = base.load()
    plain = {code: 0.0 for code in micro}  # every microregion the same neutral colour

    fig = plt.figure(figsize=(8.0, 8.0 * (base.EXTENT[3] - SOUTH) / (base.EXTENT[1] - base.EXTENT[0])))
    fig.patch.set_alpha(0.0)
    ax = fig.add_axes([0, 0, 1, 1])
    base.draw_map(ax, suppliers, plain, micro, pnae, set(), "", base.INK,
                  norm=Normalize(0, 1), cmap=ListedColormap([LAND]))
    ax.set_ylim(SOUTH, base.EXTENT[3])

    counts = suppliers["crop"].value_counts()
    crops = [Line2D([], [], marker="o", ls="none", ms=11, mfc=color, mec="white",
                    label=f"{crop} ({counts[crop]})") for crop, color in base.CROP_COLOR.items()]
    legend = ax.legend(handles=crops, title="Candidates", loc="upper left", bbox_to_anchor=(0.005, 0.995),
                       frameon=True, fontsize=13, title_fontsize=13.5, handletextpad=0.3, borderpad=0.5,
                       labelspacing=0.35)
    legend.get_title().set_fontweight("bold")
    legend.get_frame().set_edgecolor("#c3ccd8")
    ax.add_artist(legend)

    # Dot and square sizes, with the same scaling as draw_map
    top_supply = suppliers["expected_supply"].max()
    supply_sizes = [Line2D([], [], marker="o", ls="none", mfc="#8a94a3", mec="white",
                           ms=np.sqrt(12 + 320 * np.sqrt(v / top_supply)), label=f"{v:g}")
                    for v in (10, 100, 600)]
    sizes = ax.legend(handles=supply_sizes, title="Expected supply (R$ 10k / year)", loc="lower left",
                      bbox_to_anchor=(0.005, 0.005), ncol=4, frameon=True, fontsize=12.5, title_fontsize=12.5,
                      handletextpad=0.2, columnspacing=0.8, borderpad=0.5)
    sizes.get_frame().set_edgecolor("#c3ccd8")
    ax.add_artist(sizes)

    buyer = [Line2D([], [], marker="s", ls="none", ms=10, mfc="none", mec=base.CONSUMER,
                    label="school-meal buyer\n(PNAE 2022)")]
    buyers = ax.legend(handles=buyer, loc="lower right", bbox_to_anchor=(0.995, 0.005), frameon=True,
                       fontsize=12.5, handletextpad=0.4, borderpad=0.5)
    buyers.get_frame().set_edgecolor("#c3ccd8")
    for spine in ax.spines.values():
        spine.set_visible(False)
    for label in ax.texts:  # state and city names, enlarged for the slide
        label.set_fontsize(label.get_fontsize() * 1.5)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    for suffix, options in ((".pdf", {}), (".png", {"dpi": 300})):
        fig.savefig(OUT.with_suffix(suffix), transparent=True, **options)
        print("wrote", OUT.with_suffix(suffix))
    plt.close(fig)
    for extra in extras:
        shutil.copy(OUT.with_suffix(Path(extra).suffix), extra)
        print("copied to", extra)


if __name__ == "__main__":
    main(sys.argv[1:])
