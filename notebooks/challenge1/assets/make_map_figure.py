"""Map of the problem and the solution on the 86-candidate instance (PB + PE).

Run from the project folder:  python assets/make_map_figure.py [extra_output.png]
Reads data/full_database.xlsx, comparison_results/selected_suppliers.csv and data/geo/:
IBGE microregion, municipality and state boundaries (servicodados.ibge.gov.br/api/v3/malhas)
and FNDE PNAE 2022 family-farming purchases by municipality.
Writes comparison_results/10_supplier_map.png.
"""

import json
from pathlib import Path
import shutil
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Polygon
import matplotlib.patheffects as path_effects
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
GEO = ROOT / "data" / "geo"
OUT = ROOT / "comparison_results" / "10_supplier_map.png"

INK, MUTED, BG = "#14243a", "#526174", "#f5f8fc"
CROP_COLOR = {"beans": "#9a3412", "maize": "#ca8a04", "cassava": "#15803d"}
CROP_OFFSET = {"beans": -0.075, "maize": 0.0, "cassava": 0.075}  # degrees of longitude
CONSUMER = "#2458a3"
LOSS_CMAP = plt.get_cmap("YlOrRd")
LOSS_NORM = Normalize(0, 100)
NO_DATA = "#d4d9e1"  # microregion without 2012 data or without candidates
EXTENT = (-41.55, -33.9, -9.6, -5.95)  # lon min, lon max, lat min, lat max

plt.rcParams.update({"font.family": "DejaVu Sans"})


def features(name):
    return json.loads((GEO / name).read_text())["features"]


def polygons(geometry):
    """Outer rings of a (Multi)Polygon as (k, 2) arrays."""
    coords = geometry["coordinates"]
    rings = [coords[0]] if geometry["type"] == "Polygon" else [poly[0] for poly in coords]
    return [np.asarray(ring, dtype=float) for ring in rings]


def centroid(geometry):
    """Area-weighted centroid of the largest ring (shoelace formula)."""
    ring = max(polygons(geometry), key=len)
    x, y = ring[:, 0], ring[:, 1]
    cross = x * np.roll(y, -1) - np.roll(x, -1) * y
    area = cross.sum() / 2.0
    return (np.sum((x + np.roll(x, -1)) * cross) / (6 * area),
            np.sum((y + np.roll(y, -1)) * cross) / (6 * area))


def load():
    suppliers = pd.read_excel(ROOT / "data" / "full_database.xlsx", sheet_name="suppliers")
    deviation = pd.read_excel(ROOT / "data" / "full_database.xlsx", sheet_name="relative_deviation")
    deviation = deviation.set_index("id")
    deviation.columns = [int(c) for c in deviation.columns]
    suppliers["code"] = suppliers["ibge_code"].astype(str)
    suppliers["loss_2012"] = -100.0 * suppliers["id"].map(deviation[2012])
    loss_by_region = suppliers.groupby("code")["loss_2012"].mean().clip(lower=0)

    micro = {f["properties"]["codarea"]: f["geometry"]
             for uf in (25, 26) for f in features(f"microregions_{uf}.geojson")}
    suppliers[["lon", "lat"]] = [centroid(micro[c]) for c in suppliers["code"]]
    suppliers["lon"] += suppliers["crop"].map(CROP_OFFSET)

    municipalities = {f["properties"]["codarea"]: f["geometry"]
                      for uf in (25, 26) for f in features(f"municipalities_{uf}.geojson")}
    pnae = pd.read_csv(GEO / "pnae_family_farming_2022_pb_pe.csv")
    pnae["purchases"] = pnae["Valor aquisições da agricultura familiar"].fillna(0.0)
    pnae[["lon", "lat"]] = [centroid(municipalities[str(c)]) for c in pnae["IBGE"]]

    chosen = pd.read_csv(ROOT / "comparison_results" / "selected_suppliers.csv")
    chosen = chosen[chosen["instance"] == "full_database"]
    picks = {m: set(g["supplier_id"]) for m, g in chosen.groupby("method")}
    metrics = pd.read_csv(ROOT / "comparison_results" / "benchmark_results.csv")
    metrics = metrics[metrics["instance"] == "full_database"].set_index("method")
    return suppliers, loss_by_region, micro, pnae, picks, metrics


