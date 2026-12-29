# 2026-11-21 — osc_subth cold-corner design iteration: divider ratio, header W/L, stage count (issue #278)

**SIMULATED.** The oscillator results come from schematic-level fleet reports on sky130A.
Section 1 identifies the four baseline frequencies quoted from PR #297. Local replays during
review cover timestep sensitivity and a fixed-phase RTL comparison (§2), cold header currents (§3)
and full-read RTL timing at the proposed header's limiting cell (§6).
The margins from `analyze.margin` describe corner discrimination. Estimator accuracy would
require running the solve procedure.

## 0. What was asked and what this record is

The 2 ms re-runs of issue #44 narrowed the five cold `osc_subth` cells but did not clear them; #277's single-cell
fleet runs later resolved all of them (404.46 Hz at sf / 1.62 V / −40 °C up to 3043.81 Hz at ss / 1.80 V), and the
2026-11-14 gate-sizing record showed the readout-side lever (counter gate k = 14) uses 2.048 ms in gate windows alone against spec §6's
<1 ms target. This record examines the **oscillator-side** levers, one factor at a time against the committed
15-stage baseline (`design/osc_bank/osc_subth.spice`):

| lever | variant | one-factor change |
|---|---|---|
| divider ratio (vbp) | `vbp_2_3` | Rb0 300k→600k, Rb1 1500k→1200k (vbp 0.8333→0.6667·VDD; total 1.8 M unchanged) |
| divider ratio (vbp) | `vbp_1_2` | Rb0 900k, Rb1 900k (vbp 0.5·VDD; total 1.8 M unchanged) |
| header W/L | `hw3` | header `pfet_01v8_lvt` W 0.42→1.26 (×3), L=0.5 |
| header W/L | `hl35` | header L 0.5→0.35, W=0.42 |
| stage count | `st11` | 15→11 stages (NAND + 10 starved; stage 10 drives `out`) |

Holding total divider resistance fixed isolates the bias point from the divider current; the odd stage count
(including the enable NAND) is preserved; every other element is byte-identical to the baseline deck (the variant
decks are text transformations of it, `sim/subthreshold/variants/gen_variants.py`).

**A PDK constraint found while defining the header lever:** the `pfet_01v8_lvt` discrete model bins in this
open_pdks install have no L below 0.35 µm — L=0.25 and L=0.15 fail with ngspice "could not find a valid modelname"
(verified locally on the pinned models; L=0.35 and 0.5 parse). The short-channel header lever therefore stops at
L=0.35, not the 0.15 the other FETs use.

## 1. The open cell: sf / 1.62 V / −40 °C on the current schematic

**It oscillates.** The #277 single-cell fleet run (`grid_osc_subth_sf_1.62V_-40C`, 80 ms window, 80 ns max step,
38 rising edges, job klt-sim-a8f52ea96150) resolves **404.46 Hz** on the committed schematic. The trace starts with
a burst (six edges about 177 ns apart near 1.307 ms), so only the 32 edges from 2 ms on are used, with the usual
three-edge skip (28 periods). The resulting baseline minimum is **0.0414 counts at k = 10 and 0.6627
at k = 14**. The whole-trace figure of 436.93 Hz includes the burst.
[Pinned #297 extraction and source job](https://github.com/2AMLogic/sky130-process-monitor/blob/71950612d64abd191725850b94566bf976f0ea85/sim/solve/records/2026-11-21-rows1-4-fulltable.md#L64)

This record's control check reproduces the 1057.37 Hz sf / 1.98 V / −40 °C cell from
the two reports main already carries (§2). The four baseline cells missing on main, including sf / 1.62 V, use #277
frequencies. All four reproduce from the pinned revision's crossing times. The tables mark them
`UNVERIFIED` because this branch's comparison command cannot check the four external reports.

## 2. Inputs and reproduce

The comparison loads the committed grid first and its declared cold fills last. It verifies the
variant testbench and producing fleet job for each input.

- Variant decks + testbench bodies + requests: `sim/subthreshold/variants/` (`python3 -I
  sim/subthreshold/variants/gen_variants.py` regenerates every deck/tb/request byte-identically; `--check`
  verifies). Variant reports: `sim/subthreshold/variants/reports/` (gzip).
- Post-processing: `python3 -I sim/subthreshold/variants/compare.py` (imports `sim/sensitivity/analyze.py`
  unchanged; prints the fleet comparison tables; `--selftest` checks the count minima, matched draws
  and input selection).

```
# the fleet runs, two klt sim --batch-set invocations (explicit member lists, never a glob):
#   round 1: requests/grid_osc_subth_{vbp_2_3,vbp_1_2,hw3,hl35,st11}.json
#            + requests/mc_osc_subth_{...}.json + requests/probe_hdr.json
#   round 2 (after inspecting round 1): the 10 requests/cold_osc_subth_*.json fills
#            + the corrected probe_hdr.json (the first probe deck still named an L=0.15
#            device, which the lvt model bins refuse; every unit errored, nothing was used)
# both: klt sim --batch-set <members> --wait-for-capacity 600 --capacity-retries 4 \
#         -o <outdir> --report-out <envelope>; member reports -> variants/reports/
python3 -I sim/subthreshold/variants/gen_variants.py --check
python3 -I sim/subthreshold/variants/compare.py
```

The sensitivity bench drops the first three VDD/2 rising edges and requires at least five complete
periods. Section 1 and the eleven-stage diagnostic below identify the two traces with narrower
settled windows. The **window** differs per variant (sized from local single-corner probes: the vbp variants run
the ring ~30-50× faster at nominal, so the baseline 2 ms window cannot be integrated inside the per-unit timeout
at the hot cells); cells a variant window under-resolves are re-run as single-cell fills with ≥2× margin over
the ~9 edges the estimator needs — exactly the #277 method — and those fills are committed too.

The 21 variant fleet reports used ngspice 47 on the runners' own open_pdks `f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7` (per-report
`environment.remote.worker_environment.pdk`), submitted with `--wait-for-capacity 600`. Fleet job ids, one per
committed report (grids `klt-sim-{eb406f5eddf5,cca54364a447,d52979abfb9c,d8fdb1c61004,be45f6c447a9}`, MCs
`klt-sim-{4d8ec8943d3d,13b89fdbdefb,7b3a20cc30c4,1adddabf4b9c,07eec9241b4c}`, probe `klt-sim-e4146e972028`,
fills `klt-sim-{744e3ca506e7,1e4044733a0b,8e10f0ba9b0a,8da0122164e6,811e674ca893,d3aaae864648,68fa709fd02a,`
`ec3e8785efdc,baa7becb956f,155a79877575}`). Single-corner probes at tt / 1.80 V / 27 °C were used to size the grid windows.

