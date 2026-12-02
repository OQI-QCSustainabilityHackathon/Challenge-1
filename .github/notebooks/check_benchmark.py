"""Compare a fresh benchmark run with the results committed to the repository.

Run from the project folder after executing 00_full_benchmark.ipynb. Runtimes and
simulator round-off may differ between machines; the selected portfolios,
their objective values and quota feasibility must not.
"""

import io
import subprocess
import sys
from pathlib import Path

import pandas as pd

RESULTS = Path(sys.argv[1] if len(sys.argv) > 1 else "comparison_results")
KEY = ["instance", "method"]


def committed(name: str) -> pd.DataFrame:
    text = subprocess.run(["git", "show", f"HEAD:./{RESULTS / name}"],
                          check=True, capture_output=True, text=True).stdout
    return pd.read_csv(io.StringIO(text))


def fresh(name: str) -> pd.DataFrame:
    return pd.read_csv(RESULTS / name)


errors = []

old, new = committed("benchmark_results.csv"), fresh("benchmark_results.csv")
merged = old.merge(new, on=KEY, how="outer", suffixes=("_committed", "_new"), indicator=True)
for _, row in merged[merged["_merge"] != "both"].iterrows():
    errors.append(f"{row['instance']} · {row['method']}: present in only one run")
both = merged[merged["_merge"] == "both"]
for _, row in both.iterrows():
    label = f"{row['instance']} · {row['method']}"
    a, b = row["objective_committed"], row["objective_new"]
    if abs(a - b) > 1e-8 * max(1.0, abs(a)):
        errors.append(f"{label}: objective {b} differs from committed {a}")
    if not bool(row["quotas_ok_new"]):
        errors.append(f"{label}: crop quotas not satisfied")
    gap = row.get("gap_vs_exact_pct_new")
    if gap is not None and gap == gap and gap < -1e-6:  # gap == gap skips NaN
        errors.append(f"{label}: objective exceeds the proven MILP optimum (gap {gap}%)")
    fidelity = row.get("mean_state_fidelity_new")
    if row["method"] == "QADMM_ket" and not fidelity > 0.9999:
        errors.append(f"{label}: Ket state fidelity {fidelity} is below 0.9999")

old_sel = committed("selected_suppliers.csv").groupby(KEY)["supplier_id"].apply(frozenset)
new_sel = fresh("selected_suppliers.csv").groupby(KEY)["supplier_id"].apply(frozenset)
for key in old_sel.index.union(new_sel.index):
    if old_sel.get(key) != new_sel.get(key):
        errors.append(f"{' · '.join(key)}: selected suppliers differ from the committed run")

print(new[KEY + ["objective", "quotas_ok", "mean_state_fidelity", "runtime_s"]].to_string(index=False))
if errors:
    print("\nBenchmark check failed:")
    print("\n".join(f"  - {e}" for e in errors))
    sys.exit(1)
print(f"\nBenchmark check passed: {len(both)} rows match the committed run.")
