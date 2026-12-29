# Characterization report — analog partition (T1 item 8, `8.analog`)

**SIMULATED. Every figure below is simulated, labelled with its corner and its
testbench, and copied from a committed record — nothing here is measured, and
nothing will be until silicon exists.** This report aggregates; it grades
nothing anew. Each verdict is the verdict the cited record already carries, and
no spec bound, limit or recorded verdict is edited, relaxed or re-derived here.
Where a row has no recorded result it is listed as **not recorded** — never as a
pass and never as a fail.

**Numbering convention.** Rows are indexed by **`spec/target-spec.md` section**
("spec §N"), not by T1 checklist item. The two schemes collide: T1 item 6
(statistical evidence) is *not* spec §6 (conversion time), and T1 item 8 (this
report) is *not* spec §8 (area). Where a T1 item is named it is written "T1
item N".

**Partition.** Analog is the ring-oscillator bank (standard-cell and
custom-cell variants, including the leakage-starved subthreshold oscillator) and
the subthreshold sensing path, per `manifests/sky130-process-monitor.json`'s
`partition_boundary`. The readout rows are in
`characterization/digital.md`. Spec §8 (area) and spec §9 (signoff) bind the
**whole** block, so each appears in **both** reports stating only that
partition's share; neither report claims a whole-block verdict for them.

**Status of this report: `fail`** (`evidence/item8_analog.json`). Spec §2 fails its five-corner target
and passes the slow/fast fallback; spec §3 fails its target and passes its fallback. Spec §1 passes
its schematic target and fallback. The extracted evidence leaves §1 open. Spec §4 fails target, fallback and
stretch, §7 fails all three levels for both active and idle power, and the analog share of spec §9
fails target and fallback. The schematic §1–§4 verdicts use the full frequency table
(all 225 oscillator cells resolved; the reduced-table grading remains recorded, unedited, in
`sim/solve/records/2026-11-05-rows1-4.md`).

**No estimate accuracy is quoted anywhere in this report.** The worst-case
errors recorded for spec §3 and §4 below are the *graded failures* the solve
procedure produced against those rows' limits — they are recorded results, not
an accuracy claim for the block. Per `CLAUDE.md`, no accuracy is quoted that the
solve procedure has not been run against, and the sensitivity matrix and its
conditioning are shown (spec §2) before any of those rows is discussed.

---

## Row summary

| Spec row | Target | Fallback | Stretch | Binding corner | Record |
|---|---|---|---|---|---|
| §1 Oscillator bank composition | **PASS** (225 of 225 cells) | **PASS** | not recorded | two fills rest on relaxed-solver values | `sim/solve/records/2026-11-21-rows1-4-fulltable.md` |
| §2 Process discrimination | **FAIL** (8 of 9 (V,T) cells) | **PASS** (slow/fast, 9 of 9) | not recorded | 1.98 V / 27 °C | `sim/solve/records/2026-11-21-rows1-4-fulltable.md` |
| §3 Supply estimate | **FAIL** | **PASS** | not recorded | ff / 1.80 V / 125 °C | `sim/solve/records/2026-11-21-rows1-4-fulltable.md` |
| §4 Temperature estimate | **FAIL** | **FAIL** | **FAIL** (±2 °C) | sf / 1.62 V / 125 °C | `sim/solve/records/2026-11-21-rows1-4-fulltable.md` |
| §7 Active power | **FAIL** | **FAIL** | **FAIL** | osc_wire / ff / 1.98 V / −40 °C | `sim/power/records/2026-11-05-power-complete.md` (idle half superseded by `2026-11-21-idle-settle.md`) |
| §7 Idle power | **FAIL** | **FAIL** | **FAIL** | fs / 1.98 V / 125 °C = 125.9 µW (settled, no suspect point) | `sim/power/records/2026-11-21-idle-settle.md` |
| §8 Area (analog share) | **not recorded** | **not recorded** | **not recorded** | — | `layout/README.md` |
| §9 Signoff (analog share) | **FAIL** | **FAIL** | — | — | `lvs/README.md`, `sim/pex/README.md` |

Spec §5 (readout) and §6 (conversion time) are the digital partition's rows and
are in `characterization/digital.md`; the partition split for those two is
ratified in `spec/digital-rows.json`.

---

## Spec §1 — Oscillator bank composition

**Verdict: target PASS, fallback PASS.** Recorded in
`sim/solve/records/2026-11-21-rows1-4-fulltable.md` (per-cell output
`sim/solve/records/2026-11-21-rows1-4-fulltable.json`). The reduced-table
grading that failed this row with 7 of 225 cells missing remains recorded,
unedited, in `sim/solve/records/2026-11-05-rows1-4.md`.

The row binds all 45 cells of the PVT box (5 corners × 3 V × 3 T) for frequency
surfaces, five oscillators, so 225 oscillator cells.

**SIMULATED**, schematic-level netlists, no layout and no parasitics.
Testbenches `sim/sensitivity/osc/` (reusing `design/osc_bank/`), requests
`sim/sensitivity/requests/`, driven by `klt sim`. The base fleet grid used ngspice-46 on sky130A
open_pdks `c6d73a35` (`sim/pdk.json`). The new cold-cell fills used ngspice-47 on open_pdks
`f6eeac7` on the fleet.

- **All 225 oscillator cells resolve a frequency** on the full table. The seven
  formerly missing cells (all at −40 °C) were filled by five new single-cell
  fleet runs plus the two 2026-11-06 cold fills
  (`sim/solve/records/2026-11-21-rows1-4-fulltable.md` tabulates which report
  filled which cell). Lowest frequency on the table: `osc_subth` sf /
  1.62 V / −40 °C, 404.46 Hz from the 32 fleet crossings at or after 2 ms.
