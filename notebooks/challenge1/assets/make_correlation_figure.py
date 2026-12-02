"""Slide figure: correlation of harvest shortfalls for the full, medium and small instances.

Run from the project folder:  python assets/make_correlation_figure.py [extra_output_dir]
Each matrix is built by the model's own code (notebook 01, Σ_down in relative mode, normalised to a
correlation). One colour scale for the three panels; comments belong on the slide.
Writes comparison_results/14_risk_correlation_instances_{a_full,b_medium,c_small}.pdf (and .png).
"""

import json
from pathlib import Path
import shutil
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "comparison_results" / "14_risk_correlation_instances"
INK = "#14243a"
CROPS = ("beans", "maize", "cassava")
CROP_COLOR = {"beans": "#9a3412", "maize": "#ca8a04", "cassava": "#15803d"}
CMAP, NORM = plt.get_cmap("PuRd"), Normalize(0.0, 1.0)  # same scale as the shared-risk map
INSTANCES = (("full_database", "86 suppliers · PB + PE"),
             ("instance_medium", "26 suppliers · PE"),
             ("instance_small", "12 suppliers"))
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"]})


def model_namespace():
    """Run the code cells of notebook 01 to get load_instance and build_downside_semicovariance."""
    namespace = {}
    notebook = json.loads((ROOT / "1_problem" / "01_data_and_risk_model.ipynb").read_text())
    for cell in notebook["cells"]:
        if cell["cell_type"] == "code" and not {"demo", "project-setup", "standalone-setup", "colab-setup",
                                                "method-visual", "method-results"} & set(
                cell["metadata"].get("tags", [])):
            exec("".join(cell["source"]), namespace)
    return namespace


def correlation(namespace, name):
    instance = namespace["load_instance"](ROOT / "data" / f"{name}.xlsx")
    relative, _ = namespace["build_downside_semicovariance"](instance, mode="relative")
    corr = relative / np.sqrt(np.outer(np.diag(relative), np.diag(relative)))
    suppliers = instance.suppliers.reset_index(drop=True)
    rank = suppliers["crop"].map({c: k for k, c in enumerate(CROPS)})
    # crop blocks, then IBGE code: the same region order in every crop
    order = suppliers.assign(rank=rank).sort_values(["rank", "ibge_code"]).index.to_numpy()
    return corr[np.ix_(order, order)], suppliers.loc[order].reset_index(drop=True)


def draw(ax, corr, suppliers, title, labels):
    n = len(suppliers)
    ax.imshow(corr, cmap=CMAP, norm=NORM, interpolation="nearest")
    bounds = np.cumsum([0] + [int((suppliers["crop"] == c).sum()) for c in CROPS])
    for b in bounds[1:-1]:
        ax.axhline(b - 0.5, color="white", lw=2.0)
        ax.axvline(b - 0.5, color="white", lw=2.0)
    if labels:  # name every row: microregion
        names = suppliers["microregion"].str.replace("Vale do ", "V. ")
        ax.set_yticks(range(n), names, fontsize=10.5)
        for tick, crop in zip(ax.get_yticklabels(), suppliers["crop"]):
            tick.set_color(CROP_COLOR[crop])
    else:
        ax.set_yticks([])
    centers = (bounds[:-1] + bounds[1:]) / 2 - 0.5
    ax.set_xticks(centers, CROPS, fontsize=13, fontweight="bold")
    for tick, crop in zip(ax.get_xticklabels(), CROPS):
        tick.set_color(CROP_COLOR[crop])
    ax.tick_params(length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_title(title, fontsize=14.5, fontweight="bold", color=INK, pad=7)


def main(extra_dir=None):
    """One image per instance: the matrix, with its colour bar standing on the right."""
    namespace = model_namespace()
    side, bar_gap, bar_width = 3.0, 0.15, 0.13  # inches; every matrix gets the same size
    for key, (name, title) in zip(("a_full", "b_medium", "c_small"), INSTANCES):
        corr, suppliers = correlation(namespace, name)
        labels = len(suppliers) <= 12
        left = 1.15 if labels else 0.05  # room for the region names of the small instance
        width, height = left + side + bar_gap + bar_width + 0.9, side + 0.95
        fig = plt.figure(figsize=(width, height))
        fig.patch.set_alpha(0.0)
        draw(fig.add_axes([left / width, 0.5 / height, side / width, side / height]),
             corr, suppliers, title, labels)
        bar = fig.add_axes([(left + side + bar_gap) / width, 0.5 / height, bar_width / width, side / height])
        colorbar = fig.colorbar(plt.cm.ScalarMappable(norm=NORM, cmap=CMAP), cax=bar)
        colorbar.ax.tick_params(labelsize=11)
        colorbar.set_label("correlation of harvest shortfalls", fontsize=12, color=INK)
        out = OUT.with_name(f"{OUT.name}_{key}")
        OUT.parent.mkdir(parents=True, exist_ok=True)
        for suffix, options in ((".pdf", {}), (".png", {"dpi": 300})):
            fig.savefig(out.with_suffix(suffix), transparent=True, bbox_inches="tight", pad_inches=0.05,
                        **options)
        plt.close(fig)
        print(f"wrote {out.name}.pdf: {len(suppliers)} suppliers, mean off-diagonal correlation "
              f"{corr[~np.eye(len(corr), dtype=bool)].mean():.2f}")
        if extra_dir:
            for suffix in (".pdf", ".png"):
                shutil.copy(out.with_suffix(suffix), Path(extra_dir) / f"risk_correlation_{key}{suffix}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
