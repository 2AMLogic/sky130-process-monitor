# 2026-12-07 (sized full bank) — T1 item 6: `klt yield` re-recorded under the 0.10.0 pin with a repository-relative `samples` reference (issue #416)

**SIMULATED. Post-processing only: the pinned `klt yield` 0.10.0 re-reads the committed
`samples-sized-bank.json` (schematic-level mismatch Monte Carlo, sky130A open_pdks, ngspice-46 on the
batch fleet, testbenches `sim/sensitivity/osc/`); no simulator, no PDK, no new draws, nothing
measured.** Append-only: the 2026-11-06 report `yield-sized-bank.json`, its record
`RECORD-2026-11-06-item6-sized-bank.md`, every `samples-*.json` and every other committed report are
not edited. No spec bound, limit, target or seed is changed. The osc_subth sigma remains UNVALIDATED
(#8).

## Why this record exists

`6.analog` cited `yield-sized-bank.json`, whose `samples` field named the samples document by the
producing worktree's absolute path
(`/home/ubuntu/GitHub/sky130-process-monitor/.loom/worktrees/issue-31/sim/solve/mc/samples-sized-bank.json`).
Under klayout-tools 0.10.0 (the pin since #415) a `klt signoff` render hashes that document to fill the
citation's `content_hash`, and drops a candidate that a `.git` ancestor's index does not track. For an
absolute path outside the graded checkout that answer depends on the host: a fresh checkout (CI) has
no such ancestor and echoed the path under `content_hash_unresolved.searched`; a fleet worker, whose
main checkout is that path's ancestor, rendered `"searched": []`. The committed tier record therefore
rendered differently per host (#416), and `attest/item10.json`'s record audit drifted with it.

The fix is in the evidence, not in the grader: this record re-runs `klt yield` on the unchanged
samples document from the repository root, so the report names it repository-relatively, the grader
resolves it inside the graded checkout on every host, and the citation's pin becomes verifiable.

## What was run

From the repository root, on a fleet worker, with the pinned tool (`klt 0.10.0`, build
`9152898a2cde84ba0ec2d95b1053ba3274053108`, tag v0.10.0; statistics in `klt_yield_native` 0.1.0 from the
`klayout-tools[yield]` extra):

```
uvx --from 'klayout-tools[yield]==0.10.0' klt yield sim/solve/mc/samples-sized-bank.json --format json > sim/solve/mc/yield-sized-bank-2026-12-07.json   # exit 3 = fail
```

- Input: `sim/solve/mc/samples-sized-bank.json`, SHA-256
  `e31f98e7478b159026cf56444fdf2e20c832f516bd2c57d7a69a3649b0d74ce6` — the unchanged committed document
  that `sim/solve/test_records_reproduce.py` rebuilds byte-identically from the pinned 152 reports
  (`RECORD-2026-11-06-item6-sized-bank.md`, "Inputs pinned 2026-11-13").
- Output: `sim/solve/mc/yield-sized-bank-2026-12-07.json`, SHA-256
  `744cf81562bbc8d38c87b8c430cb22545d1b367db17b2f7e74dbd045971aeb1f`, `status = fail`, exit 3. The
  report contains no absolute path.

## Comparison with the 2026-11-06 report (checked as data, 2026-12-07)

Both JSON files loaded and walked key by key, and diffed as pretty-printed text: exactly two leaves
differ.

| JSON pointer | 2026-11-06 report | this report |
|---|---|---|
| `/samples` | `/home/ubuntu/GitHub/sky130-process-monitor/.loom/worktrees/issue-31/sim/solve/mc/samples-sized-bank.json` | `sim/solve/mc/samples-sized-bank.json` |
| `/source/native` | absent | `{"module": "klt_yield_native", "version": "0.1.0"}` |

Every other leaf is identical, number text included: for all 7 measurements the `n`, `errored`,
distribution, empirical and normal yield estimates, confidence intervals, capability, sample-size
verdicts, negative controls, per-measurement `status` and `warnings`, and the run-level `status`,
`confidence`, `target_ci_halfwidth`, `min_samples` and `warnings`. The figures below are therefore the
2026-11-06 figures and every yield verdict is unchanged. The earlier report graded with 0.9.1
semantics, this one with 0.10.0, and the two agree on this input.

## Result (`yield-sized-bank-2026-12-07.json`, status = fail)

| Row | Cell | n | Empirical yield, 95 % CP CI | Verdict (required n) |
|---|---|---|---|---|
| 2 true tt | 1.98 V / 27 C | 210 | 0.057 [0.030, 0.098] | insufficient (2070) |
| 2 true ff | same | 210 | 0.0 [0.0, 0.017] | sufficient (183) |
| 2 true ss | same | 208 (2 errored) | 1.0 [0.982, 1.0] | insufficient (183; 368 for the target half-width) |
| 2 true sf | same | 210 | 1.0 [0.983, 1.0] | insufficient (183; 368 for target) |
| 2 true fs | same | 210 | 0.181 [0.131, 0.240] | insufficient (5694) |
| 3 dV +-20 mV | tt 1.62 V / -40 C | 30 | 0.20 [0.077, 0.386] | insufficient (6147) |
| 4 dT +-5 C | ff 1.62 V / 27 C | 210 | 0.0 [0.0, 0.017] | sufficient (183) |

Pooled estimates above are simulated at the stated corner, testbenches `sim/sensitivity/osc/`. Rows 2
(tt, ff, fs), 3 and 4 fail the ratified limits; none is a pass. Every negative control grades
`not_detected`, as in the 2026-11-06 report: the weak +0.05 control does not register, and the
registering 0.3 control stays in the uncited, unchanged `yield-sized-bank-negctl-hd0.3.json`.

## Signoff citation and tier record

- `manifests/sky130-process-monitor.json`: `6.analog` now cites
  `sim/solve/mc/yield-sized-bank-2026-12-07.json` with
  `content_hash = sha256:e31f98e7…74ce6`, the **samples document's** hash. A yield report carries no
  `provenance.input.content_hash`; the grader hashes the `samples` document the report names, so that
  is the pin it can verify. Pinning the report file's own hash instead grades the pin `stale` (tried
  2026-12-07 on the worker; the row's `status` / `reason` did not move either way).
- `manifests/sky130-process-monitor.signoff.json`, regenerated with the workflow's command from the
  repository root. Against the record it replaces, every difference is inside the `6.analog` row's
  `detail`: the citation `file`; `content_hash` (`null` -> the samples hash); `input_verified`
  (`null` -> `true`); `content_hash_pin` (`unverifiable` -> `verified`); and both
  `content_hash_unresolved` blocks plus the pin note are gone. All 25 rows keep their `status` and
  `reason` (15 of 22 T1 rows `met`; `6.analog` stays `unmet` / `check_failed` — nothing is relaxed).
  The record no longer contains any host path.
- Item 9 and item 10 envelopes are not regenerated: no file in `attest/item9_*.json` or
  `attest/item10.json` is touched by this change, and `klt signoff --attest 10 --check
  evidence/item10.json` reports `match` on the worker once the record is committed as rendered here.

## Host independence (the acceptance check of #416)

The same commit, rendered from its repository root with the workflow pin
(`uvx --from "klayout-tools==0.10.0" klt signoff --manifest … --tiers-doc … --format json`, exit 3):

| where | pre-fix (`39eed67`) | with this record |
|---|---|---|
| fleet worker (`.git` ancestor of the old absolute path present) | differs from the committed record by the two `searched` hunks | byte-identical to the committed record |
| clean container (`ubuntu:24.04`, git 2.43.0, Python 3.12.3, `pip install klayout-tools==0.10.0`, self-contained clone mounted read-only) | byte-identical to the committed record | byte-identical to the committed record |

The pre-fix column is the control that makes the container a stand-in for CI: at `39eed67` it
reproduced the committed record of that commit (SHA-256 `b97fb3e6…250e5`) byte for byte while the
worker render differed, and the same two `searched` hunks reproduce on the worker at `04ca48f`, the
`origin/main` this was merged over. With this record both renders equal the committed record: SHA-256
`9380dea3493b8000e035c51a71a8fe2c15e517d9717291189e12444b51c7973a` at this record's own commit, and
`0c6c31b6a127c4b43cc0c8f625e02712cfaeb368574febe0b80c3e3a5b1806bc` once #417's item-2/3 rows are
merged in. Both were checked again on both hosts after that merge: against #417's record the `6.analog`
`detail` is the only difference, and no row's `status` or `reason` moves.

## Reproduce

```
# the samples document (unchanged): RECORD-2026-11-06-item6-sized-bank.md, "Inputs pinned 2026-11-13"
uvx --from 'klayout-tools[yield]==0.10.0' klt yield sim/solve/mc/samples-sized-bank.json --format json > yield.json   # exit 3 = fail, run from the repository root
cmp yield.json sim/solve/mc/yield-sized-bank-2026-12-07.json                                                         # identical
uvx --from 'klayout-tools==0.10.0' klt signoff \
    --manifest manifests/sky130-process-monitor.json \
    --tiers-doc manifests/design-evidence-tiers.md \
    --format json > signoff.json                                                                                      # exit 3 = some item unmet
cmp signoff.json manifests/sky130-process-monitor.signoff.json                                                        # identical, on any host
uvx --from 'klayout-tools==0.10.0' klt signoff --attest 10 --inventory attest/item10.json --check evidence/item10.json   # status: match
```

`klt yield` records the `samples` path exactly as invoked, so it is invoked with the repository-relative
path from the repository root, never with an absolute one; `klt signoff` resolves that value against the
current directory, like the relative `--manifest` path in the same command, and the manifest pins
the samples document's hash, not the report's.
