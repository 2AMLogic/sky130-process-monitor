# layout

Two partitions: the digital readout (P&R, `readout/`, below) and the analog oscillator bank
(generated stream, this section).

Oscillator-bank layout (T1 item 2, analog partition; issue #23). **Planning-level geometry,
generated from source; curated-deck DRC clean (`drc/`, #25), LVS in `lvs/` (#26), not extraction-checked (#32)**. Nothing
here is measured; every area below is a **simulated/derived** figure from the committed stream.

- `osc_bank.gds` — committed stream. Top cell `osc_bank`; cells `osc_hd`, `osc_nmos`, `osc_pmos`,
  `osc_wire`, `osc_subth` (ports labelled `en`, `out`, `vdd`, `vss`, plus `vbp` on `osc_subth`).
  `osc_wire` routes li1/met1/met2 like the other cells and adds the MiM stack of its loads
  (`via2`, `met3`, `via3`, `met4`, `capm`).
- `gen/gen_osc_bank.py` — the generator. `python3 layout/gen/gen_osc_bank.py` rewrites the stream
  byte-for-byte (verified: two runs give the same sha256). Needs `klayout` (`gen/requirements.txt`,
  tested 0.30.10) and the sky130A PDK of `sim/pdk.json`; `gen/pdk_cells.json` pins the sha256 of the
  `sky130_fd_sc_hd.gds` it reads and the generator refuses a different file.
- `gen/osc_subth_divider.json` — the single owner of the `osc_subth` bias-divider geometry
  (`poly_w_nm`, `pitch_nm`, and per-resistor `L_um`/`N` under `resistors`), read by `gen_osc_bank.py`; no script
  restates these values. `poly_w_nm` must be a width the PDK models as a `sky130_fd_pr__res_high_po` variant;
  `lvs/test_osc_subth_item1.py` rejects any other (issue #208). Retuning the divider means editing this file and
  regenerating the stream, not editing a constant in a script.
- `gen/osc_wire_load_model.json` — the single owner of the sizing law of the `osc_wire` shunt loads: the
  tt-corner two-term law of the pinned PDK's `sky130_fd_pr__cap_mim_m3_1` model (`camimc`, `cpmimc`,
  `m3_dw`, `tol_m3`), transcribed from the `sim/pdk.json` PDK with the files it came from.
- `gen/mim_cap.py` — turns that law and the #17 load value (the fF half of `SPECS["osc_wire"]`'s wire
  pair) into the drawn plate side: the law's root on the 5 nm grid, 6.910 µm. `gen/test_osc_wire_load.py`
  pins the arithmetic and re-reads the PDK files when the PDK is installed (run by `npm test`).
- `gen/check_connectivity.py` — net-connectivity sanity check (not LVS): labelled nets distinct,
  and the number of driven gate nets equals the #17 stage count (31 / 31 / 31 / 31 / 15), i.e.
  every stage output reaches the next stage's gate and the last output feeds back to the NAND. In
  `osc_wire` each gate net is driven through one marked met1 wire resistor and carries exactly one MiM
  load to `vss`; the other cells must show neither.
- `attest/item2_analog.json` — the item-2 attestation inventory: the two checks above, declared as
  commands so `klt signoff --attest 2` runs them and records their exit status. Both are
  `local_only` (they need `klayout==0.30.10` from `gen/requirements.txt` and, for the regeneration,
  the sky130A PDK — neither of which the signoff runner installs). Its `inputs` list pins, by
  content hash, every repo file those two commands read (issue #362): the two scripts themselves,
  the sizing module `gen/mim_cap.py` and its `gen/osc_wire_load_model.json`,
  `gen/osc_subth_divider.json`, `gen/pdk_cells.json`, `sim/pdk.json` (which names the PDK root the
  generator resolves) and `design/osc_bank/gen_schematics.py` (the `SPECS` table both load by
  path). `klt` 0.10.0 hashes each into the envelope's `provenance.input.paths` set digest, so an
  edit to any of them turns the item `drifted` (exit 3) even when the stream stays byte-identical
  — which is the whole point, since CI never re-runs a `local_only` check. `attest/test_inventory_inputs.py`
  derives that list from the scripts' own reads and fails if one is missing.

Re-attest after any change to the stream, the generator, the connectivity check, any `inputs`
member or the inventory itself (`2.analog`). A ratified `SPECS` edit in `gen_schematics.py`
therefore restales items 1 **and** 2 together — that is the intended signal, not a surprise. Both
declared checks shell out to a bare `python3` that must import `klayout`, and
`klt signoff --attest` strips its own venv's `bin` from every declared command's `PATH`
(`manifests/README.md`, "Run the producer from a different environment than the benches"), so put
the pinned `klayout` in a venv of your own and invoke the producer through a throwaway one. Run
both passes from the repo root with Bash and `jq`, setting `PDK_ROOT_SKY130A` if the PDK is outside
`sim/pdk.json`'s `default_root`. The first pass writes a temporary envelope with the current
input-set digest. The second pass records the regeneration claim with that digest in the final
envelope.

```bash
(
    set -e
    python3 -m venv .venv
    .venv/bin/pip install -r layout/gen/requirements.txt
    export PATH="$PWD/.venv/bin:$PATH"

    draft=$(mktemp)
    trap 'rm -f -- "$draft"' EXIT
    uvx --from "klayout-tools==0.10.9" klt signoff --attest 2 \
        --input layout/osc_bank.gds --inventory attest/item2_analog.json \
        -o "$draft"
    digest=$(jq -er '.provenance.input.content_hash | strings' "$draft")

    uvx --from "klayout-tools==0.10.9" klt signoff --attest 2 \
        --input layout/osc_bank.gds --inventory attest/item2_analog.json \
        --generator "python3 layout/gen/gen_osc_bank.py -o <scratch>/osc_bank.gds" \
        --regenerated-hash "$digest" \
        -o evidence/item2_analog.json
)
```

`--generator`/`--regenerated-hash` are echoed, never run: they record the regeneration claim the
grader checks against the bound artifact (it reports the item `stale_artifact` if the two differ,
and the record shows `executed_by_klt: false`). The declared `regenerate-byte-identical` check is
what actually re-runs the generator and byte-compares. **The claim's hash and the manifest pin
are both the envelope's input-set digest** (`provenance.input.content_hash`) over the stream and
the inventoried inputs. A bare stream hash in either place grades the row `unmet` /
`stale_artifact`. After the second pass, copy the digest from the final envelope's
`provenance.input.content_hash` into `content_hash` under `2.analog` in
`manifests/sky130-process-monitor.json` — the one place to copy it to. The signoff workflow reads
that pin back for its explicit `--regenerated-hash`, so the expected claim stays anchored outside
the envelope it checks and an item-2 re-attest no longer edits
`.github/workflows/signoff.yml` (run `attest/regen-item10.sh` only when the change also touches an
item-10 inventoried file). Then regenerate the signoff record and commit the envelope, the pin and
the record together. An edit to any `inputs` member moves this digest even when the stream is
byte-identical. See [manifests/README.md](../manifests/README.md#regenerate).

The envelope's `summary` is `klt`'s fixed template (`N/M attestation checks passed`) and carries no
claimant qualifier, so the scope disclosure for this stream is the paragraph at the top of this
section and nowhere in the evidence chain: **planning-level geometry, DRC-clean against the curated
deck only (`drc/`), LVS in `lvs/`, no extraction (#32); nothing here is measured.** The envelope
records thirteen checks: three `klt` stream checks (readable, non-empty top cell, dbu on grid), eight
input checks and two audits that run the declared commands.

Stage counts and device sizes follow the merged #17 schematics (`design/osc_bank/*.spice`) device
for device. The owner of that table is `SPECS` in `design/osc_bank/gen_schematics.py`, the script that
drew those schematics: `gen_osc_bank.py` and `check_connectivity.py` load it by path and derive the
stage counts and W/L (µm → nm) from it, so no script under `layout/` restates these values — the same
single-owner shape as the divider JSON above (#177, #359). `osc_hd` places PDK `nand2_1` + 30 × `inv_1`
(+ 5 `tapvpwrvgnd_1`) from the pinned PDK GDS; the other four are transistor-level (single finger,
vertical poly, li1/met1, per-stage taps).

## Passives against the #17 schematics (what is drawn, and what the drawing is worth)

Every element of the five #17 schematics now has drawn geometry. The three passive groups are PDK
devices, not the schematics' ideal elements, so a cell simulated with them is a different netlist from
its item-1 schematic (see `lvs/README.md`); the values below are the model's for the drawn geometry,
not measurements.

- `osc_wire` wire resistors (issue #26): the 31 `res_generic_m1` (W 0.14 µm, L 1000 µm) are met1
  serpentines, 12 runs, centreline 1000.020 µm (run length rounded to the 5 nm grid). The body —
  runs and jogs, both terminal stubs excluded — carries the `met1.res` marker (68/13) run for run, so
  `klt extract` reads a two-terminal `res_generic_m1` per stage, W = 0.14 µm and L = 1000.02 µm
  (+0.002 %), r = 857.16 Ω by the deck's 0.120 Ω/sq. Before the marker the plain metal read as one
  net across each wire. The marker must follow the metal exactly: the PDK-native DRC deck sweeps every
  layer-68 datatype but 5 and 44 into `met1`, so a marker drawn as the serpentine's bounding box reads
  there as a 3 µm-wide sheet and fails its `m1.3ab` (found by that cross-check, fixed before commit).
- `osc_wire` shunt loads (issue #26): the 31 × 100 fF `C` are `sky130_fd_pr__cap_mim_m3_1` plates —
  a met3 bottom plate (capm + 0.14 µm enclosure) with the load node landed by a via2, and a capm top
  plate (89/44) landed by a via3 on a met4 `vss` bus. Plate side 6.910 µm is derived, not chosen:
  `gen/mim_cap.py` solves the pinned model's two-term law, `czero = camimc·wc·lc + cpmimc·(wc + lc)·2`
  with `wc = w + m3_dw + tol_m3`, for the schematic's 100 fF at tt (`camimc` 2.00 fF/µm²,
  `cpmimc` 0.19 fF/µm, `m3_dw` −0.025 µm, `tol_m3` 0) and snaps the root to the 5 nm grid. At that side
  the model gives **100.039 fF** (ngspice, tt, nominal geometry; the neighbouring grid points give
  99.898 and 100.181 fF). `klt extract` writes each as a fixed-value card of **100.748 fF**: the deck's
  law has no `m3_dw` term, so it evaluates the drawn 6.910 µm as the effective side. The two differ by
  0.7 % (filed: 2AMLogic/klayout-tools#9295). One load per stage, on the node its wire resistor drives — the next stage's gate, `out` for
  the last one — in two staggered columns left of the feed column.
- `osc_subth` bias divider (issue #109): `Rb0` (vbp–vdd) and `Rb1` (vss–vbp) are two
  `sky130_fd_pr__res_high_po_0p35` poly serpentines (W 0.35 µm; 8 runs / L 270 µm and 34 runs / L 1360 µm), stacked
  right of the stages and tied to the `vdd`/`vss` rails and the `vbp` bus. `klt extract` reports L = 269.99 and
  1359.92 µm, both W = 0.35 µm. Lengths were set against the PDK model (tt, 27 °C, 1.8 V across the divider): ≈ 299 kΩ /
  ≈ 1.50 MΩ, `vbp` ≈ 1.500 V (ideal 1.5 V). That is the model's value for the ideal 300k/1500k, not a measurement; the
  model's resistance has a voltage and temperature dependence the ideal R does not.
  The `rpm` implant (86/20) encloses each resistor body by 0.200 µm (`rpm.3`), and the two implants are 0.840 µm
  apart (`rpm.2`). Head contacts sit 0.310 µm from the body, so the implant edge does not cut a licon (issue #502).
  `drc/check_osc_subth_rpm.py` checks these rules in CI.
- LVT header pFETs use `lvtn` (125/44), which the sky130A tech file defines for LVT devices.

## Area (derived from the stream; `klt stats --top <cell>`)

Footprint = bounding box of the cell (includes port stubs and, for `osc_wire`, the serpentine band).

| Cell | Footprint (µm) | Footprint (µm²) |
|---|---|---|
| `osc_hd` | 45.5 × 3.2 | 145 |
| `osc_nmos` | 84.8 × 8.8 | 742 |
| `osc_pmos` | 84.8 × 11.3 | 961 |
| `osc_wire` | 99.7 × 155.5 | 15 506 |
| `osc_subth` | 96.5 × 27.3 | 2 632 |
| **Sum of footprints** | | **19 987 µm² = 0.01999 mm²** |

Against spec §8 (≤ 0.02 mm² for the **whole** block, fallback ≤ 0.05 mm²): the oscillators alone,
as laid out here, are 99.9 % of the target budget and 40.0 % of the fallback, before any readout
(#24). **This issue does not pass/fail §8**; it records the oscillator share. `osc_wire` was
23 212 µm² before the repack (202.3 × 114.8 µm) and 12 257 µm² after it (83.9 × 146.1 µm); the 31 MiM
loads of issue #26 add 3 249 µm² (+26.5 %). All figures are derived from the committed stream
(`klt stats --top <cell> layout/osc_bank.gds`, summed before rounding); none is measured.

**What limits `osc_wire` now.** The met1 floor is 31 × 1000 µm × 0.28 µm pitch ≈ 8 680 µm²
(0.0087 mm²). The cell occupies 1.79× that area. The 31 capm plates occupy 1 480 µm².
Their two columns add 15.8 µm of width beside the serpentine band. Increasing the serpentine row pitch
from 4.0 to 4.2 µm adds 6.0 µm over 30 intervals. The last bottom plate extends another 3.4 µm below
the band. The serpentine run pitch stays at 0.30 µm and each wire centreline is still 1000.020 µm.

The bottom plates are 7.190 µm wide, including the 0.14 µm met3 enclosure on each side of capm.
At 8.4 µm pitch within a column, their edges are 1.210 µm apart. Across columns the gap is
1.200 µm. Both meet the 1.2 µm minimum in `capm.2b` (see `drc/README.md`).

The five-corner/PVT behaviour of this layout is untested: the parasitic-extraction records under
`sim/pex/` were all taken from earlier streams (none carries this stream's hash), so the #17
frequencies do not apply to this layout.

## Digital readout (`readout/`, T1 item 2 digital; issue #24)

Routed `readout` block from `klt place-and-route`, regenerated from the gate-level netlist
`synth/readout/readout.gl.v` (#22). **Simulated-flow output.** OpenROAD `26Q3-1510-g6cb3f2b704` routes the
`tt_025C_1v80` design with seed 1. The physical checks are recorded in `drc/`, `lvs/` and `erc/`.

- `readout/request.json` — the request: `sky130_fd_sc_hd`, `power.preset: sky130hd` (tapcells, PDN, fillers),
  40 % target utilization, `clk_ref` at 100 ns (10 MHz, spec §reference clock), `target_stage: route`.
- `readout/report.json` — the `--format json` report (committed so `--check` has a baseline). It records
  absolute paths from the machine that produced it; the hash fields drive `--check`.
- `readout/out/readout.def`, `readout.gds` — routed DEF and merged GDS. `readout/out/readout.v` — the
  **as-built** netlist after CTS and routing. **LVS (#26) should use `readout.v`, not the pre-CTS
  `synth/readout/readout.gl.v`.** Intermediate ODB, Tcl and per-corner metrics from the run are not committed.

Regenerate from the repository root with klayout-tools 0.10.9, the OpenROAD build above,
and `PDK_ROOT` pointing at the directory containing the pinned `sky130A`. Move any existing
`out/` and `out_sdf/` directories aside before a fresh run. The second request also produces
SPEF and SDF. Verify that the SDF run used the same routed design.

```console
klt place-and-route layout/readout/request.json --format json > layout/readout/report.json
klt place-and-route layout/readout/request.sdf.json --format json > layout/readout/report.sdf.json
cmp layout/readout/out/readout.def layout/readout/out_sdf/readout.def
cmp layout/readout/out/readout.v layout/readout/out_sdf/readout.v
klt place-and-route layout/readout/request.json --check layout/readout/report.json
klt place-and-route layout/readout/request.json --check layout/readout/report.json --rerun  # re-run OpenROAD, diff verdicts
```

The freshness check matched. Re-attest the new GDS with
`klt signoff --attest 2 --input layout/readout/out/readout.gds --inventory attest/item2_digital.json -o evidence/item2_digital.json`
(cited as `2.digital`).

Reported by the flow, **simulated, not a pass/fail claim here**: die 40 288.5 µm² (0.0403 mm²), core
36 610 µm², 43.0 % utilization, 5 341 components (468 tapcells, 3 608 fillers), PDN present
(`power.pdn: true`), 0 setup / hold / antenna / route-DRC violations as counted by the flow (worst setup
slack 78.53 ns across 16 corners against the 100 ns clock). Against the cell library limits, the
flow reports 419 maximum-transition violations and 17 maximum-capacitance violations.
The die includes the floorplan margin and
the 40 % utilization headroom; spec §8 (≤ 0.02 mm², *proposed*) is not judged here. Synthesis cell area was
14 857 µm². The reference-clock and oscillator-domain timing results are in `sta/README.md`.
