# layout

Two partitions: the digital readout (P&R, `readout/`, below) and the analog oscillator bank
(generated stream, this section).

Oscillator-bank layout (T1 item 2, analog partition; issue #23). **Planning-level geometry,
generated from source; curated-deck DRC clean (`drc/`, #25), LVS in `lvs/` (#26), not extraction-checked (#32)**. Nothing
here is measured; every area below is a **simulated/derived** figure from the committed stream.

- `osc_bank.gds` — committed stream. Top cell `osc_bank`; cells `osc_hd`, `osc_nmos`, `osc_pmos`,
  `osc_wire`, `osc_subth` (ports labelled `en`, `out`, `vdd`, `vss`, plus `vbp` on `osc_subth`).
- `gen/gen_osc_bank.py` — the generator. `python3 layout/gen/gen_osc_bank.py` rewrites the stream
  byte-for-byte (verified: two runs give the same sha256). Needs `klayout` (`gen/requirements.txt`,
  tested 0.30.10) and the sky130A PDK of `sim/pdk.json`; `gen/pdk_cells.json` pins the sha256 of the
  `sky130_fd_sc_hd.gds` it reads and the generator refuses a different file.
- `gen/osc_subth_divider.json` — the single owner of the `osc_subth` bias-divider geometry
  (`poly_w_nm`, `pitch_nm`, and per-resistor `L_um`/`N` under `resistors`), read by both
  `gen_osc_bank.py` and `lvs/make_reduced_refs.py`; no script restates these values. Retuning the
  divider means editing this file and regenerating the stream and LVS reference, not editing a
  constant in a script.
- `gen/check_connectivity.py` — net-connectivity sanity check (not LVS): labelled nets distinct,
  and the number of S/D-driven gate nets equals the #17 stage count (31 / 31 / 31 / 31 / 15), i.e.
  every stage output reaches the next stage's gate and the last output feeds back to the NAND.
- `attest/item2_analog.json` — the item-2 attestation inventory: the two checks above, declared as
  commands so `klt signoff --attest 2` runs them and records their exit status. Both are
  `local_only` (they need `klayout==0.30.10` from `gen/requirements.txt` and, for the regeneration,
  the sky130A PDK — neither of which the signoff runner installs). Its `inputs` list pins, by
  content hash, every repo file those two commands read (issue #362): the two scripts themselves,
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
    uvx --from "klayout-tools==0.10.0" klt signoff --attest 2 \
        --input layout/osc_bank.gds --inventory attest/item2_analog.json \
        -o "$draft"
    digest=$(jq -er '.provenance.input.content_hash | strings' "$draft")

    uvx --from "klayout-tools==0.10.0" klt signoff --attest 2 \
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
the six `inputs`. A bare stream hash (`625c8ff9…`) in either place grades the row `unmet` /
`stale_artifact`. After the second pass, copy the digest from the final envelope's
`provenance.input.content_hash` into `content_hash` under `2.analog` in
`manifests/sky130-process-monitor.json` and into the `--regenerated-hash` literal in
`.github/workflows/signoff.yml`. If the workflow changes, run `attest/regen-item10.sh` to refresh
its item-10 hygiene hash. Then regenerate the signoff record and commit the envelopes, pins and
record together. An edit to any `inputs` member moves this digest even when the stream is
byte-identical. See [manifests/README.md](../manifests/README.md#regenerate).

The envelope's `summary` is `klt`'s fixed template (`N/M attestation checks passed`) and carries no
claimant qualifier, so the scope disclosure for this stream is the paragraph at the top of this
section and nowhere in the evidence chain: **planning-level geometry, DRC-clean against the curated
deck only (`drc/`), LVS in `lvs/`, no extraction (#32); nothing here is measured.** The envelope
records eleven checks: three `klt` stream checks (readable, non-empty top cell, dbu on grid), six
input checks and two audits that run the declared commands.

Stage counts and device sizes follow the merged #17 schematics (`design/osc_bank/*.spice`) device
for device. The owner of that table is `SPECS` in `design/osc_bank/gen_schematics.py`, the script that
drew those schematics: `gen_osc_bank.py` and `check_connectivity.py` load it by path and derive the
stage counts and W/L (µm → nm) from it, so no script under `layout/` restates these values — the same
single-owner shape as the divider JSON above (#177, #359). `osc_hd` places PDK `nand2_1` + 30 × `inv_1`
(+ 5 `tapvpwrvgnd_1`) from the pinned PDK GDS; the other four are transistor-level (single finger,
vertical poly, li1/met1, per-stage taps).

## Not drawn (gaps against the #17 schematics — LVS #26 found these keep `osc_wire`/`osc_subth` off the item-1 netlist; see `lvs/README.md`)

- `osc_wire`: the 31 × 100 fF shunt capacitors (`C` in the schematic) are ideal placeholders and
  are **not drawn**. The `res_generic_m1` (W 0.14 µm, L 1000 µm) *is* drawn: met1 serpentine, 8
  runs, centreline 1000.020 µm (feed stubs excluded; run length rounded to the 5 nm grid).
- (`osc_subth` bias divider: **now drawn**, issue #109.) `Rb0` (vbp–vdd) and `Rb1` (vss–vbp) are two
  `sky130_fd_pr__res_high_po_0p35` poly serpentines (W 0.35 µm; 8 runs / L 270 µm and 34 runs / L 1360 µm), stacked
  right of the stages and tied to the `vdd`/`vss` rails and the `vbp` bus. `klt extract` reports L = 269.99 and
  1359.92 µm, both W = 0.35 µm. Lengths were set against the PDK model (tt, 27 °C, 1.8 V across the divider): ≈ 299 kΩ /
  ≈ 1.50 MΩ, `vbp` ≈ 1.500 V (ideal 1.5 V). That is the model's value for the ideal 300k/1500k, not a measurement; the
  model's resistance has a voltage and temperature dependence the ideal R does not, so `osc_subth` simulated with these
  devices is a different netlist from the item-1 schematic (see `lvs/README.md`).
- LVT header pFETs use `lvtn` (125/44), which the sky130A tech file defines for LVT devices.

## Area (derived from the stream; `klt stats --top <cell>`)

Footprint = bounding box of the cell (includes port stubs and, for `osc_wire`, the serpentine band).

| Cell | Footprint (µm) | Footprint (µm²) |
|---|---|---|
| `osc_hd` | 45.5 × 3.2 | 145 |
| `osc_nmos` | 84.8 × 8.8 | 742 |
| `osc_pmos` | 84.8 × 11.3 | 961 |
| `osc_wire` | 83.9 × 146.1 | 12 257 |
| `osc_subth` | 96.4 × 27.1 | 2 613 |
| **Sum of footprints** | | **16 720 µm² = 0.0167 mm²** |

Against spec §8 (≤ 0.02 mm² for the **whole** block, fallback ≤ 0.05 mm²): the oscillators alone,
as laid out here, are 84 % of the target budget and 33 % of the fallback, before any readout
(#24). **This issue does not pass/fail §8**; it records the oscillator share. `osc_wire` was
23 212 µm² before the repack (202.3 × 114.8 µm); it is now 12 257 µm², 47 % smaller. All figures
are derived from the committed stream (`klt stats --top <cell> layout/osc_bank.gds`, summed by
hand); none is measured, and none is DRC- or LVS-checked.

**What limits `osc_wire` now.** The met1 floor is 31 × 1000 µm × 0.28 µm pitch ≈ 8 680 µm²
(0.0087 mm²); the cell is 1.41× that, 3 580 µm² over. Rough split (derived by arithmetic from the
generator constants and the 83.9 µm width, not separately measured): the 0.70 µm clear gap between
serpentine rows costs ≈ 1 800 µm²; the stage column plus the 2 µm lead-in above the band costs
≈ 1 900 µm² (the band sits below the stage devices, so their height adds to the box instead of
overlapping it); the 0.30 µm run pitch, chosen to leave 0.16 µm of met1 space against the
0.14 µm rule, costs ≈ 600 µm² against a 0.28 µm pitch. Feed stubs are a narrow met1/met2 column at the
band's left edge and add little. Each serpentine's two ends go out on met2 to that column, so no
feed crosses a run. Closing the gap would mean pitch exactly at the rule, a tighter row gap, or
interleaving serpentines; each gives up margin that DRC (#25) should judge first. The 1000 µm
wire length is unchanged.

The five-corner/PVT behaviour of this layout is untested: no parasitics are extracted (#32), so
the #17 frequencies do not apply to this layout.

## Digital readout (`readout/`, T1 item 2 digital; issue #24)

Routed `readout` block from `klt place-and-route`, regenerated from the gate-level netlist
`synth/readout/readout.gl.v` (#22). **Simulated-flow output (OpenROAD, `tt_025C_1v80`, seed 1); not
DRC-, LVS- or extraction-checked (#25, #26, #32); nothing here is measured.**

- `readout/request.json` — the request: `sky130_fd_sc_hd`, `power.preset: sky130hd` (tapcells, PDN, fillers),
  40 % target utilization, `clk_ref` at 100 ns (10 MHz, spec §reference clock), `target_stage: route`.
- `readout/report.json` — the `--format json` report (committed so `--check` has a baseline). It records
  absolute paths from the machine that produced it; the hash fields drive `--check`.
- `readout/out/readout.def`, `readout.gds` — routed DEF and merged GDS. `readout/out/readout.v` — the
  **as-built** netlist (CTS buffers, antenna diodes). **LVS (#26) should use `readout.v`, not the pre-CTS
  `synth/readout/readout.gl.v`.** Intermediate ODB, Tcl and per-corner metrics from the run are not committed.

Regenerate (run from the repo root: the OpenROAD wrapper mounts only `$PWD`; ~5 min):

```console
klt place-and-route layout/readout/request.json --format json > layout/readout/report.json
klt place-and-route layout/readout/request.json --check layout/readout/report.json          # cheap: re-hash netlist + liberty
klt place-and-route layout/readout/request.json --check layout/readout/report.json --rerun  # re-run OpenROAD, diff verdicts
```

`--check` (cheap) and `--check --rerun` both reported `match` for the committed files. Then re-attest:
`klt signoff --attest 2 --input layout/readout/out/readout.gds --inventory attest/item2_digital.json -o evidence/item2_digital.json`
(cited as `2.digital`).

Reported by the flow, **simulated, not a pass/fail claim here**: die 39 970 µm² (0.040 mm²), core
36 435 µm², 42.9 % utilization, 5 341 components (468 tapcells, 3 620 fillers), PDN present
(`power.pdn: true`), 0 setup / hold / antenna / route-DRC violations as counted by the flow (nominal-corner worst setup
slack 82.06 ns against the 100 ns clock; the 16 swept corners are in the report). The die includes the floorplan margin and
the 40 % utilization headroom; spec §8 (≤ 0.02 mm², *proposed*) is not judged here. Synthesis cell area was
14 734 µm². The `readout` top has no timing sign-off claim: timing and PVT belong to #30.
