# sky130-process-monitor

An on-die process / voltage / temperature (PVT) monitor on
[SkyWater sky130](https://github.com/google/skywater-pdk), the 130 nm open
PDK — a bank of ring oscillators plus a subthreshold-biased sensing path,
read out by a digital counter — designed by AI agents driving
[klayout-tools](https://github.com/2AMLogic/klayout-tools), xschem + ngspice
on the analog side and cocotb + Icarus, Yosys and OpenROAD on the digital
side.

**Status: specification ratified; design, verification and layout under way.**
The repo holds oscillator and sensing-path schematics, readout RTL, layout,
ngspice and cocotb testbenches, and recorded results. Every recorded result is
*simulated*, labelled with its corner and testbench — nothing here is measured,
and nothing will be until silicon exists. T1 evidence sign-off is in progress
and not every T1 row is met; the per-row verdict of record is
[`manifests/sky130-process-monitor.signoff.json`](manifests/sky130-process-monitor.signoff.json),
re-checkable with the commands under [Reproduce](#reproduce).

**Built agent-native.** Every specification, decision record, testbench, and
line of documentation here is produced by AI agents working from a ratified
spec and an append-only evidence trail — not human-authored work that agents
merely assisted with. Verification is the product: every claim traces to a
recorded result under PVT corners. Where the agents hit friction with the
open-source tooling — most often
[klayout-tools](https://github.com/2AMLogic/klayout-tools) — that friction is
filed as a public issue against the tool itself, so the fix benefits everyone
using sky130, not just this repo.

## Why this block, on this PDK

A process monitor answers a question every other block on a die eventually
asks: *which corner did this die land in, and what are its supply and
temperature right now?* Ring oscillators whose frequency is dominated by
different device types (NMOS-limited, PMOS-limited, wire-limited, and a
leakage-starved subthreshold oscillator) each respond differently to
process, voltage and temperature; reading several of them against a
reference clock and solving for P, V and T is the classic approach.

To our knowledge, no open-source process-monitor block on an open PDK is
available with a committed, reproducible evidence chain from schematic to
layout. That gap is the reason to open this repo.

It is also a useful canary because it is **small but mixed-signal at the
seam**: the oscillators are drawn from standard cells and custom cells, the
counter and readout are synthesized, and the result is only meaningful if
the simulated frequency-versus-PVT surfaces are trustworthy — which puts the
open sky130 models, especially in subthreshold, directly under test.

## Scope

- **In scope**: the oscillator bank (standard-cell and custom-cell
  variants), the enable/select logic, a counter-based frequency readout
  against an external reference clock, and a documented calibration and
  solve procedure that turns counts into P, V and T estimates.
- **Not in scope**: an on-die reference clock, a full temperature sensor of
  the PTAT/bandgap kind, or an ADC. The readout assumes a reference clock is
  supplied from outside the block.
- **A different block from `sky130-temp-por`.** That sibling's temperature
  sensor is a PTAT/CTAT analog sensor paired with a POR. This repo's
  temperature estimate comes from oscillator frequencies. The two are not
  duplicates; the spec says so by name.

## Target specification (ratified by [decision 0001](spec/decisions/0001-ratify-target-spec.md), issue #2)

All rows are *targets*, not results: every figure is an unverified target
until the simulations named in [`spec/target-spec.md`](spec/target-spec.md)
have been run. That file is the source of truth; this table mirrors it.

| Parameter | Fallback | Target | Stretch |
|---|---|---|---|
| Oscillator bank | 3 oscillators (NMOS, PMOS, plain `hd` chain) | 5 oscillators (NMOS, PMOS, wire, subthreshold, plain `hd` chain) | add a second-library chain |
| Process discrimination | separate the slow and fast global corners | identify each of the five global corners (tt/ff/ss/sf/fs) at known V and T | estimate NMOS and PMOS skew as continuous values |
| Supply estimate (1.8 V core, 1.62–1.98 V) | ±50 mV | ±20 mV | ±10 mV |
| Temperature estimate (−40…125 °C, one-point calibration) | ±10 °C | ±5 °C | ±2 °C |
| Readout (reference clock is an input) | 24-bit counter, ref ±1000 ppm | 24-bit counter, 10 MHz ref ±100 ppm | — |
| Conversion time | < 10 ms | < 1 ms | < 100 µs |
| Active power | < 500 µW | < 100 µW | < 20 µW |
| Idle power | < 10 µW | < 1 µW | < 100 nW |
| Area | ≤ 0.05 mm² | ≤ 0.02 mm² | ≤ 0.01 mm² |
| Signoff | DRC + LVS clean | DRC + LVS clean, post-layout re-verified | — |

Maturity ladder: spec ratified → oscillator cells simulated across PVT →
readout RTL verified → calibration and solve procedure validated on
simulated data → layout DRC/LVS-clean → post-layout re-verification →
shuttle seat → measured silicon.

**Current position: through "readout RTL verified"; the solve-procedure rung is
attempted and failing.** Progress up the ladder is not strictly sequential, and
a rung is not cleared by the existence of files, so each rung carries its own
verdict — every one of them *simulated*:

- *spec ratified* — cleared ([decision 0001](spec/decisions/0001-ratify-target-spec.md)).
- *oscillator cells simulated across PVT* — cleared with a recorded gap: the
  5-oscillator × 45-cell grid ran on the batch fleet, and **7 of its 225 cells
  show no or too-short oscillation** (`sim/sensitivity/`).
- *readout RTL verified* — cleared: 9 of 9 cocotb tests pass on `rtl/readout/`,
  and 8 of those 9 also pass re-run against the routed netlist with
  back-annotated SDF, under the limits `verification/README.md` discloses.
- *calibration and solve procedure validated on simulated data* — **attempted
  and failing.** Spec rows 1, 3 and 4 and the row-2 five-corner target all grade
  FAIL; only the row-2 slow/fast *fallback* passes
  ([`sim/solve/records/2026-11-05-rows1-4.md`](sim/solve/records/2026-11-05-rows1-4.md)).
- *layout DRC/LVS-clean* — **partial.** Both streams are DRC-clean under the
  curated `sky130` deck, but the PDK-native deck reports 566 violations on the
  analog stream ([`drc/README.md`](drc/README.md)). LVS matches all five oscillator
  schematics and the routed readout, including its power connectivity. Both item-4 rows
  grade `met` ([`lvs/README.md`](lvs/README.md)).
- *post-layout re-verification* — **T1 item 7 met on both partitions; analog
  spec targets failing on extracted netlists.** The SDF re-run above covers
  `7.digital`. On the analog partition, `klt signoff` grades `7.analog` `met`
  ([`sim/pex/README.md`](sim/pex/README.md),
  [decision 0006](spec/decisions/0006-item7-cold-cells.md)): `osc_hd`, `osc_pmos`
  and the 2026-11-20 `osc_subth` re-run on the net-split-fixed extractor
  ([`sim/pex/records/2026-11-20-osc_subth-dev2493.pex.report.json`](sim/pex/records/2026-11-20-osc_subth-dev2493.pex.report.json);
  earlier 2026-11-11 `pfet_01v8` `model_mismatch` and split-`vh`
  2AMLogic/klayout-tools#5311 runs stay recorded as history in
  `sim/pex/README.md`) pass at the report level across all 45 corners, and
  decision 0006 pairs the 44 passing default-bench corners of
  `2026-11-10-osc_{nmos,wire}.pex.report.json` (whose schematic-leg
  `timestep_too_small` cold-cell errors remain unedited) with the two #102
  relaxed-solver cold-cell supplements
  (`2026-11-11-osc_{nmos,wire}-coldcell-relaxed.pex.report.json`) substituted in
  the manifest. That `met` verdict covers T1 item-7 evidence completeness only,
  not oscillator or solve performance: the four non-subthreshold rings slow once
  extracted (per-oscillator median −14 % to −24 % on the `klt pex` edge-count
  proxy; `osc_subth` median −42.4 %, with 5 cold `ss`/`sf` extracted cells below
  row 1's ≥ 9 rising edges), `osc_wire` extraction is not like-for-like against
  the item-1 netlist, and on measured extracted frequencies
  ([`sim/pex/records/2026-11-22-grade-extracted-frequencies.json`](sim/pex/records/2026-11-22-grade-extracted-frequencies.json))
  spec rows 1, 3 and 4 fail their target bounds (row 2 passes 9/9 and row 3
  passes its ±50 mV fallback; row 4 fails at 31.0 °C). The schematic-level
  oscillator frequencies above do not carry to the layout unchanged.
- *shuttle seat*, *measured silicon* — not reached. Nothing here is measured.

## Reproduce

Nothing here is measured, and nothing will be until silicon exists — but
simulated results *are* recorded, and they are reproducible.
`measurements/*.jsonl` holds 127 records, every one labelled `SIMULATED` with
its corner and testbench, and the batch-fleet reports behind the PVT surfaces
are committed under `sim/sensitivity/records/reports/` and `sim/solve/mc/`.
Each result class below names the cheapest command that reproduces its
committed record from a clean checkout. The standing rule for this table is
unchanged: a result class gets its command here in the same change that records
it, and the command is run — with its exit status and environment stated in
that change — before it is written down.

Recorded verdicts reproduce **as recorded, failures included**: the solve
procedure grades spec rows 1, 3 and 4 and the row-2 five-corner target FAIL,
and 7 of the 225 oscillator grid cells do not oscillate. Nothing in this
section quotes an estimate accuracy, because none has been established.

| Result class | Reproduce |
|---|---|
| Oscillator frequency-versus-PVT surfaces (`sim/sensitivity/`) | **command 1** — rebuilds the 225-cell frequency table from the committed grid reports. The PVT surface lives in `sim/sensitivity/`, *not* `sim/osc_bank/` |
| Single-corner oscillator bench (`sim/osc_bank/`) | **command 2** — re-simulates all five oscillators locally, at tt / 1.8 V / 27 °C only. Not a PVT surface, and its records say so |
| Sensitivity matrix and conditioning (`sim/sensitivity/`) | **command 3** — matrix, SVD, κ, rank and discrimination margin per (V,T) cell |
| Solve procedure on simulated data (`sim/solve/`) | **command 4** — grades spec rows 1–4; reproduces the recorded FAIL verdicts |
| Readout RTL verification (`verification/readout/`) | **command 5** — Verilator lint plus 9 cocotb tests on Icarus |
| Layout DRC / LVS (`drc/`, `lvs/`) | **command 6** — freshness-checks the two DRC and six cited LVS reports |
| T1 tier verdict of record | **command 7** |
| Post-layout re-verification, analog (`sim/pex/`) | **command 8** — re-grades the committed `klt pex` reports; reproduces the recorded extracted-side row-1 verdict and ratio-space layout shift |
| Characterization reports, both partitions (`characterization/`) | **command 9** — checks that every record path the two hand-assembled T1 item-8 reports cite still exists |

Commands 1, 3, 4, 8 and 9 need only `python3` (the scripts are standard-library
only); 2 needs `ngspice` and the pinned PDK; 5 needs Icarus, Verilator and a
`cocotb` virtualenv; 6 and 7 need `uv`. Tool pins are in
[`sim/toolchain.json`](sim/toolchain.json) and
[`sim/pdk.json`](sim/pdk.json); `sim/check_env.sh` reports what is missing.

**1 — oscillator frequency-versus-PVT surface.** Post-processing of the
committed fleet reports; writes the frequency table the next two commands read:

```console
python3 -I sim/sensitivity/analyze.py extract \
    sim/sensitivity/records/reports/grid_osc_{hd,nmos,pmos,wire,subth}.json.gz \
    -o /tmp/freq.json
```

This does **not** re-simulate the grid. Re-running the ngspice grid itself is a
225-unit batch-fleet submission,
`klt sim --batch-set sim/sensitivity/requests/grid_*.json` (see
[`sim/sensitivity/README.md`](sim/sensitivity/README.md) § Running) — named
here for completeness, not re-run.

**2 — single-corner oscillator bench.** One local `ngspice -b` per oscillator:

```console
sim/osc_bank/run.sh
```

Single corner by design (tt, 1.8 V, 27 °C), so it establishes **no** PVT
behaviour; each record it writes carries the note *"single-corner
start-up-skipped measurement; no PVT claim"*. Note that a successful run
**appends** five records to the tracked, append-only
`measurements/osc_bank_records.jsonl`; discard them (`git checkout --`) unless
you mean to record a new result.

**3 — sensitivity matrix and conditioning.** Needs `/tmp/freq.json` from
command 1:

```console
python3 -I sim/sensitivity/analyze.py extract-mc \
    sim/sensitivity/records/reports/mc_osc_{hd,nmos,pmos,wire,subth}.json.gz \
    -o /tmp/mc.json
python3 -I sim/sensitivity/analyze.py report /tmp/freq.json /tmp/mc.json
```

Reproduces the recorded matrices, singular values, κ and margin, and reports
the 7 missing cells by name. It forms an absolute matrix at 5 of the 9 (V,T)
cells — the four it cannot form are the ones with missing oscillators, never
interpolated. The `mc_osc_*` reports this command reads are mismatch Monte
Carlo at the nominal 1.80 V / 27 °C cell only, and command 4's `solve.py`
applies that pooled nominal σ to every cell. Off-nominal mismatch Monte Carlo
(1.62 V / 125 °C and 1.98 V / −40 °C) is recorded separately, under
`sim/sensitivity/records/reports/mc_offnom_*` and
`sim/sensitivity/records/2026-11-05-mc-offnom-partial.md` /
`2026-11-06-mc-offnominal-*.md`. All five oscillators have it at **both** of
those cells; what is **not** covered, per the latest of those records
([`2026-11-06-mc-offnominal-cold-margin.md`](sim/sensitivity/records/2026-11-06-mc-offnominal-cold-margin.md)
§4), is the other seven (V,T) cells, which have no off-nominal MC at all. Two
caveats carry on what *is* collected: the cold `osc_subth` ss and sf samples
are **truncated** (6 of 10 usable each — the slowest draws are exactly the ones
lost, so both σ are biased low), and `osc_wire` sf at 1.98 V / −40 °C has no
nominal grid cell, so no per-(V,T) margin is formed there.
`osc_subth`'s σ(ln f) is recorded as **unvalidated**; the margin it prints is a
discrimination statistic, not an accuracy.

**4 — solve procedure on simulated data.** Post-processing only — `solve.py`
re-simulates nothing:

```console
python3 -I sim/solve/solve.py grade /tmp/freq.json /tmp/mc.json --json /tmp/rows1-4.json
```

Reproduces [`sim/solve/records/2026-11-05-rows1-4.md`](sim/solve/records/2026-11-05-rows1-4.md):
row 1 FAIL (7 cells missing), row 2 five-corner **target** FAIL at 8 of 9 (V,T)
cells with the slow/fast **fallback** PASS at 9 of 9, row 3 FAIL (worst
p99 |ΔV| = 62 mV), row 4 FAIL (worst p99 |ΔT| = 19.0 °C). The grading
conventions are choices made in the script's docstring, not spec changes, and
the record lists the caveats behind each number. The printed verdicts and every
row 2/3/4 number reproduce on every CPython tried (3.10, 3.11, 3.12, 3.13), but
`/tmp/rows1-4.json` is byte-identical to the committed
[`sim/solve/records/2026-11-05-rows1-4.json`](sim/solve/records/2026-11-05-rows1-4.json)
only on **CPython >= 3.12**, which is this repo's declared floor and what CI
runs — on 3.10/3.11 two of the five `mc_pooled_sigma_lnf` values move by 1 ULP;
the measurement is in the dated interpreter note at the foot of
[`2026-11-05-rows1-4.md`](sim/solve/records/2026-11-05-rows1-4.md).

**5 — readout RTL verification.** `cocotb` is not part of the worker tool spec,
so install it in a worktree-local virtualenv rather than host-wide:

```console
python3 -m venv .venv && .venv/bin/pip install cocotb==2.1.0
PATH="$PWD/.venv/bin:$PATH" make -C verification/readout
```

Runs `check_env.sh`, `verilator --lint-only -Wall`, then the nine cocotb tests
of [`verification/readout/test_readout.py`](verification/readout/test_readout.py)
on Icarus. It does **not** re-run synthesis, place-and-route, or the
SDF-annotated post-layout re-verification; for that, and for the limits
disclosed on it, see [`verification/README.md`](verification/README.md).

**6 — layout DRC / LVS.** Freshness checks: each re-hashes its report's inputs
and reports `match` without re-running the engine.

```console
uvx --from "klayout-tools==0.9.1" klt drc layout/osc_bank.gds --deck sky130 \
    --top osc_bank --pdk sky130A --check drc/osc_bank.report.json
uvx --from "klayout-tools==0.9.1" klt drc layout/readout/out/readout.gds --deck sky130 \
    --top readout --pdk sky130A --check drc/readout.report.json
for c in osc_hd osc_nmos osc_pmos osc_wire.item1 osc_subth.item1 readout; do
    uvx --from "klayout-tools==0.10.9" --with "klayout==0.30.14" klt lvs --check "lvs/$c.report.json"
done
```

A freshness `match` confirms that the report's input hashes still match the files.
Add `--rerun` to execute either DRC check or to replay any of the five oscillator LVS
reports with the CI pins. The readout input hashes also match. Its full replay reports
`drifted` because the original run used an older klayout-tools build and KLayout
0.30.13. For the DRC verdicts, the PDK-native deck's 566 analog violations and the LVS
passive comparisons, see
[`drc/README.md`](drc/README.md) and [`lvs/README.md`](lvs/README.md).

**7 — tier verdict and repo-hygiene attestation** (needs only `uv`; the pin is
the one in [`manifests/README.md`](manifests/README.md)):

```console
uvx --from "klayout-tools==0.10.9" klt signoff \
    --manifest manifests/sky130-process-monitor.json \
    --tiers-doc manifests/design-evidence-tiers.md \
    --check manifests/sky130-process-monitor.signoff.json
uvx --from "klayout-tools==0.10.9" klt signoff --attest 10 \
    --inventory attest/item10.json --check evidence/item10.json
```

The first re-grades the block manifest and reports whether the committed
record still reproduces; the second re-runs the item-10 (repo hygiene)
attestation and diffs it against `evidence/item10.json`. The attestation's
`klt` check calls `klt` from `PATH`, so run the second from an environment
where `klt` 0.10.9 is installed (CI installs it with `pip`). CI runs both on
every push and pull request ([`signoff.yml`](.github/workflows/signoff.yml)).

**8 — post-layout re-verification, analog.** Post-processing of the committed
`klt pex` reports; re-runs no extraction and no simulation:

```console
python3 -I sim/pex/grade_pex.py /tmp/pexgrade.json \
    sim/pex/records/2026-11-10-osc_{hd,nmos,pmos,wire}.pex.report.json
```

Reproduces the edge-count grades and ratio shifts in the
[2026-11-11 grading record](sim/pex/records/2026-11-11-grade-extracted-values.json).
The current grader uses each request’s verified duration for frequency proxies.
All four oscillators pass the row-1 "oscillates" criterion on the extracted
side, and the row-2 ratio-space coordinate shifts by a median −7.8 %
(`osc_nmos`), −10.9 % (`osc_pmos`) and −1.6 % (`osc_wire`). `osc_subth` is
**not** in this 2026-11-11 record — its net-split-fixed 45-cell count run is
graded separately in
[`sim/pex/records/2026-11-20-grade-extracted-values-osc_subth-dev2493.json`](sim/pex/records/2026-11-20-grade-extracted-values-osc_subth-dev2493.json)
— and rows 2–4 are **not** re-graded by this count command (the measured-frequency
re-grade of rows 2–4 is `grade_pex.py freq` in
[`sim/pex/README.md`](sim/pex/README.md)). Re-running the extraction and the
45-cell grid themselves is a batch-fleet submission, named in
[`sim/pex/README.md`](sim/pex/README.md) § "Reproduce one oscillator" — named
there for completeness, not re-run here. `7.analog` grades `met` under
[decision 0006](spec/decisions/0006-item7-cold-cells.md) for item-7 evidence
coverage; the relaxed cold-cell solver settings, the `osc_wire` extraction
caveats (`09374950…` vs `76c8872a…`, and non-like-for-like wire modelling), and
the failing extracted performance rows are disclosed in both files.

**9 — characterization reports, both partitions.** The two T1 item-8 reports are
**hand-assembled** aggregations of the records above, so no command regenerates
them — item 8 is the one T1 item that names no `klt` verb, because no
aggregation command exists ([`manifests/design-evidence-tiers.md`](manifests/design-evidence-tiers.md)
item 8; upstream tracker klayout-tools#309). What *is* checked mechanically is
that every record path they cite still resolves:

```console
python3 -I characterization/test_citations.py
```

Standard-library `unittest`, no simulator and no PDK: it reads
[`characterization/analog.md`](characterization/analog.md) and
[`characterization/digital.md`](characterization/digital.md), extracts the
backtick-quoted repository paths, and fails if any does not exist — so a record
renamed or deleted elsewhere reds CI instead of leaving a dangling citation
behind a verdict. It also fails rather than passing vacuously if a report's
citations are all removed. `npm test` runs it as part of the chain. The reports'
own verdicts are the verdicts the cited records already carry; both envelopes
([`evidence/item8_analog.json`](evidence/item8_analog.json),
[`evidence/item8_digital.json`](evidence/item8_digital.json)) read `fail`, so
`8.analog` and `8.digital` grade `unmet` / `check_failed` in command 7's record.

## Tool flow

- **Analog / custom cells**: xschem + ngspice, sky130 corner models.
- **Digital readout**: cocotb + Icarus for verification, Yosys for
  synthesis, OpenROAD for place-and-route.
- **Layout, DRC, LVS**: klayout-tools (`klt`).

## Repo layout

```
spec/              ratified spec + decision records
design/            oscillator and sensing-path schematics (xschem)
rtl/               counter, select and readout sources
synth/             Yosys synthesis outputs for the readout (gate-level netlist)
sim/               testbenches + PVT corner results (ngspice)
verification/      cocotb testbenches for the readout
sta/               klt sta requests and static-timing reports for the readout
layout/            GDS + layout generators (klayout-tools driven)
drc/               klt drc reports for both partitions
lvs/               klt lvs reports + the reduced schematic references they match
erc/               klt erc supply-spec reports for the readout and the oscillator bank
attest/            klt signoff --attest inputs, one per T1 item
evidence/          per-item evidence records the sign-off cites
manifests/         block manifest + the per-row T1 tier verdict of record
measurements/      recorded results (simulated; silicon characterization after tape-out)
characterization/  hand-assembled T1 item-8 reports (simulated) + their citation check
```

## License

Apache License 2.0 — see [LICENSE](LICENSE).
