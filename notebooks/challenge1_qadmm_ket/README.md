# Challenge 1 · QADMM_ket benchmark notebooks

`00_full_benchmark.ipynb` runs the complete benchmark on its own, locally or in
Colab: the 12-, 26- and 86-candidate instances, every method, the results tables
and the figures. The numbered folders explain each part.

```
00_full_benchmark.ipynb          runs everything, tables and figures
1_problem/
  01_data_and_risk_model.ipynb   instances, downside risk, evaluation, quota recovery
2_classical/
  02_greedy.ipynb                baseline: supply ranking under exact quotas
  03_admm.ipynb                  baseline: same ADMM, KKT solve with NumPy
  04_exact_milp.ipynb            reference: proven optimum with HiGHS
3_quantum/
  05_qadmm_ket.ipynb             Ket circuit for the KKT solve inside ADMM (log2 N qubits)
  06_qaoa_ket.ipynb              QAOA on the binary problem, one qubit per supplier
  07_pce_ket.ipynb               improved: Pauli-correlation encoding, about sqrt(N) qubits
4_benchmark/
  08_runner.ipynb                one protocol for every method, gaps, CSV export
  09_figures.ipynb               figures 01–08 and the Ket circuit diagram
data/  assets/  comparison_results/  nb_loader.py  requirements.txt
```

## How the notebooks find each other

Every notebook starts with a `project-setup` cell (hidden on the website). It
moves to this folder, the one with `nb_loader.py`, so that `data/`, `assets/` and
the other notebooks resolve the same way in Colab, Jupyter and CI. In Colab it
first clones the repository into `/content/Challenge-1` and installs
`requirements.txt` when Ket is missing.

`00_full_benchmark` loads notebooks 01–09 with `load_notebooks` from
`nb_loader.py`. It runs their code cells in the current kernel, like IPython's
`%run`, and skips the cells tagged `project-setup`, `standalone-setup`,
`method-visual`, `pipeline-visual`, `demo` and `method-results`.

Each of notebooks 01–09 can also be opened on its own. Its `standalone-setup`
cell loads the notebooks it builds on. Notebooks 01–07 have a demo with the
method's own diagnostics (KKT size and condition number, qubits and gates,
linearized pairs); in `05_qadmm_ket` it follows one KKT solve through the Ket
circuit and compares it with NumPy.

The method notebooks 02–07 then close with the same results table: their method
on the three standard instances next to the Exact MILP rows, with the gap to the
proven optimum before and after the shared same-crop swaps. `00_full_benchmark`
shows that table with every method. On these instances the swaps alone reach the
optimum from any start, so the before-polish gap is the column that separates methods.
QAOA_ket needs one qubit per supplier and is recorded as not run above 16 qubits.

The 232-candidate instances can be enabled by editing `INSTANCES` in
`00_full_benchmark`. The figures and CSV results are also in `comparison_results/`.

## Colab

Every notebook has an **Open in Colab** badge, and the Solution page of the
website has a Colab button under the view controls for the notebook on screen.

To freeze what reviewers run, create a tag and set `REPO_REF` in the
`project-setup` cells and `COLAB_REF` in `.github/pages/website.yml` to it.
Changes made in Colab stay in Colab unless saved with
**File → Save a copy in GitHub**.

## Tests

The workflow `.github/workflows/notebooks-test.yml` runs every notebook on Linux
with Python 3.12 on each push that changes them. `.github/notebooks/check_benchmark.py`
then checks that every method still selects the committed portfolios with the
same objective values, and that no method exceeds the proven MILP optimum.

`colab/greedy_admm_qadmm_ket_colab_drive.ipynb`, at the repository root, is the
earlier Drive-based launcher. It runs the old ZIP with the earlier file names.

## Presentation graphics

Each notebook from 00 to 07 opens with an **At a glance** figure right after its
header. The eight PNGs in `assets/` are drawn by `assets/make_method_figures.py`
(matplotlib; the problem and Greedy figures read `data/instance_small.xlsx`).
Run `python assets/make_method_figures.py` from this folder to redraw them.

`00_full_benchmark` also renders `comparison_results/09_ket_circuit_diagram.png`
from the first instance and the configured risk parameters.

On the website, cells tagged `hide-input` show only their output: the figures,
the setup cells and the closing results tables.
