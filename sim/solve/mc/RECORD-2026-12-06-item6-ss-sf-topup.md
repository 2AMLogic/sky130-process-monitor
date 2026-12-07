# 2026-12-06 — T1 item 6: operator-funded row-2 ss / sf top-up to n >= 368; `klt yield` re-run (issue #31)

**SIMULATED. Schematic-level netlists (sky130A, ngspice-47 on the batch fleet), no layout or
parasitics, nothing measured.** Append-only: the five earlier records, the committed
`samples-*.json` / `yield-*.json` files and every committed report are not edited. No spec bound,
limit, target or grid is changed, and `solve.py` is as committed. Two post-processing changes are made
for this record and nothing else: `analyze.py extract-mc` additionally emits each draw's
`mismatch_seed` (a new key; its `samples` output is unchanged), and `yield_samples.py` gains an opt-in
`--pair-by-seed` that joins the named cells' draws on that seed, and labels `provenance.rng` with the
engine versions found in its input reports. With the option absent, every earlier samples file
reproduces byte-for-byte (`test_records_reproduce.py`). Every figure below is a simulated estimate at the stated
cell, testbenches `sim/sensitivity/osc/tb_osc_*.spice`; none is a measured result.

## Why this run

Operator ruling of 2026-12-06 on issue #31 (attended `/fleet:decide` round 20261206-r27, Q4 compute
spend): fund a small top-up now, row 2 `ss` / `sf` to n >= 368 only; `tt`, `fs` and row 3 are recorded
as insufficient with their shortfalls. 368 is the count `klt yield` asks for at yield 1.0 for the
requested +-0.01 half-width at the 0.99 target (`required_n_for_target`). The committed bank file had
208 valid paired draws at `ss` and 210 at `sf` (`yield-sized-bank.json`).

## What was run

- `python3 -I sim/solve/gen_binding_mc.py --topup` emits 40 requests into
  `sim/solve/mc/requests-topup/`: 5 oscillators x 2 cells (`ss`, `sf` at 1.98 V / 27 C) x 4 chunks of
  n = 50, `mismatch_scale=1` (`mc_mm_switch=1`), `seed_scope: point`. Fresh seed base 20261206, one
  seed per chunk (`20261206 + 1000 * chunk`: 20261206, 20262206, 20263206, 20264206), none of them
  used by the binding campaign (20261105) or the sized one (20261106 + 1000 * k, k < 4). Each request
  is the sized request of the same oscillator and cell under a fresh seed; same testbenches, windows
  and timeouts. The top-up covers all five oscillators because a trial of the bank needs every oscillator's
  reading of the same draw (the same `mismatch_seed`), so a top-up of one cell is a top-up of the
  whole bank there.
- The pool at each cell is the binding run's draws plus 4 x 50 sized plus 4 x 50 top-up: 30 + 200 + 200 =
  430 per oscillator, except `osc_subth` with 10 + 200 + 200 = 410 (20 fewer binding-run draws than
  each other oscillator). The binding run's draws are the only ones not common to the five oscillators,
  so 410 seeds are common to all five: 410 trials per cell before errored draws, 42 over the 368 asked
  for.
