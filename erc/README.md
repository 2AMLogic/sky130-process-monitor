# erc — T1 item 11 supply-spec evidence

T1 item 11 grades power delivery on the drawn layout. The analog evidence comes from five
per-oscillator ERC runs with klayout-tools 0.10.9. The routed readout report was produced
with 0.9.1. Both use `--findings-only` to check connectivity. All results below are tool
output on drawn geometry. Silicon measurements and antenna checks are outside this record.

## Digital — routed readout (issue #168)

The report is the `--format json` **stdout** of (there is no `-o` flag on `klt erc`):

```console
uvx --from "klayout-tools==0.9.1" klt erc layout/readout/out/readout.gds erc/readout.erc.json \
    --top readout --findings-only --omit-antenna-tables --format json > erc/readout.report.json
uvx --from "klayout-tools==0.9.1" klt erc --validate-spec erc/readout.erc.json          # spec only
uvx --from "klayout-tools==0.9.1" klt erc --check erc/readout.report.json               # freshness (cheap)
uvx --from "klayout-tools==0.9.1" klt erc --check erc/readout.report.json --rerun       # freshness (full replay)
```

| Cited as | Report | Spec | Input (committed GDS) | `erc_status` | exit | Input hash |
|---|---|---|---|---|---|---|
| `11.digital` (ERC part) | `erc/readout.report.json` | `erc/readout.erc.json` | `layout/readout/out/readout.gds` | **clean** (0 findings) | 4 | `sha256:d590c9ea2cceef8e27a53d59848ab9e8e2ca7b6aa7b0cdc95c46ba5f4306f95e` |

