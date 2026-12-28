"""Slide figures: what the risk matrix contains, on the map. No method, no selection.

Run from the project folder:  python assets/make_risk_maps.py [output_dir]
  risk_own_map.pdf     diagonal of Σ: typical shortfall of each microregion (mean of its crops), %
  risk_shared_map.pdf  one row of Σ: correlation of bean shortfalls with Garanhuns beans
Legends and colour bars sit inside the maps; comments and equations belong on the slide.
"""

from pathlib import Path
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_map_figure as base  # noqa: E402
import make_candidates_map as cand  # noqa: E402  (same canvas, fonts and southern legend strip)

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import Normalize  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
import numpy as np  # noqa: E402

OUT = base.ROOT / "comparison_results"
REFERENCE = ("Garanhuns", "beans")
SHORTFALL_NORM = Normalize(0, 60)
SHORTFALL_CMAP = plt.get_cmap("YlOrRd")
CORR_NORM, CORR_CMAP = Normalize(0, 1), plt.get_cmap("PuRd")
LON = (-41.45, -34.7)  # cropped to the two states: taller maps on a slide


def canvas():
    width = 8.0
    fig = plt.figure(figsize=(width, width * (base.EXTENT[3] - cand.SOUTH) / (LON[1] - LON[0])))
    fig.patch.set_alpha(0.0)
    return fig, fig.add_axes([0, 0, 1, 1])


def finish(ax):
    ax.set_ylim(cand.SOUTH, base.EXTENT[3])
    ax.set_xlim(*LON)
    for label in list(ax.texts):
        if label.get_text() in ("João Pessoa", "Recife"):  # city names sat in the sea, now cropped
            label.remove()
    for spine in ax.spines.values():
        spine.set_visible(False)
    for label in ax.texts:
        label.set_fontsize(label.get_fontsize() * 1.5)


def colorbar(fig, norm, cmap, label, ticks):
    bar = fig.add_axes([0.035, 0.07, 0.42, 0.033])
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=bar, orientation="horizontal", ticks=ticks)
    cb.ax.tick_params(labelsize=11)
    bar.set_title(label, fontsize=12.5, loc="left", pad=6)


def crops_legend(ax, crops):
    counts = {c: n for c, n in crops}
    handles = [Line2D([], [], marker="o", ls="none", ms=11, mfc=base.CROP_COLOR[c], mec="white", label=c)
               for c in counts]
    legend = ax.legend(handles=handles, title="Candidates", loc="upper left", bbox_to_anchor=(0.005, 0.995),
                       fontsize=13, title_fontsize=13.5, borderpad=0.5, labelspacing=0.35, handletextpad=0.3)
    legend.get_title().set_fontweight("bold")
    legend.get_frame().set_edgecolor("#c3ccd8")


def save(fig, name, extra_dir):
    for suffix, options in ((".pdf", {}), (".png", {"dpi": 300})):
        fig.savefig(OUT / f"{name}{suffix}", transparent=True, **options)
        if extra_dir:
            shutil.copy(OUT / f"{name}{suffix}", Path(extra_dir) / f"{name}{suffix}")
    plt.close(fig)
    print("wrote", name)


def main(extra_dir=None):
    plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"]})
    suppliers, _, risk_by_region, micro, pnae, _, _, _ = base.load()

    # 1 · own risk: diagonal of Σ (relative), mean of the crops in each microregion
    fig, ax = canvas()
    base.draw_map(ax, suppliers, risk_by_region, micro, pnae, set(), "", base.INK,
                  norm=SHORTFALL_NORM, cmap=SHORTFALL_CMAP)
    finish(ax)
    crops_legend(ax, [(c, 0) for c in base.CROP_COLOR])
    colorbar(fig, SHORTFALL_NORM, SHORTFALL_CMAP, "typical shortfall in bad years (% of the harvest)", [0, 20, 40, 60])
    save(fig, "risk_own_map", extra_dir)

    # 2 · shared risk: correlation of every bean candidate's shortfalls with the reference
    relative = base.model_risk_matrix(mode="relative")
    corr = relative / np.sqrt(np.outer(np.diag(relative), np.diag(relative)))
    ref = suppliers.index[(suppliers["microregion"] == REFERENCE[0]) & (suppliers["crop"] == REFERENCE[1])][0]
    beans = (suppliers["crop"] == REFERENCE[1]).to_numpy()
    shared = suppliers.loc[beans].assign(c=corr[ref, beans]).groupby("code")["c"].mean()
    fig, ax = canvas()
    base.draw_map(ax, suppliers[beans], shared, micro, pnae, set(), "", base.INK, norm=CORR_NORM, cmap=CORR_CMAP)
    star = suppliers.loc[ref]
    ax.scatter([star["lon"]], [star["lat"]], marker="*", s=700, color="#ffd23f", edgecolor=base.INK, lw=1.3, zorder=7)
    finish(ax)
    legend = ax.legend(handles=[Line2D([], [], marker="o", ls="none", ms=11, mfc=base.CROP_COLOR["beans"], mec="white",
                                       label="bean candidate"),
                                Line2D([], [], marker="*", ls="none", ms=17, mfc="#ffd23f", mec=base.INK,
                                       label=f"{REFERENCE[0]} beans")],
                       loc="upper left", bbox_to_anchor=(0.005, 0.995), fontsize=13, borderpad=0.5,
                       labelspacing=0.4, handletextpad=0.3)
    legend.get_frame().set_edgecolor("#c3ccd8")
    colorbar(fig, CORR_NORM, CORR_CMAP, f"shortfalls shared with {REFERENCE[0]} beans (correlation)", [0, 0.5, 1])
    save(fig, "risk_shared_map", extra_dir)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
