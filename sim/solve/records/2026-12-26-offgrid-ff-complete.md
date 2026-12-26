# 2026-12-26 — off-grid interpolation error of rows 3 and 4 at ff on the 12-point truth set, completed (issue #462)

**SIMULATED. Schematic-level netlists (`design/osc_bank/`), ff corner only, nominal runs with no Monte
Carlo, no layout or parasitics; ngspice-47 on the `klt sim` batch fleet, sky130A. Nothing measured. No estimate
accuracy is quoted.** This record completes the ff column of `2026-12-26-offgrid-ss-ff.md`: it re-runs the same
post-processing on the same four landed ff reports plus the `osc_nmos` report whose fleet job was still queued
for capacity when that record closed. With it the off-grid truth set of issue #462 is run in full at tt, ss
and ff: 195 fleet units requested, 195 run, every one passed. Rows 3 and 4 keep their recorded FAIL verdicts
(`2026-11-05-rows1-4.md`); those are graded with noise on the 3×3 grid and nothing here re-grades them. The
four-oscillator ff record, its JSON and its four reports are unchanged; the tt and ss records are untouched.

What this record measures, with no reading noise: at ff, how far the estimators of `sim/solve/solve.py` land
between the grid points they are built from, now with `osc_nmos` in the row 3 bank at 27 and 125 °C. For row 3
the model is the corner's own quadratic in V, so the residual includes ff's interpolation error; the truth and
model runs also differ in environment, whose contribution away from the control cell was not isolated (section
8). For row 4 the model is the
tt temperature-response surface for every die, so its off-grid residual at ff is a combined corner-model and
interpolation error, as the ss-ff record states; row 4 does not use `osc_nmos` at any corner, and every ff row 4
number here is the ss-ff record's, unchanged.

## 1. What ran

Testbench `sim/sensitivity/osc/tb_osc_nmos.spice` (the committed `design/osc_bank/` ring); ff only; request
`sim/sensitivity/requests/offgrid_ff_osc_nmos.json`, unchanged from the ss-ff record (same `tran` settings and
window as the `grid_osc_nmos.json` request the model is built from). The report is committed as
`sim/sensitivity/records/reports/offgrid_ff_osc_nmos.json.gz`. The other four ff reports are the ss-ff record's,
byte for byte.

| Oscillator | tran | Units pass / total | Fleet job | Instance | Submitted (UTC) | Launched (UTC) | Job elapsed (s) | Capacity wait |
|---|---|---|---|---|---|---|---|---|
| osc_hd | `10p 300n` | 13 / 13 | `klt-sim-fe15532a6418` | m6i.4xlarge | 12-26 13:34 | 12-26 13:49 | 60 | 5 attempts, 643 s |
| osc_nmos | `20p 800n` | 13 / 13 | `klt-sim-5a9297ab274d` | m6i.4xlarge | 12-26 16:41 | 12-26 16:47 | 64 | 3 attempts, 150 s |
| osc_pmos | `50p 2.5u` | 13 / 13 | `klt-sim-b986a566953a` | m6i.4xlarge | 12-26 13:34 | 12-26 13:40 | 73 | 3 attempts, 149 s |
| osc_wire | `50p 2.5u` | 13 / 13 | `klt-sim-598bab2fcb76` | m6i.4xlarge | 12-26 13:34 | 12-26 14:31 | 72 | 10 attempts, 3065 s |
| osc_subth | `20n 2m` | 13 / 13 | `klt-sim-e4234d4c8b39` | m6i.4xlarge | 12-26 13:34 | 12-26 13:51 | 2270 | 5 attempts, 799 s |

65 ff units, 65 passed. Points per oscillator: the four cell centres (1.71 and 1.89 V by −6.5 and 76 °C), the
two midpoints of the 1.80 V line (−6.5 and 76 °C), and off-grid V at the grid temperatures (1.71 and 1.89 V by
−40, 27 and 125 °C), plus the control cell 1.80 V / 27 °C. Frequency is `analyze.freq_from_crossings` of the
rising mid-rail crossings of `v(out)` (skip 3 edges, at least 5 cycles), as for the grid.

**Model side**: the ten reports the rows 1-4 record pins,
`sim/sensitivity/records/reports/grid_osc_{hd,nmos,pmos,wire,subth}.json.gz` and
`mc_osc_{hd,nmos,pmos,wire,subth}.json.gz` (2026-11-05; worker PDK c6d73a35, ngspice-46). Row 3's model is the
per-corner quadratic in V at each grid temperature, searched jointly over corner and V with the corner unknown.
Row 4's model is the tt tensor-product quadratic of ln f(V,T) − ln f(1.8, 27), and the die is calibrated on its
own corner's 1.80 V / 27 °C grid reading (`solve.row4`'s rule). Both are `solve.py`'s own; no new interpolation
method was added.

