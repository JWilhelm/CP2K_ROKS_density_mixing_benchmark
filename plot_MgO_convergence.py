#!/usr/bin/env python3
"""SCF convergence of ROKS for the F+ centre in MgO with the four density mixing methods and with DIIS, from the outputs in runs/."""
import os
import re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Liberation Sans", "Arial"], "font.size": 10})


def convergence(folder):
    text = open(f"{HERE}/runs/5_MgO_F_plus_centre/{folder}/run.out", encoding="utf-8").read()
    return [float(x) for x in re.findall(r"^ +\d+ \S+/Diag\. *\S+ +\S+ +(\S+) +-\d+\.\d+ +\S+$", text, re.M)]


fig, ax = plt.subplots(figsize=(5.2, 3.4), constrained_layout=True)
for folder, label, color in (("ref_diis/before", "DIRECT_P_MIXING with DIIS", "black"), ("broyden/after", "Broyden", "tab:blue"),
                             ("pulay/after", "Pulay", "tab:green"), ("multisecant/after", "Multisecant", "tab:purple"),
                             ("kerker/after", "Kerker", "tab:orange")):
    values = convergence(folder)
    print(folder, len(values), values[0], values[-1])
    ax.semilogy(range(1, len(values) + 1), values, "o-", ms=2.5, lw=1.2, color=color, label=label)
first = convergence("broyden/before")
print("steps before the crash:", len(first))
ax.semilogy([1], first, "x", color="tab:red", ms=11, mew=2.5, label="all four before the fix: crash", zorder=5)
ax.set(xlabel="SCF step", ylabel="SCF convergence", xlim=(0, 100))
ax.xaxis.set_major_locator(plt.MultipleLocator(20))
ax.grid(True, color="0.85", linewidth=0.5)
ax.set_axisbelow(True)
ax.legend(loc="upper right", frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1)
fig.savefig(f"{HERE}/MgO_convergence.png", dpi=200)