The baseline inputs have other producers: `grid_osc_subth` and both shards of the nominal
`mc_osc_subth` (jobs `klt-sim-1588bc494c00`, `klt-sim-a09aa7da6256`) ran ngspice 46 with open_pdks
`c6d73a35`; `grid_osc_subth_sf_cold` ran ngspice 46 with `f6eeac7d`. A baseline-to-variant change in
frequency or mismatch spread therefore also carries that simulator and PDK difference, which was not
separated from the sizing change.

**Counter-model validity.** `analyze.margin` models quantization as a uniform ±0.5 count, which does
not hold below one count. A (V, T) cell where any corner reads under one count at k = 10 is printed as
`invalid (<1 count)` and is left out of the baseline ratios and totals. The four quoted baseline
frequencies also flag out-of-range cells. At 1.98 V / −40 °C the committed baseline gives 0.772
counts at ss and 0.108 at sf. With the §6 full-read bench at its fixed phase, the sf baseline
stayed busy through 38,954 polls. At the same cell `hl35` returned eight counts and the full read
took 5,474 reference cycles. The model cannot rank the change in discrimination at this cell.

**Chatter in one cold trace.** `cold_osc_subth_st11_sf_1.62V_-40C` has three pairs of rising crossings
43.6, 44.1 and 49.2 ns apart after the three-edge skip, among intervals of about 1.59 ms. Including
these pairs gives 717.49 Hz. The tables use
the final five complete intervals instead, **626.79 Hz** (1.027 counts at k = 14). The review replayed
the request with Gear integration on ngspice 47 / `f6eeac7d` and reported 621.75 Hz (1.019 counts). The
k = 14 headroom of 2–3 % is provisional.

**Endpoint probe.** The original six-corner fleet report supplies the tt / 1.80 V / 27 °C control
at its actual 0.30 V drive. The revised `requests/probe_hdr.json` adds current measurements at
0.27 and 0.33 V on the same DC sweep. Fleet replay `klt-sim-c9cf047fefaf` received
`batch_no_capacity`. Section 3 gives the single-corner ss and sf results from ngspice 47,
open_pdks `f6eeac7d`, in `reports/probe_hdr_{ss,sf}_-40C_local.json.gz`. To reproduce either
probe, retain only that process's −40 °C entry in `corners.units` of the revised request, resolve
its netlist relative to the original request directory, and run `klt sim` with `--backend local`.
The bench holds VDD at 1.80 V and |Vds| at 0.90 V. The supply labels in the table identify the
ring-divider bias being tested.

**Timestep check (review replay, 2026-12-26).** The fleet grid for `vbp_1_2` reports
794.83 MHz at ff / 1.98 V / 27 °C with `20n 50u`. To isolate the timestep effect, select
that one unit from `requests/grid_osc_subth_vbp_1_2.json`, use the local backend and set
`analysis.args` to `<step> 600n 0 <step>`. With ngspice 47, open_pdks `f6eeac7d` and the
same rising-edge extractor, the simulated frequency was 616.82 MHz at 20 ns, 350.90 MHz
at 50 ps, 366.06 MHz at 25 ps and 367.51 MHz at 12.5 ps. The two finest steps differ by
0.4%. The grid maxima, dynamic ranges and rankings that depend on fast cells (including
their contributions to dT, MC spread and discrimination) remain provisional. Counter
sizing needs timestep-refined frequencies and STA at matching process, voltage and temperature.

At the proposed header's limiting count cell (sf / 1.62 V / −40 °C), repeat the
same check with `grid_osc_subth_hl35.json` and a 1 ms window. The committed grid
gives 12,414.37 Hz with the 20 ns step. At 10 and 5 ns the local replays give
12,434.31 and 12,399.48 Hz, respectively, with 12 rising edges in each run.
The three frequencies span 0.28% and yield 1.270–1.273 expected counts at k = 10.
The circuit decision uses the original fleet grid in the tables below.

For every margin table below, the four other oscillators retain their committed frequency
surfaces and pooled mismatch terms. Only the `osc_subth` surface and its mismatch term
vary. For that term, use the same 20 mismatch seeds from tt / 1.80 V / 27 °C, joined by
seed across the baseline and every candidate. Each variant's full 30-draw result is also
shown. **Ratio** uses log frequencies relative to `osc_hd` (the §2 feature space).
**Abs** uses absolute log frequencies. Both include quantization at k = 10.

## Control: the committed baseline reports reproduce the 1057.37 Hz cell
sf / 1.98 V / -40 C: f = 1057.37 Hz (n_edges = 10) -- grid_osc_subth + grid_osc_subth_sf_cold

## Baseline bank margins (committed reports only, default gate 2^10 at 10 MHz)
Baseline osc_subth sigma(ln f): 0.26613 (five-corner pooled RMS, historical); 0.20416 (20 matched tt seeds, used in margins).

| V | T | abs | pair | ratio | pair |
|---|---|-----|------|-------|------|
| 1.62 | -40 | invalid (<1 count) | - | invalid (<1 count) | - |
| 1.62 | 27 | 4.245 | ('ff', 'fs') | 2.459 | ('ff', 'fs') |
| 1.62 | 125 | 3.355 | ('ss', 'sf') | 2.111 | ('tt', 'ss') |
| 1.80 | -40 | invalid (<1 count) | - | invalid (<1 count) | - |
| 1.80 | 27 | 3.177 | ('ff', 'fs') | 2.913 | ('ff', 'fs') |
| 1.80 | 125 | 1.854 | ('tt', 'sf') | 1.791 | ('tt', 'sf') |
| 1.98 | -40 | invalid (<1 count) | - | invalid (<1 count) | - |
| 1.98 | 27 | 1.478 | ('tt', 'fs') | 1.283 | ('tt', 'ff') |
| 1.98 | 125 | 3.400 | ('ss', 'sf') | 0.598 | ('tt', 'sf') |

