# QADMM_ket presentation notebooks

Open `greedy_admm_qadmm_ket.ipynb` in Jupyter from this folder. The notebook
already displays the recorded run with 12, 26 and 86 candidates and the eight
figures. Select **Run All** to repeat the comparison.

The main notebook loads `results.ipynb`, `naive_greedy.ipynb`, `admm.ipynb`,
`qadmm_ket.ipynb` and `plots.ipynb` with IPython's `%run`. Open these files
separately as presentation sections. Run the comparison from the main
notebook so the definitions are loaded in dependency order.

In Colab, open the main notebook and upload `qadmm_ket_colab_ilustrado.zip` to the runtime under `/content`. Add a code cell before Settings and run:

```python
!unzip -oq /content/qadmm_ket_colab_ilustrado.zip -d /content
%cd /content/qadmm_ket_colab_ilustrado
```

Run all cells with the default settings for the three standard instances. The included
232-candidate instances can be enabled by editing `INSTANCES`.

The eight PNGs and accompanying results are also in `comparison_results/`.

## Presentation graphics

The main notebook shows the pipeline overview. Each method notebook contains
its own illustration. These four PNGs are in `assets/`. The main notebook
also renders `comparison_results/09_ket_circuit_diagram.png` from the first
instance and the configured risk parameters. It shows the logical circuit
and a recorded SELECT excerpt. Figures 01–08 remain the benchmark figures.
