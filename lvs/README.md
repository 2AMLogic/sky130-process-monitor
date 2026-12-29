# Layout versus schematic — T1 item 4

The five oscillator tops extracted from `layout/osc_bank.gds` match their item-1 schematics with
`klayout-tools==0.10.9`, KLayout 0.30.14 and the `sky130` deck. The manifest cites one report per
top under `4.analog`. The routed readout matches its as-built gate-level reference under `4.digital`.
Both rows grade `met`. These are tool comparisons on layout and netlists.

| Cell | Cited report in this directory | Reference | Matched nets / devices |
|---|---|---|---|
| `osc_hd` | `osc_hd.report.json` | Item-1 top included by `osc_hd.ref.spice`, with the PDK inverter and NAND bodies | 35 / 64 |
| `osc_nmos` | `osc_nmos.report.json` | Item-1 schematic | 35 / 64 |
| `osc_pmos` | `osc_pmos.report.json` | Item-1 schematic | 35 / 64 |
| `osc_subth` | `osc_subth.item1.report.json` | Item-1 schematic with the ideal divider | 34 / 48 |
| `osc_wire` | `osc_wire.item1.report.json` | Item-1 schematic with 31 wire resistors and 31 ideal shunt loads | 66 / 126 |
| `readout` | `readout.report.json` | Routed `layout/readout/out/readout.v` against `readout.gate.spice` | Signal and power connectivity both `match`. Standard cells are black boxes. |

The analog comparisons include supply nets in ordinary SPICE connectivity. The digital report
also checks power pins on the abstracted standard-cell instances. It uses KLayout
0.30.14 and the pinned sky130A cell library. For `osc_hd`, the report warns `topology.flattened` and lists 34 layout pins to four
schematic pins. For `osc_subth`, the extractor also exposes the internal divider node `vbp` as
a pin. It maps to the same internal schematic net. The MOS comparisons cover L and W. The
`osc_hd` HVT and `osc_subth` LVT reference devices map to the generic PFET class.

## Reproduce the routed readout

From the repository root with the CI tool versions and the pinned sky130A cell library on
`PDK_ROOT`, extract the routed GDS with standard cells abstracted and compare against
the as-built Verilog. The report records both signal and power connectivity.

```sh
klt extract layout/readout/out/readout.gds --deck sky130 --top readout \
    --abstract-cells 'sky130_fd_sc_hd__*' --def-net-names -o lvs/readout.gate.spice
klt lvs lvs/readout.request.json --format json -o lvs/readout.report.json
klt lvs --check lvs/readout.report.json --rerun
```

## Passive coverage