**Environment, reported**: every ff truth report, the new `osc_nmos` one included, comes from a fleet worker
reporting PDK f6eeac7d and ngspice-47, where the grid reports were produced under c6d73a35 and ngspice-46. The
JSON carries both sides (`environment`, `consistent: false`). The control cell below reproduces the recorded grid
frequency exactly on all five oscillators, which is the direct evidence that the difference does not reach those
frequencies.

## 2. Control: the grid cell 1.80 V / 27 °C, re-run at ff

SIMULATED, ff, each oscillator's own testbench. Tolerance fixed before the runs: |Δ ln f| ≤ 0.001.

| Oscillator | f grid (MHz) | f new (MHz) | Δ ln f | Within tolerance |
|---|---|---|---|---|
| osc_hd | 884.410 | 884.410 | +0.00e+00 | yes |
| osc_nmos | 293.308 | 293.308 | +0.00e+00 | yes |
| osc_pmos | 106.223 | 106.223 | +0.00e+00 | yes |
| osc_wire | 88.1901 | 88.1901 | +0.00e+00 | yes |
| osc_subth | 9.83468 | 9.83468 | +0.00e+00 | yes |

All five within tolerance, so `offgrid.py` exits 0 on the five-report ff set; it exits 2 on the four-report set
for the one missing control. No control is missing and none is out of tolerance, so nothing in this record is
flagged unvalidated. (The ss `osc_subth` control of the ss-ff record is out of tolerance and stays so; this run
does not touch it.)

The control cell fed to the row 4 estimator (bank hd, pmos, wire, subth) gives dT = +0.0 °C, as in the
four-oscillator record; the recorded in-sample tt value at this cell is 0.0 °C, and at ff the recorded noise-free
value at the die's own calibration cell is also 0.0 °C, so this is the run-to-run offset of the fleet jobs in °C.

## 3. Simulated against interpolated ln f: the twelve `osc_nmos` points

SIMULATED, ff, `osc_nmos` testbench. Error = model − simulated in ln f, written as log points (lp = 100 × Δ ln f).
Row 3 has no model at a temperature that is not a grid temperature; row 4 has no model for `osc_nmos` (no tt
surface in the pinned grid).

| Point | Osc | Edges | Unit status | f simulated (MHz) | ln f simulated | ln f row 3 model | ln f row 4 model | Row 3 err | Row 4 err |
|---|---|---|---|---|---|---|---|---|---|
| 1.71 V / -6.5 °C | nmos | 229 | pass | 287.165 | 19.4756 | — | — | — | — |
| 1.71 V / 76 °C | nmos | 202 | pass | 253.422 | 19.3506 | — | — | — | — |
| 1.89 V / -6.5 °C | nmos | 266 | pass | 333.333 | 19.6247 | — | — | — | — |
| 1.89 V / 76 °C | nmos | 232 | pass | 290.677 | 19.4877 | — | — | — | — |
| 1.80 V / -6.5 °C | nmos | 248 | pass | 311.427 | 19.5567 | — | — | — | — |
| 1.80 V / 76 °C | nmos | 217 | pass | 272.442 | 19.4229 | — | — | — | — |
| 1.71 V / -40 °C | nmos | 244 | pass | 306.444 | 19.5405 | 19.5352 | — | -0.535 lp | — |
| 1.71 V / 27 °C | nmos | 216 | pass | 271.473 | 19.4194 | 19.4191 | — | -0.027 lp | — |
| 1.71 V / 125 °C | nmos | 191 | pass | 239.748 | 19.2951 | 19.2946 | — | -0.049 lp | — |
| 1.89 V / -40 °C | nmos | 284 | pass | 356.265 | 19.6912 | 19.6918 | — | +0.064 lp | — |
| 1.89 V / 27 °C | nmos | 251 | pass | 314.465 | 19.5664 | 19.5654 | — | -0.097 lp | — |
| 1.89 V / 125 °C | nmos | 217 | pass | 272.485 | 19.4231 | 19.4238 | — | +0.067 lp | — |

