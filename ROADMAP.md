# Roadmap

sky130-process-monitor is an on-die process / voltage / temperature monitor on SkyWater sky130: a
five-oscillator bank plus a counter readout, built to carry a reproducible evidence chain from schematic
to layout. The deliverable it is driving toward is T1 (sim-validated) on both partitions — all 22 rows
of [`manifests/design-evidence-tiers.md`](manifests/design-evidence-tiers.md) graded by `klt signoff`,
tracked in #5 — against the ratified target spec ([`spec/target-spec.md`](spec/target-spec.md),
[decision 0001](spec/decisions/0001-ratify-target-spec.md)). A failing result is recorded as the
result; the spec is not relaxed to make a row pass.

**Status as of 2026-12-23.** Every result named here is *simulated*; nothing is
measured. This file states direction and order. The per-row verdict of record is
[`manifests/sky130-process-monitor.signoff.json`](manifests/sky130-process-monitor.signoff.json); the
label-driven queue is [`WORK_PLAN.md`](WORK_PLAN.md); history is [`WORK_LOG.md`](WORK_LOG.md). Tracker
of the gap to T1: #5.

## Where it stands

`klt signoff` (`klayout-tools==0.10.9`, the CI pin) grades 17 of the 22 T1 rows `met`, one
`not_applicable`, and four `unmet`. The former roadmap baseline (`a75f76e`) had 13 rows `met`.
Digital power delivery (`11.digital`) brought the count to 14 on November 14 (PR #186, `4f35fbc`).
On November 23, decision 0006 accepted the cold-cell supplements for `7.analog`, bringing the count to 15.
The five oscillator LVS matches (#26) brought it to 16. Analog power delivery (#33, #292)
brought it to 17.

| T1 item | Analog (oscillator bank) | Digital (readout) |
|---|---|---|
| 1 Design sources | met | met |
| 2 Layout | met | met |
| 3 DRC clean | met (curated deck; see below) | met |
| 4 LVS clean | met (five item-1 reports, #26) | met |
| 5 Corner verification | **unmet**, `check_failed` (#277) | met |
| 6 Monte Carlo | **unmet**, `check_failed` (no open issue; #31 closed) | not applicable |
| 7 Post-layout | met ([decision 0006](spec/decisions/0006-item7-cold-cells.md)) | met (typ SDF, repository-relative path and digest, #316) |
| 8 Characterization report | **unmet**, `check_failed` | **unmet**, `check_failed` |
| 9 Testbenches shipped | met | met |
| 10 Repo hygiene | met | met |
| 11 Power delivery | met (five per-oscillator ERC/LVS groups) | met |

All five oscillators match their item-1 schematics. The `osc_wire` report uses a 0.8% tolerance
on the 31 MiM loads. The `osc_subth` divider pairs by connectivity, with geometry checked separately
against its 300 kΩ / 1.5 MΩ design. [LVS run record](lvs/README.md)

On the drawn bank layout, `klt erc` 0.10.9 finds one island each for `vdd` and `vss` and
zero connectivity findings in every oscillator. The `osc_hd` substrate tie uses the
enclosing bank's substrate in row coordinates. All five ERC/LVS groups grade `met`.
[ERC commands and negative control](erc/README.md)

What sits behind the unmet rows, each from a committed record:

- **Spec rows fail at schematic level (5, 8).** On the full frequency table (all 225 oscillator cells resolved;
  five single-cell cold fills, [`sim/solve/records/2026-11-21-rows1-4-fulltable.md`](sim/solve/records/2026-11-21-rows1-4-fulltable.md))
  row 1 passes target and fallback — the old "7 of the 225 grid cells show no or too-short oscillation,
  all at −40 °C" is resolved, two of the fills on relaxed-solver values with an unbounded bias caveat —
  row 3 passes its ±50 mV fallback (target still fails, 34 mV at ff / 1.80 V / 125 °C), row 4 still
  fails (now 36.0 °C at sf / 1.62 V / 125 °C, 45/45 cells graded), and the row-2 five-corner target
  still fails on the 1.98 V / 27 °C fs→tt confusion. The reduced-table grading remains recorded,
  unedited, in [`sim/solve/records/2026-11-05-rows1-4.md`](sim/solve/records/2026-11-05-rows1-4.md).
- **November 22 extracted-frequency run.** The five-oscillator run used GDS `625c8ff9…`,
  which predates the drawn `osc_wire` passives in the current `layout/osc_bank.gds` (`838d0a8c…`).
  Rows 1, 3 and 4 failed their targets on that earlier layout. Row 2 passed 9/9, row 3 passed its
  ±50 mV fallback, and row 4's worst p99 error was 31.0 °C. The four non-subthreshold rings slowed
  by a median 14 % to 24 % per ring, and extracted `osc_subth` met the oscillation criterion in 40 of
  45 cells. See the [frequency grades](sim/pex/records/2026-11-22-grade-extracted-frequencies.json)
  and [PEX run record](sim/pex/README.md). The `7.analog` grade of `met` covers evidence completeness
  under decision 0006. All five signoff citations record `input_verified: false`.
- **December 22–23 current-layout frequency run** (#282). All five oscillators are recorded on
  `838d0a8c…`: four on 2026-12-22 and `osc_subth` on 2026-12-23. All 178 common resolved schematic
  frequencies of the four rings match November exactly, and so do the 39 common `osc_subth` schematic
  cells. For the 134 common resolved extracted cells of `osc_hd`, `osc_nmos` and `osc_pmos`, the
  largest frequency change rounds to +0.71 %. All 45 extracted `osc_wire` frequencies are unresolved.
  Rows 2–4 are re-graded on both legs
  ([grade record](sim/pex/records/2026-12-23-grade-extracted-frequencies.json)). Schematic leg: row 2
  8/9 (fallback 9/9), row-3 p99 62 mV, row-4 p99 19.0 °C. Extracted leg, a reduced bank without
  `osc_wire`: row 2 4/9 (fallback 5/9), row-3 p99 52 mV, row-4 p99 29.5 °C. Every row fails its
  target on both legs. See the [PEX run record](sim/pex/README.md).
- **Power and conversion time fail (8).** Spec §7 active and idle power fail at target, fallback and
  stretch. The worst active result is 1740 µW for `osc_wire`. The worst idle result is 125.9 µW summed across
  all five oscillators ([analog characterization](characterization/analog.md)). Spec §6 conversion
  time also fails all three bounds ([digital characterization](characterization/digital.md)).
- **The readout limits two oscillators.** At the default gate `osc_subth` gets under one count in the
  slow cold cells; gate exponent k = 14 (a 1.638 ms gate) lifts the absolute margin from 0.759 to 2.194
  ([`2026-11-14-osc-subth-gate-sizing.md`](sim/sensitivity/records/2026-11-14-osc-subth-gate-sizing.md)).
  And setup-limited counter fmax is about half the `osc_hd` frequency in all three timed corners
  ([decision 0003](spec/decisions/0003-counter-max-input-frequency.md), draft).
- **Monte Carlo (6).** Row 2 ff, ss and sf and row 4 are `sufficient` (ss and sf at n = 406 / 410 after
  the operator-funded top-up); row 2 tt, fs and row 3 are short of the sample counts `klt yield` asks for
  — by 1860, 5484 and 6117 draws — and stay `insufficient`
  ([`RECORD-2026-12-06-item6-ss-sf-topup.md`](sim/solve/mc/RECORD-2026-12-06-item6-ss-sf-topup.md)). The
  ruling on #31 funded ss/sf only; #31 is closed and the row stays `unmet`.
- **DRC is a curated-deck result.** The PDK-native deck reports 566 violations (`ct.4` ×220, `li.5`
  ×346) on the analog stream, all in the hand-drawn transistor cells ([`drc/README.md`](drc/README.md);
  tool gap 2AMLogic/klayout-tools#5233).

## Now

Two pieces of finished or in-flight work are waiting rather than moving; they are the nearest things
to a changed verdict or a current record:

- **Re-grade rows 1–4 on the full 225-cell table** (#277) — PR #297, held `loom:operator` since
  2026-11-23. Re-points the `5.analog` evidence at a full-table record. #318 (restate `README.md` on that
  record) waits on it.
- **`osc_subth` cold-corner design iteration** (#278, `loom:important`) — PR #299, held `loom:operator`;
  it needs `attest/regen-item9.sh analog` run on a host with the pinned PDK before the signoff gate can
  go green.

PR #304 adds argparse to the solve CLIs (#303). It is on hold with `loom:operator` and has a merge
conflict. PR #433 counts row-4 results in the analog characterization report. The tracker body of #5
is stale against the graded record and is itself a `loom:important` item. For what is dispatchable right now, run
`gh issue list --label loom:issue --state open` rather than trusting any count quoted here.

## Next

- **Native-deck DRC on the analog stream.** Rework the generator's li1 / licon geometry. *Done when*
  `klt drc --engine klayout` reports no `ct.4` / `li.5` on `osc_bank` and DRC, LVS and the item-2
  attestation are re-run. No issue yet.
- **Readout change for `osc_hd`**, after decision 0003 is ratified: prescaler RTL, re-synthesis, P&R and
  re-verification if that option is taken.

## Later

- **Close the failing estimate rows (1, 3, 4, row-2 target).** First question: is the five-oscillator
  bank sufficient, or does it need a different bank or input ([decision
  0002](spec/decisions/0002-q1-verdict-proposal.md), proposed, held open)? That in turn needs a ratified
  margin threshold. The five-corner target is the target; the continuous-skew stretch does not drive the
  bank architecture before it closes ([`CLAUDE.md`](CLAUDE.md)).
- **Close the power rows.** [Decision 0004](spec/decisions/0004-oscillator-bank-active-power-sizing.md)
  proposes an `osc_wire` / `osc_pmos` re-sizing for active power; it is not ratified, and a re-sized bank
  re-opens layout, LVS and post-layout evidence.
- **Trust in the subthreshold oscillator.** First question: is its mismatch σ(ln f) ≈ 0.27 a real spread
  or a model artefact? **Answered against the model on 2026-12-26: consistent**
  ([`sim/subthreshold/records/2026-12-26-mismatch-model-check.md`](sim/subthreshold/records/2026-12-26-mismatch-model-check.md)).
  At tt / 1.80 V the header-current prediction tracks the simulated spread at all three temperatures. Header-only runs
  account for most of the spread at 27 and 125 °C. The isolated pfet contribution at 27 °C, the timestep effect and
  other process corners remain open. The oscillator's σ in the solve is model-derived. Silicon validation awaits matching data.
  It is the largest per-oscillator mismatch estimate, and the binding row-3 holdout still fails when the fit omits
  the subthreshold reading (`sim/solve/records/2026-11-21-rows1-4-fulltable.md`).
- **Off-grid accuracy.** Rows 3 and 4 are graded on the 3×3 (V,T) grid points only. The first question, what
  off-grid truth set is affordable, is answered for tt, ss and ff (#462): twelve points per oscillator per
  corner plus a control cell, 195 fleet units requested and 195 run, recorded in `sim/solve/records/2026-12-26-offgrid-tt.md`
  (tt, five oscillators; the partial `2026-12-25-offgrid-tt.md` is kept as history),
  `sim/solve/records/2026-12-26-offgrid-ss-ff.md` (ss and ff; its ff column is on four oscillators, the
  `osc_nmos` job being still queued when it closed) and `sim/solve/records/2026-12-26-offgrid-ff-complete.md`
  (ff on all five, once that report landed). With no noise, the largest observed row 3 residual across the six
  sampled points of each corner is 6 mV at tt, ss and ff, a visible part of the row 3 budget. The truth and
  model runs used different PDK and ngspice builds and share only the 1.80 V / 27 °C control cell per
  oscillator, so the environment contribution away from it was not isolated. Row 4's
  off-grid residual is 2.5 °C at tt, 38 °C at ss and 24.5 °C at ff: at ss and ff it combines the tt-surface
  model's corner error with interpolation, and the set does not separate the two. At ss the `osc_subth` control cell
  is out of tolerance (its period is not stationary), so every ss estimate that uses that ring is flagged
  unvalidated. Next: a between-grid accuracy claim still needs noise and the sf / fs corners.
- **Shuttle seat, measured silicon.** The last two rungs of the README ladder; not reached, and not
  scheduled here.

## Blocked and waiting

- **#277 and #278** — pull requests #297 and #299 are held for the operator; #318 waits on #297.
  **#282** — all five oscillators are recorded on `838d0a8c…` and rows 2–4 are re-graded on both
  legs; the full five-oscillator extracted grade waits on the extracted `osc_wire` leg
  (klayout-tools#10380).
- **#412** (optional partition argument for `sim/check_env.sh`) — parked on a worker-host fault recorded
  on the issue, not on a design question.
- **6.analog Monte Carlo** — more draws for row 2 tt, fs and row 3 are a spend decision.
- **Decisions 0002, 0003, 0004 and 0005** — proposed, not ratified.

## Not planned

- An on-die reference clock, a PTAT/bandgap temperature sensor, or an ADC (README Scope; the PTAT/CTAT
  sensor is `sky130-temp-por`).
- Relaxing a ratified spec threshold to make a row pass. A failing result is recorded as the result.
- A second design of anything a sibling block builds; it is taken by a pinned reference
  ([`CLAUDE.md`](CLAUDE.md)).

## Open direction questions

1. PRs #297 and #299 opened on 2026-11-21 and received `loom:operator` on 2026-11-23. Should they
   merge, go back for changes, or close? The cold-corner header proposal on #299 is now [decision 0007](spec/decisions/0007-osc-subth-header-l035.md).
2. Decisions 0002 and 0003 gate the failing estimate rows and the `osc_hd` readout change: what margin
   threshold is ratified, and which decision-0003 option is taken?
3. With #31 closed and row 2 tt, fs and row 3 `insufficient`, is `6.analog` accepted as `unmet` at T1, or
   is a further Monte Carlo spend intended? No open issue owns the row.
4. Should the native-deck DRC rework (566 `ct.4` / `li.5` violations) be filed as an issue now, or does
   it wait for the bank-sufficiency question, which may change the generator anyway?
