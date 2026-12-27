# CP2K ROKS with density mixing

Benchmark for the CP2K pull request that makes `do_roks_diag` skip the DIIS step when DIIS is switched off, `src/qs_scf_diagonalization.F` (`change.patch`). The crash was reported in the CP2K mailing list, without an input: https://lists.cp2k.org/archives/cp2k-user/2018-May/010279.html

ROKS (the same spatial orbitals for both spins) with diagonalization and Broyden, Pulay, Kerker or multisecant mixing stopped with a segmentation fault after the first SCF step, because the ROKS diagonalization routine used the DIIS buffer, although these mixing methods switch DIIS off and the buffer is not allocated.

## Test set

Five systems with unpaired electrons: O₂ (triplet), NO₂ (doublet), CH₂ (triplet), CH₃ (doublet, GAPW) and the F⁺ centre in MgO (64-atom cell without one O atom, charge +1, doublet). PBE, DZVP-MOLOPT-SR-GTH, 400 Ry. Each with four mixing methods; references are DIIS (`ref_diis`, `DIRECT_P_MIXING`) and the orbital transformation (`ref_ot`).

`before` = current CP2K master, `after` = with the change (the references work without the change and ran with `before`). `EPS_SCF 1E-7` everywhere.

`direct_eps_diis`: `DIRECT_P_MIXING` with `EPS_DIIS` smaller than `EPS_SCF`. CP2K then switches DIIS off as well, and the crash is the same.

## Result

![SCF convergence of ROKS for the F+ centre in MgO](MgO_convergence.png)

ROKS for the F⁺ centre in MgO (`plot_MgO_convergence.py`).

[table_all_cases.md](table_all_cases.md): without the change 19 of 20 runs with the four mixing methods crash and with the change all 19 converge. The 20th (multisecant mixing with GAPW) is not implemented in CP2K and stops with a message in both versions. The five `direct_eps_diis` runs crash without and converge with the change. All final energies (`ENERGY| Total FORCE_EVAL`) agree with DIIS within 1E-6 meV; the orbital transformation gives the same energy within 1E-4 meV.

The energies in the lines `Total energy:` of the last SCF step differ from DIIS by up to 0.5 meV, because the last mixed density is not yet the converged one; the final energy does not have this error.

- `regtest_O2`: the new CP2K regtest (O₂ in a small cell) with DIIS and with Broyden mixing. The energies differ by 0.014 meV with `EPS_SCF 1E-7` and by 0.00002 meV with `1E-10`, so the difference comes from the SCF threshold.

## Run it again

    python3 make_inputs.py runs
    export CP2K_DATA_DIR=<CP2K source tree>/data
    ./run_all.sh <folder with cp2k.psmp> after runs/*/*
    python3 make_table.py .

`before`: CP2K master of 27 December 2026, commit bd889df7c8; `after`: the CP2K master a few commits later (d4d3697573) with the final change (the revision printed in the outputs is a local commit). The `ELSE` with `diis_step = .FALSE.` follows the other diagonalization routines; the SCF loop sets this value already, the calculation of orbitals without an SCF (`qs_nonscf.F`) does not. GCC 14.3, AMD EPYC (Zen 3), 2 MPI ranks, 1 thread, on a node shared with other calculations. Account name, host names and cluster paths in the outputs were replaced with `neutral_paths.py`.

Inputs that stopped with an input error or did not converge in a first attempt were corrected and run again; the outputs show the last attempt.

Run time of the CP2K regtests (slowest of ten runs, 2 MPI ranks x 2 threads, wall time of the whole command): `O2-ROKS-broyden.inp` 1.2 s.