`osc_nmos` at ff is interpolated in V by the row 3 model to within 0.54 lp at the three grid temperatures
(per-cell errors −0.535 to +0.067 lp); at tt the same ring gives −0.07 to +0.12 lp, with no model at −40 °C
because its tt 1.80 V / −40 °C grid cell is missing (`2026-12-26-offgrid-tt.md`). At ff the −40 °C cells do
have a model, and the 1.71 V / −40 °C cell carries this ring's largest ff residual, −0.535 lp. That residual
enters no dV below: at −40 °C the row 3 set is `osc_hd` and `osc_pmos` only, because `osc_nmos` lacks that tt
cell (`osc_wire` and `osc_subth` lack cells of other corners there).

Every other number of the ss-ff record's ff per-cell table is unchanged, because the four other reports are the
same bytes. With five oscillators at ff, largest |error|: row 3 model 23.09 lp, row 4 model 177.96 lp, both
`osc_subth` and both the ss-ff record's. Per oscillator at ff, error in lp: osc_hd row 3 −0.42 to 0.62, row 4
−1.92 to 2.98; osc_nmos row 3 −0.53 to 0.07 (no row 4 model); osc_pmos row 3 −4.55 to 2.95, row 4 −4.17 to
3.01; osc_wire row 3 −0.07 to 0.08, row 4 −4.19 to 5.62; osc_subth row 3 −3.92 to 23.09, row 4 −177.96 to 42.29.

## 4. Noise-free dV: row 3 (V solved, T known, corner unknown) recomputed on the five-oscillator bank

SIMULATED, ff, no noise added to the simulated frequencies. Joint search over corner and V on the estimator's
2 mV grid, as graded. The oscillator set is `solve.py`'s rule for that temperature: at −40 °C only `osc_hd` and
`osc_pmos` have all five corners at all three voltages, so those two points do not change; at 27 and 125 °C it is
now all five oscillators, `osc_nmos` included. The last two columns are the four-oscillator record
(`2026-12-26-offgrid-ss-ff.md` section 5).

| Point | Oscillator set | V estimated (V) | dV (mV) | Corner picked | dV with ff given (mV) | Four-osc. V est. (V) | Four-osc. dV (mV) |
|---|---|---|---|---|---|---|---|
| 1.71 V / -40 °C | hd, pmos | 1.714 | +4 | ff | +4 | 1.714 | +4 |
| 1.71 V / 27 °C | hd, nmos, pmos, wire, subth | 1.708 | -2 | ff | -2 | 1.708 | -2 |
| 1.71 V / 125 °C | hd, nmos, pmos, wire, subth | 1.712 | +2 | ff | +2 | 1.712 | +2 |
| 1.89 V / -40 °C | hd, pmos | 1.894 | +4 | ff | +4 | 1.894 | +4 |
| 1.89 V / 27 °C | hd, nmos, pmos, wire, subth | 1.894 | +4 | ff | +4 | 1.896 | +6 |
| 1.89 V / 125 °C | hd, nmos, pmos, wire, subth | 1.884 | **-6** | ff | -6 | 1.882 | -8 |

Worst |dV| = **6 mV** at 1.89 V / 125 °C (6 of 6 points gradable); the four-oscillator record's worst was 8 mV at
the same point. Adding `osc_nmos` moves two of the four 27 and 125 °C estimates by one search step, 2 mV:
1.89 V / 27 °C from +6 to +4 mV and 1.89 V / 125 °C from −8 to −6 mV. The other four points are the earlier
record's to the millivolt, the corner picked is ff at all six points, and the corner-given diagnostic equals the
joint search at all six. Row 3 has no model at −6.5 or 76 °C, so the other six points carry no dV.

Against `solve.BOUNDS` (row 3 target 20 mV, fallback 50 mV, stretch 10 mV): the worst point is 30 % of the
target, 12 % of the fallback and 60 % of the stretch bound, and all six sampled points are within the 10 mV
stretch bound. With the four-oscillator bank the same comparison read 40 % of the target.

The same-corner noise-free grid baseline exists and is unchanged (`systematic_err_v` of the rows 1-4 record,
quoted by the JSON as `recorded.row3_systematic_err_v_ff`, not recomputed here): 0 mV at the six in-sample ff
cells (1.62 and 1.98 V) and 32 / 28 / 28 mV at the held-out 1.80 V cells at −40 / 27 / 125 °C, linear across the
held-out point. That is a different quantity from a quadratic between two grid points, and neither is an
accuracy; the recorded worst p99 **with noise** is 62 mV (tt / 1.62 V / −40 °C).

So 6 mV is the largest observed noise-free row 3 residual across the six sampled ff points; the environment
contribution away from the control cell was not isolated (section 8). The tt and ss figures are also 6 mV
(`2026-12-26-offgrid-tt.md`, `2026-12-26-offgrid-ss-ff.md`).