- **Two of the fills rest on relaxed-solver values** (`osc_wire` sf /
  1.98 V / −40 °C and `osc_nmos` tt / 1.80 V / −40 °C, options
  `reltol=0.01 gmin=1e-10 method=gear`): the bias at those cells themselves is
  not bounded (the 2026-11-06 cold-margin record's caveat, carried unchanged).
  The other five fills are longer-window default-solver runs (10–80 ms,
  23–32 rising edges plus the 10 ms `osc_subth` sf/1.98 V fill).
- **Fallback bank** (`osc_hd`, `osc_nmos`, `osc_pmos`) also passes: the
  formerly binding `osc_nmos` tt / 1.80 V / −40 °C cell now resolves (on the
  relaxed-solver value, with the caveat above).

**Post-layout (extracted) side**, from
`sim/pex/records/2026-11-11-grade-extracted-values.json` and
`sim/pex/records/2026-11-20-grade-extracted-values-osc_subth-dev2493.json`:
`osc_hd`, `osc_nmos`, `osc_pmos` and `osc_wire` meet the row-1 "oscillates"
criterion (≥ 9 rising edges per cell, counted over each request's own
observation window — 300 ns for `osc_hd`, 800 ns for `osc_nmos`, 2.5 µs for
`osc_pmos` and `osc_wire`) at **45 of 45 cells each**. The extracted
`osc_subth` starts on the net-split-fixed extractor (klayout-tools#5311): its
2026-11-20 dev2493 report
(`sim/pex/records/2026-11-20-osc_subth-dev2493.pex.report.json`) has status
`pass` with 45/45 cells compared, and in the 2 ms window **40 of 45** extracted
cells meet the nine-edge minimum. The five below (ss and sf corners at −40 °C,
where the schematic leg needed longer windows or relaxed solver options to
resolve) are the remaining §1 failures on the
extracted side. The extracted `osc_wire` is not a like-for-like netlist. See
`sim/pex/README.md`. The extracted side therefore does not close this row
either. The 2026-11-22 frequency pass (issue #282,
`sim/pex/records/2026-11-22-grade-extracted-frequencies.json`) confirms this on
measured frequencies: 220 of 225 extracted cells resolve, the same five
`osc_subth` ss/sf −40 °C cells do not.

**Stretch** (a second oscillator on a second standard-cell library): **not
recorded** — no such oscillator exists in `design/osc_bank/` and no record
grades it.

---

## Spec §2 — Process discrimination

**Verdict: five-corner target FAIL (8 of 9 (V,T) cells identified); slow/fast
fallback PASS (9 of 9).** Recorded in
`sim/solve/records/2026-11-21-rows1-4-fulltable.md`. This is a **split verdict** and is
rendered as such: the row is not a plain failure and it is not a pass.

- **Binding cell for the target failure**: 1.98 V / 27 °C — one fs→tt
  misclassification in 2000 draws (**SIMULATED**, seed 20261105, post-processing
  of the committed grid and mismatch-MC reports by `sim/solve/solve.py`).
- On the full table **every (V,T) cell grades on the full five-oscillator
  bank**; in the reduced-table grading the three −40 °C cells used 3–4
  oscillators. The verdict is unchanged by the fuller bank.

### Sensitivity matrix and its conditioning (shown before any estimate is discussed)

Per `CLAUDE.md`, the matrix and its conditioning are stated before the §3/§4
estimate rows. Recorded in
`sim/sensitivity/records/2026-11-05-grid-sensitivity-partial.md`
(**SIMULATED**, schematic-level; testbenches `sim/sensitivity/osc/`; columns
scaled by box half-range V × 0.18, T × 82.5, Pn/Pp = corner extent ±1):

| Quantity | Recorded value |
|---|---|
| (V,T) cells where the full 5×4 absolute matrix forms | **5 of 9** |
| (V,T) cells where the 4×4 ratio-only matrix forms | **5 of 9** |
| Absolute-matrix condition number κ | **27.8 to 67.9** |
| Ratio-only κ | **19.8 to 67.9** |
| Rank | **4 / 4** in every formed cell |

The four (V,T) cells that cannot be formed are the three −40 °C cells and
1.80 V / 27 °C — the cells with oscillators missing from the table that record
graded (the §1 cells, since filled by
`sim/solve/records/2026-11-21-rows1-4-fulltable.md`); they are
never interpolated. The full-table sensitivity matrix has not been re-recorded;
the matrix and κ above are the 2026-11-05 record's figures. The record also resolves the spec's open sf/fs question from
a local single-corner DC operating-point probe (`probe_skew.sh`, tt/sf/fs,
27 °C, |Vgs| = |Vds| = 0.9 V): **sf = NMOS-fast / PMOS-slow, fs = NMOS-slow /
PMOS-fast.**

Disclosed in the same record, not relaxed: `osc_subth` has **fewer than 100
counts** in the default 2^10-at-10 MHz gate in 10 cells (as low as 0.77 counts
at ss / 1.98 V / −40 °C), so counter quantization dominates there; and the
mismatch Monte Carlo the discrimination margin needs was **not** run in that
record (77 spot-instance interruptions), so no Q1 verdict is proposed in it.

### Mismatch-Monte-Carlo yield (T1 item 6, `6.analog`)

Recorded in `sim/solve/mc/yield-sized-bank-topup-2026-12-06.json`
(`status = fail`, the `6.analog` citation), narrated in
`sim/solve/mc/RECORD-2026-12-06-item6-ss-sf-topup.md`. For the row-2 ss and sf
arms it supersedes the 2026-11-06 bank record (`sim/solve/mc/yield-sized-bank.json`
with `sim/solve/mc/RECORD-2026-11-06-item6-sized-bank.md`). The 2026-12-07
portable-path report re-grades that historical bank's samples. Every
other arm's samples are those of the 2026-11-23 regeneration
(`sim/solve/mc/samples-sized-bank-2026-11-23.json`,
`sim/solve/mc/RECORD-2026-11-23-row4-negative-control.md`), unchanged; that is
the baseline for the row-4 negative control, which differs from the 2026-11-06
yield report's (the pre-0005 control). **SIMULATED**,
`mismatch_scale = 1` (`mc_mm_switch=1`), ngspice-46 on the batch fleet for the
binding and sized draws and ngspice-47 for the 2026-12-06 top-up draws,
testbenches `sim/sensitivity/osc/`; graded with `klt yield` 0.9.1; 95 %
Clopper-Pearson intervals:

| Measurement | Cell | n | Empirical yield [95 % CI] | Sample-size verdict |
|---|---|---|---|---|
| §2 margin, true tt | 1.98 V / 27 °C | 210 | 0.057 [0.030, 0.098] | insufficient (needs 2070; short by 1860) |
| §2 margin, true ff | 1.98 V / 27 °C | 210 | 0.000 [0.000, 0.017] | sufficient (183) |
| §2 margin, true ss | 1.98 V / 27 °C | 406 (4 errored) | 1.000 [0.991, 1.000] | sufficient (183; 368 for the target half-width) |
| §2 margin, true sf | 1.98 V / 27 °C | 410 | 1.000 [0.991, 1.000] | sufficient (183; 368 for the target half-width) |
| §2 margin, true fs | 1.98 V / 27 °C | 210 | 0.181 [0.131, 0.240] | insufficient (needs 5694; short by 5484) |

The ss and sf cells were topped up to n ≥ 368 under the operator ruling of
2026-12-06 on #31; tt, fs and row 3 receive no further draws under that ruling
and stay `insufficient`, with their shortfalls stated in the record. As the
record states: spec rows 2 (tt, ff, fs), 3 and 4 fail the ratified
limits; **none is a pass**. In the full-table solve, `osc_subth` has the largest
pooled per-oscillator mismatch estimate, σ(ln f) ≈ 0.27. Its physical spread
remains unvalidated. The §3 holdout still exceeds the voltage target when the
fit omits that reading (`sim/solve/records/2026-11-21-rows1-4-fulltable.md`).

**Stretch** (continuous NMOS/PMOS skew as values): **not recorded**. No record
grades it, and per `CLAUDE.md` the stretch does not drive the bank architecture
before the target closes.

---

## Spec §3 — Supply estimate

**Verdict: target FAIL (±20 mV), fallback PASS (±50 mV).** Recorded in
`sim/solve/records/2026-11-21-rows1-4-fulltable.md`.

- **Worst simulated p99 |ΔV| is 34 mV at ff / 1.80 V / 125 °C.** With 1.80 V held out,
  the noiseless solve selects ff at 1.828 V using linear interpolation of log frequency between
  the two ff endpoints. That accounts for +28 mV before adding noise. `sim/solve/solve.py`
  graded all 45 cells with five oscillators. The reduced table's worst p99 was 62 mV at
  tt / 1.62 V / −40 °C on the reduced cold bank.
- Yield half, `sim/solve/mc/yield-sized-bank-topup-2026-12-06.json`: at tt / 1.62 V / −40 °C,
  n = 30, empirical yield 0.200 [0.077, 0.386], verdict **insufficient** (needs
  6147 draws; short by 6117, and no further draws are funded for it). The record states the shortfall rather than imputing it; σ is not
  pooled across cells. (That yield record predates the full table and grades
  the reduced-bank binding cell of the 2026-11-05 record.)
- Disclosed, not relaxed: only the 1.80 V cells are held out — the 1.62 V and
  1.98 V cells are in-sample (noise-only). Grading is on the 3×3 (V,T) grid
  points only. Between them an off-grid truth set exists at tt, ss and ff,
  without noise, with all five oscillators at every corner: the largest
  observed noise-free residual across the six sampled points per corner is
  6 mV at each of tt, ss and ff. The truth and model runs used different PDK
  and ngspice builds and share only the 1.80 V / 27 °C control cell per
  oscillator, so the environment contribution away from it was not isolated
  ([`sim/solve/records/2026-12-26-offgrid-tt.md`](../sim/solve/records/2026-12-26-offgrid-tt.md),
  [`sim/solve/records/2026-12-26-offgrid-ss-ff.md`](../sim/solve/records/2026-12-26-offgrid-ss-ff.md) and
  [`sim/solve/records/2026-12-26-offgrid-ff-complete.md`](../sim/solve/records/2026-12-26-offgrid-ff-complete.md),
  **SIMULATED**; these studies predate the full-table re-grade). That is a
  recorded property of the model at those points, not a bound, and **no accuracy between grid points is quoted** anywhere.
- Conditioning that bears on this row is in §2 above (absolute κ 27.8–67.9,
  rank 4/4 as recorded in the 2026-11-05 sensitivity record, whose matrix
  formed in 5 of 9 (V,T) cells on the then-available table).

The known-temperature solve also fails the ±10 mV bound. The spec §3 stretch requires
a joint P/V/T solve, which has no recorded result.

---

## Spec §4 — Temperature estimate

**Verdict: target FAIL (±5 °C), fallback FAIL (±10 °C), stretch FAIL (±2 °C).** Recorded in
`sim/solve/records/2026-11-21-rows1-4-fulltable.md`.

- **Recorded worst-case graded error: p99 |ΔT| = 36.0 °C**, binding cell
  **sf / 1.62 V / 125 °C** (systematic −31.5 °C) (**SIMULATED**; one-point
  calibration at 27 °C / 1.80 V, V known; tt-model and corner-agnostic;
  `sim/solve/solve.py`). The full table grades **45 of 45 cells with all five oscillators**.
  The reduced table excluded `osc_nmos` and had numerical results for 27 of 45 cells.
  Its worst p99 was 19.0 °C at ff / 1.62 V / 27 °C. The sf cell now setting the worst
  error had no numerical result in that run. The tt die is in-sample.
- Yield half, `sim/solve/mc/yield-sized-bank-topup-2026-12-06.json`: at ff / 1.62 V / 27 °C,
  n = 210, empirical yield **0.000** [0.000, 0.017], verdict **sufficient**
  (183). The sample supports a failure of the ±5 °C limit at that cell, which
  was the binding cell on the reduced table when the yield run was recorded.
- This estimate is **not** `sky130-temp-por`. Per `spec/target-spec.md` §4 and
  `CLAUDE.md`, the sibling block builds a PTAT/CTAT sensor; this row is an
  oscillator-frequency-derived estimate and nothing here is copied from or
  depends on that sibling.
- Across the twelve sampled off-grid tt points, the largest observed noise-free row 4
  |ΔT| was 2.5 °C, half the ±5 °C target. At 1.71 V / 76 °C the estimate was
  73.5 °C. The grid and truth runs used different ngspice and PDK versions and
  agreed at their only common point, 1.80 V / 27 °C. The environment contribution
  away from that control remains undetermined. The bank excludes `osc_nmos` because
  it has no tt surface. For `osc_subth`, which has little weight in the estimate,
  the model residual ranges from −22 to +55 log points (100 × Δ ln f)
  ([`sim/solve/records/2026-12-26-offgrid-tt.md`](../sim/solve/records/2026-12-26-offgrid-tt.md),
  **SIMULATED**). Between-grid accuracy remains ungraded.
- Off-grid, ss and ff, without noise
  ([`sim/solve/records/2026-12-26-offgrid-ss-ff.md`](../sim/solve/records/2026-12-26-offgrid-ss-ff.md),
  **SIMULATED**): the same twelve points give |dT| up to 38 °C at ss (one
  reduced-bank point; 37.5 °C on the full bank) and 24.5 °C at ff, with 9 of
  12 ss points and 5 of 12 ff points above the ±10 °C fallback. Row 4's model is the tt surface for every die, so
  these residuals combine the corner-model error with interpolation and the set
  does not separate them. The off-grid records predate the full table. The ff
  grid baseline they cite (noise-free systematic error up to 16 °C at
  1.98 V / 27 °C, from the 2026-11-05 record) is at different points and is not a
  decomposition of them, and the reduced table graded no ss cell. The full-table
  re-grade does grade ss, but the off-grid points have not been re-run against it.
  The ss `osc_subth` control cell is out of tolerance, so every
  ss estimate that uses that ring is flagged unvalidated in the record. This is
  the recorded row-4 FAIL seen between the grid points, not a new verdict.

**Numerical coverage versus the stored `cells_graded`.** `sim/solve/solve.py`
marks each process corner whose surface is incomplete with one
`gradable: false` entry, keyed by the corner's name, in the same
`row4.cells` map as the graded cells, and sets `cells_graded` to that map's
length — so every skipped corner raises the stored count by one without
adding a result. Numerical coverage below counts the `row4.cells` entries
whose `p99_abs_err_c` is a number in each committed JSON record; the stored
counts are quoted as committed, and nothing was re-solved:

| Committed record | Numerical coverage | Stored `cells_graded` | Skipped-corner markers counted in it |
|---|---:|---:|---|
| `sim/solve/records/2026-11-05-rows1-4.json` (2026-11-05 solve) | **27 of 45** | 29 | `sf`, `ss` |
| `sim/solve/records/2026-11-21-rows1-4-fulltable.json` (full-table re-grade, #277) | **45 of 45** | 45 | — |
| `sim/pex/records/2026-11-22-grade-extracted-frequencies-rows234-schematic.json` (2026-11-22 schematic replay) | **18 of 45** | 21 | `fs`, `sf`, `ss` |
| `sim/pex/records/2026-11-22-grade-extracted-frequencies-rows234-extracted.json` (2026-11-22 extracted replay) | **27 of 45** | 29 | `sf`, `ss` |
| `sim/pex/records/2026-12-23-grade-extracted-frequencies-rows234-schematic.json` (2026-12-23 schematic replay) | **27 of 45** | 29 | `sf`, `ss` |
| `sim/pex/records/2026-12-23-grade-extracted-frequencies-rows234-extracted.json` (2026-12-23 extracted replay, no `osc_wire`) | **27 of 45** | 29 | `sf`, `ss` |

The four replays are the 2026-11-22 and 2026-12-23 frequency passes of §9
(issue #282): the same `sim/solve/solve.py grade` run on each leg's measured
frequencies, schematic and extracted netlist (**SIMULATED**; provenance in §9 and
`sim/pex/README.md`). `sf` and `ss` are skipped in the 2026-11-05 record and the four replays because
their `osc_subth` −40 °C cells do not resolve; the 2026-11-22 schematic replay also skips
`fs`, where `osc_subth` fs / 1.62 V / 125 °C is unresolved with a solver error
(`sim/pex/records/2026-11-22-grade-extracted-frequencies.json`). The smaller
numerical coverage alters no recorded verdict: the worst errors and the FAIL
verdicts quoted above and in §9 are the records' own.

The recorded ±2 °C stretch grade uses the known-supply solve. The separate joint V+T variant was not run.

---

## Spec §7 — Active and idle power

**Verdict: active FAIL at target, fallback and stretch; idle FAIL at target,
fallback and stretch.** Recorded in
`sim/power/records/2026-11-21-idle-settle.md` (tables
`sim/power/records/2026-11-21-power-table.json` and
`sim/power/records/2026-11-21-power-grade.json`; also carried in the
`5.analog` envelope `evidence/item5_analog.json`). The 2026-11-05 record's
active half is carried forward verbatim; its idle half is superseded (kept;
records are append-only).

**SIMULATED**, oscillator bank only, schematic-level, no layout. Testbenches
under `sim/power/` ran on the sky130A batch fleet with `klt sim --batch-set`. The
carried active results used ngspice-46 and the new idle results used ngspice-47. Graded by `sim/power/analyze_power.py`.

| | Target | Fallback | Stretch | Binding cell, recorded value |
|---|---|---|---|---|
| Active (oscillator only) | < 100 µW **FAIL** | < 500 µW **FAIL** | < 20 µW **FAIL** | `osc_wire` / ff / 1.98 V / −40 °C = **1740 µW** (carried, 219/225 cells) |
| Idle (bank sum) | < 1 µW **FAIL** | < 10 µW **FAIL** | < 100 nW **FAIL** | fs / 1.98 V / 125 °C = **125.9 µW** (45/45 cells) |

**Coverage:** idle 45 of 45 cells, all five oscillators at every cell —
`osc_hd`/`osc_pmos`/`osc_subth` re-run as `op`; `osc_nmos` and `osc_wire`
re-benched as **transient-settle** decks (`en` held low from t = 0, mean supply
current over the final half-window): a transient settles the gated-off ring
where the `op` solve does not. The graded settle decks start from the DC
operating point (plain `tran`); the defined all-zero start (`uic`) is the
separate cross-check recorded below. Active 219 of 225 oscillator
cells, unchanged: the six not graded and never filled are
`osc_subth` ss / 1.62 V, ss / 1.80 V, sf / 1.62 V, sf / 1.80 V, sf / 1.98 V at
−40 °C (below the nine-edge minimum in the window) and `osc_wire`
sf / 1.62 V / −40 °C (`timestep too small` transient abort).

**The counter's power is NOT covered** by this row's evidence — there is no
SPICE-level counter netlist. Spec §7 binds "one oscillator running plus
counter"; only the oscillator half is recorded, so the recorded figures are a
**lower bound** on the block's active power. The flow-estimated readout power is
in `characterization/digital.md`, and it is a different basis that cannot be
added to these numbers to form a block figure; this report forms none.

**The idle figure is no longer suspect.** The 2026-11-05 idle binding figure
(490 µW at sf / 1.62 V / 27 °C) came from the gated-off ring's DC operating-point solve. In transient runs, all nine flagged cells move to nA-scale leakage under
the settle bench (0.36 nA at that cell, ~850 000× down); a zero-start (`uic`,
all nodes 0 V) run and an all-nodes-1.8 V `.ic` run reach the same nA scale at
all nine cells (the cold sf/ss graded currents are 1.62–1.70× their zero-start values, of the
order of the rshunt floor), and no other cell in either grid moves by more
than 10×. The record states what is not reproduced: the earlier claim that a
different measurement set flips the sf / 1.62 V / 27 °C `op` cell to 0.36 nA was
not reproduced in two single-unit runs (both give 301.8 µA). The
graded 125.9 µW binding figure is the physical leakage of the gated-off bank at
125 °C: in the settled forced logic state, the OFF pull-up pfet of every
alternate un-gated stage conducts min-channel-length subthreshold current —
`osc_wire`'s W = 8 µm / L = 0.15 µm pfets at 2.38 µA each (fs / 1.98 V / 125 °C)
× 15 stages give 35.7 µA, or 70.7 µW at 1.98 V (70.6 µW measured). For `osc_nmos`,
15 pfets (W = 3 µm, L = 0.15 µm) at 1.56 µA each give 23.4 µA, or 46.3 µW
(45.0 µW measured). At the same corner,
`osc_subth` contributes ~10 µW (5.03 µA) of which ~2.2 µW is its ungated bias divider.
The named next design iteration (recorded, not adopted): lengthen or gate the
pull-ups of the un-gated stages, and adopt the `en`-gated divider candidate.

**`osc_subth`'s divider is ungated in the ratified design and an `en`-gated
candidate exists.** The candidate (`sim/power/cand/osc_subth_gated.spice`, one
edit: the divider return through an en-gated nfet) cuts the nominal-cell idle
current from 1.004 µA to 0.478 nA (~2100×) and, over all 45 cells
(`sim/power/records/2026-11-23-cand-idle.json`), from between 0.9 µA and 5.0 µA
to between 0.234 nA and 643 nA (reduction 6× at fs / 1.62 V / 125 °C to ~3850×
at ss / 1.62 V / −40 °C; the hottest fast cells keep 0.2–0.64 µA that is not
the divider and not the switch, whose isolated OFF leakage is ≤ 0.3 nA). It
keeps `vbp` within 0.11 mV of the ungated bench's settled value and its
bias settles to within 1 % by 10 ns after `en` rises, at least 13× before the
first output edge (≥ 0.13 µs). **Frequency equivalence is not established
everywhere**: 11 of the 16 sampled cells resolve a frequency in both variants
(by output-edge timestamps), 6 agree within 1 %, and 5 do not (fs at −40 °C
differs by 5–8 %, tt / 1.98 V / −40 °C by 4.7 %); the other 5 cells are below the
nine-edge rule in both variants. It is **not adopted**: `design/osc_bank/` is item-1 / LVS / pex evidence; adoption would
invalidate the `osc_subth` rows 1-4, Monte Carlo, layout, LVS and pex evidence
and is a follow-up issue.

Disclosures carried from the record: `.options rshunt=1e12` stays on the two
settle benches (it fails to converge without it on two ss / −40 °C `osc_wire`
cells; with a 1e13 Ω shunt both cells converge at 0.42 / 0.47 nA against the
graded 0.70 / 0.78 nA, so at the nA scale of the −40 °C cells the 1e12 shunt
accounts for up to ~0.3 nA, ~1.7× of the figure there, and six orders below the
binding figure; no converged shunt-free result was obtained); active mean current is taken over the second
half of each transient window, not an integer number of cycles (error ≤ 1 cycle
per window).

**What sets each oscillator's power, and the over-target iteration, are recorded
in `sim/power/records/2026-11-21-active-power-iteration.md`** (issue #280;
SIMULATED, same scope — oscillator only, counter not covered). It decomposes
each oscillator's active power at its binding cell (the wire ring's explicit
31 × 100 fF load explains 77.6 % of its 1740 µW; the residual is slope-driven
overlap current), sweeps the levers one at a time (stage count measured
power-neutral on all four ring families; the capacitor value power-neutral in
the wire ring's RC-dominated regime; resistor length and driver size the real
levers), and carries 45-cell candidate grids: `osc_wire` r004w02 at 447.2 µW
worst-cell (under the fallback everywhere, wire-RC fraction preserved at 0.72)
and `osc_pmos` l10 at 81.7 µW (under the target everywhere). It also grades the
six cells this section lists as not graded — union coverage 225/225 — with the
`osc_wire` sf/1.62 V/−40 °C cell coming from a disclosed relaxed bench
(`reltol`/`gmin`/`method=gear`, #8's precedent) after two `timestep too small`
aborts, and the five cold `osc_subth` cells from ms-scale windows. **No verdict
above changes**: row 7 stays FAIL at every bound for the committed bank; the
sizing changes are [decision 0004](../spec/decisions/0004-oscillator-bank-active-power-sizing.md),
status proposed, with the downstream re-runs listed there. The record's §5 also
states the measured infeasibility of the 100 µW target for the committed bank
composition (`osc_hd`'s power is fixed by the library cell at ~396 µW and
stage-count-invariant).

---

## Spec §8 — Area budget (analog share)

**Verdict: not recorded.** Spec §8 binds the **whole** block (oscillators,
counter and register file, ≤ 0.02 mm² target / ≤ 0.05 mm² fallback / ≤ 0.01 mm²
stretch, all *proposed*). **No committed record carries a whole-block area
verdict**, and this report does not compute one — summing the analog and digital
figures below would be a new figure, not a recorded one.

What *is* recorded, for the analog share only, in `layout/README.md`
(**SIMULATED-flow output**, derived from the committed stream
`layout/osc_bank.gds` by `klt stats --top <cell>` and summed before rounding; footprint
= cell bounding box, including port stubs and, for `osc_wire`, the serpentine
band):

| Cell | Footprint (µm) | Footprint (µm²) |
|---|---|---|
| `osc_hd` | 45.5 × 3.2 | 145 |
| `osc_nmos` | 84.8 × 8.8 | 742 |
| `osc_pmos` | 84.8 × 11.3 | 961 |
| `osc_wire` | 99.7 × 155.5 | 15 506 |
| `osc_subth` | 96.4 × 27.1 | 2 613 |
| **Sum of footprints** | | **19 968 µm² = 0.01997 mm²** |

Against the spec §8 whole-block target, the oscillators alone are **99.8 % of the
target budget and 39.9 % of the fallback**, before any readout (the `osc_wire`
MiM loads of issue #26 took that cell from 12 257 µm² to 15 506 µm²). `layout/README.md`
states verbatim that *"this issue does not pass/fail §8"* — it records the
oscillator share only. None of these figures is DRC- or LVS-checked as an area
claim, and none is measured.

---

## Spec §9 — Signoff (analog share)

**Verdict: target FAIL, fallback FAIL — for the analog share.** Spec §9 binds
the whole block ("DRC + LVS clean, and post-layout re-verification of every row
above"; fallback "DRC + LVS clean"), and **no committed record carries a
whole-block §9 verdict**; this report records only the analog share, whose
recorded components are negative.

**DRC (T1 item 3, `3.analog`) — clean, with disclosure.**
`drc/osc_bank.report.json`: `klt drc --deck sky130` (curated engine) on
`layout/osc_bank.gds`, `klayout-tools==0.9.1`, PDK sky130A — **clean, 0
violations**. `drc/README.md` discloses what that does not mean: the curated
deck leaves 14 stream layers without rules and skips a long rule list, and the
**PDK-native deck disagrees on the same stream, reporting 566 violations**
(`ct.4` ×220, `li.5` ×346) in the hand-drawn cells. That cross-check is not
cited as evidence. DRC covers drawn geometry only.

**LVS (T1 item 4) — `4.analog` is NOT cited and stays `unmet`.** Per
`lvs/README.md`: `osc_nmos`, `osc_pmos` and `osc_hd` match against their item-1
netlists (`osc_hd` with a `topology.flattened` warning). The two cells with
passives do not: `osc_subth` matches only against a **reduced** reference that
swaps the item-1 ideal 300 kΩ/1.5 MΩ for PDK `res_high_po_0p35` devices, and
`osc_wire` has **no** `klt lvs` match since issue #26 drew its wire resistors
and MiM loads — the reduced reference (which shorts each resistor and drops
each load) now reports `mismatch`, and against the item-1 netlist `klt lvs`
refuses to load the reference at all (its model-only `res_generic_m1` cards;
`lvs/README.md`, "Wire passives drawn"). The drawn `osc_wire` passives are
checked only by a stdlib topology test against the item-1 netlist and by the
item-2 connectivity check, not by LVS. So the fallback ("DRC + LVS clean") is
**not** met for this partition.

Also disclosed, because `manifests/design-evidence-tiers.md` item 4 says an
`"unchecked"` body verification "is not `verified`": each report's
`body_verification.status` is **`unchecked`** for `osc_hd`, `osc_nmos`,
`osc_pmos` and `osc_wire` (`lvs/osc_hd.report.json`,
`lvs/osc_nmos.report.json`, `lvs/osc_pmos.report.json`,
`lvs/osc_wire.report.json`) and `verified` only for `osc_subth`
(`lvs/osc_subth.report.json`). So on four of the five cells the compare did not
verify the body ties at all, independently of the reduced-reference problem
above. `klt lvs` also does not compare resistor L/W
(`device.geometry_not_compared`), so the `osc_subth` divider lengths agree by a
hand check against `klt extract`, not by LVS.

**Post-layout re-verification (T1 item 7) — `7.analog` is `met`** for
item-7 evidence coverage under
[decision 0006](../spec/decisions/0006-item7-cold-cells.md)
(`met` in `manifests/sky130-process-monitor.signoff.json`). That verdict is a
statement about evidence coverage, not about oscillator performance: the
oscillator and solve failures below (five cold `osc_subth` cells under row 1's
9-edge criterion; spec rows 1/3/4 failing their target bounds on measured
extracted frequencies) are unchanged and are not what `7.analog` grades. All
five cited PEX reports were extracted from earlier oscillator-bank streams —
`input_verified: false` for every citation since issue #26 changed the layout
(`manifests/README.md`). The 2026-12-22 re-run on the current stream `838d0a8c…`
(issue #282, `sim/pex/records/2026-12-22-freq-osc_hd.pex.report.json` and the four
beside it — the `osc_subth` one is dated 2026-12-23 — **SIMULATED**) changes no citation.
Per `sim/pex/README.md`: the extracted side meets the §1 "oscillates" criterion
for four oscillators at 45/45 cells and for `osc_subth` at 40/45 (2026-11-20
dev2493 grade), and **spec rows 2–4 are now re-graded on measured frequencies**
(2026-11-22 frequency pass, issue #282:
`sim/pex/records/2026-11-22-grade-extracted-frequencies.json`, **SIMULATED**,
`klt pex --measure-command` reports under `sim/pex/records/`): the same
`f_osc = (n-1)/(t_last - t_first)` estimator as the schematic record, measured
per corner on the schematic and the extracted netlist of all five oscillators
over the 45-cell box, with both legs graded by the same `sim/solve/solve.py`
replay (seed 20261105, 2000 row-2 draws; the pooled mismatch model is
schematic-side MC data applied unchanged to both legs, disclosed in the
record). On the **extracted leg**, row 2 identifies 9/9 cells (the schematic
leg reproduces the 2026-11-05 result: 8/9, the same `1.98 V/27 °C` `fs->tt`
error), row 3's worst p99 voltage error is 30 mV at 125 °C ff 1.80 V
(fallback PASS, target FAIL) and row 4's worst p99 temperature error is
31.0 °C at ff 1.80 V 125 C (FAIL) — rows 3 and 4 stay FAIL at the target
tiers on both legs, and the `osc_wire` extraction is not like-for-like. The
§2 frequency ratios f_i/f_osc_hd change by a median −7.6 % (`osc_nmos`), −11.2 %
(`osc_pmos`), −1.7 % (`osc_wire`) and −26.3 % (`osc_subth`). All 225
oscillator/corner pairs per leg are accounted for with unresolved cells as
null plus cause (the two known schematic cold cells and `osc_subth`'s ss/sf
−40 °C cells). The item-7 citation for `osc_subth`
(`sim/pex/records/2026-11-20-osc_subth-dev2493.pex.report.json`) grades `met`;
until decision 0006 the overall verdict was `unmet` / `check_failed`, solely
because of the 2026-11-10 `osc_nmos` and `osc_wire` count reports at status
`error` — one schematic-side cold cell each (the 2026-11-22 frequency reports
hit the same two cells on the schematic leg and record them as null with
cause). Decision 0006 (issue #264) closes item 7 by citing the 2026-11-11
converged single-corner supplements for those two cells in place of the two
`error` reports, each paired with the 44 passing cells of its 2026-11-10 report
(45 corners per oscillator), and `7.analog` now grades `met`; the 2026-11-10
`osc_nmos` / `osc_wire` reports are no longer cited by any manifest evidence key.

**2026-12-22/23 re-run on the current layout `838d0a8c…` (issue #282, complete — all five
oscillators).** The five oscillators were re-extracted
and re-measured with the same estimator
(`sim/pex/records/2026-12-22-freq-osc_{hd,nmos,pmos,wire}.pex.report.json` and
`sim/pex/records/2026-12-23-freq-osc_subth.pex.report.json`, **SIMULATED**;
`sim/pex/README.md` § "Re-run 2026-12-22"). All 178 common resolved schematic
frequencies of the four rings match November exactly, and so do the 39 common
`osc_subth` schematic cells. Across the 134 common resolved extracted
cells of `osc_hd`, `osc_nmos` and `osc_pmos`, the largest frequency change
from November rounds to +0.71 %. The drawn
`osc_wire` passives are now in the extraction, but its extracted netlist does
not load in ngspice — the klt sky130 deck writes the met1 resistor under a model
name the PDK library does not define (klayout-tools#10380) — so all 45
`osc_wire` extracted cells are unresolved with that cause, recorded in
`sim/pex/records/2026-12-22-osc_wire-res-generic-m1-diagnosis.json`, and the
`osc_wire` post-layout comparison is open. And the extracted `osc_nmos`
sf / 1.98 V / −40 °C cell no longer converges (it ran to 171 edges on
2026-11-22). `osc_subth` resolves 40 of 45 cells on each leg (the five ss/sf
−40 °C cells have fewer than nine rising edges), and its extracted leg moves by
−8.8 % to +73.2 % against November although the two netlists differ only in how
each net's series resistance is split (finding 8 in `sim/pex/README.md`).

**Rows 2–4 re-graded on both legs of the current layout**
(`sim/pex/records/2026-12-23-grade-extracted-frequencies.json`, **SIMULATED**;
`grade_pex.py freq` on the five reports above, the same `sim/solve/solve.py`
replay with seed 20261105 and 2000 row-2 draws, the pooled mismatch model
applied unchanged to both legs). All 225 oscillator/corner pairs per leg are
accounted for: 218 schematic and 174 extracted frequencies resolved, every
other cell null with a cause, and every resolved value rebuilt from the
recorded rising edges. The extracted leg is a **reduced bank** with no
`osc_wire`, so its five-oscillator row-1 target, full row-2 ratio space,
five-oscillator row-3 solve and row-4 solve with `osc_wire` are unavailable and
are not approximated. Its row-2 classifiers (target and fallback) use the other
four oscillators at 27 and 125 °C, `osc_hd`/`osc_nmos`/`osc_pmos` at −40 °C for
1.62 and 1.80 V, and only `osc_hd`/`osc_pmos` at −40 °C for 1.98 V. On the **schematic leg**, row 2 identifies 8/9 cells (the
same `1.98 V/27 °C` `fs->tt` error as the 2026-11-05 record; fallback PASS),
row 3's worst p99 voltage error is 62 mV (−40 °C tt 1.62 V) and row 4's worst
p99 temperature error is 19.0 °C (ff 1.62 V 27 °C) — every row FAIL at the
target tier, as in November; the row-3 binding move from November's 158 mV is
the one `osc_subth` cell that now resolves. On the **extracted leg**, row 2
identifies 4/9 cells (fallback 5/9, both FAIL), row 3's worst p99 voltage error
is 52 mV (−40 °C fs 1.62 V; fallback FAIL) and row 4's worst p99 temperature
error is 29.5 °C (ff 1.62 V 125 °C) — every row FAIL at the target and fallback
tiers. Row 4 has a numerical result in 27 of 45 cells on each leg (`tt`, `ff` and
`fs`; stored `cells_graded` 29, see §4) and does not grade `sf` and `ss` on
either. The frequency ratios f_i/f_osc_hd change, extracted against schematic, by
a median −7.6 % (`osc_nmos`), −11.4 % (`osc_pmos`) and −27.5 % (`osc_subth`);
these are percent changes of the ratio, not of its logarithm, the row-2
classifier coordinate. `klt signoff` with the CI pin (`klayout-tools==0.10.9`)
reproduces the committed record byte-identically: `7.analog` stays `met`
with every citation `input_verified: false`; none of these reports is cited
for item 7.

**Body bias, stated because item 7 requires the claimant to state it.**
`manifests/design-evidence-tiers.md` item 7 says `klt signoff` surfaces a
citation's `body_bias` verbatim but does **not** grade on it, so a claim citing
item 7 must read the field and say whether its post-layout numbers came from a
properly-biased netlist. They did: `sim/pex/README.md` records
`body_bias.status = biased` (0 unbiased devices) **for all five extractions**,
and the four committed reports confirm it individually. The extraction model is
disclosed in the same place and is a lumped RC one (net-to-ground
area/perimeter, vertical-overlap coupling, one lumped series R per net as a
star, quasi-static; **no lateral coupling**, because no `--critical-net` was
named).

Two further disclosures from `sim/pex/README.md`, carried rather than left out:
the `klt pex` report status is **`error` for `osc_nmos` and `osc_wire`** and
`pass` for `osc_hd` and `osc_pmos` — the two errors are *schematic*-side
non-convergence at one cell each (`osc_nmos` tt / 1.80 V / −40 °C and
`osc_wire` sf / 1.98 V / −40 °C, `timestep_too_small`), so those two
oscillators have a schematic-vs-extracted delta at 44 of 45 cells rather than
45; the **extracted** leg converged at both, which is why the extracted-side
row-1 count above is 45 of 45. The 2026-11-10 reported quantity is a
**quantised frequency proxy** (rising crossings in a fixed window), which is
why rows 2–4 could not be re-graded from those reports; the 2026-11-22
frequency pass superseded the proxy with the measured `f_osc` itself (the
proxy is retained and labelled as such wherever the historical records are
discussed). The §9 target's "post-layout re-verification of every row above"
is still not met on this partition: rows 3 and 4 fail on the extracted
frequencies.

---

## What this report does not establish

- **Nothing here is measured.** Every figure is simulated or a
  simulated-flow/tool output, at the corner and testbench named beside it.
- **No estimate accuracy is quoted.** The §3 and §4 numbers are recorded graded
  failures against those rows' limits, on the 3×3 (V,T) grid points only. The
  off-grid truth sets (`sim/solve/records/2026-12-26-offgrid-tt.md`,
  `sim/solve/records/2026-12-26-offgrid-ss-ff.md` and
  `sim/solve/records/2026-12-26-offgrid-ff-complete.md`: tt, ss and ff, without
  noise, all five oscillators at every corner) measure the estimators' residual at
  twelve sampled points per corner, with the environment contribution away from the
  control cell not isolated. That is not an accuracy, and no
  between-grid result exists with noise or for sf or fs.
- **No whole-block verdict** is formed for spec §8 or §9; each is recorded as a
  partition share, and §8 has no recorded verdict at all.
- **No new simulation, extraction or Monte Carlo was run for this report.** It
  is an aggregation of already-committed records; the T1 item-8 checklist is
  satisfied by a hand-assembled record because no `klt` aggregation verb exists
  (`manifests/design-evidence-tiers.md` item 8; upstream tracker
  klayout-tools#309).
- Open proposals touching these rows are cited as proposals, not resolutions:
  the `spec/decisions/` records that are `draft` do not grade any row here.

**Reproduce the per-row evidence**: the `README.md` "Reproduce" table names the
cheapest command for each result class cited above (commands 1, 3, 4, 6, 7 and
8). The citation-existence check for this report is
`characterization/test_citations.py`, run from `npm test`.
