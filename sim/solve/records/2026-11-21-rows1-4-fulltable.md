# 2026-11-21 — spec rows 1-4 re-graded on the fullest frequency table main supports (issue #277)

**SIMULATED. Schematic-level netlists, no layout/parasitics, nothing measured.** Post-processing only: no
simulation is run for the grade itself; every input is a committed `klt sim` report. This record supersedes
`2026-11-05-rows1-4.md` for T1 item 5 (analog) — that record graded with 7 of 225 oscillator cells missing and
**is not edited** (append-only; it remains the grading of the reduced table). The difference here: the seven
cold cells now carry frequencies from five new single-cell fleet runs plus the two
2026-11-06 cold fills. All 225 coordinates resolve, and rows 1-4 are graded on the full five-oscillator bank at
every (V,T) cell. To reproduce the grade byte-for-byte from the repository root on CPython 3.12,
run `python3 -I sim/solve/test_records_reproduce.py ReproducePinnedRecords.test_full_table_grade`.
The historical record uses the same interpreter floor and pooled MC sigmas.

## Inputs — explicit, ordered, no glob

`analyze.table()` is last-wins, so the input order decides the frequency table (the #140 lesson). The list is
the nine reports of `records/2026-11-14-osc-subth-gate-sizing.md` §1 — which keeps `grid_osc_hd_5p` before
`grid_osc_hd` so the default-step `osc_hd` value wins, and carries `probe_wire_sf_relaxed` after both
`grid_osc_wire*` — followed by the five new single-cell reports of this issue. Paths below are relative to `sim/sensitivity/`:

```
records/reports/grid_osc_hd_5p.json.gz
records/reports/grid_osc_hd.json.gz
records/reports/grid_osc_nmos.json.gz
records/reports/grid_osc_pmos.json.gz
records/reports/grid_osc_subth.json.gz
records/reports/grid_osc_subth_sf_cold.json.gz
records/reports/grid_osc_wire.json.gz
records/reports/grid_osc_wire_sf_cold.json.gz
records/reports/probe_wire_sf_relaxed.json.gz
records/reports/grid_osc_subth_ss_1.8V_-40C.json.gz
records/reports/grid_osc_subth_ss_1.62V_-40C.json.gz
records/reports/grid_osc_subth_sf_1.8V_-40C.json.gz
records/reports/grid_osc_subth_sf_1.62V_-40C.json.gz
records/reports/probe_nmos_tt_relaxed.json.gz
```

MC table: the five nominal MC reports only (`mc_osc_{hd,nmos,pmos,wire,subth}`), **not** `mc_osc_hd_5p` — the
2026-11-05 grading convention, so the pooled sigmas, seed (20261105) and draw count (2000) are unchanged from
that record and the diff below is attributable to the filled cells alone. Checked: the nine-report prefix
resolves 220/225 with all 218 originally resolved frequencies identical to `GRID_5` and only the two known fills
added (`osc_subth` sf/1.98 V/-40 C = 1057.366 Hz, `osc_wire` sf/1.98 V/-40 C = 84.9858 MHz); the five new
reports take coverage to 225/225.

## The seven previously missing cells — where each frequency comes from

| Cell | Filled by | Value | Caveat |
|---|---|---|---|
| `osc_subth` sf / 1.98 V / -40 C | `grid_osc_subth_sf_cold` (2026-11-06 fill) | 1057.37 Hz | longer window (10 ms), later open_pdks stamp than the base grid |
| `osc_wire` sf / 1.98 V / -40 C | `probe_wire_sf_relaxed` (2026-11-06 fill) | 84.986 MHz | **relaxed solver** (reltol=0.01 gmin=1e-10 method=gear), local probe run; bias up to +0.2 % at three converging cells (2026-11-06 record §1) |
| `osc_nmos` tt / 1.80 V / -40 C | `probe_nmos_tt_relaxed` (this issue) | 253.23 MHz | **relaxed solver** (same option set on `tb_osc_nmos_probe.spice`), fleet job; the same bias caveat as the wire probe is carried — the relaxed bias at this cell itself is not bounded |
| `osc_subth` ss / 1.80 V / -40 C | `grid_osc_subth_ss_1.8V_-40C` (this issue) | 3043.81 Hz | longer window (10 ms, 10 ns max step), fleet job klt-sim-2a87a76bfba6 |
| `osc_subth` ss / 1.62 V / -40 C | `grid_osc_subth_ss_1.62V_-40C` (this issue) | 1251.87 Hz | longer window (20 ms, 20 ns max step), fleet job klt-sim-20fe1964e087 |
| `osc_subth` sf / 1.80 V / -40 C | `grid_osc_subth_sf_1.8V_-40C` (this issue) | 586.21 Hz | longer window (40 ms, 40 ns max step), fleet job klt-sim-2b166cd03834 |
| `osc_subth` sf / 1.62 V / -40 C | `grid_osc_subth_sf_1.62V_-40C` (this issue) | 404.46 Hz | fleet job klt-sim-a8f52ea96150, 80 ms transient with 80 ns max step. Extraction uses crossings at or after 2 ms (below). |

All five new reports used for the grade came from single-cell `klt sim` fleet jobs on ngspice 47.
The workers report open_pdks `f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`.
Window sizes follow the #44 2 ms edge-spacing runs (`sim/subthreshold/README.md`) with >= 2x margin over the
nine edges the estimator needs; the max step is sized per window so each job stays ~1M internal steps, inside
the fleet whole-job ceiling. Edge counts: 202 / 30 / 25 / 23 / 32 rising edges — all well above the five-cycle
minimum. The ss/1.62 V and sf/1.80 V frequencies agree with the #44 spacings (~1.25 kHz, one edge at 1.94 ms);
nothing is interpolated or taken from edge spacing.

### Start-up burst at `osc_subth` sf / 1.62 V / -40 C

Fleet job `klt-sim-a8f52ea96150` recorded six rising edges 177 ns apart near 1.307 ms, a 1.18 ms gap,
then a steady 2.47 ms period. Applying the usual three-edge skip to the whole trace gives 436.93 Hz.
For this report alone, the pinned `analyze.py extract` command uses
`--window-start records/reports/grid_osc_subth_sf_1.62V_-40C.json.gz 0.002` with the paths listed above.
This retains the 32 rising edges at or after 2 ms. Skipping the first three of those leaves 28 complete
periods and gives 404.4607878228849 Hz. The local `_settled` cross-check, recorded after fleet capacity
refusal `klt-sim-4613e05b90c6`, contains the same 32 timestamps. The grade reads the original fleet report.

## Verdicts (target / fallback)

| Row | Target | Fallback | Binding / why |
|---|---|---|---|
| 1 oscillates at all 45 cells | **PASS** (225/225) | **PASS** (135/135) | was FAIL/FAIL with 7 missing cells; the full bank oscillates everywhere. Lowest f is the new `osc_subth` sf / 1.62 V / -40 C cell, 404.46 Hz |
| 2 five-corner ID at known V,T (ratio space) | **FAIL** (8 of 9 (V,T) cells identified) | **PASS** (slow/fast, 9 of 9) | 1.98 V / 27 C: 1 fs->tt error in 2000 draws — unchanged from the reduced-table grade. **Every (V,T) cell now grades on the full 5-oscillator bank** (the three -40 C cells used 3-4 oscillators before) |
| 3 V solve, T known, corner unknown | **FAIL** | **PASS** | worst p99 \|dV\| = 34 mV at 125 C, ff, 1.80 V (the held-out interior cell, systematic +28 mV). Was FAIL/FAIL with 62 mV at -40 C, tt, 1.62 V on the reduced -40 C bank. 45/45 cells graded, five oscillators everywhere |
| 4 T solve, one-point cal at 27 C/1.80 V, V known | **FAIL** | **FAIL** | worst p99 \|dT\| = 36.0 C at sf, 1.62 V, 125 C (systematic -31.5 C). **Worse than the recorded 19.0 C** because 45/45 cells are now graded with all five oscillators (previously 27/45 numerical results, `osc_nmos` excluded): the previously ungradable cells fail harder than the old binding cell (ff, 1.62 V, 27 C). tt-model, corner-agnostic; the tt die is in-sample |

Row 2 misclassifies fs draw 272 (one-based) as tt at 1.98 V / 27 C. A replay with the recorded seed
gives four contributions to the difference in squared distance (tt minus fs, with negative values
favoring tt). The contributions are −11.32 (`osc_nmos`/`osc_hd`), +13.53 (`osc_pmos`/`osc_hd`),
−3.33 (`osc_wire`/`osc_hd`) and −2.85 (`osc_subth`/`osc_hd`). Omitting the subthreshold ratio still
selects tt on that draw. Omitting the NMOS ratio selects fs. These comparisons explain the decision
on this draw. A redesign would require evidence across draws and cells.

For row 3, the fit holds out the true ff / 1.80 V / 125 C point and linearly
interpolates each oscillator's log frequency between 1.62 and 1.98 V. On the noiseless vector the solver selects ff at 1.828 V, a systematic
error of +28 mV before noise brings the p99 to 34 mV. Replaying this cell with
the same 200 five-oscillator noise draws (seed 20261105) and omitting only the
`osc_subth` reading from the fit gives the same +28 mV noiseless error and
34 mV p99. The ±20 mV target still fails at this cell. Reproduce the comparison
with `python3 -I sim/solve/test_records_reproduce.py ReproducePinnedRecords.test_row3_binding_holdout_without_subthreshold`.

For row 4, the one-point-calibrated tt model
has a systematic error of −31.5 C at the newly graded sf / 1.62 V / 125 C cell. Its p99 of 36.0 C
also fails the ±2 C stretch. The older row-4 map stored 29 entries, including two skipped-corner
markers (sf and ss) alongside the 27 numerical results.

## Caveats (not hidden)

- Two of the seven fills (`osc_wire` sf/1.98 V/-40 C, `osc_nmos` tt/1.80 V/-40 C) rest on **relaxed-solver**
  values whose bias at the filled cell itself is not bounded (the 2026-11-06 caveat, carried unchanged); the
  other five rest on longer-window runs with the default solver. Row 1's PASS therefore rests on two
  relaxed-solver cells.
- The noise model combines counter quantization with a per-oscillator mismatch
  estimate pooled over corners at 1.80 V / 27 C and applied at every cell.
  `osc_subth` has the largest pooled σ(ln f), approximately 0.27. Its physical
  spread remains unvalidated.
- This five-oscillator grade evaluates rows 3 and 4 only on the 3×3 (V,T) grid.
  Between-grid accuracy remains ungraded for the full bank.
- Row 4 joint V+T solve: not run. Row 2 absolute-ln f variant: not run. Mismatch MC beyond the pooled noise
  term is #31.
- The synthetic negative controls (`test_solve.py`) still show the estimators recover a known V/T and fail under
  excess noise.