## 5. Noise-free dT: row 4 (T solved, V known), unchanged

Row 4's bank is the oscillators with a complete tt surface (hd, pmos, wire, subth). `osc_nmos` has none, so it
takes no part in row 4 at any corner and completing the ff truth set leaves every ff row 4 number where the
ss-ff record put it. The JSON of this record and the four-oscillator JSON carry the same twelve `row4` entries
and the same `control_row4`; `test_records_reproduce.py` asserts it.

| Point | Oscillator set | T estimated (°C) | dT (°C) |
|---|---|---|---|
| 1.71 V / -6.5 °C | hd, pmos, wire, subth | -26 | -19.5 |
| 1.71 V / 76 °C | hd, pmos, wire, subth | 86.5 | +10.5 |
| 1.89 V / -6.5 °C | hd, pmos, wire, subth | -7 | -0.5 |
| 1.89 V / 76 °C | hd, pmos, wire, subth | 100.5 | **+24.5** |
| 1.80 V / -6.5 °C | hd, pmos, wire, subth | -16.5 | -10.0 |
| 1.80 V / 76 °C | hd, pmos, wire, subth | 94 | +18.0 |
| 1.71 V / -40 °C | hd, pmos, wire, subth | -45 | -5.0 |
| 1.71 V / 27 °C | hd, pmos, wire, subth | 16 | -11.0 |
| 1.71 V / 125 °C | hd, pmos, wire, subth | 130 | +5.0 |
| 1.89 V / -40 °C | hd, pmos, wire, subth | -45 | -5.0 |
| 1.89 V / 27 °C | hd, pmos, wire, subth | 36.5 | +9.5 |
| 1.89 V / 125 °C | hd, pmos, wire, subth | 130 | +5.0 |

Worst |dT| = **24.5 °C** at 1.89 V / 76 °C (12 of 12 points gradable). Against `solve.BOUNDS` (row 4 target
5 °C, fallback 10 °C, stretch 2 °C): 7 of the 12 points exceed the target, 5 the fallback and 11 the stretch.

The same-corner grid baseline exists at ff (`recorded.row4_systematic_err_c_ff`, worst 16 °C at 1.98 V / 27 °C):
−5 / −13.5 / +5 °C at 1.62 V, −5 / 0.0 / +5 °C at 1.80 V and −2.5 / +16 / +5 °C at 1.98 V for −40 / 27 / 125 °C.
At the grid points the tt surface passes through the tt data, so the recorded ff figure is a corner-model
residual at those points; the off-grid figure is a combined corner-model and interpolation residual at other
points. The two are reported side by side on their own terms and are not a decomposition. That is the recorded
row 4 FAIL seen between the grid points (`2026-11-05-rows1-4.md`, binding cell ff / 1.62 V / 27 °C, p99 19 °C
**with noise**); it is not a new verdict.

## 6. Summary against the bounds

| Quantity | ff, four oscillators (`2026-12-26-offgrid-ss-ff.md`) | ff, five oscillators (this record) | Bounds target / fallback / stretch |
|---|---|---|---|
| Controls within tolerance | 4 of 4 run (`osc_nmos` not run) | 5 of 5 | — |
| Off-grid cells with a frequency | 48 of 48 run (12 not run) | 60 of 60 | — |
| Row 3, worst noise-free \|dV\| | 8 mV | 6 mV | 20 / 50 / 10 mV |
| Row 3 same-corner grid baseline, worst | 32 mV (held-out) | 32 mV (held-out) | — |
| Row 4, worst noise-free \|dT\| | 24.5 °C | 24.5 °C (unchanged) | 5 / 10 / 2 °C |
| Row 4 same-corner grid baseline, worst | 16 °C | 16 °C | — |

The largest observed noise-free row 3 |dV| is 6 mV at each of tt, ss and ff. At tt, the largest observed
noise-free row 4 |dT| across the twelve sampled points is 2.5 °C at 1.71 V / 76 °C (estimate 73.5 °C).
The tt grid used ngspice-46 with PDK c6d73a35, and the tt truth runs used ngspice-47 with PDK f6eeac7d.
All five oscillator frequencies agree at the only shared point, 1.80 V / 27 °C. That control leaves the
environment contribution at 1.71 V / 76 °C undetermined. At ss and ff, the largest observed |dT| is
38 °C and 24.5 °C respectively.
Both comparisons use the tt surface, so they also include corner-model error. Five of five controls are
within tolerance at tt and ff, and four of five at ss.
The record's p99 values are not quoted as results here: nothing in this record is with noise. Rows 3 and 4 keep
their recorded FAIL verdicts.

