"""Slide figure: where the 30 contracts go on the 232-producer Northeast instance, Greedy vs. Q-ADMM.

Run from the project folder:  python assets/make_ne_portfolio_map.py [output_dir]
Selections are recomputed with the benchmark code (02 Greedy, 03 ADMM; the ADMM portfolio equals the
Q-ADMM one and the optimum proven by the exact MILP). Boundaries: IBGE malhas API (data/geo).
"""

import json
from pathlib import Path
import shutil
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
GEO = ROOT / "data" / "geo"
INK, MUTED = "#14243a", "#526174"
CROP_COLOR = {"beans": "#9a3412", "maize": "#ca8a04", "cassava": "#15803d"}
CROP_OFFSET = {"beans": -0.09, "maize": 0.0, "cassava": 0.09}
STATES = {"23": "CE", "24": "RN", "25": "PB", "26": "PE", "27": "AL"}
EXTENT = (-41.6, -34.6, -10.6, -2.6)
SKIP = {"project-setup", "colab-setup", "standalone-setup", "demo", "method-visual", "pipeline-visual",
        "method-results"}
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"]})


def rings(geometry):
    if geometry["type"] == "Polygon":
        return [np.asarray(geometry["coordinates"][0])]
    return [np.asarray(p[0]) for p in geometry["coordinates"]]


def centroid(geometry):
    ring = max(rings(geometry), key=len)
    x, y = ring[:, 0], ring[:, 1]
    cross = x * np.roll(y, -1) - np.roll(x, -1) * y
    area = cross.sum() / 2
    return (np.sum((x + np.roll(x, -1)) * cross) / (6 * area), np.sum((y + np.roll(y, -1)) * cross) / (6 * area))


def portfolios():
    ns = {}
    for f in ("1_problem/01_data_and_risk_model.ipynb", "2_classical/02_greedy.ipynb", "2_classical/03_admm.ipynb"):
        for c in json.load(open(ROOT / f))["cells"]:
            if c["cell_type"] == "code" and not SKIP & set(c["metadata"].get("tags", [])):
                exec("".join(c["source"]), ns)
    inst = ns["load_instance"](ROOT / "data" / "extended_northeast.xlsx")
    sigma, _ = ns["build_downside_semicovariance"](inst)
    greedy = ns["solve_greedy"](inst)
    greedy = np.asarray(greedy["x_final"] if isinstance(greedy, dict) else greedy)
    qadmm = np.asarray(ns["solve_classical_admm"](inst, sigma, 0.5)["x_final"])
    return inst.suppliers.reset_index(drop=True), {"Supply only (Greedy)": greedy, "Q-ADMM": qadmm}


def draw(ax, suppliers, x, title, color):
    states = {f["properties"]["codarea"]: f["geometry"]
              for f in json.loads((GEO / "states_ne.geojson").read_text())["features"]}
    for code, geometry in states.items():
        inside = code in STATES
        for ring in rings(geometry):
            ax.add_patch(Polygon(ring, closed=True, facecolor="#fdfdf8" if inside else "#eef1f5",
                                 edgecolor="#c3ccd8", lw=0.6, zorder=0))
    for uf in STATES:
        for f in json.loads((GEO / f"microregions_{uf}.geojson").read_text())["features"]:
            for ring in rings(f["geometry"]):
                ax.add_patch(Polygon(ring, closed=True, fill=False, edgecolor="#d5dbe4", lw=0.4, zorder=1))
    for code, geometry in states.items():
        if code in STATES:
            for ring in rings(geometry):
                ax.add_patch(Polygon(ring, closed=True, fill=False, edgecolor=INK, lw=1.3, zorder=2))
    chosen = x > 0.5
    size = 25 + 420 * np.sqrt(suppliers["expected_supply"] / suppliers["expected_supply"].max())
    ax.scatter(suppliers.loc[~chosen, "lon"], suppliers.loc[~chosen, "lat"], s=14, color="#b8c1cd", zorder=3,
               edgecolor="none")
    ax.scatter(suppliers.loc[chosen, "lon"], suppliers.loc[chosen, "lat"], s=size[chosen],
               color=suppliers.loc[chosen, "crop"].map(CROP_COLOR), edgecolor="white", lw=1.0, zorder=4)
    labels = {"CE": (-39.7, -4.9), "RN": (-36.6, -5.55), "PB": (-36.9, -7.0), "PE": (-38.6, -8.55),
              "AL": (-37.55, -9.5)}
    for name, (lon, lat) in labels.items():
        ax.text(lon, lat, name, fontsize=13, fontweight="bold", color=INK, ha="center", va="center", zorder=5,
                bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.75))
    counts = suppliers.loc[chosen, "state"].value_counts()
    summary = "  ·  ".join(f"{s} {int(counts.get(s, 0))}" for s in ("CE", "RN", "PB", "PE", "AL"))
    ax.set_title(title, fontsize=15, fontweight="bold", color=color, loc="left", pad=6)
    ax.text(0.5, -0.02, summary, transform=ax.transAxes, fontsize=13, color=INK, va="top", ha="center",
            fontweight="bold")
    ax.set_xlim(EXTENT[0], EXTENT[1])
    ax.set_ylim(EXTENT[2], EXTENT[3])
    ax.set_aspect("equal")
    ax.axis("off")