Baseline osc_subth sensitivity rows (scaled dV/dT/dPn/dPp of ln f), where gradable:
| V | T | dV | dT | dPn | dPp |
|---|---|----|----|-----|-----|
| 1.62 | 27 | 0.491 | 2.441 | -0.454 | 2.712 |
| 1.62 | 125 | 0.101 | 1.139 | -0.195 | 1.560 |
| 1.80 | 27 | 0.818 | 2.031 | -0.545 | 2.497 |
| 1.80 | 125 | 0.325 | 0.811 | -0.014 | 1.112 |
| 1.98 | -40 | 0.887 | 4.134 | -0.618 | 3.675 |
| 1.98 | 27 | 1.146 | 1.862 | -0.389 | 2.193 |
| 1.98 | 125 | 0.549 | 0.309 | 0.488 | 1.106 |

## 3. What sets the cold slow-corner frequency (header probe)

### Divider idle current (derived from the netlist resistors, not simulated)
Every variant keeps Rb0+Rb1 = 1.8 M exactly, so the divider draws V/1.8 M: 0.90 / 1.00 / 1.10 uA at 1.62 / 1.80 / 1.98 V.

### Header Id (A) from the DC probe: device x |Vgs| at the cold corners and the tt/27 control
| device / lever | corner | Id @ 0.30 V | @ 0.54 | @ 0.60 | @ 0.66 | @ 0.81 | @ 0.90 | @ 0.99 |
|---|---|---|---|---|---|---|---|---|
| baseline/st11 | ss / -40 C | 6.19e-11 | 2.87e-08 | 8.46e-08 | 2.2e-07 | 1.22e-06 | 2.39e-06 | 4.03e-06 |
| baseline/st11 | sf / -40 C | 5.03e-12 | 6.67e-09 | 2.35e-08 | 7.2e-08 | 6.64e-07 | 1.6e-06 | 3.05e-06 |
| baseline/st11 | tt / 27 C | 4.04e-08 | 8.15e-07 | 1.31e-06 | 1.97e-06 | 4.36e-06 | 6.37e-06 | 8.85e-06 |
| hw3 | ss / -40 C | 2.02e-10 | 9.53e-08 | 2.78e-07 | 7.14e-07 | 4.01e-06 | 7.94e-06 | 1.35e-05 |
| hw3 | sf / -40 C | 2.32e-11 | 2.51e-08 | 8.83e-08 | 2.65e-07 | 2.3e-06 | 5.48e-06 | 1.04e-05 |
| hw3 | tt / 27 C | 1.49e-07 | 2.66e-06 | 4.21e-06 | 6.22e-06 | 1.35e-05 | 1.94e-05 | 2.68e-05 |
| hl35 | ss / -40 C | 5e-09 | 3.7e-07 | 7.33e-07 | 1.27e-06 | 3.46e-06 | 5.4e-06 | 7.86e-06 |
| hl35 | sf / -40 C | 6.06e-10 | 1.31e-07 | 3.21e-07 | 6.74e-07 | 2.45e-06 | 4.18e-06 | 6.44e-06 |
| hl35 | tt / 27 C | 3.54e-07 | 2.51e-06 | 3.47e-06 | 4.63e-06 | 8.47e-06 | 1.15e-05 | 1.5e-05 |

Divider-ratio mapping (|Vgs| = (1 - Rb1/(Rb0+Rb1)) x VDD): baseline 0.8333 ratio -> 0.27/0.30/0.33 V at 1.62/1.80/1.98 V; vbp_2_3 -> 0.54/0.60/0.66 V; vbp_1_2 -> 0.81/0.90/0.99 V. The hw3/hl35 rows read the baseline drive (0.27/0.30/0.33 V) on their own device row; |Vds| = 0.90 V and Vdd = 1.8 V throughout.

### Simulated header current at the baseline divider biases (local DC probes, −40 °C)
| Process | Header | 0.27 V (1.62 V supply) | 0.30 V (1.80 V) | 0.33 V (1.98 V) |
|---|---|---:|---:|---:|
| ss | baseline/st11 | 2.29e-11 A | 6.19e-11 A | 1.62e-10 A |
| ss | hw3 | 7.77e-11 A | 2.02e-10 A | 5.16e-10 A |
| ss | hl35 | 2.32e-09 A | 5e-09 A | 1.01e-08 A |
| sf | baseline/st11 | 1.8e-12 A | 5.03e-12 A | 1.4e-11 A |
| sf | hw3 | 8.71e-12 A | 2.32e-11 A | 6.12e-11 A |
| sf | hl35 | 2.38e-10 A | 6.06e-10 A | 1.46e-09 A |

### Stage count: st11 / baseline frequency at the five cold cells (15/11 = 1.364)
| cell | baseline f (Hz) | st11 f (Hz) | ratio |
|---|---:|---:|---:|
| ss / 1.62 V | 1251.87 | 1908.11 | 1.524 |
| ss / 1.80 V | 3043.81 | 4648.12 | 1.527 |
| sf / 1.62 V | 404.46 | 626.79 | 1.550 |
| sf / 1.80 V | 586.21 | 982.64 | 1.676 |
| sf / 1.98 V | 1057.37 | 1860.90 | 1.760 |

**Stage loading.** The DC probe measures header current only. The one sweep that moves total load is
the stage count: 15→11 stages speeds the five cold cells by 1.52–1.76×, above the 1.36× that the stage
count alone gives, whereas the header geometry changes move the same cells by much larger factors (`hl35`:
about 31× at sf / 1.62 V, 73× at sf / 1.98 V). The stronger frequency response to shortening the header
is consistent with current-limited stages. Per-stage load capacitance was not varied on its own, so its contribution (and the reason for
the excess over 1.36×) is not separated. The probe holds |Vds| = 0.90 V and Vdd = 1.8 V, so its current
ratios exceed the frequency gains and are not a ring operating point.

## 4. Per-lever results

## Variant vbp_2_3
Reports (order is load-bearing, last wins): ['grid_osc_subth_vbp_2_3.json.gz']