## 7. Cells without a frequency

None at ff: 60 of 60 off-grid cells and 5 of 5 control cells gave a frequency. The smallest `osc_nmos` cell has
191 edges, far above the 9 the extraction needs. No value was filled in. Over the whole truth set the one cell
without a frequency is the ss `osc_subth` cell at 1.71 V / −40 °C, listed in the ss-ff record.

## 8. What this does and does not say

- It measures the off-grid residual of the estimators exactly as they are built from the 2026-11-05
  coarse-step grid, at ff, noise-free, on all five oscillators and the twelve sampled points. That includes
  whatever the `tran` step does to each ring between grid points (`osc_hd` 10 ps,
  `2026-11-05-osc-hd-step-refined.md`), which this set cannot separate from model curvature. The set is too
  small to bound the error everywhere between the grid points; it samples twelve places.
- Completing the bank moves the ff row 3 figure from 8 to 6 mV, one estimator search step. 6 mV is the largest
  observed noise-free row 3 residual across the six sampled ff points. It is not a bound.
- Row 4 at ff is unchanged and remains a combined corner-model and interpolation residual; this set does not
  separate the two, and the ff grid comparison of section 5 is at different points.
- It is not an accuracy for the block. No off-grid accuracy is claimed with noise, and none for sf or fs, which
  were not run. Rows 3 and 4 keep their recorded FAIL verdicts.
- The truth runs and the model runs come from different fleet images (section 1). For each oscillator the two
  sets share one operating point, the control cell 1.80 V / 27 °C, and all five frequencies agree there. That
  does not exclude a voltage- or temperature-dependent difference between the environments, which would pass
  every control. The environment contribution away from the control was not isolated, so the residuals of
  sections 3 to 5 are not attributed to interpolation and corner effects alone.

## 9. Run notes (reported, not hidden)

- The `osc_nmos` request is the ss-ff record's, unchanged. It was submitted at 16:41 UTC on 2026-12-26 as one
  `klt sim --wait-for-capacity 3000`. The fleet's shared vCPU budget was still over-subscribed (the fleet
  listing showed five launch reservations holding 160 vCPU, the oldest more than a day old): the launch was
  refused for `batch_no_capacity` on three logged attempts before the job was admitted at 16:47 UTC
  (`capacity_wait`: 3 attempts, 150 s). The job then ran 64 s; its slowest unit took 28.6 s. No duplicate ran;
  the ss-ff record's job for this request (`klt-sim-c6d84e6d9886`) reads `cancelled` and nothing from it is
  used here.
- The request sets `batch.job_ceiling_check: warn`, and the client warned that the job's conservative serial
  bound (3000 s × 13 units + 120 s = 39120 s) exceeds the fleet's 3600 s whole-job ceiling. The job finished in
  64 s, far inside it.
- 9 of the 13 units carry the diagnostics `nonconvergence` (dynamic gmin stepping failed) and
  `dc_homotopy_recovery`: the DC operating point was recovered by true gmin stepping on seven units and by
  source stepping on the two −40 °C units. All 13 units pass, and the same two codes appear on 9 of the 13 units
  of the tt `osc_nmos` report.
- The grid reports the model is built from were produced by runner klt 0.9.0; the four earlier ff truth reports
  by runner klt 0.10.0 (client 0.10.13), and the `osc_nmos` report by runner klt 0.10.0 (client 0.10.13). Both
  grade the same deck with the same `crossings` measurement.
- Frequency is taken from the first 400 crossings at most (`crossings.max`), as for the grid.

## Reproduce

Post-processing of committed reports; no simulator and no PDK are needed. `offgrid.py` exits 0: every oscillator
has a control cell within tolerance. `sim/solve/test_records_reproduce.py` pins this command beside the
four-report command of the earlier record, which still exits 2 and still writes the same bytes.

```
R=sim/sensitivity/records/reports
python3 -I sim/solve/offgrid.py $R/offgrid_ff_osc_{hd,nmos,pmos,wire,subth}.json.gz --json out.json
cmp out.json sim/solve/records/2026-12-26-offgrid-ff-complete.json   # identical
python3 -I sim/solve/offgrid.py $R/offgrid_ff_osc_{hd,pmos,wire,subth}.json.gz --json out.json
cmp out.json sim/solve/records/2026-12-26-offgrid-ff.json             # identical
python3 -I sim/solve/test_records_reproduce.py
```
