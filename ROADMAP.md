# Roadmap

sky130-process-monitor is an on-die process / voltage / temperature monitor on SkyWater sky130: a
five-oscillator bank plus a counter readout, built to carry a reproducible evidence chain from schematic
to layout. The deliverable it is driving toward is T1 (sim-validated) on both partitions — all 22 rows
of [`manifests/design-evidence-tiers.md`](manifests/design-evidence-tiers.md) graded by `klt signoff`,
tracked in #5 — against the ratified target spec ([`spec/target-spec.md`](spec/target-spec.md),
[decision 0001](spec/decisions/0001-ratify-target-spec.md)). A failing result is recorded as the
result; the spec is not relaxed to make a row pass.

**Status as of 2026-12-21, `main` @ `ebc9e3a`.** Every result named here is *simulated*; nothing is
measured. This file states direction and order. The per-row verdict of record is
[`manifests/sky130-process-monitor.signoff.json`](manifests/sky130-process-monitor.signoff.json); the
label-driven queue is [`WORK_PLAN.md`](WORK_PLAN.md); history is [`WORK_LOG.md`](WORK_LOG.md). Tracker
of the gap to T1: #5.

## Where it stands

`klt signoff` (`klayout-tools==0.10.0`, the CI pin) grades 15 of the 22 T1 rows `met`, one
`not_applicable`, six `unmet` — the same count as five weeks ago; the work since then moved what sits
behind the unmet rows, not the verdicts.