### The five cold cells (-40 C; SIMULATED, sensitivity bench, VDD/2 crossings)
| cell | baseline f (Hz) | vbp_2_3 f (Hz) | edges | counts @ k=10 | counts @ k=14 |
|------|-----------------|-----------|-------|--------------|--------------|
| ss / 1.62 V | 1251.87 UNVERIFIED (quoted from PR #297, not committed) | 1543473.51 | 308 | 158.052 | 2528.827 |
| ss / 1.80 V | 3043.81 UNVERIFIED (quoted from PR #297, not committed) | 3926530.87 | 400 | 402.077 | 6433.228 |
| sf / 1.62 V | 404.46 UNVERIFIED (quoted from PR #297, not committed) | 301026.82 | 60 | 30.825 | 493.202 |
| sf / 1.80 V | 586.21 UNVERIFIED (quoted from PR #297, not committed) | 1044321.54 | 208 | 106.939 | 1711.016 |
| sf / 1.98 V | 1057.37 | 2846956.91 | 400 | 291.528 | 4664.454 |

### 45-cell coverage and reported extrema (fast-cell frequencies provisional)
- resolved cells: 45 / 45
- min f = 301026.82 Hz at sf 1.62 V -40 C; max f = 5.863e+08 Hz at ff 1.98 V 125 C; ratio 1948

### Nominal mismatch MC (tt / 1.80 V / 27 C, seed 20261105, scale 1)
- usable draws 30 / 30, sigma(ln f) = 0.29444
- same 20 seeds as baseline, sigma(ln f) = 0.32112 (used in margins)

### Crossing-spacing screen at the five cold cells (after the 3 start-up edges)
| cell | intervals < 0.5x median | > 1.5x median | total | 1 / median (Hz) |
|---|---:|---:|---:|---:|
| ss / 1.62 V | 23 | 14 | 304 | 1492687.00 |
| ss / 1.80 V | 100 | 0 | 396 | 3297554.44 |
| sf / 1.62 V | 0 | 0 | 56 | 297139.30 |
| sf / 1.80 V | 1 | 0 | 204 | 1011119.64 |
| sf / 1.98 V | 0 | 0 | 396 | 2852267.13 |

### Row-2 margins with vbp_2_3 (default gate, matched osc_subth draws; other four fixed)
| V | T | abs | pair | ratio | pair | vs baseline abs | vs baseline ratio |
|---|---|-----|------|-------|------|-----------------|-------------------|
| 1.62 | -40 | 2.734 | ('ff', 'fs') | 1.913 | ('tt', 'ss') | - | - |
| 1.62 | 27 | 2.071 | ('ss', 'sf') | 0.865 | ('ss', 'sf') | 0.488 | 0.352 |
| 1.62 | 125 | 1.148 | ('tt', 'fs') | 1.747 | ('tt', 'ff') | 0.342 | 0.828 |
| 1.80 | -40 | ungradable | - | ungradable | - | - | - |
| 1.80 | 27 | 1.525 | ('tt', 'sf') | 0.962 | ('ff', 'fs') | 0.480 | 0.330 |
| 1.80 | 125 | 0.395 | ('tt', 'fs') | 0.410 | ('tt', 'fs') | 0.213 | 0.229 |
| 1.98 | -40 | 1.900 | ('ff', 'fs') | 1.669 | ('ss', 'sf') | - | - |
| 1.98 | 27 | 2.442 | ('ff', 'fs') | 0.986 | ('ss', 'sf') | 1.652 | 0.768 |
| 1.98 | 125 | 1.859 | ('tt', 'fs') | 1.218 | ('tt', 'ss') | 0.547 | 2.037 |

Totals over the 6 cells valid and gradable for both: ratio margin higher in 1, lower in 5; absolute higher in 1, lower in 5.

### vbp_2_3 sensitivity rows (scaled), where gradable
| V | T | dV | dT | dPn | dPp | baseline dT |
|---|---|----|----|-----|-----|-------------|
| 1.62 | -40 | 0.660 | 2.401 | -0.666 | 2.238 | - |
| 1.62 | 27 | -0.354 | 1.643 | 0.058 | 1.235 | 2.441 |
| 1.62 | 125 | 0.749 | 1.125 | 0.139 | 0.681 | 1.139 |
| 1.80 | -40 | 0.648 | 1.152 | -0.472 | 1.845 | - |
| 1.80 | 27 | 0.060 | 1.687 | 0.263 | 1.513 | 2.031 |
| 1.80 | 125 | -0.252 | 2.053 | 0.012 | 1.312 | 0.811 |
| 1.98 | -40 | 0.635 | 0.953 | -0.261 | 1.757 | 4.134 |
| 1.98 | 27 | 0.473 | 0.744 | 0.201 | 1.523 | 1.862 |
| 1.98 | 125 | -1.252 | 0.601 | 0.191 | 1.136 | 0.309 |

## Variant vbp_1_2
Reports (order is load-bearing, last wins): ['grid_osc_subth_vbp_1_2.json.gz']

### The five cold cells (-40 C; SIMULATED, sensitivity bench, VDD/2 crossings)
| cell | baseline f (Hz) | vbp_1_2 f (Hz) | edges | counts @ k=10 | counts @ k=14 |
|------|-----------------|-----------|-------|--------------|--------------|
| ss / 1.62 V | 1251.87 UNVERIFIED (quoted from PR #297, not committed) | 17849556.57 | 400 | 1827.795 | 29244.713 |
| ss / 1.80 V | 3043.81 UNVERIFIED (quoted from PR #297, not committed) | 53650108.71 | 400 | 5493.771 | 87900.338 |
| sf / 1.62 V | 404.46 UNVERIFIED (quoted from PR #297, not committed) | 22085614.68 | 400 | 2261.567 | 36185.071 |
| sf / 1.80 V | 586.21 UNVERIFIED (quoted from PR #297, not committed) | 51932265.97 | 400 | 5317.864 | 85085.825 |
| sf / 1.98 V | 1057.37 | 93573402.91 | 400 | 9581.916 | 153310.663 |

### 45-cell coverage and reported extrema (fast-cell frequencies provisional)
- resolved cells: 45 / 45
- min f = 17849556.57 Hz at ss 1.62 V -40 C; max f = 7.948e+08 Hz at ff 1.98 V 27 C; ratio 44.53

### Nominal mismatch MC (tt / 1.80 V / 27 C, seed 20261105, scale 1)
- usable draws 30 / 30, sigma(ln f) = 0.26460
- same 20 seeds as baseline, sigma(ln f) = 0.27678 (used in margins)

### Crossing-spacing screen at the five cold cells (after the 3 start-up edges)
| cell | intervals < 0.5x median | > 1.5x median | total | 1 / median (Hz) |
|---|---:|---:|---:|---:|
| ss / 1.62 V | 24 | 49 | 396 | 18638440.43 |
| ss / 1.80 V | 0 | 5 | 396 | 55382045.09 |
| sf / 1.62 V | 0 | 0 | 396 | 22104412.55 |
| sf / 1.80 V | 0 | 0 | 396 | 52009152.95 |
| sf / 1.98 V | 0 | 0 | 396 | 93802278.22 |

### Row-2 margins with vbp_1_2 (default gate, matched osc_subth draws; other four fixed)
| V | T | abs | pair | ratio | pair | vs baseline abs | vs baseline ratio |
|---|---|-----|------|-------|------|-----------------|-------------------|
| 1.62 | -40 | 1.568 | ('tt', 'fs') | 1.264 | ('tt', 'fs') | - | - |
| 1.62 | 27 | 1.151 | ('tt', 'fs') | 0.842 | ('ss', 'sf') | 0.271 | 0.342 |
| 1.62 | 125 | 1.663 | ('tt', 'fs') | 1.020 | ('sf', 'fs') | 0.496 | 0.483 |
| 1.80 | -40 | ungradable | - | ungradable | - | - | - |
| 1.80 | 27 | 1.064 | ('tt', 'fs') | 0.934 | ('tt', 'fs') | 0.335 | 0.321 |
| 1.80 | 125 | 0.350 | ('tt', 'fs') | 1.092 | ('ss', 'sf') | 0.189 | 0.610 |
| 1.98 | -40 | 1.305 | ('tt', 'sf') | 0.918 | ('tt', 'sf') | - | - |
| 1.98 | 27 | 1.614 | ('tt', 'sf') | 0.890 | ('ss', 'sf') | 1.092 | 0.694 |
| 1.98 | 125 | 0.832 | ('tt', 'fs') | 0.884 | ('tt', 'fs') | 0.245 | 1.479 |

Totals over the 6 cells valid and gradable for both: ratio margin higher in 1, lower in 5; absolute higher in 1, lower in 5.

### vbp_1_2 sensitivity rows (scaled), where gradable
| V | T | dV | dT | dPn | dPp | baseline dT |
|---|---|----|----|-----|-----|-------------|
| 1.62 | -40 | -0.091 | 1.106 | -0.006 | 1.100 | - |
| 1.62 | 27 | -0.184 | 0.580 | 0.166 | 0.661 | 2.441 |
| 1.62 | 125 | 0.211 | 0.220 | 0.211 | 0.204 | 1.139 |
| 1.80 | -40 | 0.113 | 0.992 | -0.107 | 0.876 | - |
| 1.80 | 27 | -0.208 | 0.731 | 0.060 | 1.018 | 2.031 |
| 1.80 | 125 | 0.020 | 0.553 | 0.228 | 0.553 | 0.811 |
| 1.98 | -40 | 0.318 | 0.314 | 0.013 | 0.791 | 4.134 |
| 1.98 | 27 | -0.232 | 0.487 | 0.141 | 0.905 | 1.862 |
| 1.98 | 125 | -0.170 | 0.605 | 0.062 | 0.724 | 0.309 |

## Variant hw3
Reports (order is load-bearing, last wins): ['grid_osc_subth_hw3.json.gz', 'cold_osc_subth_hw3_ss_1.62V_-40C.json.gz', 'cold_osc_subth_hw3_ss_1.8V_-40C.json.gz', 'cold_osc_subth_hw3_sf_1.62V_-40C.json.gz', 'cold_osc_subth_hw3_sf_1.8V_-40C.json.gz', 'cold_osc_subth_hw3_sf_1.98V_-40C.json.gz']

### The five cold cells (-40 C; SIMULATED, sensitivity bench, VDD/2 crossings)
| cell | baseline f (Hz) | hw3 f (Hz) | edges | counts @ k=10 | counts @ k=14 |
|------|-----------------|-----------|-------|--------------|--------------|
| ss / 1.62 V | 1251.87 UNVERIFIED (quoted from PR #297, not committed) | 4376.66 | 43 | 0.448 **<1** | 7.171 |
| ss / 1.80 V | 3043.81 UNVERIFIED (quoted from PR #297, not committed) | 10755.07 | 107 | 1.101 | 17.621 |
| sf / 1.62 V | 404.46 UNVERIFIED (quoted from PR #297, not committed) | 993.96 | 10 | 0.102 **<1** | 1.629 |
| sf / 1.80 V | 586.21 UNVERIFIED (quoted from PR #297, not committed) | 1905.01 | 18 | 0.195 **<1** | 3.121 |
| sf / 1.98 V | 1057.37 | 4308.83 | 42 | 0.441 **<1** | 7.060 |

### 45-cell coverage and reported extrema (fast-cell frequencies provisional)
- resolved cells: 45 / 45
- min f = 993.96 Hz at sf 1.62 V -40 C; max f = 4.361e+08 Hz at ff 1.98 V 125 C; ratio 4.388e+05

### Nominal mismatch MC (tt / 1.80 V / 27 C, seed 20261105, scale 1)
- usable draws 30 / 30, sigma(ln f) = 0.09074
- same 20 seeds as baseline, sigma(ln f) = 0.08416 (used in margins)

### Crossing-spacing screen at the five cold cells (after the 3 start-up edges)
| cell | intervals < 0.5x median | > 1.5x median | total | 1 / median (Hz) |
|---|---:|---:|---:|---:|
| ss / 1.62 V | 0 | 0 | 39 | 4376.00 |
| ss / 1.80 V | 0 | 0 | 103 | 10729.65 |
| sf / 1.62 V | 0 | 0 | 6 | 993.26 |
| sf / 1.80 V | 0 | 0 | 14 | 1904.55 |
| sf / 1.98 V | 0 | 0 | 38 | 4307.60 |

### Row-2 margins with hw3 (default gate, matched osc_subth draws; other four fixed)
| V | T | abs | pair | ratio | pair | vs baseline abs | vs baseline ratio |
|---|---|-----|------|-------|------|-----------------|-------------------|
| 1.62 | -40 | invalid (<1 count) | - | invalid (<1 count) | - | - | - |
| 1.62 | 27 | 9.377 | ('tt', 'fs') | 4.835 | ('tt', 'ff') | 2.209 | 1.967 |
| 1.62 | 125 | 4.925 | ('tt', 'fs') | 4.150 | ('ss', 'sf') | 1.468 | 1.965 |
| 1.80 | -40 | invalid (<1 count) | - | invalid (<1 count) | - | - | - |
| 1.80 | 27 | 10.635 | ('ss', 'sf') | 7.621 | ('tt', 'ff') | 3.347 | 2.616 |
| 1.80 | 125 | 7.788 | ('ss', 'sf') | 3.662 | ('ss', 'sf') | 4.201 | 2.045 |
| 1.98 | -40 | invalid (<1 count) | - | invalid (<1 count) | - | - | - |
| 1.98 | 27 | 9.043 | ('ss', 'sf') | 4.194 | ('ff', 'fs') | 6.117 | 3.268 |
| 1.98 | 125 | 7.933 | ('ff', 'fs') | 4.092 | ('ff', 'fs') | 2.333 | 6.845 |

Totals over the 6 cells valid and gradable for both: ratio margin higher in 6, lower in 0; absolute higher in 6, lower in 0.

### hw3 sensitivity rows (scaled), where gradable
| V | T | dV | dT | dPn | dPp | baseline dT |
|---|---|----|----|-----|-----|-------------|
| 1.62 | -40 | 1.067 | 4.656 | -0.444 | 3.845 | - |
| 1.62 | 27 | -0.024 | 2.698 | -0.457 | 2.334 | 2.441 |
| 1.62 | 125 | 0.425 | 1.359 | 0.207 | 1.167 | 1.139 |
| 1.80 | -40 | 0.917 | 3.313 | -0.713 | 3.927 | - |
| 1.80 | 27 | -0.035 | 2.377 | -0.562 | 2.235 | 2.031 |
| 1.80 | 125 | 0.279 | 1.737 | 0.178 | 1.544 | 0.811 |
| 1.98 | -40 | 0.767 | 2.313 | -0.517 | 3.528 | 4.134 |
| 1.98 | 27 | -0.045 | 2.060 | -0.173 | 2.063 | 1.862 |
| 1.98 | 125 | 0.133 | 1.887 | -0.049 | 1.730 | 0.309 |

## Variant hl35
Reports (order is load-bearing, last wins): ['grid_osc_subth_hl35.json.gz']

### The five cold cells (-40 C; SIMULATED, sensitivity bench, VDD/2 crossings)
| cell | baseline f (Hz) | hl35 f (Hz) | edges | counts @ k=10 | counts @ k=14 |
|------|-----------------|-----------|-------|--------------|--------------|
| ss / 1.62 V | 1251.87 UNVERIFIED (quoted from PR #297, not committed) | 92819.89 | 93 | 9.505 | 152.076 |
| ss / 1.80 V | 3043.81 UNVERIFIED (quoted from PR #297, not committed) | 277423.34 | 276 | 28.408 | 454.530 |
| sf / 1.62 V | 404.46 UNVERIFIED (quoted from PR #297, not committed) | 12414.37 | 12 | 1.271 | 20.340 |
| sf / 1.80 V | 586.21 UNVERIFIED (quoted from PR #297, not committed) | 30839.96 | 30 | 3.158 | 50.528 |
| sf / 1.98 V | 1057.37 | 77442.08 | 77 | 7.930 | 126.881 |

### 45-cell coverage and reported extrema (fast-cell frequencies provisional)
- resolved cells: 45 / 45
- min f = 12414.37 Hz at sf 1.62 V -40 C; max f = 3.512e+08 Hz at ff 1.98 V 125 C; ratio 2.829e+04

### Nominal mismatch MC (tt / 1.80 V / 27 C, seed 20261105, scale 1)
- usable draws 30 / 30, sigma(ln f) = 0.31648
- same 20 seeds as baseline, sigma(ln f) = 0.31384 (used in margins)

### Crossing-spacing screen at the five cold cells (after the 3 start-up edges)
| cell | intervals < 0.5x median | > 1.5x median | total | 1 / median (Hz) |
|---|---:|---:|---:|---:|
| ss / 1.62 V | 0 | 0 | 89 | 93470.25 |
| ss / 1.80 V | 27 | 0 | 272 | 261777.57 |
| sf / 1.62 V | 0 | 0 | 8 | 12492.75 |
| sf / 1.80 V | 0 | 0 | 26 | 30594.14 |
| sf / 1.98 V | 0 | 0 | 73 | 78502.76 |

### Row-2 margins with hl35 (default gate, matched osc_subth draws; other four fixed)
| V | T | abs | pair | ratio | pair | vs baseline abs | vs baseline ratio |
|---|---|-----|------|-------|------|-----------------|-------------------|
| 1.62 | -40 | 2.149 | ('ff', 'fs') | 1.597 | ('ff', 'fs') | - | - |
| 1.62 | 27 | 2.384 | ('ss', 'sf') | 1.244 | ('tt', 'ss') | 0.562 | 0.506 |
| 1.62 | 125 | 0.632 | ('tt', 'fs') | 0.726 | ('tt', 'fs') | 0.188 | 0.344 |
| 1.80 | -40 | ungradable | - | ungradable | - | - | - |
| 1.80 | 27 | 1.831 | ('tt', 'sf') | 1.305 | ('ff', 'fs') | 0.576 | 0.448 |
| 1.80 | 125 | 1.760 | ('tt', 'fs') | 1.357 | ('tt', 'sf') | 0.949 | 0.757 |
| 1.98 | -40 | 1.338 | ('tt', 'fs') | 0.596 | ('tt', 'ff') | - | - |
| 1.98 | 27 | 1.273 | ('tt', 'sf') | 0.852 | ('tt', 'sf') | 0.861 | 0.664 |
| 1.98 | 125 | 1.129 | ('tt', 'sf') | 0.676 | ('tt', 'sf') | 0.332 | 1.131 |

Totals over the 6 cells valid and gradable for both: ratio margin higher in 1, lower in 5; absolute higher in 0, lower in 6.

### hl35 sensitivity rows (scaled), where gradable
| V | T | dV | dT | dPn | dPp | baseline dT |
|---|---|----|----|-----|-----|-------------|
| 1.62 | -40 | 0.591 | 1.385 | -0.600 | 2.804 | - |
| 1.62 | 27 | -0.092 | 1.768 | -0.287 | 1.536 | 2.441 |
| 1.62 | 125 | 0.417 | 2.030 | -0.224 | 1.023 | 1.139 |
| 1.80 | -40 | 1.004 | 0.544 | -0.899 | 2.852 | - |
| 1.80 | 27 | 0.642 | 1.681 | -0.333 | 1.410 | 2.031 |
| 1.80 | 125 | -0.177 | 2.459 | 0.350 | 1.096 | 0.811 |
| 1.98 | -40 | 1.418 | 0.492 | -0.595 | 2.283 | 4.134 |
| 1.98 | 27 | 1.375 | 0.586 | 0.045 | 0.878 | 1.862 |
| 1.98 | 125 | -0.772 | 0.651 | 0.395 | 1.123 | 0.309 |

## Variant st11
Reports (order is load-bearing, last wins): ['grid_osc_subth_st11.json.gz', 'cold_osc_subth_st11_ss_1.62V_-40C.json.gz', 'cold_osc_subth_st11_ss_1.8V_-40C.json.gz', 'cold_osc_subth_st11_sf_1.62V_-40C.json.gz', 'cold_osc_subth_st11_sf_1.8V_-40C.json.gz', 'cold_osc_subth_st11_sf_1.98V_-40C.json.gz']

### The five cold cells (-40 C; SIMULATED, sensitivity bench, VDD/2 crossings)
| cell | baseline f (Hz) | st11 f (Hz) | edges | counts @ k=10 | counts @ k=14 |
|------|-----------------|-----------|-------|--------------|--------------|
| ss / 1.62 V | 1251.87 UNVERIFIED (quoted from PR #297, not committed) | 1908.11 | 38 | 0.195 **<1** | 3.126 |
| ss / 1.80 V | 3043.81 UNVERIFIED (quoted from PR #297, not committed) | 4648.12 | 92 | 0.476 **<1** | 7.615 |
| sf / 1.62 V | 404.46 UNVERIFIED (quoted from PR #297, not committed) | 626.79 | 28 | 0.064 **<1** | 1.027 |
| sf / 1.80 V | 586.21 UNVERIFIED (quoted from PR #297, not committed) | 982.64 | 39 | 0.101 **<1** | 1.610 |
| sf / 1.98 V | 1057.37 | 1860.90 | 74 | 0.191 **<1** | 3.049 |

### 45-cell coverage and reported extrema (fast-cell frequencies provisional)
- resolved cells: 45 / 45
- min f = 626.79 Hz at sf 1.62 V -40 C; max f = 1.572e+08 Hz at ff 1.98 V 125 C; ratio 2.508e+05

### Nominal mismatch MC (tt / 1.80 V / 27 C, seed 20261105, scale 1)
- usable draws 30 / 30, sigma(ln f) = 0.24400
- same 20 seeds as baseline, sigma(ln f) = 0.27635 (used in margins)

### Crossing-spacing screen at the five cold cells (after the 3 start-up edges)
| cell | intervals < 0.5x median | > 1.5x median | total | 1 / median (Hz) |
|---|---:|---:|---:|---:|
| ss / 1.62 V | 0 | 0 | 34 | 1908.84 |
| ss / 1.80 V | 0 | 0 | 88 | 4652.47 |
| sf / 1.62 V | 3 | 0 | 24 | 627.94 |
| sf / 1.80 V | 0 | 0 | 35 | 982.37 |
| sf / 1.98 V | 0 | 0 | 70 | 1860.15 |

### Row-2 margins with st11 (default gate, matched osc_subth draws; other four fixed)
| V | T | abs | pair | ratio | pair | vs baseline abs | vs baseline ratio |
|---|---|-----|------|-------|------|-----------------|-------------------|
| 1.62 | -40 | invalid (<1 count) | - | invalid (<1 count) | - | - | - |
| 1.62 | 27 | 2.731 | ('ff', 'fs') | 2.638 | ('ff', 'fs') | 0.643 | 1.073 |
| 1.62 | 125 | 2.591 | ('ss', 'sf') | 1.765 | ('ss', 'sf') | 0.772 | 0.836 |
| 1.80 | -40 | invalid (<1 count) | - | invalid (<1 count) | - | - | - |
| 1.80 | 27 | 2.448 | ('ff', 'fs') | 2.440 | ('ff', 'fs') | 0.770 | 0.838 |
| 1.80 | 125 | 1.735 | ('tt', 'sf') | 1.177 | ('tt', 'sf') | 0.936 | 0.657 |
| 1.98 | -40 | invalid (<1 count) | - | invalid (<1 count) | - | - | - |
| 1.98 | 27 | 2.322 | ('ff', 'fs') | 1.150 | ('ff', 'fs') | 1.570 | 0.896 |
| 1.98 | 125 | 1.884 | ('tt', 'sf') | 0.388 | ('tt', 'sf') | 0.554 | 0.649 |

Totals over the 6 cells valid and gradable for both: ratio margin higher in 1, lower in 5; absolute higher in 1, lower in 5.

### st11 sensitivity rows (scaled), where gradable
| V | T | dV | dT | dPn | dPp | baseline dT |
|---|---|----|----|-----|-----|-------------|
| 1.62 | -40 | 1.004 | 4.210 | -0.459 | 3.971 | - |
| 1.62 | 27 | 0.475 | 2.269 | -0.508 | 2.682 | 2.441 |
| 1.62 | 125 | 0.009 | 0.941 | -0.109 | 1.593 | 1.139 |
| 1.80 | -40 | 0.983 | 3.559 | -0.743 | 3.984 | - |
| 1.80 | 27 | 0.464 | 1.771 | -0.575 | 2.646 | 2.031 |
| 1.80 | 125 | 0.295 | 0.548 | -0.164 | 1.313 | 0.811 |
| 1.98 | -40 | 0.962 | 2.932 | -0.553 | 3.583 | 4.134 |
| 1.98 | 27 | 0.453 | 1.581 | -0.244 | 2.185 | 1.862 |
| 1.98 | 125 | 0.582 | 0.657 | 0.469 | 1.117 | 0.309 |

## 5. Conclusion

All five candidates resolve 45/45 schematic cells with the §2 edge criterion. The
committed baseline resolves 41/45. The baseline count minimum (‡) uses the four
additional frequencies quoted from #277. Gate windows assume a 10 MHz reference,
with the other four oscillators at k = 10 throughout.

### Minimum expected counts over the five cold cells
| Variant | Limiting cell (process / V) | Min @ k=10 | Min @ k=14 | First k ≥ 10 with ≥1 count | Five gate windows (µs) | σ(ln f), 20 matched tt seeds |
|---|---|---:|---:|---:|---:|---:|
| baseline‡ | sf / 1.62 | 0.041 | 0.663 | 15 | 3,686.4 | 0.20416 |
| vbp_2_3 | sf / 1.62 | 30.825 | 493.202 | 10 | 512.0 | 0.32112 |
| vbp_1_2 | ss / 1.62 | 1,827.795 | 29,244.713 | 10 | 512.0 | 0.27678 |
| hw3 | sf / 1.62 | 0.102 | 1.629 | 14 | 2,048.0 | 0.08416 |
| hl35 | sf / 1.62 | 1.271 | 20.340 | 10 | 512.0 | 0.31384 |
| st11 | sf / 1.62 | 0.064 | 1.027 | 14 | 2,048.0 | 0.27635 |

**Proposal.** Take the 0.35 µm header (`hl35`) forward for verification. It gives
1.271 expected counts at the limiting sf / 1.62 V / −40 °C cell. Both divider
variants also clear one expected count in all five cold cells at k = 10. The
preference for `hl35` among those three rests on the following trade-offs.

- **Header drive and temperature sensitivity.** The shorter header keeps the existing
  divider bias, |Vgs| = 0.27 / 0.30 / 0.33 V at 1.62 / 1.80 / 1.98 V. §3 gives its
  probed current gain over the baseline at those three drives. At tt / 27 °C the
  scaled dT at 1.62, 1.80 and 1.98 V falls from 2.441 / 2.031 / 1.862 to
  1.768 / 1.681 / 0.586 (losses of 27.6%, 17.2% and 68.5%). The divider
  alternatives increase the drive to 0.60 or 0.90 V at nominal VDD. Their dT
  values are 1.643 / 1.687 / 0.744 and 0.580 / 0.731 / 0.487. The 2/3 divider
  retains more dT than `hl35` at 1.98 V, and both dividers give larger count
  headroom.
- **Discrimination.** At 27 °C and 1.62 / 1.80 V, the simulated §2 ratio margins
  for `hl35` are 1.244 / 1.305, compared with 0.865 / 0.962 for the 2/3 divider
  and 0.842 / 0.934 for the 1/2 divider. At 1.98 V / 27 °C both dividers score
  higher. Against the baseline, `hl35` loses ratio margin in five of the six
  cells valid for both (absolute margin in all six). At 1.62 V / 125 °C the ratio
  margin falls 2.111 → 0.726 (absolute 3.355 → 0.632). No comparison is made at
  1.98 V / −40 °C, where the baseline is under one count. The matched nominal
  mismatch σ(ln f) rises 0.20416 → 0.31384. These losses are costs of the proposal.
- **Other levers.** Widening the header (`hw3`) gives the lowest matched spread
  (0.08416) and improves the simulated ratio margin at all six valid shared cells.
  Its dT at 1.98 V / −40 °C falls from 4.134 to 2.313. Four cold cells stay below
  one count at k = 10. Removing four stages (`st11`) leaves all five below one
  count, raises the matched spread to 0.27635 and loses ratio margin in five of
  the six valid shared cells. Both variants need k = 14 for the count criterion
  (for `st11` only provisionally, §2), where the gates alone exceed 1 ms.
  Extrapolating from the simulated 993.96 Hz for W×3 at sf / 1.62 V / −40 °C
  would require about 29.5× baseline width to reach 9,765.625 Hz if frequency
  scaled linearly with width. The sweep includes neither that width nor a
  combined short and wide header.
- **Frequency range.** The baseline and `hl35` grids give peaks of 151 and
  351 MHz at ff / 1.98 V / 125 °C. Including the quoted baseline minimum gives
  a max/min ratio of about 3.7×10⁵, compared with 2.8×10⁴ for `hl35`. Section 2
  shows why raw grid peaks cannot establish a frequency limit for the readout.
  Each variant's per-cell range and limiting corners are recorded in §4.

The proposed decision prioritizes maintaining the divider bias and the observed
low- and nominal-supply discrimination among candidates that clear one count at
the default gate. Timestep convergence and a bank-wide readout check are open
before adoption. [Decision 0007](../../../spec/decisions/0007-osc-subth-header-l035.md)

## 6. Full five-oscillator read (spec §6)

At 10 MHz the five k = 10 windows occupy 512 µs. With only `osc_subth` changed
to k = 14 they occupy 2.048 ms, which already rules out the <1 ms target. At
k = 15 the windows occupy 3.6864 ms. A gate budget below the <10 ms fallback
still requires a completed read to grade it.

**RTL replay (2026-12-26), hl35, sf / 1.62 V / −40 °C.** Drive the five
oscillators in `verification/readout/test_readout.py::_conv_full_read` in bench
order with the last-row-wins frequencies from `compare.BANK` plus the `hl35`
grid. The frequencies in Hz are 397618180.78, 189483289.36, 44171744.21,
59086485.87 and 12414.37. Use `CONV_GATE_SETTINGS[0]` with `sdf_leg=False`.
At the bench's fixed half-period phase, Icarus 13.0 and cocotb 2.1.0 gave
**6,938 reference cycles (693.8 µs)** from the first CTRL write through the
fifth DONE. That includes 5,120 gate cycles and 1,818 cycles of overhead.
This simulated RTL read meets the <1 ms target and <10 ms fallback and exceeds
the <100 µs stretch. Other cells, phases and the SDF leg remain ungraded here.

## Limits of the comparison

- The baseline is below one count at all three cold supplies. The committed baseline grid and
  fill also lack four cold `osc_subth` frequencies, and the fixed bank lacks the tt `osc_nmos`
  frequency at 1.80 V / −40 °C.
- The crossing-spacing screen in §4 covers the five cold cells only. Some of them
  have intervals far from the median (for example 27 short of 272 for `hl35` at
  ss / 1.80 V, where 1 / median is 6% below the tabulated frequency). The limiting
  `hl35` cell has none. The same kind of irregularity occurs in many faster traces
  of the baseline and variant grids and MC runs. Its cause was not investigated,
  so frequencies, spreads and margins that rest on those traces are provisional.
- The five-corner pooled baseline σ(ln f) of 0.26613 is the historical RMS of
  the corner spreads (20 draws per corner). The sizing comparison uses the
  matched tt population. Model mismatch in this oscillator remains unvalidated.
