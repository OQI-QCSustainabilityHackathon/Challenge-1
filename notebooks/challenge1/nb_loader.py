"""Load the definitions of companion notebooks into the running kernel.

This works like IPython's ``%run notebook.ipynb``: each code cell runs in the
current namespace. Cells tagged for presentation are skipped, so a notebook
can show its own illustration and demo when opened on its own without
repeating them when another notebook loads it.
"""

from pathlib import Path

import nbformat
from IPython import get_ipython

# Cells with these tags only run when their notebook is opened directly.
SKIP_TAGS = {"project-setup", "colab-setup", "standalone-setup", "method-visual", "pipeline-visual", "demo", "method-results"}


def load_notebooks(*names: str) -> None:
    """Run the code cells of each notebook, in order, skipping SKIP_TAGS."""
    shell = get_ipython()
    if shell is None:
        raise RuntimeError("load_notebooks must run inside Jupyter or IPython.")
    folder = Path(__file__).resolve().parent
    for name in names:
        notebook = nbformat.read(folder / name, as_version=4)
        for cell in notebook.cells:
            tags = set(cell.metadata.get("tags", []))
            if cell.cell_type != "code" or tags & SKIP_TAGS:
                continue
            shell.run_cell(cell.source, silent=True).raise_error()