| T1 item | Analog (oscillator bank) | Digital (readout) |
|---|---|---|
| 1 Design sources | met | met |
| 2 Layout | met | met |
| 3 DRC clean | met (curated deck; see below) | met |
| 4 LVS clean | **unmet**, `no_evidence` (#26) | met |
| 5 Corner verification | **unmet**, `check_failed` (#277) | met |
| 6 Monte Carlo | **unmet**, `check_failed` (no open issue; #31 closed) | not applicable |
| 7 Post-layout | met ([decision 0006](spec/decisions/0006-item7-cold-cells.md)) | met |
| 8 Characterization report | **unmet**, `check_failed` | **unmet**, `check_failed` |
| 9 Testbenches shipped | met | met |
| 10 Repo hygiene | met | met |
| 11 Power delivery | **unmet**, `no_evidence` (#33, #292) | met |

What sits behind the unmet rows, each from a committed record:

- **LVS, analog (4).** The operator ruled that the missing devices be drawn and the item-1 netlists left
  unchanged (#26). Both are now drawn: the `osc_subth` bias divider and the 31 wire resistors and 31 MiM
  shunt loads of `osc_wire`. `osc_hd`, `osc_nmos` and `osc_pmos` match their item-1 netlists; the two
  cells with passives cannot yet be compared against item 1 inside `klt lvs` at the 0.10.0 pin (deck-typed
  passive versus ideal R/C, 2AMLogic/klayout-tools#9361; replay gap 2AMLogic/klayout-tools#9362)
  ([`lvs/README.md`](lvs/README.md)).
- **Spec rows fail at schematic level (5, 8).** The record on `main` grades rows 1, 3 and 4 and the
  row-2 five-corner target FAIL; only the row-2 slow/fast fallback passes
  ([`sim/solve/records/2026-11-05-rows1-4.md`](sim/solve/records/2026-11-05-rows1-4.md)), with 7 of the
  225 grid cells missing, all at −40 °C. A re-grade on the full 225-cell table exists only in the
  unmerged PR #297 (#277).
- **Spec rows fail on extracted frequencies too.** Rows 1, 3 and 4 fail their target bounds (row 2
  passes 9/9, row 3 passes its ±50 mV fallback, row 4 fails at 31.0 °C)
  ([`sim/pex/records/2026-11-22-grade-extracted-frequencies.json`](sim/pex/records/2026-11-22-grade-extracted-frequencies.json));
  the four non-subthreshold rings slow by a median 14 % to 24 % once extracted, and the extracted
  `osc_subth` oscillates in 40 of 45 cells ([`sim/pex/README.md`](sim/pex/README.md)). `7.analog` `met`
  covers item-7 evidence completeness only, not this performance.
- **Power and conversion time fail (8).** Spec §7 active and idle power grade FAIL at every bound for
  the committed bank (`osc_wire` worst; [`characterization/analog.md`](characterization/analog.md)), and
  spec §6 conversion time fails its target ([`characterization/digital.md`](characterization/digital.md)).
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
- **Power delivery, analog (11).** Per-oscillator ERC reports are committed (`erc/osc_*.report.json`,
  #276) with one recorded finding on `osc_hd` (#292); the manifest citation is deferred — the released
  grader has no multi-member item-11 citation shape (2AMLogic/klayout-tools#5597) — and the row also
  needs item 4's LVS ([`erc/README.md`](erc/README.md)).
- **DRC is a curated-deck result.** The PDK-native deck reports 566 violations (`ct.4` ×220, `li.5`
  ×346) on the analog stream, all in the hand-drawn transistor cells ([`drc/README.md`](drc/README.md);
  tool gap 2AMLogic/klayout-tools#5233).

## Now

Three pieces of finished or in-flight work are waiting rather than moving; they are the nearest things
to a changed verdict or a current record:

- **Re-grade rows 1–4 on the full 225-cell table** (#277) — PR #297, held `loom:operator` since
  2026-11-21. Re-points the `5.analog` evidence at a full-table record. #318 (restate `README.md` on that
  record) waits on it.
- **`osc_subth` cold-corner design iteration** (#278, `loom:important`) — PR #299, held `loom:operator`;
  it needs `attest/regen-item9.sh analog` run on a host with the pinned PDK before the signoff gate can
  go green.
- **Re-grade rows 2–4 on extracted frequencies for all five oscillators** (#282) — released to the build
  queue on 2026-12-20; the live batch run was attempted on 2026-12-21 and parked on batch capacity.

Smaller items in flight: #303 (argparse for the solve CLIs; PR #304 has a merge conflict) and PR #433
(count row-4 results in the analog characterization report). The tracker body of #5 is stale against the
graded record and is itself a `loom:important` item. For what is dispatchable right now, run
`gh issue list --label loom:issue --state open` rather than trusting any count quoted here.

## Next

- **Close 4.analog** (#26, `loom:very-important`): compare `osc_wire` and `osc_subth` against their
  item-1 netlists once the pin carries the 2AMLogic/klayout-tools#9361 fix, then cite the five reports.
- **11.analog** (#33), after 4.analog is met and the `osc_hd` `missing_tie` finding is closed by a re-run
  on a tool release that carries the complement-well fix (#292).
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
  or a model artefact? It is recorded as unvalidated and dominates every solve it enters.
- **Off-grid accuracy.** Rows 3 and 4 are graded on the 3×3 (V,T) grid points only. First question: what
  off-grid truth set is affordable to simulate?
- **Shuttle seat, measured silicon.** The last two rungs of the README ladder; not reached, and not
  scheduled here.

## Blocked and waiting

- **#26, #292, and through them #33 — the `klayout-tools` pin.** The fixes both issues wait for are in
  tool releases after 0.10.0, and this repo pins 0.10.0. A pin bump edits `.github/workflows/signoff.yml`,
  an item-10 file, so it carries `attest/regen-item10.sh`; whether a post-0.10.0 pin installs in CI is
  unverified (2AMLogic/klayout-tools#6897, per the 2026-12-21 re-check on #26). No issue owns the bump.
- **#277 and #278** — pull requests #297 and #299 are held for the operator; #318 waits on #297.
  **#282** waits on batch-fleet capacity.
- **#316** — the SDF functional-verification report names a producer-absolute path again; upstream
  regression of 2AMLogic/klayout-tools#5784.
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

1. Should the `klayout-tools` pin move past 0.10.0 now, and to which release? #26, #292 and #33 all wait
   on it and no issue owns the bump.
2. PRs #297 and #299 have been held `loom:operator` since 2026-11-21: merge, send back, or close? (#299
   also adds a proposed decision numbered 0004, which `main` has since used for the active-power
   proposal.)
3. Decisions 0002 and 0003 gate the failing estimate rows and the `osc_hd` readout change: what margin
   threshold is ratified, and which decision-0003 option is taken?
4. With #31 closed and row 2 tt, fs and row 3 `insufficient`, is `6.analog` accepted as `unmet` at T1, or
   is a further Monte Carlo spend intended? No open issue owns the row.
5. Should the native-deck DRC rework (566 `ct.4` / `li.5` violations) be filed as an issue now, or does
   it wait for the bank-sufficiency question, which may change the generator anyway?
