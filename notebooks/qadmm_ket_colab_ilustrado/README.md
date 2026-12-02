# QADMM_ket presentation notebooks

Read the notebooks in numbered order. Start with `00_start_here.ipynb`, which
runs the whole benchmark with 12, 26 and 86 candidates and shows the figures.
Select **Run All** there to repeat the comparison.

| Notebook | What it explains |
|---|---|
| `00_start_here.ipynb` | Settings, the benchmark run, results table and figures |
| `01_data_and_risk_model.ipynb` | Instances, downside risk, evaluation and quota recovery |
| `02_greedy_baseline.ipynb` | Supply ranking and exact crop quotas |
| `03_classical_admm.ipynb` | Classical KKT solve and the ADMM steps |
| `04_qadmm_ket.ipynb` | Ket circuit, postselection and ADMM updates |
| `05_benchmark_runner.ipynb` | One protocol for the three methods, CSV export |
| `06_figures.ipynb` | Figures 01–08 and the Ket circuit diagram |

`00_start_here` loads notebooks 01–06 with `load_notebooks` from
`nb_loader.py`. It runs their code cells in the current kernel, like IPython's
`%run`, and skips the cells tagged `standalone-setup`, `method-visual`,
`pipeline-visual` and `demo`.

Each of notebooks 01–06 can also be opened on its own. Its first code cell
loads the notebooks it builds on. Notebooks 01–04 end with a demo on the
12-candidate instance; in `04_qadmm_ket` the demo follows one KKT solve through
the Ket circuit and compares it with NumPy.

The 232-candidate instances can be enabled by editing `INSTANCES` in
`00_start_here`. The figures and CSV results are also in `comparison_results/`.

## Colab

Every notebook has an **Open in Colab** badge, and the Solution page of the
website has a Colab button under the view controls for the notebook on screen.
Colab opens the notebook straight from GitHub. Its first code cell (tagged
`colab-setup`, hidden on the website) runs only in Colab: it clones this
repository into `/content/Challenge-1`, moves into this folder and installs
`requirements.txt` when Ket is missing. Any notebook can then run on its own.

To freeze what reviewers run, create a tag and set `REPO_REF` in the
`colab-setup` cells and `COLAB_REF` in `.github/pages/website.yml` to it.
Changes made in Colab stay in Colab unless saved with
**File → Save a copy in GitHub**.

The workflow `.github/workflows/notebooks-test.yml` runs all seven notebooks on
Linux with Python 3.12 on every push that changes them. It then checks with
`.github/notebooks/check_benchmark.py` that every method still selects the
committed portfolios with the same objective values.

`colab/greedy_admm_qadmm_ket_colab_drive.ipynb`, at the repository root, is the
earlier Drive-based launcher. It runs the old ZIP with the earlier file names.

## Presentation graphics

`00_start_here` shows the pipeline overview. Each method notebook contains its
own illustration. These four PNGs are in `assets/`. `00_start_here` also renders
`comparison_results/09_ket_circuit_diagram.png` from the first instance and the
configured risk parameters.
