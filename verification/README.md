# verification

Digital flow (cocotb + Icarus, Verilator lint) for the readout partition. There is no root Makefile; run from the
repo root with `make -C verification/readout <target>`. Tool pins and `PATH` requirements: see `sim/README.md`
§ Environment. Synthesis is driven through `klt synthesize` (`synth/readout/`, see `rtl/README.md`). The analog
and pin negative controls are in `sim/negative_controls.sh`.

## Entry point

    make -C verification/readout            # check-env, Verilator lint (-Wall), cocotb on Icarus
    make -C verification/readout negative-control

`verification/readout/test_readout.py` tests `rtl/readout/` (register map: `rtl/README.md`): count correctness over
several (f_osc, k) pairs within the ±2 CDC tolerance, saturation and overflow, select switching, busy/done
sequencing, `CAL` read-back, reset values and reset mid-gate. With the oscillators parked, the regression
timestamps the 3↔4 mux changes and both gate edges. A back-to-back CTRL start tests readback and busy
during the setup cycle. Saturation preloads the counter through a hierarchical deposit because reaching 2^24 organically costs minutes of simulation. The log reports the
five-oscillator read at 10 MHz, k = 10 as a simulated figure (RTL simulation, Icarus). `conversion_time_surfaces`
(spec §6, issue #281) drives the five oscillators at periods taken from the committed frequency surfaces
(`sim/sensitivity/records/reports/`) at the nominal cell and the slowest-`osc_subth` cell (sf, 1.98 V, −40 °C),
reads the bank at three gate settings (spec default 2^10; 2^14 on the whole bank; 2^14 on `osc_subth` only — the
two k = 14 readings of `sim/sensitivity/records/2026-11-14-osc-subth-gate-sizing.md`), and writes
`verification/readout/conversion-time.json` itself: per-oscillator and full-read conversion time in clk_ref cycles
and seconds at 10 MHz, every oscillator period traced to a named surface report and grid cell, reads that do not
complete recorded as such with gate and period, and each completed full read graded against the spec §6
target / fallback / stretch bounds exactly as it comes out (the SDF-annotated run of the same test writes
`conversion-time-sdf.json`, nominal cell only — see the post-layout section). `negative-control` runs with
`READOUT_BREAK=1` (every expected count offset) and must fail with an `AssertionError`. cocotb is not provisioned on
workers: use a venv inside the worktree (`sim/README.md`).

The pre-layout functional report runs the same suite with seed 1. With the tools above on
`PATH`, regenerate the report and its referenced XML from the repository root:

```sh
bench=verification/readout
uvx --from 'klayout-tools[functional-verification]==0.10.9' --with 'cocotb==2.1.0' \
  klt functional-verification "$bench/functional-verification.json" -o "$bench/.fv-rtl" \
    --format json > "$bench/functional-verification.report.json"
```

## Cold-start invocation (T1 item 9)

    make -C verification/readout

is the documented cold start for the digital partition, declared by `attest/item9_digital.json` and
run by `klt signoff --attest 9` to produce `evidence/item9_digital.json` (cited as `9.digital`). It
reproduces the pre-layout run cited as `5.digital` in full: `check_env.sh`, Verilator lint `-Wall`,
then the whole cocotb suite on Icarus. cocotb is not provisioned on workers — make a worktree venv
first (`sim/README.md` § Environment).

The attestation runs the RTL bench. The separate SDF run resolves the cell models from the pinned sky130A installation.
That exclusion is stated in `manifests/README.md` § "Item 9 (testbenches shipped)".

## Post-layout re-run with back-annotated SDF (T1 item 7, digital; issue #32)

SIMULATED with Icarus 13.0, cocotb 2.1.0 and klayout-tools 0.10.9.

- `layout/readout/request.sdf.json` adds `post_route_spef` and `post_route_sdf` to the routing request.
  The flow reads the extracted SPEF and writes `layout/readout/out_sdf/readout_route.sdf` at
  `tt_025C_1v80` (SHA-256 prefixes: SPEF `5e15142ac10f`, SDF
  `0e7d1a7d536c`). Both runs produced byte-identical routed DEF
  (`c8332fcd6ebe`) and Verilog (`c3e08be8c8c6`).
  `layout/readout/report.sdf.json` records the SPEF annotation coverage.
- `request-sdf.json` runs the port-level tests from `test_readout.py` against the routed netlist.
  It resolves the timing models (`primitives.v`, `sky130_fd_sc_hd.v`) from sky130A.
  `conversion_time_surfaces` writes `conversion-time-sdf.json` at the nominal cell. Run from the
  repository root with `PDK_ROOT` pointing at the directory containing the pinned `sky130A`.

  ```sh
  bench=verification/readout
  uvx --from 'klayout-tools[functional-verification]==0.10.9' --with 'cocotb==2.1.0' \
    klt functional-verification "$bench/request-sdf.json" --pdk-root "$PDK_ROOT" \
      -o "$bench/.fv-sdf" --format json > "$bench/functional-verification-sdf.report.json"
  ```

- The report records `environment.sdf.file` as a repo-relative hashed envelope,
  `{"path": "layout/readout/out_sdf/readout_route.sdf", "scope": "repo", "sha256": ...}`, so the
  committed evidence re-verifies from a fresh clone (issue #316). That shape is a property of the
  pin: klayout-tools 0.10.9 writes `environment.sdf` through `hashed_path_envelope` against the
  repo root (klayout-tools#5784), whereas 0.9.1 and 0.9.2 echo `os.path.abspath` of the producer's
  checkout. 0.10.9 is therefore a floor for this field. Before lowering the pin, check the published
  wheel's `klayout_tools/functional_verification_sdf_units.py` for that envelope, and never
  hand-relativize the path in the committed report.
- Cited as `7.digital`; `klt signoff --manifest` grades it **met**.

Disclosed limits (not relaxed):

1. **RTL hierarchy.** The routed run selects nine of eleven tests. `saturation_overflow` preloads
   the RTL counter through `u_cnt`. `select_settles_before_gate` observes the counter clock and gate
   at RTL delta-cycle resolution. Both run in the pre-layout suite.
2. **Partial annotation.** Icarus drops 324 SDF `TIMINGCHECK` sections and uses the library's
   placeholder setup/hold checks. The report also lists 1,130 zero-delay `INTERCONNECT` entries
   omitted before annotation (3 on output aliases, 156 on input bus bits, 970 on internal bus bits, 1 on physical-only pins).
   Separately, the P&R timing session annotated all 1,268 design nets from SPEF.
3. **One corner.** The SDF is the `tt_025C_1v80` post-route session and was annotated at `typ`; no min/max
   or other-corner SDF was run, so this says nothing about the corner box. It does not replace the
   multi-corner STA of item 5.
4. **Oscillator timing.** The conversion bench drives `osc_hd` at its nominal 1.560 ns period
   (641 MHz). With the default gate, the bench observed 65,962 rising edges on both the input
   and the selected counter clock through the DONE poll. Both `tog_o` and `done` rose once.
   The five-oscillator read took 0.5161 ms. For that `osc_hd` read, the routed COUNT was 361
   and the RTL COUNT was 65,641. The conversion bench grades elapsed time.
   Independent STA reports −1.227 ns of counter setup slack at this corner
   (`sta/readout.osc-corner.sta.report.json`).
5. **Run artifacts.** The report's `environment` block records the SHA-256 digests of
   `.fv-sdf/test_icarus.log`, `.fv-sdf/build_icarus.log` and `.fv-sdf/results_icarus.xml`.
   The run generates the two logs locally. The committed XML carries the per-test results.
   From the repo root, verify its digest against the report with
   `jq -r '.environment.results_xml | (.sha256 | sub("^sha256:"; "")) + "  " + .path' verification/readout/functional-verification-sdf.report.json | sha256sum -c -`.
