#!/usr/bin/env python3
"""Final energies ("ENERGY| Total FORCE_EVAL" line) of ROKS with density mixing against DIIS and OT. usage: make_table.py <benchmark folder>"""
import os, re, sys
b = sys.argv[1]; eV = 27.211386245988
def run(f):
    """energy (eV), number of SCF steps or the way the run ended, run time (s)"""
    if not os.path.exists(f): return None, "not run", ""
    t = open(f, errors="replace").read(); m = re.search(r"ENERGY\| Total FORCE_EVAL.*?(-?\d+\.\d+)\s*$", t, re.M); s = re.findall(r"outer SCF loop converged in\s+\d+ iterations or\s+(\d+) steps", t) or re.findall(r"SCF run converged in\s+(\d+)", t)
    if s and m: return float(m.group(1)) * eV, s[-1], re.search(r"^ CP2K  .*?(\S+)$", t, re.M).group(1)
    if "is not implemented for GAPW" in t: return None, "stops: not implemented for GAPW", ""
    return None, f"crash after step {len(re.findall(r'/Diag[.]', t))}", ""
print("| System | METHOD in &MIXING | current CP2K master | final energy (eV) | E - E(DIIS) (meV) | SCF steps | run time (s) |\n|---|---|---|---|---|---|---|")
for s in sorted(os.listdir(b + "/runs")):
    r = run(f"{b}/runs/{s}/ref_diis/before/run.out"); o = run(f"{b}/runs/{s}/ref_ot/before/run.out")
    print(f"| {s} | DIRECT_P_MIXING with DIIS (reference) | converges | {r[0]:.7f} | 0 | {r[1]} | {r[2]} |")
    print(f"| {s} | none, orbital transformation (second reference) | converges | {o[0]:.7f} | {(o[0] - r[0]) * 1000:.1e} | {o[1]} | {o[2]} |")
    for m in ("direct_eps_diis", "broyden", "pulay", "kerker", "multisecant"):
        if not os.path.isdir(f"{b}/runs/{s}/{m}"): continue
        x, y = run(f"{b}/runs/{s}/{m}/before/run.out"), run(f"{b}/runs/{s}/{m}/after/run.out")
        name = "DIRECT_P_MIXING, EPS_DIIS below EPS_SCF" if m == "direct_eps_diis" else m.upper() + "_MIXING"
        print(f"| {s} | {name} | {'converges' if x[0] else x[1]} | " + (f"{y[0]:.7f} | {(y[0] - r[0]) * 1000:.1e}" if y[0] else "- | -") + f" | {y[1]} | {y[2]} |")
