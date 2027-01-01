# drc — T1 item 3 (issue #25)

The curated sky130 deck for the oscillator bank is from klayout-tools 0.9.1,
`sha256:029ef177c1f4e872c13cc81093f94a02a9bbfe1f51939a88194a83532d60bf7c`.
The readout uses the CI pin, 0.10.9, with deck
`sha256:293a797ec83ffe99843aefb706a2af006bb4a99ebb918687cc7f4ada0c7fa257`.
The readout uses the repository's open_pdks pin (`c6d73a35…`). Its report flags a
compatibility mismatch with the curated deck's package pin (`f6eeac7d…`). The
PDK-native cross-check below uses the repository pin as well. **All results are
simulated-flow outputs on drawn geometry.** Reports are the `--format json -o` output of:

```console
klt drc layout/osc_bank.gds --deck sky130 --top osc_bank --pdk sky130A --format json -o drc/osc_bank.report.json
klt drc layout/readout/out/readout.gds --deck sky130 --top readout --pdk sky130A --format json -o drc/readout.report.json
klt drc layout/osc_bank.gds --deck sky130 --top osc_bank --pdk sky130A --check drc/osc_bank.report.json   # freshness
```

| Cited as | Report | Input (committed GDS) | status | Input hash |
|---|---|---|---|---|
| `3.analog` | `drc/osc_bank.report.json` | `layout/osc_bank.gds` | **clean** (0 violations) | `sha256:638ca3820e393d6bd66f62286b0c405f5caecf3f36a3b4a0d8f740df154f65b3` |
| `3.digital` | `drc/readout.report.json` | `layout/readout/out/readout.gds` | **clean** (0 violations) | `sha256:4397c78f9a15fd9b39e0d2cd09f7b71943744f88c6717f6c75e8bdc6a3a279a5` |

## Coverage fields, quoted verbatim from each report's `coverage` block

A `clean` status does **not** mean these are checked. `klt signoff` grades on `status` alone.

### 3.analog

- `coverage.layers_in_stream_without_rules`: `["64/5", "64/16", "64/59", "66/13", "67/5", "67/16", "68/5", "68/13", "68/16", "81/4", "83/44", "94/44", "122/16", "236/0"]`
- `coverage.rules_skipped`: `["areaid_re.ongrid.1", "capm2.enclosing.via4.1", "capm2.separation.via4.1", "capm2.space.1", "capm2.width.1", "dnwell.angle.1", "dnwell.ongrid.1", "hvi.angle.1", "hvi.ongrid.1", "hvntm.angle.1", "hvntm.ongrid.1", "hvtr.angle.1", "hvtr.ongrid.1", "met4.enclosing.capm2.1", "met4.enclosing.via4.1", "met5.angle.1", "met5.area.1", "met5.enclosing.via4.1", "met5.holes_area.1", "met5.ongrid.1", "met5.space.1", "met5.width.1", "mf.angle.1", "mf.ongrid.1", "ncm.angle.1", "ncm.ongrid.1", "nsm.angle.1", "nsm.ongrid.1", "nwell.enclosed.hvi.1", "pad.angle.1", "pad.ongrid.1", "pwbm.angle.1", "pwbm.ongrid.1", "pwde.angle.1", "pwde.ongrid.1", "pwell_rs.angle.1", "pwell_rs.ongrid.1", "tunm.angle.1", "tunm.ongrid.1", "uhvi.angle.1", "uhvi.ongrid.1", "urpm.width.1", "vhvi.angle.1", "vhvi.ongrid.1", "via4.angle.1", "via4.ongrid.1", "via4.space.1", "via4.width.1", "vpp.angle.1", "vpp.ongrid.1"]`
- `coverage.deck_scope`: `["cap2m", "capm", "ct", "difftap", "li", "licon", "m1", "m2", "m3", "m4", "m5", "npc", "nsdm", "nwell", "poly", "psdm", "rpm", "urpm", "via", "via2", "via3", "via4", "x"]`

### 3.digital