def draw_map(ax, suppliers, loss_by_region, micro, pnae, selected, title, color):
    ax.set_facecolor("#e8eef5")
    for f in features("states_ne.geojson"):
        for ring in polygons(f["geometry"]):
            ax.add_patch(Polygon(ring, closed=True, facecolor="#f3f5f8", edgecolor="#c3ccd8", lw=0.6))
    for code, geometry in micro.items():
        loss = loss_by_region.get(code, np.nan)
        fill = NO_DATA if np.isnan(loss) else LOSS_CMAP(LOSS_NORM(loss))
        for ring in polygons(geometry):
            ax.add_patch(Polygon(ring, closed=True, facecolor=fill, edgecolor="white", lw=0.6, alpha=0.9))
    for f in features("states_ne.geojson"):
        if f["properties"]["codarea"] in ("25", "26"):
            for ring in polygons(f["geometry"]):
                ax.add_patch(Polygon(ring, closed=True, fill=False, edgecolor=INK, lw=1.4))

    sizes = 8 + 260 * np.sqrt(pnae["purchases"] / pnae["purchases"].max())
    ax.scatter(pnae["lon"], pnae["lat"], s=sizes, marker="s", facecolor="none",
               edgecolor=CONSUMER, lw=0.7, alpha=0.55, zorder=3)

    supply = 12 + 320 * np.sqrt(suppliers["expected_supply"] / suppliers["expected_supply"].max())
    ax.scatter(suppliers["lon"], suppliers["lat"], s=supply, c=suppliers["crop"].map(CROP_COLOR),
               edgecolor="white", lw=0.6, zorder=4)
    mask = suppliers["id"].isin(selected)
    ax.scatter(suppliers.loc[mask, "lon"], suppliers.loc[mask, "lat"], s=supply[mask] * 2.6 + 140,
               facecolor="none", edgecolor=color, lw=2.4, zorder=5)

    for name, lon, lat in (("João Pessoa", -34.86, -7.12), ("Recife", -34.88, -8.05)):
        ax.text(lon + 0.05, lat, name, fontsize=9, color=INK, va="center", ha="left", zorder=6)
    halo = [path_effects.withStroke(linewidth=3.5, foreground="white")]
    for name, lon, lat in (("PARAÍBA", -37.25, -6.55), ("PERNAMBUCO", -38.7, -8.95)):
        ax.text(lon, lat, name, fontsize=11.5, color=INK, fontweight="bold", ha="center",
                path_effects=halo, zorder=6)
    ax.set_xlim(EXTENT[0], EXTENT[1])
    ax.set_ylim(EXTENT[2], EXTENT[3])
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_edgecolor("#c3ccd8")
    ax.set_title(title, fontsize=15, fontweight="bold", color=color, loc="left", pad=8)


def metrics_line(fig, x, row, color):
    text = (f"Expected supply  R$ {row.expected_supply_r10k / 100:,.1f} M/yr      "
            f"2012 shortfall  {row.worst_year_loss_pct:.1f} %      "
            f"CVaR-10 %  {row.cvar10_loss_pct:.1f} %")
    fig.text(x, 0.262, text, fontsize=12.5, color=color, fontweight="bold", va="center")


def main(extra=None):
    suppliers, loss_by_region, micro, pnae, picks, metrics = load()
    fig = plt.figure(figsize=(19.2, 9.4), dpi=200)
    fig.patch.set_facecolor(BG)
    fig.text(0.03, 0.94, "Which family-farm suppliers should feed public schools in Paraíba and Pernambuco?",
             fontsize=22, fontweight="bold", color=INK)
    fig.text(0.03, 0.895,
             "86 candidates (IBGE microregion × crop) · 5 beans, 5 maize and 5 cassava contracts · "
             f"{len(pnae)} school-meal buyers (FNDE PNAE 2022, R$ {pnae['purchases'].sum() / 1e6:,.0f} M "
             "from family farms) · colour = harvest loss in the 2012 drought",
             fontsize=12.5, color=MUTED)

    left = fig.add_axes([0.03, 0.30, 0.46, 0.52])
    right = fig.add_axes([0.51, 0.30, 0.46, 0.52])
    draw_map(left, suppliers, loss_by_region, micro, pnae, picks["Greedy"],
             "Problem · Greedy picks the largest offers", "#c25b16")
    draw_map(right, suppliers, loss_by_region, micro, pnae, picks["Exact MILP"],
             "Solution · proven optimum (QADMM_ket = PCE_ket = MILP)", "#7c48ba")
    metrics_line(fig, 0.035, metrics.loc["Greedy"], "#c25b16")
    metrics_line(fig, 0.515, metrics.loc["Exact MILP"], "#7c48ba")

    handles = [Line2D([], [], marker="o", ls="none", ms=10, mfc=c, mec="white", label=crop)
               for crop, c in CROP_COLOR.items()]
    handles += [
        Line2D([], [], marker="o", ls="none", ms=13, mfc="none", mec=INK, mew=2.2,
               label="contracted supplier (circled)"),
        Line2D([], [], marker="s", ls="none", ms=9, mfc="none", mec=CONSUMER,
               label="school-meal buyer (size = PNAE family-farm purchases)"),
        Patch(facecolor=NO_DATA, edgecolor="white", label="no 2012 data / no candidate"),
    ]
    fig.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.03, 0.1), ncol=3, frameon=False,
               fontsize=11.5, handletextpad=0.4, columnspacing=1.6)
    bar = fig.add_axes([0.70, 0.15, 0.25, 0.024])
    colorbar = fig.colorbar(plt.cm.ScalarMappable(norm=LOSS_NORM, cmap=LOSS_CMAP), cax=bar,
                            orientation="horizontal")
    colorbar.set_label("Harvest loss in the microregion, 2012 drought (%)", fontsize=11, color=INK)
    fig.text(0.03, 0.035,
             "Dot size = expected supply. Same instance, same evaluation: the optimum gives up some supply "
             "to avoid suppliers that failed together in 2012. Sources: IBGE PAM 1990–2024, IBGE malhas, "
             "FNDE PNAE 2022.", fontsize=10.5, color=MUTED, style="italic")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, facecolor=BG)
    plt.close(fig)
    print("wrote", OUT)
    if extra:
        shutil.copy(OUT, extra)
        print("copied to", extra)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