def main(extra_dir=None):
    suppliers, picks = portfolios()
    micro = {}
    for uf in STATES:
        for f in json.loads((GEO / f"microregions_{uf}.geojson").read_text())["features"]:
            micro[f["properties"]["codarea"]] = f["geometry"]
    suppliers[["lon", "lat"]] = [centroid(micro[str(c)]) for c in suppliers["ibge_code"]]
    suppliers["lon"] += suppliers["crop"].map(CROP_OFFSET)

    fig = plt.figure(figsize=(12.0, 5.6))
    grid = fig.add_gridspec(1, 3, width_ratios=[1, 1, 0.62], wspace=0.04)
    for k, ((title, x), color) in enumerate(zip(picks.items(), ("#c25b16", "#5d158e"))):
        draw(fig.add_subplot(grid[0, k]), suppliers, x, title, color)
    side = fig.add_subplot(grid[0, 2])
    side.axis("off")
    handles = [Line2D([], [], marker="o", ls="none", ms=13, mfc=c, mec="white", label=crop)
               for crop, c in CROP_COLOR.items()]
    handles.append(Line2D([], [], marker="o", ls="none", ms=7, mfc="#b8c1cd", mec="none", label="not contracted"))
    legend = side.legend(handles=handles, title="Contracted", loc="upper left", frameon=False, fontsize=13.5,
                         title_fontsize=14, handletextpad=0.4, labelspacing=0.8, bbox_to_anchor=(0.0, 0.97))
    legend.get_title().set_fontweight("bold")
    legend._legend_box.align = "left"
    sizes = [Line2D([], [], marker="o", ls="none", mfc="#8a94a3", mec="white", ms=v, label=lab)
             for v, lab in ((6, "small"), (11, "medium"), (17, "large"))]
    legend2 = side.legend(handles=sizes, title="Expected supply", loc="upper left", frameon=False, fontsize=13,
                          title_fontsize=14, handletextpad=0.6, labelspacing=0.7, bbox_to_anchor=(0.0, 0.53))
    legend2.get_title().set_fontweight("bold")
    legend2._legend_box.align = "left"
    side.add_artist(legend)
    side.text(0.0, 0.0, "30 contracts:\n10 beans, 10 maize,\n10 cassava", transform=side.transAxes,
              fontsize=12.5, color=MUTED, va="bottom", linespacing=1.35)
    out = ROOT / "comparison_results" / "15_portfolio_map_232"
    for suffix, options in ((".pdf", {}), (".png", {"dpi": 250})):
        fig.savefig(out.with_suffix(suffix), transparent=True, bbox_inches="tight", pad_inches=0.05, **options)
        if extra_dir:
            shutil.copy(out.with_suffix(suffix), Path(extra_dir) / f"portfolio_map_232{suffix}")
    plt.close(fig)
    print("wrote", out.with_suffix(".png"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