**Wire oscillator.** The request pairs the extracted MiM class with the ideal capacitor class
(`device.class_paired`). A 6.910 µm square plate implements the schematic's 100 fF on the
5 nm grid. The pinned PDK model gives 100.039 fF at tt. The extraction deck omits the −0.025 µm
width correction and gives 100.7478 fF. KLayout reports a 0.7422% relative difference.
A 0.7% control fails on all 31 capacitances. The request uses 0.8%, the next tenth of a percent.
This tolerance applies to all device classes in this request. Exactly 31 `device.parameter_tolerated`
findings use it, one C value per load. The other warnings disclose secondary geometry on passive
classes (`device.geometry_not_compared`) and the reference wire resistors' placeholder R
(`device.placeholder_value`). Each resistor pairs by connectivity.
[Plate sizing and model provenance](../layout/README.md#passives-against-the-17-schematics-what-is-drawn-and-what-the-drawing-is-worth)

`test_osc_wire_passives.py` checks the two input hashes, the class pairing, and every tolerated
device and value against the netlists. It also checks resistor W/L, capacitance at the drawn
geometry and the connection of every load to its downstream node and `vss`, including `out`.

**Subthreshold divider.** The item-1 request maps extracted `res_high_po` devices to `RES` and
declares their schematic body connection to `vss` (`device.bulk_reconciled`). LVS excludes the
converted layout's placeholder resistance and the secondary resistor geometry
(`device.placeholder_value`, `device.geometry_not_compared`). The two resistors match by
connectivity. The separate check in `test_osc_subth_item1.py` verifies the actual extracted body
and both terminals, the ideal schematic values and the geometry sized with the tt/27 °C PDK model.
It also rejects a `poly_w_nm` that selects no `sky130_fd_pr__res_high_po` variant of the pinned PDK
(issue #208; the check moved here from the retired reduced-reference generator, #463):

| Item-1 resistor | Signal terminals | Ideal R | Extracted L × W |
|---|---|---:|---:|
| `Rb0` | `vdd` – `vbp` | 300 kΩ | 269.99 × 0.35 µm |
| `Rb1` | `vbp` – `vss` | 1.5 MΩ | 1359.92 × 0.35 µm |

## Reproduce the analog reports

From the repository root, use a Python virtual environment for the CI pins. Replay checks
include the engine version.

```sh
python3 -m pip install klayout-tools==0.10.9 klayout==0.30.14
scratch=$(mktemp -d)
for report in osc_hd osc_nmos osc_pmos osc_subth.item1 osc_wire.item1; do
    top=${report%%.*}
    klt extract layout/osc_bank.gds --deck sky130 --top "$top" -o "$scratch/$top.spice"
    cmp "$scratch/$top.spice" "lvs/$top.layout.spice"
    klt lvs --check "lvs/$report.report.json" --rerun
done
python3 -I lvs/test_osc_subth_item1.py
python3 -I lvs/test_osc_wire_passives.py
```

To regenerate one report, run `klt lvs lvs/$report.request.json --format json -o lvs/$report.report.json`
with `report` set to its name from the loop. The manifest pins each layout netlist hash. The following
earlier runs document how the layout and tool comparisons reached the current result.

## Layout fixes this run required (`layout/gen/gen_osc_bank.py`, `layout/osc_bank.gds` regenerated)

LVS against the first-pass stream mismatched on device parameters (all values from `klt extract`):
1. One straight poly stripe crossed NFET and PFET, so every PFET extracted at the NFET gate length
   (0.5 µm instead of the schematic 0.15 µm in `osc_nmos`; the converse in `osc_pmos`). The stripe now steps
   between the two widths in the gap.
2. In `osc_subth` the series LVT header PFET shared the 0.84 µm inverter-PFET diffusion; the schematic header is
   0.42 µm. The diffusion now steps to 0.42 µm across the header.

`evidence/item2.json` (renamed `evidence/item2_analog.json` in #157) was re-attested for the new stream. DRC was re-run (#25, `drc/README.md`); extraction (#32) has not been.

## Divider added (issue #109) — all re-run with `klayout-tools==0.9.1`

`layout/osc_bank.gds` now draws the `osc_subth` bias divider (two `res_high_po_0p35` serpentines). Re-run with the CI pin
(`uvx --from klayout-tools==0.9.1 klt extract … ; klt lvs …`): `osc_subth` `match` (34/34 nets, 48/48 devices); the other
four cells still `match` with unchanged counts. The deck reads the resistors as `res_high_po` with its own sheet
resistance, so the extracted `r=` (1.263 MΩ / 252 kΩ) differs from the 1.50 MΩ / 300 kΩ the *ngspice* model gives for the
same L; the layout lengths were set from the ngspice model, not the extractor's `r`. Note: the current host `klt`
(0.9.2.dev661) extracts the *unmodified* main stream with 14 `osc_subth` header-pFET mismatches, so these results are for
the pin only; that drift is not caused by this change.

**Fixed diagnostic (issue #463).** `osc_subth.ref.spice`, `osc_subth.request.json` and `osc_subth.report.json`
record the reduced comparison — the item-1 netlist with `Rb0`/`Rb1` realised as PDK `res_high_po_0p35` at the
divider geometry, so a transistor-topology result, not item-1 evidence — and are kept byte-for-byte, so the
citations in `characterization/analog.md` and `sim/pex/README.md` and the replay inputs stay available. Nothing
writes or drift-checks them: `make_reduced_refs.py` and `lvs/test_make_reduced_refs.py` were deleted, so an edit
to the item-1 `design/osc_bank/osc_subth.spice` leaves these three files untouched. Do not regenerate them: the
LVS evidence cited for this cell is `osc_subth.item1.report.json` (the table above), which the signoff workflow
replays, and the reduced reference's regeneration was retired by operator ruling (option
`retire-keep-width-check`, #463). The divider is still checked by `lvs/test_osc_subth_item1.py` against the
item-1 netlist ("Passive coverage"), which now carries the generator's check that `poly_w_nm` selects a
PDK-modelled `res_high_po` width (#208). The mentions of the generator that remain in `layout/gen/` — the
`note` in `layout/gen/osc_subth_divider.json` (it "writes the LVS reference") and the comment above its read in
`layout/gen/gen_osc_bank.py` — are historical: both files are hash-pinned item-2 inputs (#362) and are reworded
with the next layout change.

## Wire passives drawn (issue #26, first increment) — re-run with `klayout-tools==0.9.1`

`layout/osc_bank.gds` (sha256 `838d0a8c…`) now carries, in `osc_wire`, the `met1.res` marker on every wire
serpentine and one `sky130_fd_pr__cap_mim_m3_1` shunt load per stage (`layout/README.md`, "Passives against the
#17 schematics"). The other four cells are unchanged: re-extracted from this stream, their netlists are
byte-identical to the committed `*.layout.spice`, and `klt lvs --check` reports `match` for all five other
reports (with `provenance.klayout_version` 0.30.13 → 0.30.14 noted as drift).

**Extraction** (run from this directory's parent):

```console
uvx --from "klayout-tools==0.9.1" klt extract layout/osc_bank.gds --deck sky130 --top osc_wire \
    -o lvs/osc_wire.layout.spice --format json > lvs/osc_wire.extract.json
uvx --from "klayout-tools==0.9.1" klt extract --check lvs/osc_wire.extract.json            # re-hashes the stream
uvx --from "klayout-tools==0.9.1" klt extract --check lvs/osc_wire.extract.json --rerun     # re-extracts and diffs
```

Both checks report `match`. `lvs/osc_wire.extract.json` is bound to the committed bytes — its
`provenance.input.content_hash` is the stream's sha256 and its `netlist_sha256` the committed netlist's — and
records 126 devices on 66 nets with 4 pins, no `unsupported_devices`, `single_terminal_nets` or `dead_metal`:

| class | count | extracted card |
|---|---|---|
| `nfet`, `pfet` | 32 + 32 | `M … nfet L=0.15U W=…` as before |
| `res_generic_m1` | 31 | `R$k a b 857.16 res_generic_m1 L=1000.02U W=0.14U` — every one the same |
| `sky130_fd_pr__model__cap_mim` | 31 | `C$k <node> vss 1.007478e-13` — every one `vss` on one terminal |

The resistor is the schematic's wire to +0.002 % in L (1000.02 vs 1000 µm) at W = 0.14 µm. The capacitor card is
the deck's fixed-value two-term law at the drawn 6.910 µm plate, 100.748 fF, against the pinned model's 100.039 fF
at tt (`layout/README.md` explains the 0.7 %: the deck's law has no `m3_dw` term). With `--pdk sky130A` the same
run writes each load as `X$k <node> vss sky130_fd_pr__cap_mim_m3_1 l=6.91 w=6.91` and each MOSFET as a PDK
subcircuit call, while the wire resistors stay `R` cards (the PDK gives `res_generic_m1` a model card, not a
subcircuit); that form is not committed.

**Connectivity, verified two ways.**

- `lvs/test_osc_wire_passives.py` (stdlib, run by `npm test`) reads the committed netlist and the item-1
  `design/osc_bank/osc_wire.spice` and matches their nets by partition refinement from the four pins. The
  R/C/MOS topology is isomorphic to the item-1 netlist: every wire resistor joins the driving drain net to the
  gate net of the stage it feeds, and every load joins that gate net to `vss` — 31 of each, `out` included.
  It also pins the report binding above, the resistor geometry and the loads' value to the plate side derived
  from SPECS, and carries negative controls (a load or a wire resistor moved to the neighbouring node is
  rejected).
- `layout/gen/check_connectivity.py` (item-2 attestation, `klayout==0.30.10`): on the stream itself, 31 marked
  wire resistors each run from an S/D net to a gate net, and 31 MiM loads each join a driven gate net to `vss`
  through a met3 bottom plate and a via3-landed capm top plate. Dropping one via3, one marker box, one met3
  plate, or shorting two nodes with a met2 bar each fails the check (tried by hand, not committed).

**Historical comparisons at the earlier pins.**

- Against the reduced `osc_wire.ref.spice` (`klt lvs lvs/osc_wire.request.json --format json -o
  lvs/osc_wire.report.json`): **`mismatch`**, as it must be — the reference shorts each wire resistor and drops
  each load, so the layout has 66 nets and 126 devices against 36 and 64, with 122 unmatched devices. The
  reduced reference is no longer evidence of anything for this cell.
  - **Fixed diagnostic (issue #429).** `osc_wire.ref.spice`, `osc_wire.request.json` and `osc_wire.report.json`
    record that historical comparison and are kept byte-for-byte, so existing citations and replay inputs stay
    available. Nothing writes or drift-checks them (`make_reduced_refs.py` stopped writing the wire reference in
    #429 and was deleted with its test in #463), so an edit to the item-1 `design/osc_bank/osc_wire.spice` leaves
    these three files untouched. Do not regenerate them: the reference describes the schematic as it was before
    the passives were drawn, and its regeneration was retired by operator ruling (option `a`, #429). The drawn
    passives are still checked by `lvs/test_osc_wire_passives.py` against the item-1 netlist ("Connectivity,
    verified two ways"); the passing item-1 comparison is documented above.
- At 0.10.0 the item-1 wire reference stopped in the SPICE reader at the model-only
  `res_generic_m1` cards. After klayout-tools#9300 the reference parsed and 95 of 126
  devices paired. The remaining 31 class discrepancies were the extracted MiM devices
  compared with ideal capacitors (klayout-tools#9361).

## Historical item-1 diagnostic (issue #26, second increment) — `klayout-tools==0.10.0`

At 0.10.0 the original divider comparison reported six `device.property` errors. It paired
46 of 48 devices and 31 of 34 nets. The two poly resistors paired by position, but comparing
their placeholder R and secondary L/W against ideal schematic resistors produced three errors
per pair. That release also omitted `reference.device_bulk` during replay. The fixes for
klayout-tools#9361 and #9362 shipped before 0.10.9. The current comparison and its coverage
are recorded above.

## PDK provenance of the original runs

The original run records `open_pdks f6eeac7d…` found under `~/.ciel`; `sim/pdk.json` pins `c6d73a35…` (also present under
`~/.volare`). The sky130A decks and the cell SPICE used here come from the search roots as listed in each report.
