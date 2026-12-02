"""Map of the 86-candidate instance (PB + PE): Greedy vs PCE_ket before and after the swaps.

Run from the project folder:  python assets/make_map_figure.py [extra_output.png]
Reads data/full_database.xlsx, comparison_results/selected_suppliers*.csv and data/geo/:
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
from matplotlib.colors import TwoSlopeNorm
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
LOSS_CMAP = plt.get_cmap("RdYlGn_r")  # one scale for every map: % of the harvest
LOSS_NORM = TwoSlopeNorm(vmin=-80, vcenter=0, vmax=100)  # + shortfall, − surplus (%)
NO_DATA = "#d4d9e1"  # microregion without 2012 data or without candidates
EXTENT = (-41.55, -33.35, -9.6, -5.95)  # lon min, lon max, lat min, lat max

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


def model_risk_matrix(mode="absolute"):
    """Σ_down exactly as the benchmark builds it: run the code cells of notebook 01."""
    namespace = {}
    notebook = json.loads((ROOT / "1_problem" / "01_data_and_risk_model.ipynb").read_text())
    for cell in notebook["cells"]:
        if cell["cell_type"] == "code" and not {"demo", "project-setup", "standalone-setup",
                                                "method-visual"} & set(cell["metadata"].get("tags", [])):
            exec("".join(cell["source"]), namespace)
    instance = namespace["load_instance"](ROOT / "data" / "full_database.xlsx")
    sigma, _ = namespace["build_downside_semicovariance"](instance, mode=mode)
    return sigma


def load():
    suppliers = pd.read_excel(ROOT / "data" / "full_database.xlsx", sheet_name="suppliers")
    deviation = pd.read_excel(ROOT / "data" / "full_database.xlsx", sheet_name="relative_deviation")
    deviation = deviation.set_index("id")
    deviation.columns = [int(c) for c in deviation.columns]
    suppliers["code"] = suppliers["ibge_code"].astype(str)
    # Model risk per unit of supply: sqrt(Σ_ii) of Σ_down built by the model's own function
    # (01_data_and_risk_model, relative mode) = typical shortfall in bad years over 35 harvests, %.
    # The model multiplies it by expected supply; dot size shows that weight.
    suppliers["risk_pct"] = 100.0 * np.sqrt(np.diag(model_risk_matrix(mode="relative")))
    loss_by_region = suppliers.groupby("code")["risk_pct"].mean()

    micro = {f["properties"]["codarea"]: f["geometry"]
             for uf in (25, 26) for f in features(f"microregions_{uf}.geojson")}
    suppliers[["lon", "lat"]] = [centroid(micro[c]) for c in suppliers["code"]]
    suppliers["lon"] += suppliers["crop"].map(CROP_OFFSET)

    municipalities = {f["properties"]["codarea"]: f["geometry"]
                      for uf in (25, 26) for f in features(f"municipalities_{uf}.geojson")}
    pnae = pd.read_csv(GEO / "pnae_family_farming_2022_pb_pe.csv")
    pnae["purchases"] = pnae["Valor aquisições da agricultura familiar"].fillna(0.0)
    pnae[["lon", "lat"]] = [centroid(municipalities[str(c)]) for c in pnae["IBGE"]]

    def picks(name):
        chosen = pd.read_csv(ROOT / "comparison_results" / name)
        chosen = chosen[chosen["instance"] == "full_database"]
        return {m: set(g["supplier_id"]) for m, g in chosen.groupby("method")}

    final, before = picks("selected_suppliers.csv"), picks("selected_suppliers_before_polish.csv")
    metrics = pd.read_csv(ROOT / "comparison_results" / "benchmark_results.csv")
    metrics = metrics[metrics["instance"] == "full_database"].set_index("method")
    return suppliers, deviation, loss_by_region, micro, pnae, final, before, metrics


def portfolio_metrics(suppliers, deviation, selected):
    """Expected supply, worst-year (2012) shortfall and CVaR-10 %, as in 01_data_and_risk_model."""
    chosen = suppliers[suppliers["id"].isin(selected)]
    supply = chosen["expected_supply"].to_numpy(dtype=float)
    dev = deviation.loc[chosen["id"]].to_numpy(dtype=float)
    observed = ~np.isnan(dev)
    expected_t = (supply[:, None] * observed).sum(axis=0)
    realized_t = (supply[:, None] * np.where(observed, 1.0 + dev, 0.0)).sum(axis=0)
    losses = -100.0 * np.where(expected_t > 0, (realized_t - expected_t) / expected_t, 0.0)
    tail = max(1, int(np.ceil(0.10 * len(losses))))
    return {"supply": supply.sum(), "worst_year": int(deviation.columns[np.argmax(losses)]),
            "worst_loss": losses.max(), "cvar10": np.sort(losses)[-tail:].mean()}


def draw_map(ax, suppliers, loss_by_region, micro, pnae, selected, title, color, norm=None, cmap=None):
    norm, cmap = norm or LOSS_NORM, cmap or LOSS_CMAP
    ax.set_facecolor("#e8eef5")
    for f in features("states_ne.geojson"):
        for ring in polygons(f["geometry"]):
            ax.add_patch(Polygon(ring, closed=True, facecolor="#f3f5f8", edgecolor="#c3ccd8", lw=0.6))
    for code, geometry in micro.items():
        loss = loss_by_region.get(code, np.nan)
        fill = NO_DATA if np.isnan(loss) else cmap(norm(loss))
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
        ax.text(lon + 0.2, lat, name, fontsize=8, color=INK, va="center", ha="left", zorder=6)
    halo = [path_effects.withStroke(linewidth=3.5, foreground="white")]
    for name, lon, lat in (("PARAÍBA", -37.25, -6.55), ("PERNAMBUCO", -38.7, -8.95)):
        ax.text(lon, lat, name, fontsize=9.5, color=INK, fontweight="bold", ha="center",
                path_effects=halo, zorder=6)
    ax.set_xlim(EXTENT[0], EXTENT[1])
    ax.set_ylim(EXTENT[2], EXTENT[3])
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_edgecolor("#c3ccd8")
    ax.set_title(title, fontsize=13.5, fontweight="bold", color=color, loc="left", pad=6)


def metrics_lines(fig, x, values, gap, note, color):
    fig.text(x, 0.325, f"R$ {values['supply'] / 100:,.1f} M/yr expected  ·  "
             f"{values['worst_year']} loss {values['worst_loss']:.1f} %  ·  CVaR-10 % {values['cvar10']:.1f} %",
             fontsize=11.5, color=color, fontweight="bold", va="center")
    fig.text(x, 0.285, f"Objective gap to the proven optimum: {gap:.1f} %  ·  {note}",
             fontsize=11, color=MUTED, va="center")


def main(extra=None):
    suppliers, deviation, loss_by_region, micro, pnae, final, before, metrics = load()
    fig = plt.figure(figsize=(19.2, 7.0), dpi=200)
    fig.patch.set_facecolor(BG)
    fig.text(0.025, 0.925, "PCE_ket on the real supplier map: 86 candidates, 9 qubits",
             fontsize=22, fontweight="bold", color=INK)
    fig.text(0.025, 0.87,
             "Paraíba and Pernambuco · 5 beans, 5 maize and 5 cassava contracts · "
             f"{len(pnae)} school-meal buyers (FNDE PNAE 2022, R$ {pnae['purchases'].sum() / 1e6:,.0f} M "
             "from family farms) · colour = model risk: typical shortfall in bad years, 1990–2024",
             fontsize=12.5, color=MUTED)

    panels = [
        ("1 · Greedy: largest offers", final["Greedy"], "#c25b16",
         metrics.loc["Greedy", "gap_vs_exact_pct"], "no risk term"),
        ("2 · PCE_ket circuit output (9 qubits)", before["PCE_ket"], "#a78bda",
         metrics.loc["PCE_ket", "gap_before_polish_pct"], "before the classical swaps"),
        ("3 · PCE_ket + same-crop swaps", final["PCE_ket"], "#7c48ba",
         metrics.loc["PCE_ket", "gap_vs_exact_pct"],
         "same 15 suppliers as the MILP" if final["PCE_ket"] == final["Exact MILP"]
         else "differs from the MILP optimum"),
    ]
    for k, (title, selected, color, gap, note) in enumerate(panels):
        x = 0.025 + k * 0.325
        ax = fig.add_axes([x, 0.36, 0.31, 0.41])
        draw_map(ax, suppliers, loss_by_region, micro, pnae, selected, title, color)
        metrics_lines(fig, x + 0.004, portfolio_metrics(suppliers, deviation, selected), gap, note, color)

    handles = [Line2D([], [], marker="o", ls="none", ms=10, mfc=c, mec="white", label=crop)
               for crop, c in CROP_COLOR.items()]
    handles += [
        Line2D([], [], marker="o", ls="none", ms=13, mfc="none", mec=INK, mew=2.2,
               label="contracted supplier (circled)"),
        Line2D([], [], marker="s", ls="none", ms=9, mfc="none", mec=CONSUMER,
               label="school-meal buyer (size = PNAE family-farm purchases)"),
        Patch(facecolor=NO_DATA, edgecolor="white", label="no candidate supplier"),
    ]
    fig.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.025, 0.065), ncol=3, frameon=False,
               fontsize=11.5, handletextpad=0.4, columnspacing=1.6)
    bar = fig.add_axes([0.70, 0.16, 0.25, 0.03])
    colorbar = fig.colorbar(plt.cm.ScalarMappable(norm=LOSS_NORM, cmap=LOSS_CMAP), cax=bar,
                            orientation="horizontal")
    colorbar.set_label("% of the harvest: + shortfall, − surplus (same scale in every map)",
                       fontsize=10.5, color=INK)
    fig.text(0.025, 0.025,
             "Dot size = expected supply, the weight the model puts on each supplier's risk. PCE_ket avoids pairs "
             "that fail in the same years. Sources: IBGE PAM 1990–2024, IBGE malhas, FNDE PNAE 2022.",
             fontsize=10.5, color=MUTED, style="italic")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, facecolor=BG)
    plt.close(fig)
    print("wrote", OUT)
    if extra:
        shutil.copy(OUT, extra)
        print("copied to", extra)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