`--findings-only` runs the connectivity scope (everything item 11 grades) and skips the per-gate
antenna accumulation, which dominates runtime on this 5341-component block; it is mutually
exclusive with `--pdk`, so no antenna-ratio limit table is applied. The run's **exit status is 4**
and the envelope's top-level `status` reads `not_checked` by design — that is the antenna scope
saying it did not run. The connectivity scope's own rollup, `erc_status`, reads `clean`.
Item 11 grades the connectivity scope only; an antenna verdict or `erc.floating_gate` finding
"is not this item's subject and does not block it" (`manifests/design-evidence-tiers.md`, #1994).
`--omit-antenna-tables` drops the 3844-gate `gates[]` array (every entry ungraded here) so the
report stays reviewable.

### Verdict

`erc_status: clean`, `erc_finding_count: 0`. Every declared supply resolves to exactly one
electrical island, and both declared ties were checked (not skipped) with zero
`erc.missing_tie`:

| Declared net | `kind` | `matched_islands` / expected |
|---|---|---|
| `VDD` | supply (`same_net_as` `VPWR`) | 1 / 1 |
| `VSS` | supply (`same_net_as` `VGND`) | 1 / 1 |
| `VPWR` | supply | 1 / 1 |
| `VGND` | supply | 1 / 1 |

The two label-name families are bound by `nets[].same_net_as` rather than declared as four
independent nets because the stream labels them differently: the PDN top-level names are
`VDD`/`VSS` (met5 label layer `72/5`), the standard-cell rails are `VPWR`/`VGND`
(met1 label layer `68/5`, 5345 labels each). Declared naively, `klt erc` sees `VDD` and `VPWR`
as distinct nets and the item cannot grade. No `erc.expected_short_missing` fired, so each
declared alias pair is verified connected through the declared via stack (`mcon` → `via` →
`via2` → `via3` → `via4`, the full met1–met5 PDN path the P&R `connects[]` describes).

Ties (`ties[]`, both `tap_is_dedicated` — sky130's `tap` layer `65/44` draws only taps, drawn
by the 468 `sky130_fd_sc_hd__tapvpwrvgnd_1` instances and nothing else):

- `nwell_tap` — well `nwell` (`64/20`, 35 merged shapes), tap → `li1`, net `VPWR`: checked, clean.
- `psub_tap` — well = top-cell extent minus `nwell` (`well_layer: null` +
  `well_complement_of: ["64/20"]` — the substrate is not a drawn layer), tap → `li1`,
  net `VGND`: checked, clean. Its well side rests on the caller-named complement, so the
  citation discloses it under `checked_by_well_assertion` — real evaluated work, not a skipped
  or asserted-away check.

### `erc_coverage` (connectivity scope), quoted verbatim

- `skipped`: `[]` — no tie was reported degenerate, so the zero-`missing_tie` verdict is a
  checked pass, not `supply_spec_incomplete`.
- `inapplicable`:
  `[{"id": "erc.supply_short", "reason": "substrate_continuity_not_modelled"}]` — substrate
  continuity is not modeled, so supply-to-supply shorts through the substrate cannot be checked
  here. Rail-to-rail shorts on the **modeled conductors** (`stackup`/`vias`) are still checked
  and reported directly as `erc.supply_short` findings (zero here); the single-island counts
  above establish per-supply continuity (no `erc.unconnected_net`), not rail isolation.
- `missing_tie_checked`: `true` — both `erc.missing_tie:["nwell_tap"]` and
  `erc.missing_tie:["psub_tap"]` really ran.
- `checked_by_assertion`: `[]` — no tie needed a caller-asserted tap region.
- `checked_by_well_assertion`: `["erc.missing_tie:[\"psub_tap\"]"]`.
- `checked`: 3850 identities — the 6 connectivity work items above plus 3844
  `erc.floating_gate:["gate<i>"]` checks, **all clean** (declaring `licon1` between `poly` and
  `li1` gives every gate a conductive path, so no gate floats).
- `layers_in_stream_without_declaration`: `["64/5", "64/16", "64/59", "65/20", "66/15", "67/16", "68/16", "70/5", "70/16", "72/16", "78/44", "81/4", "81/23", "83/44", "93/44", "94/20", "95/20", "122/16", "235/4", "236/0"]`
  — the disclosure the spec never mentions: signal labels (`70/5`), implants/markers
  (`93/44` `nsdm`, `94/20` `psdm`, `95/20`, …), and cell-fill/cell-boundary purposes (`81/*`,
  `83/44`, `236/0`). Declared label layers and their measured text counts
  (`provenance.label_layers`): `li1` `67/5` = 9712, `met1` `68/5` = 10690, `met5` `72/5` = 2.
  `met2` and `met4` carry no label layer in this stream and declare none.

### What is not claimed

- **`--findings-only` leaves every antenna verdict unchecked.** The `coverage` (antenna scope)
  block records `skipped: [{"id": "antenna:[]", "reason": "findings_only"}]` and
  `nothing_checked_reasons: ["findings_only", "gate_reference_level"]`. No antenna-ratio limit
  table was applied (`--pdk` is mutually exclusive with `--findings-only`), and no antenna
  verdict is claimed here. Antenna coverage on this stream is separate work, not part of
  item 11 (#1994).
- **`VPB`/`VNB` are not declared in `nets[]`, and the ties target the rails.** The body-tie
  label texts exist (`VPB` on `64/5`, `VNB` on `64/59`, 4877 each) but sit physically over the
  cell rails, and a `klt erc` spec has one `label_layer` per stackup entry — the four slots go
  to the label layers the four declared supply names resolve through (`67/5`, `68/5`, `72/5`
  for `VPWR`/`VGND`/`VDD`/`VSS`; `70/5`'s signal-only labels are not needed). The taps are
  therefore graded against the nets they physically land on (`tapvpwrvgnd` taps tie the well/
  substrate to the rails), and the body names are the same islands by that tie:
  `lvs/readout.report.json`'s `power_connectivity.power_pins` is
  `["VGND", "VPB", "VPWR"]` (declared by every instantiated master), consistent with this.
- **`erc` coverage is a connectivity model over the declared stackup/vias only.** The source/
  drain `active` layer (`65/20`) is not declared — the model has no diffusion conductor — so
  signal-net connectivity below `li1` is not what a full extraction would see. The supply
  verdict does not rest on it: the PDN path is `li1` → `met5`, and the taps wire to `li1`.
- `status: not_checked` / exit 4 is the designed `--findings-only` outcome (see above), not a
  failure; the freshness pair (`--check`, and `--check --rerun` for full mode) both report
  `match` on the committed report.

### Item 11 (digital) grading

`11.digital` cites this report plus the two artifacts the compound rule requires
(`klt signoff` item 11 is graded over a cited *set*):

- `layout/readout/report.json` — the P&R response: `power.pdn: true`,
  `power.tapcell_master: sky130_fd_sc_hd__tapvpwrvgnd_1` (468 placed), and every
  `power.straps[].layer` (`met1`, `met4`, `met5`) — a subset of this spec's stackup, which
  declares the full `met1`–`met5` routing stack (the straps' met2/met3 shapes are that via
  stack's intermediate landing pads; `power.placed.special_nets[].stripe_layers` agrees).
- `lvs/readout.report.json` — `power_connectivity.status: "match"` (`finding_count: 0`), the
  same report item 4 grades (`4.digital`).

The pinned `klt signoff` command below grades the three readout artifacts together as
**`11.digital: met`**.

## Analog — oscillator bank (#33, #276, #292)

**`11.analog: met`, five of five oscillators.** Each group pairs one ERC report with
that oscillator's item-1 LVS report from `4.analog`. The ERC citation pins
`layout/osc_bank.gds` (`sha256:838d0a8ccde14d5162b24050e96718e14e57c8c7a6f206d72eb6ce117c3f2d5a`).
All five groups have `input_verified: true`. The layout draws five separate oscillators,
so the single-island expectation applies to each cell's supplies individually.

### Reproduce the layout checks

Run from the repository root with the CI versions of klayout-tools and KLayout. The script
writes the complete `osc_hd` spec to stdout. Its `--check` mode compares the derived spec
with the committed file. CI runs that comparison and replays all five ERC reports.

```bash
set -e
klt() { uvx --with klayout==0.30.14 --from klayout-tools==0.10.9 klt "$@"; }
uv run --no-project --with klayout==0.30.14 python erc/derive_substrate_boxes.py > erc/osc_hd.erc.json
uv run --no-project --with klayout==0.30.14 python erc/derive_substrate_boxes.py --check
klt erc --validate-spec erc/osc_bank.erc.json
klt erc --validate-spec erc/osc_hd.erc.json
for cell in osc_hd osc_nmos osc_pmos osc_subth osc_wire; do
  spec=erc/osc_bank.erc.json
  if [ "$cell" = osc_hd ]; then spec=erc/osc_hd.erc.json; fi
  rc=0
  klt erc layout/osc_bank.gds "$spec" --top "$cell" --deck sky130 \
      --findings-only --omit-antenna-tables --format json > "erc/$cell.report.json" || rc=$?
  test "$rc" -eq 4
  klt erc --check "erc/$cell.report.json" --rerun
done
rc=0
klt signoff --manifest manifests/sky130-process-monitor.json \
    --tiers-doc manifests/design-evidence-tiers.md --format json > /tmp/osc-bank-signoff.json || rc=$?
test "$rc" -eq 3  # four other T1 rows are unmet
cmp /tmp/osc-bank-signoff.json manifests/sky130-process-monitor.signoff.json
```

Each ERC run above returns 4 because the antenna scope is unchecked. In all five reports
`erc_status` is `clean`, `erc_findings` and `erc_coverage.skipped` are empty, and both
`vdd` and `vss` match their one expected island. The `checked` list includes
`erc.missing_tie:["nwell_tap"]` and `erc.missing_tie:["psub_tap"]` in every report.

### Routing and tie coverage

The stack includes poly, li1 and met1 through met4. The via2/met3/via3/met4 declarations
cover the drawn `osc_wire` loads. The sky130 deck carves the metal resistor and MiM
capacitor bodies out of met1 and via3 respectively. It also carves the two `osc_subth`
bias-divider resistor bodies out of poly. In each report, the only layers under
`layers_in_stream_without_declaration` are diffusion (`65/20`) and pin text (`68/16`),
plus PDK body labels (`64/5`, `64/59`) and the cell marker (`83/44`) in `osc_hd`.

Both ties use dedicated taps on `65/44` connecting to li1. The n-well tie checks drawn
`64/20` against `vdd`. The substrate tie targets `vss` with `well_layer: null`. For
`osc_nmos`, `osc_pmos`, `osc_subth` and `osc_wire`, its region is the cell's own
bounding box minus `64/20` (`well_complement_of`).

#### The osc_hd substrate assertion

In `osc_hd`, the cell boundary clips the substrate at both ends of the n-well.
Applying the complement inside that boundary isolates a 50 nm strip above the n-well
from the substrate below it. In the bank, the substrate connects around the right
end of the row. The derivation follows the
[pinned ERC recipe](https://github.com/2AMLogic/klayout-tools/blob/v0.10.9/docs/cli/erc.md#a-row-boundary-that-clips-the-substrate-complement-issue-9176).

`derive_substrate_boxes.py` subtracts recursively collected, merged n-wells (`64/20`)
from the bank bounding box and selects every connected substrate component overlapping
the `osc_hd` instance. It maps each whole component into the instance's local coordinates
and decomposes it into exact rectangles. On this stream the result is one component,
represented by 14 `well_boxes` in µm. ERC still checks the taps and supply islands in
`--top osc_hd`. Its `checked_by_well_assertion` names `erc.missing_tie:["psub_tap"]`.
For that tie, `well_assertion_coverage` reports `uncovered_tap_fraction: 0.0`
and `extent_uncovered_fraction: 0.501563`. The boxes cover all substrate-side tap
area while excluding the n-well portion of the row extent.

### Negative control for the grouped citation

In a disposable checkout, use the pinned `klt` function above and change only the
spec used to produce the `osc_hd` report. Leave the grouped manifest in place.

```bash
rc=0
klt erc layout/osc_bank.gds erc/osc_bank.erc.json --top osc_hd --deck sky130 \
    --findings-only --omit-antenna-tables --format json > erc/osc_hd.report.json || rc=$?
test "$rc" -eq 3
rc=0
klt signoff --manifest manifests/sky130-process-monitor.json \
    --tiers-doc manifests/design-evidence-tiers.md --format json > /tmp/osc-bank-control.json || rc=$?
test "$rc" -eq 3
jq '.items[] | select(.id == 11 and .partition == "analog") |
    {status, reason, members_covered, members_total, citations_graded}' /tmp/osc-bank-control.json
git restore -- erc/osc_hd.report.json
```

ERC reports one `erc.missing_tie` on `vss` at `(-190,2910;45270,2960)` dbu.
Signoff grades `11.analog` **`unmet` / `supply_not_continuous`, four of five**,
naming `erc/osc_hd.report.json` as the failing member. Restoring the derived spec's
report returns the grade to five of five.

### Internal nodes

The `osc_subth` supply declaration covers `vdd` and `vss`. Its labelled `vbp` is the
starved-gate bias signal of the poly-resistor divider. The `vh1` through `vh14` header
junctions are unlabelled diffusion and have no named ERC result.