- `coverage.layers_in_stream_without_rules`: `["64/5", "64/16", "64/59", "67/5", "67/16", "68/5", "68/16", "70/5", "70/16", "72/5", "72/16", "81/4", "81/23", "83/44", "122/16", "235/4", "236/0"]`
- `coverage.rules_skipped`: `["areaid_re.ongrid.1", "capm.enclosing.via3.1", "capm.separation.via3.1", "capm.space.1", "capm.width.1", "capm2.enclosing.via4.1", "capm2.separation.via4.1", "capm2.space.1", "capm2.width.1", "dnwell.angle.1", "dnwell.ongrid.1", "hvi.angle.1", "hvi.ongrid.1", "hvntm.angle.1", "hvntm.ongrid.1", "hvtr.angle.1", "hvtr.ongrid.1", "lvtn.angle.1", "lvtn.ongrid.1", "met3.enclosing.capm.1", "met4.enclosing.capm2.1", "mf.angle.1", "mf.ongrid.1", "ncm.angle.1", "ncm.ongrid.1", "nsm.angle.1", "nsm.ongrid.1", "nwell.enclosed.hvi.1", "pad.angle.1", "pad.ongrid.1", "pwbm.angle.1", "pwbm.ongrid.1", "pwde.angle.1", "pwde.ongrid.1", "pwell_rs.angle.1", "pwell_rs.ongrid.1", "rpm.angle.1", "rpm.ongrid.1", "rpm.width.1", "tunm.angle.1", "tunm.ongrid.1", "uhvi.angle.1", "uhvi.ongrid.1", "urpm.width.1", "vhvi.angle.1", "vhvi.ongrid.1", "vpp.angle.1", "vpp.ongrid.1"]`
- `coverage.deck_scope`: `["cap2m", "capm", "ct", "difftap", "li", "licon", "m1", "m2", "m3", "m4", "m5", "npc", "nsdm", "nwell", "poly", "psdm", "rpm", "urpm", "via", "via2", "via3", "via4", "x"]`

## rpm rules on the osc_subth divider (issue #502)

The cited 0.9.1 report and the CI pin check only `rpm` width, angle and grid. On the previous stream `838d0a8c…` the
`rpm` marker had the same outline as the resistor body, so `rpm.3` failed while `3.analog` read `clean`.
`drc/check_osc_subth_rpm.py` runs these `sky130A.lydrc` expressions in CI (edge pairs or edges, drawn geometry):

| Rule | Minimum | `838d0a8c…` | Committed stream |
|---|---|---:|---:|
| `rpm.2` implant spacing | 0.840 µm | 0 | 0 |
| `rpm.3` implant enclosure of the body | 0.200 µm | 48 | 0 |
| `rpm.7` implant spacing to unrelated poly | 0.200 µm | 0 | 0 |
| `licon.1` contact size outside the resistor | 0.170 µm | 0 | 0 |

`licon.1` is there because growing `rpm` by 0.200 µm without moving the heads cuts all four head contacts (8 edges).
The curated deck in klayout-tools v0.10.18 (a git tag, not on PyPI) has the `rpm.3` and `rpm.7` rules. It reports both
as checked, with zero findings:

```console
klt drc layout/osc_bank.gds --deck sky130 --top osc_bank --rules poly_rs.enclosed.rpm.1,rpm.separation.poly.1 --format json
```

**Still open in the newer deck.** The full curated deck at `0.10.19.dev18` reports 572 findings on this stream, 580 before the
fix; the 8 removed are `rpm.3`. Ten of the rest are on the divider: `rpm.straddle.poly.1` (`rpm.8`, 4),
`poly_rs.enclosed.npc.1` (`rpm.5`, 2) and `li1.enclosing_adjacent.licon1.1` on the head contacts (4).

## PDK-native deck on the readout stream

