"""Fault-tolerant resource estimate from the gate lists Ket records (order of magnitude).

Run from the project folder:  python assets/make_ft_estimate.py
Writes comparison_results/ft_estimate.json, the numbers of the orange Fault tolerance boxes in 05, 06, 07.
"""
import json, math, numpy as np
from ket import Process

SKIP={"project-setup","colab-setup","standalone-setup","demo","method-visual","pipeline-visual","method-results"}
ns={}
for f in ["1_problem/01_data_and_risk_model.ipynb","2_classical/03_admm.ipynb","3_quantum/05_qadmm_ket.ipynb",
          "3_quantum/06_qaoa_ket.ipynb","3_quantum/07_pce_ket.ipynb"]:
    for c in json.load(open(f))["cells"]:
        if c["cell_type"]=="code" and not SKIP & set(c.get("metadata",{}).get("tags",[])): exec("".join(c["source"]), ns)

EPS_ROT = 1e-3                                   # synthesis accuracy per rotation
T_ROT = math.ceil(3 * math.log2(1 / EPS_ROT))    # ~3 log2(1/eps) T gates per rotation (Ross-Selinger)
T_TOF = 7                                        # T gates per Toffoli

def clifford_angle(v): return abs((v / (math.pi / 2)) - round(v / (math.pi / 2))) < 1e-9

def t_cost(gate):
    k = len(gate["control"]); g = gate["gate"]
    if isinstance(g, dict):                      # rotation with an angle
        (kind, val), = g.items(); v = list(val.values())[0]
        if clifford_angle(v) and k == 0: return 0, 1
        rot = 1 if k == 0 else 2                 # controlled rotation = 2 rotations + 2 CNOT
        return rot * T_ROT + (2 * (k - 1) * T_TOF if k >= 2 else 0), rot
    if k <= 1: return 0, 0                       # Pauli, H, S, CNOT, CZ: Clifford
    return (2 * k - 3) * T_TOF, 0                # multi-controlled Pauli via Toffolis

def summary(gates, qubits):
    t = rots = 0
    for g in gates:
        a, b = t_cost(g); t += a; rots += b
    ops = len(gates) + t
    two = sum(1 for g in gates if len(g["control"]) >= 1)
    return {"logical_qubits": qubits, "gates": len(gates), "rotations": rots, "t_count": t, "ops": ops, "controlled": two}

def needed_distance(ops, p=1e-3, p_th=1e-2, budget=0.1):
    d = 3
    while ops * 0.1 * (p / p_th) ** ((d + 1) / 2) > budget: d += 2
    return d

def gates_of(builder, n):
    proc = Process(simulator="dense v2", num_qubits=n) if n <= 20 else Process(execution="batch", num_qubits=n, simulator="sparse")
    q = proc.alloc(n); builder(q); return proc.gates()

rows = {}
rng = np.random.default_rng(1)
for label, n in (("PCE 86 suppliers", 9), ("PCE 232 suppliers", 13)):
    rows[label] = summary(gates_of(lambda q: ns["pce_layers"](q, 6, rng.uniform(0.1, 3, 2 * n * 6)), n), n)
for name, label in (("instance_small", "QAOA 12 suppliers"), ("full_database", "QAOA 86 suppliers")):
    inst = ns["load_instance"](f"data/{name}.xlsx"); sig, _ = ns["build_downside_semicovariance"](inst)
    try:
        rows[label] = summary(gates_of(lambda q: ns["qaoa_circuit"](q, inst, sig, 0.5, rng.uniform(0.1, 1, 6)), inst.n_suppliers), inst.n_suppliers)
    except Exception as e:
        rows[label] = {"error": str(e)[:200]}
for name, label in (("instance_small", "QADMM 12 suppliers"), ("instance_medium", "QADMM 26 suppliers"), ("full_database", "QADMM 86 suppliers")):
    inst = ns["load_instance"](f"data/{name}.xlsx"); sig, _ = ns["build_downside_semicovariance"](inst)
    kkt = ns["build_kkt_system"](inst, sig, lam=0.5, rho=1.5); co, sc = ns["compute_odd_chebyshev_inversion_coeffs"](kkt.kappa)
    circ = ns["KetChebyshevCircuit"].build(kkt.m_pad / kkt.gamma, kkt.m_raw.shape[0], co, 1.5 / kkt.gamma)
    rhs = np.zeros(len(kkt.m_pad)); rhs[:len(kkt.m_raw)] = np.concatenate([inst.mu_normalized + 0.75, inst.quota_vector])
    p, *_ = circ.build_process(rhs)
    rows[label] = summary(p.gates(), circ.system_qubits + 1 + circ.selector_qubits)
for label, r in rows.items():
    if "ops" in r:
        d = needed_distance(r["ops"]); n = r["logical_qubits"]
        r.update(d_needed=d, surface_data=n * d * d, surface_total=n * (2 * d * d - 1), d3_surface_data=9 * n, d3_steane_data=7 * n,
                 expected_faults_d3=r["ops"] * 1e-3)
    print(label, r, flush=True)
json.dump(rows, open("comparison_results/ft_estimate.json", "w"), indent=1)
