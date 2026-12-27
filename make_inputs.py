#!/usr/bin/env python3
"""ROKS with density mixing: five open-shell systems, each with four mixing methods and two references without mixing on the grid.
usage: make_inputs.py <output folder>"""
import os, sys
out = sys.argv[1]
def mol(xyz, mult, box, charge=0, method="GPW", extra=""):
    return dict(xyz=xyz, mult=mult, box=box, charge=charge, method=method, extra=extra)
a = 4.212
mgo = [(e, a / 2 * i, a / 2 * j, a / 2 * k) for i in range(4) for j in range(4) for k in range(4)
       for e in (("Mg", "O")[(i + j + k) % 2],)]
mgo = [m for m in mgo if m != ("O", a / 2, 0.0, 0.0)]          # one oxygen atom removed: F+ centre
S = {
 "1_O2_triplet": mol([("O", 0, 0, 0), ("O", 0, 0, 1.208)], 3, 8.0),
 "2_NO2_doublet": mol([("N", 0, 0, 0), ("O", 0, 1.0989, 0.4653), ("O", 0, -1.0989, 0.4653)], 2, 8.0),
 "3_CH2_triplet": mol([("C", 0, 0, 0), ("H", 0, 0.9885, 0.4240), ("H", 0, -0.9885, 0.4240)], 3, 8.0),
 "4_CH3_GAPW": mol([("C", 0, 0, 0), ("H", 1.079, 0, 0), ("H", -0.5395, 0.93444, 0), ("H", -0.5395, -0.93444, 0)], 2, 8.0, method="GAPW"),
 "5_MgO_F_plus_centre": mol(mgo, 2, 2 * a, charge=1),
}
q = dict(Mg="GTH-PBE-q10", O="GTH-PBE-q6", N="GTH-PBE-q5", C="GTH-PBE-q4", H="GTH-PBE-q1")
MIX = {m: f"""      &MIXING
        ALPHA 0.2
        BETA 0.5
        METHOD {k}
      &END MIXING
      &DIAGONALIZATION
      &END DIAGONALIZATION""" for m, k in
      dict(broyden="BROYDEN_MIXING", pulay="PULAY_MIXING", kerker="KERKER_MIXING", multisecant="MULTISECANT_MIXING").items()}
MIX["ref_diis"] = """      &MIXING
        ALPHA 0.2
        METHOD DIRECT_P_MIXING
      &END MIXING
      &DIAGONALIZATION
      &END DIAGONALIZATION"""
MIX["direct_eps_diis"] = MIX["ref_diis"]   # with EPS_DIIS below EPS_SCF CP2K switches DIIS off as well
MIX["ref_ot"] = """      &OT
        MINIMIZER DIIS
        PRECONDITIONER FULL_ALL
        ROTATION T
      &END OT
      &OUTER_SCF
        EPS_SCF 1.0E-7
        MAX_SCF 20
      &END OUTER_SCF"""
for name, s in S.items():
    for m, mix in MIX.items():
        d = f"{out}/{name}/{m}"; os.makedirs(d, exist_ok=True)
        kinds = "".join(f"""    &KIND {e}
      BASIS_SET {'DZVP-MOLOPT-SR-GTH'}
      POTENTIAL {q[e]}
    &END KIND
""" for e in dict.fromkeys(x[0] for x in s["xyz"]))
        xyz = "".join(f"      {e} {x:.6f} {y:.6f} {z:.6f}\n" for e, x, y, z in s["xyz"])
        open(f"{d}/run.inp", "w").write(f"""&GLOBAL
  PROJECT run
  RUN_TYPE ENERGY_FORCE
&END GLOBAL
&FORCE_EVAL
  METHOD QUICKSTEP
  &DFT
    BASIS_SET_FILE_NAME BASIS_MOLOPT
    CHARGE {s['charge']}
    MULTIPLICITY {s['mult']}
    POTENTIAL_FILE_NAME GTH_POTENTIALS
    ROKS
    &MGRID
      CUTOFF 400
      REL_CUTOFF 50
    &END MGRID
    &QS
      EPS_DEFAULT 1.0E-12
      METHOD {s['method']}
    &END QS
    &SCF
      EPS_SCF 1.0E-7{chr(10) + '      EPS_DIIS 1.0E-8' if m == 'direct_eps_diis' else ''}
      MAX_SCF {dict(ref_ot=50, direct_eps_diis=400).get(m, 200)}
      SCF_GUESS ATOMIC
{mix}
    &END SCF
    &XC
      &XC_FUNCTIONAL PBE
      &END XC_FUNCTIONAL
    &END XC
  &END DFT
  &PRINT
    &FORCES
    &END FORCES
  &END PRINT
  &SUBSYS
    &CELL
      ABC {s['box']} {s['box']} {s['box']}
    &END CELL
    &COORD
{xyz}    &END COORD
{kinds}  &END SUBSYS
&END FORCE_EVAL
""")
