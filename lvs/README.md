# lvs — T1 item 4 (issue #26)

`klt lvs` reports, engine `klayout` (0.30.13 as resolved here; `klt 0.9.2.dev441`), deck `sky130`,
PDK `sky130A`. **Simulated-flow results; nothing here is measured.** Each `*.report.json` is the
`--format json -o` output of the same-named `*.request.json` (run from this directory's parent:
`klt lvs lvs/<cell>.request.json --format json -o lvs/<cell>.report.json`; `--check` re-hashes inputs).

| Cell | Layout side | Reference | status | Counts (nets/devices) |
|---|---|---|---|---|
| `readout` (4.digital) | `readout.gate.spice` (`klt extract --abstract-cells 'sky130_fd_sc_hd__*' --def-net-names`) | as-built `layout/readout/out/readout.v`, `gate-level-verilog` | **match**, `power_connectivity` **match** | 1290 / 0 (cells are black boxes) |
| `osc_nmos` | `layout/osc_bank.gds` | `design/osc_bank/osc_nmos.spice` (item 1) | **match** | 35/35, 64/64 |
| `osc_pmos` | same | `design/osc_bank/osc_pmos.spice` (item 1) | **match** | 35/35, 64/64 |
| `osc_hd` | same | item-1 `osc_hd.spice` + PDK cell bodies (`make_osc_hd_ref.py`), flattened | **match** (warning `topology.flattened`) | 35/35, 64/64 |
| `osc_wire` | same | **reduced** `osc_wire.ref.spice` — a fixed historical reference, no longer regenerated (issue #429); predates the drawn passives | **mismatch**, expected (see below) | 66/36, 126/64 |
| `osc_subth` | same | `osc_subth.ref.spice` (`make_reduced_refs.py`): item-1 netlist with `Rb0`/`Rb1` realised as PDK `res_high_po_0p35` at the geometry owned by `layout/gen/osc_subth_divider.json` | match, *not item-1* (ideal R replaced) | 34/34, 48/48 |
| `osc_subth` (item-1 diagnostic) | same | **original** `design/osc_bank/osc_subth.spice` (`osc_subth.item1.request.json`) | **mismatch**, expected until 2AMLogic/klayout-tools#9361 — a diagnostic, not cited | 31/34, 46/48 |

## What is and is not claimed

- `4.digital` is cited in the manifest and graded `met`.
- **`4.analog` is NOT cited and stays unmet.** The three transistor-only cells match their item-1 netlists; the two
  cells with passives do not: `osc_subth` matches only a reference with the ideal divider replaced (a
  transistor-topology result, not LVS against item 1), and `osc_wire` has no `klt lvs` match at all since its
  passives were drawn (below):
  - `osc_wire` (issue #26, first increment): the 31 wire resistors and 31 MiM shunt loads are now drawn and
    extract as devices. The reduced reference still shorts each resistor and drops each load, so it no longer
    describes the layout and reports `mismatch`; against the item-1 netlist `klt lvs` cannot run yet. Both are
    under "Wire passives drawn" below.
  - `osc_subth` (issue #109): the divider is now drawn. The reference keeps `Rb0`/`Rb1` but swaps each ideal R for a
    `sky130_fd_pr__res_high_po_0p35` at the geometry owned by `layout/gen/osc_subth_divider.json`
    (per-resistor `L_um`/`N` and `poly_w_nm`; layout lengths: 269.99 / 1359.92 µm by `klt extract`).
    The item-1 schematic keeps its ideal 300k / 1500k — the operator ruled that the missing devices be drawn in
    layout, the netlists unchanged (#26) — so a match against this reference is still not LVS against item 1.
    **`klt lvs` does not compare resistor
    L/W** (`device.geometry_not_compared`; `R` is a placeholder 0 on the reference side), so the L agreement above is
    checked by hand from the extract, not by LVS. Topology (which net each resistor joins) is compared and matches.
    `lvs/test_make_reduced_refs.py` is the committed drift check (issue #177) that the committed `osc_subth.ref.spice`
    bytes still equal what `make_reduced_refs.py` emits, byte-for-byte. It no longer guards `osc_wire.ref.spice`
    (issue #429); see "Wire passives drawn".
  Both cells' devices are drawn; what each still lacks is the comparison against item 1, and both now stop
  inside `klt lvs` itself ("Item-1 comparisons" below): `osc_wire` on the unreleased ingestion fix for its
  model-only `res_generic_m1` cards (2AMLogic/klayout-tools#9293, merged as klt#9300 after 0.10.0) and on the
  deck-typed MiM load versus the ideal `C`; `osc_subth` on the deck-typed poly resistor versus the ideal `R`.
  The two passive cases are one tool gap, 2AMLogic/klayout-tools#9361; 2AMLogic/klayout-tools#9362 is the
  replay gap that keeps the `osc_subth` diagnostic from re-running under `--check --rerun`.
- The pin-count line for `osc_hd` (34 layout pins vs 4) is the flattened reference; see the report.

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

**`klt lvs` — where item 4 still stops.**

- Against the reduced `osc_wire.ref.spice` (`klt lvs lvs/osc_wire.request.json --format json -o
  lvs/osc_wire.report.json`): **`mismatch`**, as it must be — the reference shorts each wire resistor and drops
  each load, so the layout has 66 nets and 126 devices against 36 and 64, with 122 unmatched devices. The
  reduced reference is no longer evidence of anything for this cell.
  - **Fixed diagnostic (issue #429).** `osc_wire.ref.spice`, `osc_wire.request.json` and `osc_wire.report.json`
    record that historical comparison and are kept byte-for-byte, so existing citations and replay inputs stay
    available. `make_reduced_refs.py` no longer writes the wire reference and `lvs/test_make_reduced_refs.py` no
    longer drift-checks it, so an edit to the item-1 `design/osc_bank/osc_wire.spice` leaves these three files
    untouched. Do not regenerate them: the reference describes the schematic as it was before the passives were
    drawn, and its regeneration was retired by operator ruling (option `a`, #429). The drawn passives are still
    checked by `lvs/test_osc_wire_passives.py` against the item-1 netlist ("Connectivity, verified two ways");
    the item-1 comparison is the next bullet and stays with issue #26.
- Against the item-1 netlist (`lvs/osc_wire.item1.request.json`: `reference.form: subckt-call`,
  `reference.deck: sky130`, `../design/osc_bank/osc_wire.spice`): `klt lvs` refuses the reference and writes no
  report, exit 1 —

  > could not parse reference netlist '…/design/osc_bank/osc_wire.spice': Can't find a value for a R, C or L
  > device … line 11 (hint: a foundry-style resistor card with a model name and W/L but no value token needs
  > `reference.form: "subckt-call"` together with `reference.deck`, which rewrites it for the deck's resistor classes)

  The hint's remedy is what the request already carries, so this is the ingestion gap the curator recorded, not a
  request error (filed: 2AMLogic/klayout-tools#9293). The item-1 netlists and the ratified criteria remain the
  comparison authority; nothing here is cited as `4.analog`.
  - Measured past the ingestion gap, on klt `main` @ `3f18cd0bef67` (`0.10.1.dev1006`, which carries the klt#9300
    fix; **not a released pin, so not a committed report**): the reference parses and the compare runs —
    126/126 devices, 95 matched. The 31 wire resistors pair (`RES_GENERIC_M1`: `R` excluded as the reference's
    placeholder, `L`/`W` secondary); the 31 loads fail `device.class` — *layout `sky130_fd_pr__model__cap_mim`,
    reference `CAP`*: the comparer pairs them by position and then rejects the class, and the 30 `topology`
    "name/identity conflict" entries follow from that. This is the capacitor half of
    2AMLogic/klayout-tools#9361; whether the 0.7 % value difference then passes is not reachable until the
    class check does.

## Item-1 comparisons (issue #26, second increment) — pinned `klayout-tools==0.10.0`

`osc_subth` now has a reproducible comparison against the **original** `design/osc_bank/osc_subth.spice`
(`osc_subth.item1.request.json`; run like the other reports). It is a **diagnostic** — `status: mismatch`, not
evidence for `4.analog` — that fixes what already agrees and isolates the rest. Two request declarations bring the
schematic's ideal divider and the extracted poly resistors into one compare:

- `layout.form: subckt-call` + `layout.device_map` bind each extracted `X$47|$48 … res_high_po` card to the
  generic resistor class `RES` (`R$47 vss vbp vss 0 RES L=1359.92U W=0.35U`: the deck class and the extracted
  `r=` are set aside, the geometry kept). The schematic's plain `R` cards read as `RES` on their own.
- `reference.device_bulk: {"RES": "vss"}` adds the body terminal the schematic's ideal cards do not model, tied
  to `vss` — the net both extracted resistors show. The report discloses it as `device.bulk_reconciled`: that
  terminal's connectivity was asserted by the request, not read from the schematic.

Result (`osc_subth.item1.report.json`; `lvs/test_osc_subth_item1.py` pins the shape, with negative controls):

| | |
|---|---|
| devices | 48 / 48, **46 matched** — every MOSFET (16 NFET + 30 PFET), `L` and `W` compared |
| nets | 34 / 34, 31 matched; the three unpaired are exactly the divider's `vbp`, `vdd`, `vss` |
| resistor pairing | by position: `$48` (L 269.99 µm) ↔ `Rb0` (vdd–vbp, 300k), `$47` (L 1359.92 µm) ↔ `Rb1` (vbp–vss, 1500k); each joins the two nets its schematic card joins |
| errors | six `device.property` and nothing else: per resistor `r` (layout `0` vs 300 000 / 1 500 000), `l_um` (269.99 / 1359.92 vs 0), `w_um` (0.35 vs 0) |
| warnings | `device.bulk_reconciled`, `device.geometry_not_compared` |

So the resistors' terminal connectivity — both terminals and the asserted body — is now compared against item 1
instead of inferred, and the drawn geometry is the owner's 300 kΩ / 1.5 MΩ implementation
(`layout/gen/osc_subth_divider.json`: L 270 / 1360 µm, W 0.35 µm; the test checks it). What is **not** compared
is the resistors' value or geometry: the layout side carries a `0` placeholder where the schematic states the
ideal value, and geometry where the ideal card has none. No request closes that on 0.10.0 or on klt `main`:
`options.compare_parameters` refuses an empty list and keeps whatever it names compared,
`options.parameter_tolerance` cannot call zero-vs-nonzero equal, and the klt#1907 placeholder exclusion applies
only to a *reference*-side conversion (2AMLogic/klayout-tools#9361). `klt lvs --check` re-hashes the report;
`--check --rerun` reports `drifted`, because the report does not echo `reference.device_bulk` and the replay
drops it (2AMLogic/klayout-tools#9362).

`osc_wire` against item 1 needs the same gap closed for its loads (above) *and* a released klt that ingests its
model-only resistor cards (2AMLogic/klayout-tools#9293 / klt#9300), then a pin bump here. Neither cell reaches
`match` before both; the manifest still does not cite `4.analog`.

## PDK provenance

The report records `open_pdks f6eeac7d…` found under `~/.ciel`; `sim/pdk.json` pins `c6d73a35…` (also present under
`~/.volare`). The sky130A decks and the cell SPICE used here come from the search roots as listed in each report.
