# Block manifest and tier-verdict record

The machine-readable statement of this block's gap to the klayout-tools T1
checklist: the `klt signoff` input and its committed output.

## Files

- **`sky130-process-monitor.json`** — the block manifest. `kind` is
  `mixed-signal`; `partition_boundary` states the intended analog/digital
  split as the top-level README describes it today (the grader reports it and
  does not grade it; the target spec is ratified — decision 0001, 2026-10-17 —
  and the split mirrors that README). Its `evidence` block has 21 keys covering all
  22 T1 rows. The bare key `"10"` covers both partitions.

  | keys | evidence directory | form |
  |------|--------------------|------|
  | `1.analog`, `1.digital`, `2.analog`, `2.digital`, `5.analog`, `9.analog`, `9.digital`, `10` | `evidence/` | one `klt signoff --attest` envelope each |
  | `3.analog`, `3.digital` | `drc/` | DRC report each |
  | `4.analog` | `lvs/` | Five reports against the item-1 schematics. Each citation pins the extracted netlist hash and grades `met`. CI re-extracts each netlist from the bank GDS. |
  | `4.digital` | `lvs/` | LVS report |
  | `5.digital` | `sta/`, `verification/readout/` | **list** — STA report plus pre-layout functional report |
  | `6.analog` | `sim/solve/mc/` | Monte-Carlo yield report — `yield-sized-bank-topup-2026-12-06.json`, graded with `klt yield` 0.9.1 from the seed-paired row-2 ss/sf top-up (#31) |
  | `6.digital` | `spec/`, `verification/readout/` | **`not_applicable` block** — a spec citation plus a statement, not a pass |
  | `7.analog` | `sim/pex/records/` | **list** — five `klt pex` reports: `2026-11-10-osc_{hd,pmos}.pex.report.json`, `2026-11-11-osc_{nmos,wire}-coldcell-relaxed.pex.report.json` (substituted per [decision 0006](../spec/decisions/0006-item7-cold-cells.md), which pairs each with the 44 passing cells of its 2026-11-10 report) and `2026-11-20-osc_subth-dev2493.pex.report.json` |
  | `7.digital` | `verification/readout/` | SDF-annotated functional report |
  | `8.analog`, `8.digital` | `evidence/` | one hand-assembled `generic` envelope each (no klt aggregation verb, klayout-tools#309), grading `check_failed` today |
  | `11.analog` | `erc/`, `lvs/` | Five groups, each pairing a per-oscillator ERC report (pinned bank GDS) with its LVS citation from `4.analog` |
  | `11.digital` | `erc/`, `lvs/`, `layout/readout/` | **list** — ERC, LVS and layout reports |

  The signoff command below grades `11.analog` as `met` with five of five groups
  verified against the drawn layout and extracted netlists. The `osc_hd` substrate
  assertion is derived from the bank stream. Restoring the cell-local complement
  makes its group fail. See the [ERC commands and negative control](../erc/README.md).
  The per-item sections below (`## Item 10 attestation`, `## Item 1 attestations`,
  `## Item 2 attestations`, `## Item 3 (DRC)`, `## Item 5 (digital)`,
  `## Item 9 (testbenches shipped)`) carry the per-key envelopes, checks and
  regeneration recipes.
- **`design-evidence-tiers.md`** — the checklist the grader parses. Vendored
  **byte-identical** from
  [`2AMLogic/klayout-tools@31a3e3c`](https://github.com/2AMLogic/klayout-tools/blob/31a3e3c41c08bbd58719e0b99a3b6d19beb9be63/docs/design-evidence-tiers.md)
  `docs/design-evidence-tiers.md` (the commit the sibling `sky130-opamp` vendors). Upstream is MIT-licensed; this
  repo's `LICENSE` does not relicense the vendored copy. When upstream moves,
  re-vendor and regenerate the record in the same PR.
- **`sky130-process-monitor.signoff.json`** — the **verdict of record**,
  graded with `klayout-tools==0.10.9`. Today 17 of the 22 T1 rows read `met`
  (items 1, 2, 3, 4, 7, 9, 10 and 11 on both partitions, plus 5.digital).
  `7.analog` closes on the five `klt pex` citations under
  [decision 0006](../spec/decisions/0006-item7-cold-cells.md), establishing post-layout
  re-simulation coverage across the 45-cell box while the oscillator and solve
  performance failures remain recorded under `5.analog` and `8.analog`. `6.digital`
  reads `not_applicable`. `5.analog`, `6.analog` and item 8 on both partitions read
  `unmet` / `check_failed`.
  The T2-T4 tier rows read `unmet` / `tier_not_supported` (the grader does
  not grade those tiers). Never hand-edit it.
  **`7.analog`'s five citations all read `input_verified: false`** since issue #26
  replaced the oscillator-bank stream: the grader compares each PEX report's
  `provenance.input.content_hash` — the layout it was extracted from — with the
  committed `layout/osc_bank.gds`, and none of the five was extracted from it. Four
  already described earlier streams; the fifth (`2026-11-20-osc_subth-dev2493`) was
  bound to the stream #26 replaced. The row stays `met` on the reports' own recorded
  status, which the grader does not tie to the current layout. The #282 `klt pex` re-run
  measured `838d0a8c…`, the stream before issue #502 redrew the `osc_subth` divider implant.

## Regenerate

```console
uvx --from "klayout-tools==0.10.9" klt signoff \
    --manifest manifests/sky130-process-monitor.json \
    --tiers-doc manifests/design-evidence-tiers.md \
    --format json > manifests/sky130-process-monitor.signoff.json
```

Exit `3` (some item `unmet`) and `0` (all met) are both valid runs. Any change
that affects the verdict — new evidence, a manifest edit, a vendored-doc bump,
a version-pin bump — regenerates and commits the record in the same PR.

**Run it from the repository root, on any host (#416).** Every path in the
command is relative — the manifest, the tier doc, and the `samples` document that
`6.analog`'s yield report names — so it is run from the repository root, of a
worktree or a fresh clone alike, and since #416 both give the same bytes. Before
that the cited report named its `samples` document by the producing worktree's
absolute path, and the grader drops a candidate that a `.git` ancestor's index
does not track: a fresh checkout — CI — echoed that path under
`detail.content_hash_unresolved.searched`, while a fleet worker, whose main
checkout is that path's ancestor, rendered `"searched": []`. The record was
host-dependent, `attest/item10.json`'s record audit drifted with it, and it had
to be rendered in a throwaway container. #416 documented the portable-path
fix in `sim/solve/mc/RECORD-2026-12-07-item6-sized-bank-portable-samples.md`.
The current `6.analog` citation, `yield-sized-bank-topup-2026-12-06.json`,
likewise names its samples by a repository-relative path. The grader resolves
and hashes that document inside the graded checkout
(`content_hash_pin: verified`). With the portable path, `attest/regen-item10.sh` and
`klt signoff --attest 10 --check` agree with CI on a worker too. Never patch the
record by hand.

When a yield report is re-recorded, run `klt yield` from the repository root with
the repository-relative path to the samples document, so the report never names
an absolute path, and pin the **samples document's** hash in the manifest: a
yield report carries no `provenance.input.content_hash`, so the grader hashes
the `samples` document the report names, and a pin on the report file's own bytes
grades `stale`.

## Item 10 attestation

`attest/item10.json` lists the hygiene files (README, LICENSE, spec, CI
workflow) and one check: that the committed record above still reproduces.
**The hygiene files' bytes are hashed into the envelope**, so a
documentation-only edit to any of them turns the item stale and reds CI until
the envelope is regenerated in the same commit (issue #172). `CLAUDE.md`
carries that obligation; the one-line way to meet it is:

```console
attest/regen-item10.sh
```

It reads the pinned `klayout-tools` version out of
`.github/workflows/signoff.yml` (the version CI byte-compares against — an
unpinned `klt` writes a different `provenance.klt_version` and a
non-reproducing envelope), regenerates only `evidence/item10.json`, then
re-runs both checks CI asserts and prints their verdicts. It exits `3`,
without writing a verdict change, in the rarer case that the signoff record
has to move too. The raw command it wraps is:

```console
uvx --from "klayout-tools==0.10.9" klt signoff --attest 10 \
    --inventory attest/item10.json -o evidence/item10.json
```

**Why it is not a single command.** The check is circular by construction: the
record cites the envelope, and the envelope's one check re-renders the record.
While the envelope is stale that check fails, and `klt` writes no output file
for a failing attestation — so one pass cannot refresh it. Bootstrap or repair
it by regenerating the record against the stale envelope, re-attesting against
that, then re-rendering the record, and confirming both `--check` commands
report `match`. `attest/regen-item10.sh` does exactly that and restores the
record to its committed bytes afterwards, which for a content-only edit is
where it started. If a hygiene file is genuinely **missing**, no envelope can
be produced at all: restore the file, or change what item 10 attests through a
`spec/` decision record — never by narrowing the inventory to quiet the gate.

## CI

`.github/workflows/signoff.yml` re-runs this on every push and PR with the
same pinned version and byte-compares against the committed record.
It also runs `klt signoff --attest 10 --check evidence/item10.json`.

## Item 1 attestations

`attest/item1_digital.json` (readout RTL, synthesis request, `synth/readout/readout.gl.v`, freshness via
`klt synthesize --check`) and `attest/item1_analog.json` (the five `design/osc_bank/osc_*.sch` and their
`klt netlist --check` netlists) produce `evidence/item1_{digital,analog}.json` with
`klt signoff --attest 1 --inventory <inv> -o <envelope>`, run with `PDK=sky130A` and `PDK_ROOT` set to the pinned
PDK and `klayout-tools==0.10.9` on `PATH`. The manifest cites them as `1.digital` / `1.analog` (hash = the
envelope's `provenance.input.content_hash`). Their freshness commands are `local_only` (need the PDK, xschem,
Yosys), so CI re-checks the input hashes and carries the committed outcome; regenerate the signoff record after
any change.

## Item 2 attestations

- `2.analog`: follow the two-pass recipe in [layout/README.md](../layout/README.md) to read
  the new digest from a temporary envelope, then write `evidence/item2_analog.json` with
  that digest as `--regenerated-hash`. The inventory's two declared checks —
  `regenerate-byte-identical` (re-run the generator into a
  scratch dir and `cmp` against the committed stream) and `connectivity-sanity`
  (`layout/gen/check_connectivity.py`) — are both `local_only` (they need `klayout==0.30.10` of
  `layout/gen/requirements.txt` and, for the regeneration, the sky130A PDK); CI re-hashes the
  stream and the inventory, re-hashes every `inputs` member, re-runs klt's own three stream
  checks, re-compares the recorded regeneration claim and carries the committed outcome of the
  commands. `inputs` (issue #362, needs `klayout-tools>=0.10.0`) pins both entrypoints and their
  repository dependencies, including the MiM sizing module and model, so a generator-only edit reports `drifted` (exit 3) instead of passing
  green. The envelope binds an input *set*, so the manifest's `2.analog` `content_hash` is the
  envelope's `provenance.input.content_hash` (the set digest over the stream and the inventoried
  inputs, printed by the attestation as its `manifest entry`) — not the bare stream hash, which
  grades `unmet` / `stale_artifact`. Re-pin it after every item-2 re-attest, not only after a new
  stream; it is the one place to copy the digest to. `--generator` / `--regenerated-hash` are
  echoed, never run, and `provenance.regeneration` is part of what `--check` compares, so CI's
  step passes both flags explicitly: `--generator` verbatim, and `--regenerated-hash` read from the
  manifest's `2.analog` `content_hash` rather than restated as a literal in the workflow. The
  expected claim therefore stays anchored outside the envelope being checked, and an item-2
  re-attest does not touch the item-10 inventoried `.github/workflows/signoff.yml`.
- `2.digital`: `evidence/item2_digital.json`, `klt signoff --attest 2 --input layout/readout/out/readout.gds
  --inventory attest/item2_digital.json -o evidence/item2_digital.json`. The inventory's one declared check,
  `klt place-and-route layout/readout/request.json --check layout/readout/report.json`, is `local_only`
  (needs OpenROAD and the pinned PDK); CI re-hashes the routed GDS and carries the committed outcome. The
  manifest pins the GDS's hash; re-running P&R without re-attesting turns the row stale.

## Item 3 (DRC)

- `3.analog`: `drc/osc_bank.report.json`; `3.digital`: `drc/readout.report.json` (hash = the report's `provenance.input.content_hash`,
  i.e. the GDS). Re-run `klt drc` (commands in `drc/README.md`) after any GDS change, then re-attest item 2 and regenerate the signoff record.
  The coverage disclosure and the native-deck disagreement on the analog stream are in `drc/README.md`.

## Item 9 (testbenches shipped)

Two inventories, one per partition (item 9 is graded per partition):

- `attest/item9_analog.json` -> `evidence/item9_analog.json`, cited as `9.analog`. It pins every
  committed analog SPICE deck, every committed `klt sim` request that drives one, the solve
  procedure's own Python bench under `sim/solve/`, the PEX grader behind the item-8 derived grade,
  the shared sibling-module loader those benches import at run time, and the owner data files
  those benches load
  (497 files in total, including 110 SPICE decks and testbench bodies, 361 requests (198 under
  `sim/solve/mc/`), 19 Python modules, four shell scripts and three owner data files).
  The 34 files under `sim/subthreshold/variants/` for issue #278 include five variant decks,
  five testbench bodies, the header probe deck, 21 requests, the generator and the comparison script.
  The 23 files under `sim/subthreshold/mismatch/` for issue #460 are the single-device mismatch deck,
  the flat oscillator body, 18 requests, the generator, the analysis and its unit tests.
  The 15 `sim/sensitivity/requests/offgrid_{tt,ss,ff}_osc_*.json` of issue #462 are inventoried with a
  `--dry-run` cold start each; the off-grid comparison itself is the post-processor
  `sim/solve/offgrid.py` (pinned by hash; its hermetic suite `sim/solve/test_offgrid.py` runs for real).
- `attest/item9_digital.json` -> `evidence/item9_digital.json`, cited as `9.digital`. It pins the
  readout cocotb bench, its two `klt functional-verification` requests, and the 3 environment
  files the bench's cold start reads through `sim/check_env.sh` (`sim/check_env.sh` itself, plus
  `sim/pdk.json` and `sim/toolchain.json`).

Regenerate either with `attest/regen-item9.sh <partition>` (`analog`, `digital`, or `both`; issue
#190): it reads the `klayout-tools` pin from `.github/workflows/signoff.yml`, pre-flights the
partition's toolchain (naming what is missing, and for `digital` the venv recipe below), runs the declared cold
starts for real, re-runs the gate's own checks, and reports whether the committed signoff record
still reproduces -- writing neither the record nor anything else. An ordinary source edit moves only
content hashes inside the envelope (the manifest cites the inventory's sha256, not the envelope's
bytes), so the record usually reproduces unchanged; only an inventory edit moves it, and the script
then exits 3 with the record-regeneration command. By hand, the same regeneration is
`klt signoff --attest 9 --inventory attest/item9_<p>.json -o evidence/item9_<p>.json`. The manifest
pins each envelope by its `provenance.input.content_hash` (the inventory's own sha256), so an
inventory edit without a re-attest turns the row stale.

**The analog partition needs no venv.** Its inventory-level cold start is `sim/check_env.sh analog` (the PDK
revision and files, the ngspice floor and the xschem pin) and its benches run ngspice and `klt sim --dry-run` only,
so on a worker with the pinned PDK, ngspice and xschem, `attest/regen-item9.sh analog` runs as it stands and asks
for no cocotb (issue #412).

**For the digital partition, run the producer from a different environment than the benches.** `klt signoff
--attest` strips its own venv's `bin` from every declared command's `PATH` (so a bare `python3` resolves to the
repo's interpreter). If `klt` and the pinned `cocotb` share one venv, the cold starts lose that venv. Install the
toolchain pins in a worktree venv, put its `bin` on `PATH`, and invoke the producer through a throwaway
environment. With that `PATH` prefix, `attest/regen-item9.sh digital` runs too: its preflight asks for cocotb on
`PATH`, and its producer is the uvx `klt`, not the venv's.

```console
python3 -m venv .venv && .venv/bin/pip install cocotb==2.1.0 klayout-tools==0.10.9
PATH="$PWD/.venv/bin:$PATH" uvx --from "klayout-tools==0.10.9" klt signoff --attest 9 \
    --inventory attest/item9_digital.json -o evidence/item9_digital.json
```

### What the cold starts do and do not cover (disclosure)

`klt signoff --attest 9` only records that each declared cold start exited `0`; it cannot check that
the command reproduces the measurement it is attached to (the tier doc says so for items 1, 2, 9 and
10 — "Citing them honestly is the claimant's responsibility"). Stated plainly, then:

| Bench family | Declared cold start | Does it reproduce the claimed numbers? |
|---|---|---|
| `sim/smoke/`, `sim/osc_bank/` | `run.sh --no-record [osc]` — the real single-corner `ngspice -b` | **Yes**, in full: these benches are single-unit and local by design. `--no-record` exists so repeating the cold start does not grow the append-only `measurements/*.jsonl`. |
| `sim/sensitivity/`, `sim/power/`, `sim/pex/`, `sim/subthreshold/` | `klt sim <request> --dry-run` | **No.** The dry run validates the committed request and deck against the pinned PDK — deck staging, model resolution, corner / Monte-Carlo expansion and seeds — without simulating. Those grids ran on the batch fleet over hours; re-running them is not an attestation-time operation. Each bench's README gives the full fleet invocation (`klt sim --batch-set …`, `klt pex … --submit-only` / `--attach`), and the committed `records/` carry the results. |
| `sim/subthreshold/variants/gen_variants.py`, `compare.py` | `python3 -I sim/subthreshold/variants/gen_variants.py --check` and `python3 -I sim/subthreshold/variants/compare.py --selftest` | The generator checks all 32 decks, bodies and requests against the committed files. The comparison self-test exercises the math on synthetic data. Run `compare.py` without arguments to reproduce the tables from the committed reports. |
| `sim/subthreshold/mismatch/` (issue #460) | `klt sim <request> --dry-run` on each of the 18 requests; `python3 -I sim/subthreshold/mismatch/gen_mismatch.py --check`, `analyze_mismatch.py --selftest`, `test_mismatch.py` | **No** for the requests: the dry run validates deck staging, model resolution and the Monte Carlo expansion, including the `monte_carlo.instances` gate, without simulating; the device and oscillator Monte Carlo ran on the batch fleet (reports committed under `mismatch/runs/`). The generator check proves the committed decks and requests are what it emits and that the flat body is the committed design netlist; the self-test and the unit tests exercise the chi-square intervals, the ring statistics, the model-bin rule and the quoted spreads of the two earlier benches. Run `analyze_mismatch.py` without arguments to reproduce the tables of `sim/subthreshold/records/2026-12-26-mismatch-model-check.md` from the committed reports. On a dispatch worker that exports `KLT_SIM_BACKEND=batch`, unset it for the attestation: the dry-runs resolve on the local backend as in CI, where the CI pin accepts `monte_carlo.instances`; on batch it refuses them. |
| `sim/solve/mc/requests/` (18), `sim/solve/mc/requests-sized/` (140), `sim/solve/mc/requests-topup/` (40) | `klt sim <request> --dry-run` | **No**, same as the row above — and for 20 of the 140 sized requests there is nothing to reproduce: the `tt`/1.62 V/−40 °C chunks (5 oscillators × 4 chunks) are committed and drift-checked but **were never run**, so no report backs them (`RECORD-2026-11-06-item6-sized-partial.md`). The 18 binding-cell requests, the other 120 sized ones and the 40 top-up ones (the operator-funded row-2 ss/sf top-up of 2026-12-06, `RECORD-2026-12-06-item6-ss-sf-topup.md`) have committed reports under `mc/reports/`, `mc/reports-sized/` and `mc/reports-topup/`, submitted with `klt sim --batch-set` only (fleet job ids in each report's `environment.remote`); no local ngspice grid was ever run. The generator is `sim/solve/gen_binding_mc.py`, and `test_gen_binding_mc.py` is the committed drift check (issue #71) that the committed request bytes still equal what it emits. |
| `sim/solve/` drivers — `solve.py`, `gen_binding_mc.py`, `yield_samples.py`, `make_envelope.py` | none of their own (pinned by hash; exercised by the two suites below) | **Partly, and unevenly.** These are the testbench behind the rows 1–4 estimate (`5.analog`) and the item-6 yield figures (`6.analog`): pure post-processing on the committed `mc/samples-*.json` inputs, no simulation. `solve.py` and `yield_samples.py` are exercised by `test_solve.py` on synthetic fixtures with negative controls, and `gen_binding_mc.py`'s `--sized`, `--topup` and binding paths by `test_gen_binding_mc.py`; **`make_envelope.py` is covered by no suite** (it builds `evidence/item5_analog.json`, and only its output is pinned, by the `5.analog` citation). In every case regrading the *recorded* rows is the explicit `python3 -I sim/solve/solve.py grade …` / `yield_samples.py build …` command in each `RECORD-*.md`, which the attestation does not run. |
| `sim/solve/test_solve.py`, `sim/solve/test_gen_binding_mc.py` | `python3 -I sim/solve/<test>.py` | **Yes**, in full: both are stdlib `unittest` suites that run for real at attestation time, including `test_solve.py`'s synthetic negative controls and `test_gen_binding_mc.py`'s request-drift check against the committed `requests-sized/`, `requests-topup/` and `mc/requests/` bytes (issue #183). |
| `sim/sensitivity/analyze.py`, `gen_requests.py` | none of their own (pinned by hash; `analyze.py` is exercised by the suite below) | **No simulation.** `analyze.py` turns the committed fleet reports into the frequency and Monte-Carlo tables that `sim/solve/solve.py` grades, and `solve.py` imports it at run time; `gen_binding_mc.py` imports `gen_requests.py`. `analyze.py extract` / `extract-mc` is the **first step** of the reproduce chain in `sim/solve/records/2026-11-05-rows1-4.md` and `sim/solve/mc/RECORD-2026-11-06-item6-sized-bank.md`, neither of which the attestation runs. Inventoried because they are on the `5.analog` / `6.analog` measurement path. |
| `sim/sensitivity/test_analyze.py` | `python3 -I sim/sensitivity/test_analyze.py` | **Yes**, in full: a stdlib `unittest` suite that runs for real at attestation time. It covers `analyze.py`; `gen_requests.py` is pinned by hash only — its request bytes are drift-checked by the uninventoried `sim/sensitivity/test_gen_requests.py` (issue #183), which carries no declared cold start. |
| `sim/pex/grade_pex.py` | none of its own (pinned by hash only) | **No simulation, and no value comparison.** `grade_pex.py` post-processes the committed `klt pex` reports into the derived grade `sim/pex/records/*grade-extracted-values*.json`: `characterization/analog.md` cites it for the row-1 and row-2 post-layout statements, and `evidence/item8_analog.json`'s method names it for the item-8 spec-row-9 analog share — so it sits on the item-8 measurement path and is inventoried like the `sim/sensitivity/` post-processors rather than left an unpinned helper (issue #267: a grader edit could otherwise silently stop reproducing that record, item 9 staying green). No `7.analog` citation names the grade record — the manifest cites the `klt pex` reports — so the item-7 verdict does not depend on it. The reproduce entry point is the documented four-report `python3 -I sim/pex/grade_pex.py` invocation (README §8, `sim/pex/README.md`), which the attestation does not run; the hash pin is what flags a grader edit, and re-grading the committed reports against the historical record is a separate, revision-specific check (the #265 window change moves the `f_proxy` values while preserving the edge grades). Its regression suite is the uninventoried `sim/pex/test_grade_pex.py`, which carries no declared cold start. |
| `sim/pex/probe/osc_subth_vbp_probe.cir` | none (pinned by hash only) | **No.** One `ngspice -b`, but minutes on the extracted `osc_subth` netlist; it is a vh-split diagnosis probe (#117), not a spec-row measurement. |
| `verification/readout/` | `make -C verification/readout` | **Yes** for the pre-layout run cited as `5.digital`: check-env, Verilator lint `-Wall`, then the full cocotb suite on Icarus (11/11). |
| `verification/readout/request-sdf.json` | none (pinned by hash only) | **No.** The separate SDF-annotated run cited as `7.digital` uses the routed netlist, SDF and pinned PDK models (`verification/README.md`). |
| `attest/item9_analog.json` top-level | `sim/check_env.sh analog` | **Not a reproduction.** The partition's own precondition: the PDK revision and files, the ngspice floor and the xschem pin, and no digital pin. The analog cold starts run no Icarus, Yosys, Verilator or cocotb, so the no-partition call (what this was until issue #412) refused an analog re-attestation on a worker without cocotb, for tools none of these benches runs. Those four pins stay asserted for the partition that does run them: `verification/readout/`'s `check-env` target calls `sim/check_env.sh` with no argument. |

Rows the spec names that no committed bench covers, so no inventory lists one: **counter power**
(spec §7's "one oscillator running plus counter" — the counter has no SPICE-level netlist, stated
with every verdict in `sim/power/analyze_power.py`) and **spec §8 area**, whose testbench is the
layout/P&R report, not a bench (`layout/README.md`).

**Inventory scope: decks, requests and the solve bench — not every file a bench reads.** Four
classes of committed input are deliberately *not* pinned here, so that "inventoried" keeps one
meaning (a testbench or the request that drives one):

- `sim/pex/extracted/*.spice` — the parasitic-extracted netlists that the `7.analog` decks' single
  `.include` is re-pointed to. They are `klt pex` **output**, not hand-written benches: each
  `sim/pex/records/*.pex.report.json` names one by path and pins, in its
  `provenance.input.content_hash`, the **layout** it was extracted from — so the GDS side is
  hash-pinned and the extraction is regenerable, but the extracted netlist's own bytes are pinned
  by nothing. Stated here rather than left to inference.
- The per-bench helper scripts that back no cited row — `sim/power/analyze_power.py`,
  `sim/power/gen_requests.py`, `sim/subthreshold/analyze.py` and
  `sim/subthreshold/gen_probe.py`, `sim/pex/diag/vh_split.py`, `sim/sensitivity/probe_skew.sh`
  (which generates its deck inline and backs the sf/fs mapping in
  `sim/sensitivity/records/2026-11-05-grid-sensitivity-partial.md`, a record no manifest row cites),
  and `sim/pex/gen_requests.py` — the deterministic generator that derives the `sim/pex/osc/*.spice`
  testbenches and the `sim/pex/requests/<osc>.json` requests from the committed `sim/sensitivity/`
  benches and grid requests. Its **outputs** are what the inventory pins (all 8 committed files
  under `sim/pex/osc/` and all 7 under `sim/pex/requests/` are inventoried above), and `7.analog`
  cites the `klt pex` reports rather than this script, so the generator itself backs no cited row.
  **`sim/sensitivity/analyze.py` and `sim/sensitivity/gen_requests.py` (a different file from the
  pex generator just named) are deliberately *not* in this class and *are* inventoried** —
  `sim/solve/solve.py` imports `analyze` at run time (taking `OSCS`,
  `BASELINE`, `PROCESS`, `VDD`, `TEMP` and the `sigma_quant` quantization term from it) and
  `sim/solve/gen_binding_mc.py` imports `gen_requests`, and `analyze.py extract` / `extract-mc` is
  the first step of the reproduce chain in `sim/solve/records/2026-11-05-rows1-4.md` and
  `sim/solve/mc/RECORD-2026-11-06-item6-sized-bank.md`. They are on the measurement path for
  `5.analog` / `6.analog`, not convenience wrappers, so they are pinned with the rest of that path.
  **`sim/pex/grade_pex.py` was moved out of this class into the inventory (issue #267)** — it backs
  no `7.analog` citation (the manifest cites the `klt pex` reports, not the derived grade), but it
  is on the measurement path for `8.analog`: `evidence/item8_analog.json`'s method names the grade
  record it produces and `characterization/analog.md` cites it for the row-1 and row-2 post-layout
  statements, and a grader edit could otherwise silently stop reproducing that record with item 9
  green. See its table row above.
- `sim/*/negative_controls.sh`, the top-level `sim/negative_controls.sh` (which that glob does
  not match) and `sim/neg_control_common.sh` (the pass rule and `check_env.sh` baseline all three
  source) — control runs that assert a bench fails when it should; they back no recorded
  measurement row.
- The `unittest` suites added after this inventory was attested — `sim/pex/test_gen_requests.py`
  (`4556cec`), `sim/solve/test_records_reproduce.py` (`d157a7f`),
  `sim/power/test_analyze_power.py` (`81c12d8`, found unnamed by the issue #183 invariant
  spot-check — the row was missed when that suite landed),
  `sim/power/test_gen_requests.py` (issue #504),
  `sim/sensitivity/test_gen_requests.py` (issue #183) and `sim/test_check_env.py` (issue #412:
  `sim/check_env.sh`'s partition contract, on stub tools and a skeleton PDK). All are plain stdlib
  `unittest` files over committed inputs (no simulator, no PDK) run by `npm test` in `package.json`,
  and so by `.github/workflows/tests.yml`. They are **not** inventoried and `klt signoff --attest 9`
  does not run them: the three suites that *are* inventoried — `sim/sensitivity/test_analyze.py`,
  `sim/solve/test_solve.py` and `sim/solve/test_gen_binding_mc.py` — each carry a declared cold
  start in `attest/item9_analog.json`, and these six carry none. Whether they belong with those
  three is a separate question this list does not settle; it only states the omission.

Of the four classes, only the extracted netlists are an input to a cited row (`7.analog`); the
helper scripts, negative controls and test suites named above back no cited row at all. This list
exists so each omission is stated rather than inferred from the inventory, since
`klt signoff --attest 9` cannot check completeness. Every `.py` and `.sh` file committed under
`sim/` is therefore either a pinned `path` in `attest/item9_analog.json` or named here; a script
added under `sim/` later belongs in one or the other.

### CI

`.github/workflows/signoff.yml` runs `klt signoff --attest 9 --check evidence/item9_<p>.json` for
both partitions. Every declared cold start is `local_only` (the analog ones need the pinned PDK, ngspice and xschem;
the digital one needs the pinned PDK and every tool pin, Icarus, Verilator and cocotb included, because its
`check-env` target calls `sim/check_env.sh` with no partition -- none of which the runner has), so `--check`
re-hashes the inventoried files and carries the committed outcome of the commands, exactly as it does for items 1
and 2.

## Item 5 (digital)

`5.digital` cites two envelopes (list form): `sta/readout.sta.report.json` (`klt sta`, three liberty corners,
reference clock only) and `verification/readout/functional-verification.report.json` (`klt
functional-verification`, 11/11). Read `sta/README.md` for what the `constrained` verdict does not cover
(oscillator-clocked counter untimed; 125 C / 1.62 V / 1.98 V not in the liberty set). Regenerate both with
`uvx --from "klayout-tools==0.10.9" [--with cocotb==2.1.0] klt ...`, then the record.

## Item 8 (characterization report)

`8.analog` and `8.digital` each cite a **bare generic evidence envelope** —
`evidence/item8_analog.json` and `evidence/item8_digital.json` — over the
hand-assembled reports `characterization/analog.md` and
`characterization/digital.md`. Item 8 is the only T1 item `"kind": "generic"`
may satisfy (`design-evidence-tiers.md` item 8: it names no `klt` verb, because
no aggregation command exists; upstream tracker klayout-tools#309), and it is
graded **per partition**.

The envelopes are deliberately **bare**: `file` only in the manifest, with no
`content_hash` pin, and no `coverage` block. Item 8 is not one of the items
requiring an *anchored* generic envelope (items 1, 2, 9 and 10 are), so it needs
neither a `provenance.input.path` nor a manifest-pinned hash — and pinning a
Markdown report's own hash would turn every wording fix into a stale row and
force a record regeneration. A `coverage` block is omitted on purpose: on a
generic envelope it is a graded claim, not free disclosure (a block declaring
skipped work downgrades a `pass` to `pass_partial`, and a malformed one renders
`malformed`), so the reports disclose their gaps in prose and in the envelope
`summary` instead.

**Both envelopes read `"status": "fail"`, so both rows grade `unmet` /
`check_failed`** — off `no_evidence`, and not `met`. `"pass"` is the only
passing token for this kind, and a `fail` is the honest outcome: the analog
report aggregates recorded failures of spec rows 1-4 and 7, and the digital
report carries a recorded corner-matched STA failure (the counter does not cover
`osc_hd` in any liberty corner) plus the spec row 6 conversion-time misses. Per `CLAUDE.md` a recorded verdict is not relaxed to make a result pass, so
these do not become `pass` by dropping a row.

Regenerate nothing to refresh these: the envelopes are hand-written records, not
tool output. Editing either report means updating its envelope `summary` by hand
in the same change, and `characterization/test_citations.py` (run from
`npm test`) checks that every record path the two reports cite still exists.