`sky130A_mr.drc` on `layout/readout/out/readout.gds` (issue #461): **`clean`, 0 violations, 256 of 256 expected rule
categories** (`drc/readout.sky130A_mr.report.json`). Tool output on drawn geometry only; nothing here is measured.
**Not cited by the manifest:** `3.digital` still cites `drc/readout.report.json` (curated deck).

| What | Value |
|---|---|
| Input GDS | `sha256:4397c78f9a15fd9b39e0d2cd09f7b71943744f88c6717f6c75e8bdc6a3a279a5`, top `readout` |
| Deck | `sky130A_mr.drc`, release `2024.2.11_01.09`, `sha256:caf4a6b08cb12f78d6bb2d120737424c786b3bae8d6489234b9b269e91107bfc` |
| PDK | sky130A, `open_pdks c6d73a35f524070e85faff4a6a9eef49553ebc2b` (the `sim/pdk.json` pin) |
| `klt` | `klayout-tools==0.10.9` (the signoff workflow pin), with `klayout==0.30.14` module |
| KLayout application | 0.30.12, which ran the deck |
| Deck variables | `feol=true`, `beol=true`, `offgrid=true`, `seal=true`, `floating_met=false`, `sram_exclude=false`, `top_cell=readout`, `thr=2` |

The report carries two disclosures. `klt` 0.10.9 was tested against KLayout application 0.30.14, not 0.30.12. Its
`provenance.pdk.compatibility` also reads `mismatch`, because that `klt` release expects open_pdks `f6eeac7d…`; this
repo pins `c6d73a35…`. The deck bytes hash the same under both revisions.

```console
export PDK_ROOT=<root holding the pinned sky130A>   # e.g. volare enable --pdk-root "$PDK_ROOT" --pdk sky130 c6d73a35...
DECK=$PDK_ROOT/sky130A/libs.tech/klayout/drc/sky130A_mr.drc
python drc/readout_mr.py plant layout/readout/out/readout.gds <scratch-dir>   # needs the klayout module
klt drc layout/readout/out/readout.gds --engine klayout --pdk sky130A --pdk-root $PDK_ROOT --deck-file $DECK \
  --top readout --deck-var top_cell=readout --deck-var feol=true --deck-var beol=true --deck-var offgrid=true \
  --deck-var seal=true --deck-var floating_met=false --deck-var sram_exclude=false --deck-var thr=2 \
  --expect-rule-categories 256 --negative-control <scratch-dir>/readout.planted-poly-width.gds \
  --negative-control-categories poly.1a --portable-paths --format json -o drc/readout.sky130A_mr.report.json
python drc/readout_mr.py rules $DECK layout/readout/out/readout.gds --report drc/readout.sky130A_mr.report.json
```

**Where 256 comes from.** `drc/readout_mr.py rules` counts the `.output(...)` calls in the deck source that the switch
set above enables: 259 calls, 256 distinct names. It does not read any run output to get that number. With `--report`
it also checks that the run's category names are exactly that set; they are. A zero-finding native run without
`--expect-rule-categories` ends `coverage_unknown` (exit 4).

**Planted errors.** Each scratch copy adds shapes to the `readout` top cell, in the empty bottom margin of the die. Each
was run as the input with the same options, without `--negative-control`. Neither copy is committed (a rewrite changes
the GDS bytes, so the hashes in these two reports will not reproduce).

| Planted | Location (um) | Report | Findings |
|---|---|---|---|
| Two met1 squares 0.10 um apart (rule needs 0.14) | gap (1.4, 1.0)-(1.5, 1.4) | `readout.sky130A_mr.planted-m1-spacing.report.json` | exactly one, `m1.2`, at that box |
| Poly bar 0.10 um wide, front-end (rule needs 0.15) | (3.0, 1.0)-(3.1, 2.0) | `readout.sky130A_mr.planted-poly-width.report.json` | exactly one, `poly.1a`, at that box |

They show that front-end and back-end rules run and report top-level geometry. They do not test an edit inside a
library cell. The committed stream has no findings, so there is nothing to group by rule or cell.

**Groups that stay off.** `floating_met=false`: `m1.x`, `m2.x`, `m3.x`, `m4.x`, `m5.x` (floating metal) did not run.
`sram_exclude=false` is not a rule group; it only controls whether SRAM cells are excluded from some rules.

**What the zero covers.** By a static walk of the deck source, 148 categories check a layer that has geometry in this
stream. The other **108 read an empty layer, so their zero is trivially true**:

- No `capm` / `cap2m` (MiM): `capm.1`, `capm.2a`, `capm.2b`, `capm.2b_a`, `capm.3`, `capm.4`, `capm.5`, `capm.11`,
  `cap2m.1`, `cap2m.2a`, `cap2m.2b`, `cap2m.2b_a`, `cap2m.3`, `cap2m.3_a`, `cap2m.4`, `cap2m.5`, `cap2m.11`
- No `areaid:ce` (81/2), so core-only rules have nothing to check: `difftap.1`, `difftap.1_b`, `difftap.2`, `poly.3`,
  `ldntm.1`, `ldntm.2`, `nsdm.3`, `nsdm.4`, `nsdm.5`, `nsdm.6`, `nsdm.6a`, `psdm.3`, `psdm.4`, `psdm.5`, `psdm.6`,
  `psdm.6a`, `licon.6`, `li.7`, `li.8`, `m2.4_b`
- No high-voltage or well-option layers: `dnwell.1`, `dnwell.2`, `nwell.6`, `nwell.9`, `pwde.1`, `pwde.2`, `hvtr.1`,
  `hvtr.2`, `hvtr.2_a`, `lvtn.1a`, `lvtn.2`, `MR_lvtn.OVL.2`, `ncm.1`, `ncm.2a`, `tunm.1`, `tunm.2`,
  `MR_tunm.CON.1`, `thkox.1`, `thkox.2`, `MR_thkox.CON.1`, `hvi.1`, `hvi.2a`, `hvntm.1`, `hvntm.2`
- No resistor markers, RDL, pad or other special layers: `rpm.1a`, `rpm.2`, `urpm.1a`, `urpm.2`, `rdl.1`, `rdl.2`,
  `MR_rdl.CON.1`, `nsm.1`, `nsm.2`, `MR_li.WID.4`, `pad.2`, `moduleCut.1`
- Off-grid and angle checks on absent layers: the `_OFFGRID` and `_angle` pair of `dnwell`, `pwbm`, `pwde`, `hvtr`,
  `lvtn`, `ncm`, `tunm`, `rpm`, `vpp`, `nsm`, `pad`, `mf`, `hvi`, `hvntm`, `vhvi`, `uhvi`, `pwell_rs`, and
  `areaid_re_OFFGRID`

With no `areaid:ce`, rules the deck splits by that marker grade the whole design with the periphery threshold. The
result is for this design with no core marker drawn. The seal-ring checks are enabled and read drawn cut layers, but
the stream has no ring-shaped cut.

**Stream layers that no rule in this deck reads:** 64/5, 64/16, 64/59, 67/5, 67/16, 68/5, 68/16, 70/5, 70/16,
72/5, 72/16, 83/44, 122/16, 235/4, 236/0.

## What is not claimed

- DRC covers **drawn geometry only**. Every element of the #17 schematics is now drawn: the `osc_subth` bias divider
  (issue #109; `rpm.width.1` / `rpm.angle.1` / `rpm.ongrid.1` have geometry and pass) and the `osc_wire` wire resistors
  and MiM shunt loads (issue #26). The loads brought `via2`, `met3`, `via3`, `met4` and `capm` into the stream, so 31
  rules that had no geometry before are now checked and pass — the `capm.*`, `met3.*`, `met4.*`, `via2.*`, `via3.*`
  width, space, enclosure, area, on-grid and angle rules (103 checked in all, 72 before). The two resistor markers
  66/13 and 68/13 are listed under `layers_in_stream_without_rules`, so they are not rule-checked.
- **The PDK-native deck disagrees on the analog stream.** Cross-check, not cited:
  `klt drc layout/osc_bank.gds --engine klayout --pdk sky130A --top osc_bank` (`sky130A.lydrc`, BEOL section) reports
  **566 violations: `ct.4` x220, `li.5` x346**, all in the hand-drawn transistor cells; none on the MiM stack. The same
  command on the stream before issue #26 reports the same 566 (the 562 / `li.5` x342 recorded earlier was the same two
  rules under klayout 0.30.13; the pinned `klt` 0.9.1 now resolves 0.30.14). The curated deck neither checks nor lists
  those rules as unmodeled (tool gap filed: 2AMLogic/klayout-tools#5233). `3.analog` `clean` is therefore a
  curated-deck result; a foundry-deck clean needs the generator's li1/licon geometry reworked (follow-up, not done
  here). The readout stream has its own native-deck result, from the other PDK deck: see
  [PDK-native deck on the readout stream](#pdk-native-deck-on-the-readout-stream).
- **The native deck does not check the MiM caps.** `sky130A.lydrc` keeps its `capm.*` rules in the FEOL section, which
  the deck hard-wires off (`FEOL = false`; a patched copy with it on aborts), so `klt drc --engine klayout` cannot run
  them (2AMLogic/klayout-tools#9294). The curated deck also lists `capm.2b`, `capm.2b_a`, `capm.5`
  and `capm.11` as unmodeled. CI runs all eight `sky130A_mr.drc` MiM rules on the drawn cell with
  `python drc/check_osc_wire_mim.py layout/osc_bank.gds` (the KLayout Python module comes with the pinned klt).
  On the reviewed stream `c50cfc68…`, this check and the original CAPM rule block run in KLayout each
  reported one `capm.2b` error region. The bottom-plate gaps were 0.810 µm along the columns and
  0.900 µm across them. The regenerated stream has gaps of 1.210 and 1.200 µm respectively.
  The committed check reports zero findings for all eight rules. Running the original CAPM block
  separately on both `osc_wire` and `osc_bank` also reports zero for each rule.
- Standard-cell instances (`sky130_fd_sc_hd__*`) are DRC-clean standalone under the curated deck; no waivers are used.

## Layout fixes this run required (`layout/gen/gen_osc_bank.py`, `layout/osc_bank.gds` regenerated)

First pass on the #23 stream: 862 violations. All were in generator geometry:
1. `met1.ongrid.1` x744: serpentine run length was not on the 5 nm grid; rounded up (centreline is now 1 000.020 um,
   +0.002 %, not exactly 1000 um).
2. `nwell.space.1` x104: per-stage wells left 0.10 um gaps; one continuous well per cell (all on vdd).
3. `osc_hd` routing pads that notched the std cells' li1 (`li1.space.1`), an isolated 260 nm met1 pad
   (`met1.area.1`) and 70 nm met1 spurs at L-joints (`met1.width.1`).

LVS (#26) was re-run on the regenerated stream with the same pin: all six `lvs/*.report.json` still `match`
(`osc_wire`/`osc_subth` still against reduced references, so `4.analog` stays unmet). `evidence/item2.json` re-attested (renamed `evidence/item2_analog.json` in #157).