- Submitted with `klt sim --batch-set <40 requests> --max-in-flight 8 --wait-for-capacity 600
  --capacity-retries 3`, backend batch only; no local ngspice. Client klt 0.9.1 (the repo pin, via
  `uvx --from "klayout-tools==0.9.1"`), fleet runner klt 0.9.0 (`runner_compatibility: match`),
  ngspice-47 on the runner, runner PDK stamp `open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`
  (the fleet image's). Reports: `reports-topup/mc_topup_osc_<osc>_<cell>_c<k>.json.gz`, each the
  member `report.json` of the set, gzip level 9 with a zero mtime.

### Fleet result

39 of 40 chunks passed 50/50. One chunk, `osc_nmos` `ss` c3 (job `klt-sim-4b1bea62e3b1`), ended fleet
state `failed` / report `error` with **49 valid and 1 errored** draw (`ss/1.980V/27C/mc29`:
`timestep_too_small`, "Transient op failed, timestep too small"). It was not re-run and the draw is
not imputed: the same seed reproduces the same draw. 1999 of the 2000 top-up draws are valid.

| chunk | job | valid / errored | fleet state | instance s |
|---|---|---|---|---|
| `subth_sf_1.98V_27C_c0` | `klt-sim-cc7cdceca64b` | 50/0 | done | 127 |
| `subth_sf_1.98V_27C_c1` | `klt-sim-60d517e16087` | 50/0 | done | 161 |
| `subth_sf_1.98V_27C_c2` | `klt-sim-27132f4a642c` | 50/0 | done | 134 |
| `subth_sf_1.98V_27C_c3` | `klt-sim-286ba4eaf954` | 50/0 | done | 127 |
| `subth_ss_1.98V_27C_c0` | `klt-sim-fd97645b8c56` | 50/0 | done | 147 |
| `subth_ss_1.98V_27C_c1` | `klt-sim-e5156606a0de` | 50/0 | done | 143 |
| `subth_ss_1.98V_27C_c2` | `klt-sim-05665e573030` | 50/0 | done | 143 |
| `subth_ss_1.98V_27C_c3` | `klt-sim-1e6eab075130` | 50/0 | done | 144 |
| `hd_sf_1.98V_27C_c0` | `klt-sim-8be4e86d87ef` | 50/0 | done | 95 |
| `hd_sf_1.98V_27C_c1` | `klt-sim-801eadb1accc` | 50/0 | done | 109 |
| `hd_sf_1.98V_27C_c2` | `klt-sim-fe6bd91eea9b` | 50/0 | done | 91 |
| `hd_sf_1.98V_27C_c3` | `klt-sim-05b946188c6f` | 50/0 | done | 93 |
| `hd_ss_1.98V_27C_c0` | `klt-sim-5d85e837cfe7` | 50/0 | done | 99 |
| `hd_ss_1.98V_27C_c1` | `klt-sim-ac7cf21c917b` | 50/0 | done | 87 |
| `hd_ss_1.98V_27C_c2` | `klt-sim-e3ac406da5f8` | 50/0 | done | 95 |
| `hd_ss_1.98V_27C_c3` | `klt-sim-b77a59f3d805` | 50/0 | done | 90 |
| `pmos_sf_1.98V_27C_c0` | `klt-sim-18b9b94b6040` | 50/0 | done | 99 |
| `pmos_sf_1.98V_27C_c1` | `klt-sim-480b72edf64b` | 50/0 | done | 98 |
| `pmos_sf_1.98V_27C_c2` | `klt-sim-976000072036` | 50/0 | done | 100 |
| `pmos_sf_1.98V_27C_c3` | `klt-sim-115defba9605` | 50/0 | done | 130 |
| `pmos_ss_1.98V_27C_c0` | `klt-sim-96dd5b3a7929` | 50/0 | done | 95 |
| `pmos_ss_1.98V_27C_c1` | `klt-sim-e81f81eb8041` | 50/0 | done | 105 |
| `pmos_ss_1.98V_27C_c2` | `klt-sim-48d51c9d92a2` | 50/0 | done | 100 |
| `pmos_ss_1.98V_27C_c3` | `klt-sim-f7bf28ceb1d3` | 50/0 | done | 97 |
| `nmos_sf_1.98V_27C_c0` | `klt-sim-04670c3ce846` | 50/0 | done | 98 |
| `nmos_sf_1.98V_27C_c1` | `klt-sim-feb4f9a6027f` | 50/0 | done | 95 |
| `nmos_sf_1.98V_27C_c2` | `klt-sim-32aecd480777` | 50/0 | done | 103 |
| `nmos_sf_1.98V_27C_c3` | `klt-sim-b78167652465` | 50/0 | done | 97 |
| `nmos_ss_1.98V_27C_c0` | `klt-sim-42f2134e3630` | 50/0 | done | 102 |
| `nmos_ss_1.98V_27C_c1` | `klt-sim-19135656053a` | 50/0 | done | 629 |
| `nmos_ss_1.98V_27C_c2` | `klt-sim-161db17dceef` | 50/0 | done | 98 |
| `nmos_ss_1.98V_27C_c3` | `klt-sim-4b1bea62e3b1` | 49/1 | failed | 96 |
| `wire_sf_1.98V_27C_c0` | `klt-sim-434ef0c33074` | 50/0 | done | 106 |
| `wire_sf_1.98V_27C_c1` | `klt-sim-ac8607f64c01` | 50/0 | done | 95 |
| `wire_sf_1.98V_27C_c2` | `klt-sim-1728ac1939d9` | 50/0 | done | 100 |
| `wire_sf_1.98V_27C_c3` | `klt-sim-45b023064331` | 50/0 | done | 95 |
| `wire_ss_1.98V_27C_c0` | `klt-sim-e6ce79d6a509` | 50/0 | done | 92 |
| `wire_ss_1.98V_27C_c1` | `klt-sim-e9f3ade542ac` | 50/0 | done | 92 |
| `wire_ss_1.98V_27C_c2` | `klt-sim-5f603a14a55b` | 50/0 | done | 94 |
| `wire_ss_1.98V_27C_c3` | `klt-sim-1852a04a0748` | 50/0 | done | 96 |

40 jobs, 4797 s of instance time in total (29 on c7i.4xlarge, 11 on m7i.4xlarge).

### A first submission was refused and ran nothing

Before the run above the same 40 requests were submitted once with the host client
(`klt 0.10.1.dev698+g98f7b7999690`). The fleet runner is klt 0.9.0 and its gate compares major.minor,
so every launched job exited 87 (`batch_runner_version_mismatch`) in 5-26 s without running `klt
sim`: 24 jobs were launched before the client was stopped (18 collected, each `failed` with no unit
simulated; 6 abandoned in flight), and 16 were never submitted. The 24 job ids are
`klt-sim-105c74e29235`, `klt-sim-97934892e2d8`, `klt-sim-dac26e48a431`, `klt-sim-d4de9d66d59a`,
`klt-sim-5bdb4ff5479c`, `klt-sim-cd716c9b78b8`, `klt-sim-2e2863d6a792`, `klt-sim-c36a89b73894`,
`klt-sim-44563fd76f8b`, `klt-sim-ab657e27fad6`, `klt-sim-3bcde39c17e0`, `klt-sim-4a941e88890f`,
`klt-sim-e923294ba4b0`, `klt-sim-ceb0aa883aeb`, `klt-sim-7aa1eed4338c`, `klt-sim-447e5046d135`,
`klt-sim-f2555dddabd6`, `klt-sim-843119689de7`, `klt-sim-f375fff6ca56`, `klt-sim-3cee2f745745`,
`klt-sim-6b91a75eb38d`, `klt-sim-3ff6bd5371ab`, `klt-sim-776e7946da14`, `klt-sim-cc12aaba4f74`.
No draw exists from that attempt and none is counted here. Reported as a recurrence on
2AMLogic/klayout-tools#9114 (the `--batch-set` path is not covered by the stop added in #9123).

## Pooled counts at the two cells (1.98 V / 27 C)

The top-up pools with the binding and sized draws in that order, and the five oscillators are joined
per draw on the report's `monte_carlo.mismatch_seed` (`yield_samples.py --pair-by-seed`), not by pooled
position: the binding run gave `osc_subth` 10 draws and each other oscillator 30, so from the first
pooled draw on, position does not identify one draw across oscillators.

| cell | osc_hd | osc_nmos | osc_pmos | osc_subth | osc_wire | joined trials | valid | errored |
|---|---|---|---|---|---|---|---|---|
| `ss` | 430 / 430 | 430 / 427 | 430 / 430 | 410 / 410 | 430 / 429 | 410 | **406** | 4 |
| `sf` | 430 / 430 | 430 / 430 | 430 / 430 | 410 / 410 | 430 / 430 | 410 | **410** | 0 |

(draws / valid per oscillator, before the join.) A trial is a seed present in all five oscillators' lists
at the cell: 410, the whole of `osc_subth`'s list. The 20 other draws of each of the four other
oscillators (binding-run seeds `osc_subth` never ran) belong to no trial and are not used as readings.
A trial is null when any of its five draws errored, and the null is not imputed. At `ss` the four null
trials are, by trial index in the joined order (binding, sized, top-up), 7 (`osc_nmos`, binding run),
166 (`osc_wire`, sized c3), 196 (`osc_nmos`, sized c3) and 389 (`osc_nmos`, top-up c3, the draw
above); `sf` has none. Each trial uses one mismatch seed in all five oscillators
(`test_records_reproduce.py` asserts it for every trial of both funded cells).

**Which draws set the weights.** The per-oscillator weights are computed by `yield_samples.draws` from
`analyze.mc_sigmas`, i.e. from every valid draw of that oscillator at the cell in the input, not only
the joined trials: 430 (410 `osc_subth`) draws per oscillator minus errors, so the 20 unjoined draws
of the four other oscillators contribute to the weights and to nothing else. The weights, and with them
every margin, therefore depend on those inputs; they are the same whether or not the join is applied.

## Result (`yield-sized-bank-topup-2026-12-06.json`, status = fail)

`klt yield` 0.9.1 with `klt_yield_native` built from tag v0.9.1 into the worktree-local `.venv-yield`;
95 % Clopper-Pearson intervals; reading-noise seed 20261105.

| Measurement | Cell | n | Empirical yield [95 % CI] | required n | Verdict |
|---|---|---|---|---|---|
| 2 margin, true tt | 1.98 V / 27 C | 210 | 0.057 [0.030, 0.098] | 2070 | insufficient |
| 2 margin, true ff | 1.98 V / 27 C | 210 | 0.000 [0.000, 0.017] | 183 | sufficient |
| 2 margin, true ss | 1.98 V / 27 C | 406 (4 errored) | 1.000 [0.991, 1.000] | 183; 368 for the target half-width | **sufficient** |
| 2 margin, true sf | 1.98 V / 27 C | 410 | 1.000 [0.991, 1.000] | 183; 368 for the target half-width | **sufficient** |
| 2 margin, true fs | 1.98 V / 27 C | 210 | 0.181 [0.131, 0.240] | 5694 | insufficient |
| 3 dV +-20 mV | tt 1.62 V / -40 C | 30 | 0.200 [0.077, 0.386] | 6147 | insufficient |
| 4 dT +-5 C | ff 1.62 V / 27 C | 210 | 0.000 [0.000, 0.017] | 183 | sufficient |

Both funded cells reach n >= 368 and the tool now returns `sufficient` for them. Only the two funded
arms moved: the tt, ff, fs, row-3 and row-4 arms, nominal and control, are those of
`samples-sized-bank-2026-11-23.json`, unchanged (`test_records_reproduce.py` asserts it). The tt, ff
and fs arms and rows 3 and 4 still fail the ratified limits, so no spec-row verdict changes: row 2
still fails its five-corner target, rows 3 and 4 fail theirs. The 1.000 at ss and sf is the
correct-classification yield of those two true corners at this cell, now on an adequate sample; it is
not a pass of spec row 2. The `osc_subth` sigma (ln f) = 0.27 remains **UNVALIDATED** and dominates
every solve it enters, these two cells included.

## Negative control (`yield-sized-bank-topup-negctl-hd0.3-2026-12-06.json`)

`yield_samples.py --defect 0.3 --defect-osc osc_hd`: +0.3 on ln f of `osc_hd`, injected in software on
the same draws, seed 20261105 (not a second simulation). `klt yield` reports:

| Measurement | n | nominal yield | control yield | Control verdict |
|---|---|---|---|---|
| 2 margin, true tt | 210 | 0.057 | 0.000 | detected |
| 2 margin, true ff | 210 | 0.000 | 1.000 | not_detected (a gross shift lands on the ff centroid) |
| 2 margin, true ss | 406 | 1.000 | 0.000 | **detected** |
| 2 margin, true sf | 410 | 1.000 | 0.000 | **detected** |
| 2 margin, true fs | 210 | 0.181 | 0.000 | detected |
| 3 dV | 30 | 0.200 | 0.000 | not_detected |
| 4 dT | 210 | 0.000 | 0.000 | not_detected (already at yield 0) |

The control registers on both funded cells (1.0 to 0.0) and is visible in the committed report with
its seed and N. `klt yield` warns that at least one control did not show the expected degradation;
reported as is.

## Shortfall (stated, not imputed; no further draws under the ruling)

| Cell | valid draws | required | short by |
|---|---:|---:|---:|
| Row 2 `tt` | 210 | 2,070 | 1,860 |
| Row 2 `fs` | 210 | 5,694 | 5,484 |
| Row 3 | 30 | 6,147 | 6,117 |

No draws were queued for these three: the ruling funds `ss` / `sf` only. Sigma is not pooled across
cells.

## Caveats carried with these numbers

- **Two simulator versions in one pooled cell.** The binding and sized draws ran on ngspice-46 (138
  reports), the top-up draws on ngspice-47 (all 40 top-up reports; the fleet image moved). Of the 410
  trials at each cell, 210 (trial indices 0-209: 10 binding + 200 sized) are ngspice-46 in all five
  oscillators and 200 (210-409) are ngspice-47 in all five; no trial mixes versions. The 20 unjoined
  draws of four oscillators are ngspice-46 and enter only the weights. `provenance.rng` in the two new
  samples files is taken from the input reports' `environment.engine_version` and reads "ngspice-46
  and ngspice-47"; the earlier files keep their historical 46-only label, which is correct for their
  inputs. A version-to-version shift in mean frequency was not measured and is not corrected for.
- **Fleet PDK stamp versus the repo pin; the executed model bytes are unverified.** The fleet runner
  stamps `open_pdks f6eeac7d...` (`environment.remote.worker_environment.pdk`); the repo pins
  `c6d73a35...`. The `sky130.lib.spice` sha256 in the reports (`17c208a699228f5a...`) is a
  **client-side** hash: all 40 reports have `environment.models_lib_sha256_scope = "client"`,
  `remote.worker_environment.pdk.models_staged = false` and `remote.runner_model_inputs = null`. It
  identifies the deck the client resolved (the same file hash as in the host's `f6eeac7d` install and
  in a `c6d73a35` install; the model files it includes were not compared), not bytes the worker
  executed. No worker-side model hash exists in these reports, so the model bytes the fleet executed
  are **unverified**; the runner's PDK stamp is the only worker-side identification and is recorded
  here separately.
- The `osc_hd` step artefact (20 ps tran step) is carried, not fixed here.
- The committed `yield-*.json` reports before this one name their `samples` input by a host-absolute
  path; this record's two name it by a repo-relative path, the path as passed to `klt yield` from the
  repository root.

## Signoff

`6.analog` cites `yield-sized-bank-topup-2026-12-06.json` (manifest hash updated for the seed-joined
report). **Pending, not done in this revision:** the item-9 analog envelope (`evidence/item9_analog.json`)
and the signoff record (`manifests/sky130-process-monitor.signoff.json`) still describe the earlier
revision of this PR. This revision edits `sim/sensitivity/analyze.py`, `sim/solve/yield_samples.py` and
two test modules, all item-9 inventoried, and `attest/regen-item9.sh analog` could not run where the
revision was made: the pinned PDK (open_pdks `c6d73a35...`) is not published in the ciel release
manifest and is not installed there. The envelope is not regenerated against a different PDK; it, then
the record, are to be regenerated with the pinned klt on a host that has the pinned PDK.

## Reproduce (pinned input sets, no globs)

The exact literal lists are `sim/solve/test_records_reproduce.py`'s `GRID_8`, `MCNOM_6`, `MCBIND_18`,
`MCSIZED_ALL_120` and `MCTOPUP_40`, which this record incorporates by reference; that test regenerates
both samples files from them and compares byte-for-byte on every `npm test` run. The brace forms below
expand to exactly those paths in the same order (the top-up form was compared path-for-path with
`MCTOPUP_40`). Run from the repository root.

```
R=sim/sensitivity/records/reports
B=sim/solve/mc/reports
Z=sim/solve/mc/reports-sized
U=sim/solve/mc/reports-topup

python3 -I sim/sensitivity/analyze.py extract \
  $R/grid_osc_hd.json.gz $R/grid_osc_hd_5p.json.gz $R/grid_osc_nmos.json.gz \
  $R/grid_osc_pmos.json.gz $R/grid_osc_subth.json.gz $R/grid_osc_subth_sf_cold.json.gz \
  $R/grid_osc_wire.json.gz $R/grid_osc_wire_sf_cold.json.gz -o freq_8.json
python3 -I sim/sensitivity/analyze.py extract-mc \
  $R/mc_osc_hd.json.gz $R/mc_osc_hd_5p.json.gz $R/mc_osc_nmos.json.gz \
  $R/mc_osc_pmos.json.gz $R/mc_osc_subth.json.gz $R/mc_osc_wire.json.gz -o mcnom_6.json
python3 -I sim/sensitivity/analyze.py extract-mc \
  $B/mc_bind_osc_hd.json.gz \
  $B/mc_bind_osc_nmos_{ff_1.62V_27C,ff_1.98V_27C,fs_1.98V_27C,sf_1.98V_27C,ss_1.98V_27C,tt_1.62V_-40C,tt_1.98V_27C}.json.gz \
  $B/mc_bind_osc_pmos.json.gz \
  $B/mc_bind_osc_subth_-40C.json.gz $B/mc_bind_osc_subth_27C.json.gz \
  $B/mc_bind_osc_wire_{ff_1.62V_27C,ff_1.98V_27C,fs_1.98V_27C,sf_1.98V_27C,ss_1.98V_27C,tt_1.62V_-40C,tt_1.98V_27C}.json.gz \
  $Z/mc_sized_osc_{hd,nmos,pmos,subth,wire}_{ff_1.62V_27C,ff_1.98V_27C,fs_1.98V_27C,sf_1.98V_27C,ss_1.98V_27C,tt_1.98V_27C}_c{0,1,2,3}.json.gz \
  $U/mc_topup_osc_{hd,nmos,pmos,subth,wire}_{sf,ss}_1.98V_27C_c{0,1,2,3}.json.gz \
  -o mcbind.json                                                           # 18 + 120 + 40 reports
python3 -I sim/solve/yield_samples.py build freq_8.json mcnom_6.json mcbind.json \
  --pair-by-seed sf:1.98:27,ss:1.98:27 -o samples.json
cmp samples.json sim/solve/mc/samples-sized-bank-topup-2026-12-06.json      # identical
python3 -I sim/solve/yield_samples.py build freq_8.json mcnom_6.json mcbind.json \
  --defect 0.3 --defect-osc osc_hd --pair-by-seed sf:1.98:27,ss:1.98:27 -o negctl.json
cmp negctl.json sim/solve/mc/samples-sized-bank-topup-negctl-hd0.3-2026-12-06.json   # identical

# klt yield <each samples file> --format json   # exit 3 = fail; needs klt_yield_native
#   (2AMLogic/klayout-tools#5018; built from tag v0.9.1 into a worktree-local .venv-yield)
```

Checked 2026-12-07 on CPython 3.12.3: the block was run as written and both `cmp` steps exit 0; both
`klt yield` reports were re-run from the repository root with klayout-tools 0.9.1 and
`klt_yield_native` built from tag v0.9.1 (`maturin develop --release`, a scratch venv outside the
repository), and are byte-identical to the committed files. The same toolchain also reproduced the
earlier (positional-pairing) report byte-for-byte before it was replaced. The `klt yield` steps are not
covered by `test_records_reproduce.py`, which pins the samples files only.

The fleet invocation itself (not re-run by anything here):

```
klt sim --batch-set sim/solve/mc/requests-topup/*.json --max-in-flight 8 \
    --wait-for-capacity 600 --capacity-retries 3 -o <outdir>
```

with `klt` being `klayout-tools==0.9.1` (major.minor of the fleet runner); a 0.10 client is refused.
