# 2026-12-26 — `osc_subth` mismatch: the simulated spread against the PDK's own parameters (issue #460)

**SIMULATED. Schematic-level, the open `sky130A` models with their installed mismatch terms, ngspice-47 on the
batch fleet. Nothing is measured: there is no silicon, and no published sky130 matching figure is available in this
repository or in the installed PDK.** Append-only: no earlier record, report or request is changed by this file.

The question ([`ROADMAP.md`](../../../ROADMAP.md), Later; [`2026-11-05-mc-margin.md`](../../sensitivity/records/2026-11-05-mc-margin.md)):
`osc_subth`'s simulated σ(ln f) ≈ 0.27 is about forty times the next largest in the bank, is marked `UNVALIDATED`, and dominates
every solve it enters. Is it a real spread or a model artefact, and should the label stay?

## Verdict: consistent with the model

The spread is what the open model specifies for the oscillator's header devices, and nothing else in the simulation
inflates it. Three findings carry that:

1. **Per device, the Monte Carlo delivers the model's own numbers.** The constant-current threshold spread of each of
   the four MOSFET geometries equals the quadrature sum of the terms its model bin names (`vth0`, `toxe`, `voff`,
   `nfactor`), and doubling a device's area lowers it by 1/√2 within sampling error in every one of the eighteen
   controls (six pairs at three temperatures). With `mismatch_scale 0` the device control's five samples are identical.
2. **The oscillator's σ(ln f) follows from the header's own σ(ln I) to first order at all three temperatures.** A
   starved stage's delay is inverse in its header current, and the 14 starved stages add, so σ(ln f) = σ(ln I_header)/√14
   = 0.23 / 0.16 / 0.09 at −40 / 27 / 125 °C from the single-device runs, 0.27 / 0.17 / 0.10 once the sum of 14 lognormal
   delays is taken instead of its linear limit. Simulated: 0.28 / 0.18 / 0.10, within 5 % of the latter at each temperature.
3. **One device group carries it.** Randomising only the 14 `pfet_01v8_lvt` headers gives 0.172 against 0.176 for all
   MOSFETs at 27 °C and 0.094 against 0.101 at 125 °C; at 27 °C the nfets alone give 0.008 and the pfets plus nfets
   together, on the same header draws, 0.016, so the squared contributions add up to the full result within sampling
   error. The 16 `pfet_01v8` devices alone give 0.004 at −40 °C. The divider resistors are ideal `R` elements and carry
   no mismatch.

So the spread is real *in the model*. Whether the model's mismatch magnitudes are right is not decided here and cannot
be with the data available (section 7). The `UNVALIDATED` label should go (section 8), replaced by wording that says what
was checked and what was not.

Coverage is stated per number: the fleet was over its budget for the whole session, so the header-only run did not get
in at −40 °C, the pfet-only and nfet-only runs got in at one temperature each, and the oscillator control and the
step-check requests were never admitted (section 6 and Tables). The two simulated spreads at tt / 1.80 V / 27 °C, 0.134
and 0.204, are consistent with sampling: their 95 % intervals overlap and the rerun at the committed step lands between
them.

## What was run

| bench | request | corner | N | what it randomises |
|---|---|---|---|---|
| `mismatch/dev_tb.spice` | `dev_mc_{tm40,t27,t125}.request.json` | tt, 1.80 V, −40 / 27 / 125 °C | 300 each | one DC sweep of |Vgs| per sample, eleven single devices |
| same | `dev_mc_control0.request.json` | tt, 1.80 V, 27 °C | 5 | `mismatch_scale 0` |
| `mismatch/osc_flat_tb.spice` | `osc_mc_full_{tm40,t27,t125}.request.json` | tt, 1.80 V, three temperatures | 100 each | all 46 MOSFETs |
| same | `osc_mc_header_{tm40,t27,t125}.request.json` | same | 100 each | the 14 headers only |
| same | `osc_mc_{pfet,nfet}_{tm40,t27,t125}.request.json` | same | 50 each | the 16 `pfet_01v8`, or the 16 `nfet_01v8`, only |
| same | `osc_mc_control0_t27.request.json` | tt, 1.80 V, 27 °C | 5 | `mismatch_scale 0` |
| same | `osc_mc_full_t27_step10n.request.json` | tt, 1.80 V, 27 °C | 50 | all MOSFETs, at the `sim/sensitivity` step `10n 500u` |

The oscillator requests use the committed `sim/subthreshold/osc_mc*.request.json` step and window per temperature (`5n 400u`,
`2n 80u`, `0.2n 3u`) and the same measurement, f = 8 cycles between rising edges 3 and 11 of v(out) = 0.9 V, with seed
20261105. `osc_flat_tb.spice` is the committed `design/osc_bank/osc_subth.spice` with its `.subckt` wrapper removed: the
same 46 MOSFETs and 2 resistors in the same order at top level, which is what lets `klt sim`'s `monte_carlo.instances`
gate reach one group at a time (the design subcircuit hides its instances from the gate). A local single-unit probe of it
with mismatch off gave 1 706 830 Hz at 27 °C, the committed bench's value exactly; the fleet control request itself was
never admitted. The
design netlist and the installed PDK are unchanged.

All of it went through `klt sim --batch-set` on the batch fleet (`--wait-for-capacity 7200 --capacity-retries 3`); no
recorded number comes from local ngspice. The only local runs were single-unit debug probes that validated the decks
before submission (one sample each at one temperature). The fleet was over its shared vCPU budget for the whole session,
so launches were refused `batch_no_capacity` most of the time and arrived about one every three to four minutes; the
submissions were closed 72 minutes after the first launch and each unfinished request was read once with
`--collect-partial`, so its committed report holds the finished shards and marks the others `lost_shard`. What that
leaves, per request, with the sample count each table rests on:

| request | shards finished | samples used |
|---|---|---|
| `dev_mc_t27`, `dev_mc_control0` | all | 300; 5 |
| `dev_mc_tm40` | 2 of 3 | 200 |
| `dev_mc_t125` | 1 of 3 | 100 |
| `osc_mc_full_t27`, `osc_mc_full_tm40`, `osc_mc_full_t125` | 1 of 2 each | 50 each (at −40 and 125 °C one sample is too slow for the later window, so `f_avg` has 49) |
| `osc_mc_header_t27` | 2 of 2 | 100 |
| `osc_mc_header_t125` | 1 of 2 | 50 (`f_avg` 49) |
| `osc_mc_header_tm40` | 0 of 2 | not run (no report) |
| `osc_mc_nfet_t27`, `osc_mc_pfet_tm40` | 1 of 1 | 50 each |
| `osc_mc_pfet_t27`, `osc_mc_pfet_t125`, `osc_mc_nfet_tm40`, `osc_mc_nfet_t125` | 0 of 1 | not run (no report) |
| `osc_mc_control0_t27`, `osc_mc_full_t27_step10n` | 0 of 1 | not run (no report) | Client klt 0.10.13.dev209, runner klt 0.10.0, ngspice-47, `m6i.4xlarge` Spot
workers, runner PDK stamp `open_pdks f6eeac7…` (the fleet image's; the repository pins `c6d73a35…` locally). The model
library hash is `17c208a6…` in these reports and in the November ones alike, and the two earlier benches ran on ngspice-46.
Reports: `mismatch/runs/*.report.json.gz`; fleet job ids in each report's `environment.remote`.

## 1. The model's terms, and three corrections to the issue's starting reading

Read from the installed `sky130A` by `analyze_mismatch.py`, and from `showmod` on this host:

- **Fourteen headers, not fifteen.** The oscillator has 15 stages (one enable NAND and 14 starved inverters); the
  `pfet_01v8_lvt` headers number 14, `pfet_01v8` 16 (two in the NAND, 14 in the starved stages) and `nfet_01v8` 16.
- **The header's bin is not the one the issue's note read.** L = 0.5 µm is the upper edge of the bin L 0.35–0.5 µm,
  W 0.42–0.55 µm, and ngspice-47 selects that bin, whose terms are `vth0_slope1` = 9.789 mV·µm and `toxe_slope3` = 0.02389
  — not `vth0_slope2` / `toxe_slope2`. Every edge geometry in this design takes the bin for which the edge is the upper
  bound (L = 0.15, W = 0.42 and W = 0.84 included), the rule the analysis uses.
- **Each term's one-sigma is `slope / sqrt(L·W·mult)`, with L and W in micrometre.** That is what the fleet data shows:
  every measured spread in section 2 meets its model term with no scale factor, where a truncated or rescaled `AGAUSS(0, 1.0, 1)`
  would leave them all low by the same ratio.

| device | geometry | bin: L, W (µm) | σ(vth0) | σ(toxe)/toxe | σ(voff) | σ(nfactor) |
|---|---|---|---|---|---|---|
| `h042` header | `pfet_01v8_lvt` W 0.42 L 0.5 | 0.35–0.5, 0.42–0.55 | 21.4 mV | 5.21 % | 0 | 0 |
| `p084` inverter pfet | `pfet_01v8` W 0.84 L 0.15 | 0.15–0.18, 0.64–0.84 | 20.7 mV | 1.82 % | 0 | 0.282 |
| `n042` inverter nfet | `nfet_01v8` W 0.42 L 0.15 | 0.15–0.18, 0.39–0.42 | 13.4 mV | 1.37 % | 27.9 mV | 0 |
| `n084` enable nfet | `nfet_01v8` W 0.84 L 0.15 | 0.15–0.18, 0.74–0.84 | 9.5 mV | 0.97 % | 19.7 mV | 0 |

Mismatch here is more than `vth0`: for the header the 5 % gate-oxide term is the larger half, and for the nfets `voff`
is. A `vth0`-only hand calculation would understate both.

## 2. Single devices

Extraction definitions (all at tt, 1.80 V, `dev_tb.spice`, |Vds| = 0.90 V and Vsb = 0 unless the name says otherwise):

- `vth100n`: Vgs at Id = 100 nA per parallel copy, from a 5 mV sweep of |Vgs| (the primary definition; `vth1u`, at 1 µA, is tabulated beside it).
- `ln I(0.30 V)`: log of |Id| at |Vgs| = 0.30 V, the header's in-circuit gate bias (the divider puts `vbp` at 5/6 of vdd).
- `S`: subthreshold slope between |Vgs| 0.15 and 0.30 V.

The four geometries, σ(vth100n) with the exact chi-square 95 % interval for n:

| T | n | header `h042` (model σ(vth0) 21.4 mV) | inverter pfet `p084` (20.7 mV) | inverter nfet `n042` (13.4 mV) | enable nfet `n084` (9.5 mV) |
|---|---|---|---|---|---|
| −40 °C | 200 | 36.7 [33.4, 40.7] | 22.3 [20.3, 24.8] | 25.8 [23.5, 28.6] | 20.6 [18.7, 22.8] |
| 27 °C | 300 | 36.2 [33.6, 39.4] | 22.3 [20.7, 24.3] | 29.3 [27.1, 31.9] | 21.8 [20.2, 23.7] |
| 125 °C | 100 | 35.4 [31.0, 41.1] | 22.0 [19.3, 25.5] | 31.0 [27.2, 36.0] | 21.6 [19.0, 25.1] |

(mV.)

- The header's threshold spread is 36 mV at every temperature, against 21.4 mV from `vth0` alone: the `toxe` draw moves
  the threshold by √(36² − 21.4²) ≈ 29 mV on its own. In the current, at the 0.30 V bias, that is σ(ln I) = 0.87 / 0.59 /
  0.35 at −40 / 27 / 125 °C, shrinking as the slope steepens with T.
- The inverter nfet's spread exceeds its `vth0` term because of `voff` (√(13.4² + 27.9²) = 31 mV against 25–31 measured);
  the inverter pfet's meets its `vth0` term to within a milli volt.
- The body-biased header points (`h042b09`, `h042b13`) are reference only: the header is wired source-at-vdd, so its
  in-circuit Vsb is 0 and the moving node `vh_k` is its drain. They show how much a source-body bias would amplify the
  spread (σ(ln I) 1.2–1.8 at 27 °C), which is what the inverter pfets see, not the headers.

## 3. Area scaling and controls

Every control passed. σ with twice the area over σ once, expected 1/√2 = 0.707:

| pair | −40 °C (n 200 / 200) | 27 °C (n 300 / 300) | 125 °C (n 100 / 100) |
|---|---|---|---|
| header, two in parallel (`mult=2 m=2`, same bin) | 0.68 [0.51, 0.89] | 0.72 [0.57, 0.90] | 0.80 [0.54, 1.18] |
| header, W 0.42 → 0.84 (next bin, same slopes) | 0.64 [0.49, 0.85] | 0.66 [0.53, 0.83] | 0.71 [0.48, 1.05] |
| inverter pfet, two in parallel | 0.75 [0.57, 0.99] | 0.78 [0.62, 0.98] | 0.86 [0.58, 1.28] |
| inverter pfet, W 0.84 → 1.68 | 0.73 [0.56, 0.97] | 0.76 [0.60, 0.95] | 0.80 [0.54, 1.19] |
| inverter nfet, two in parallel | 0.80 [0.61, 1.06] | 0.77 [0.62, 0.97] | 0.73 [0.49, 1.09] |
| inverter nfet, W 0.42 → 0.84 | 0.80 [0.61, 1.05] | 0.74 [0.59, 0.93] | 0.70 [0.47, 1.03] |

(vth100n, σ twice the area over σ once; the ln I(0.30 V) ratios are in Tables and agree. The interval is a normal
approximation on the log scale.) Every interval contains 1/√2, in all thirty-six (eighteen pairs of spreads, two
definitions each).

With `mismatch_scale 0` the device control's five samples are identical on all 66 measurements, so its spread is exactly
zero. The oscillator control's fleet request was never admitted; the committed control of `README.md` (five identical
samples at 27 °C on the subcircuit bench) stands, and a local single-unit probe of the flat body with mismatch off gave
the same 1 706 830 Hz.

## 4. Predicted against simulated σ(ln f)

First order: 14 starved stages in series, each delay inverse in its header's current, so σ(ln f) = σ(ln I_header)/√14.
The "lognormal sum" column is σ of the sum of 14 iid lognormal delays with that σ, which is larger because one slow stage
holds the whole ring.

| T | σ(ln I_header) from `h042` [95 % CI] | predicted, linear | predicted, lognormal sum | simulated, full mismatch [95 % CI] | simulated, headers only [95 % CI] | earlier record, N = 30 [95 % CI] |
|---|---|---|---|---|---|---|
| −40 °C | 0.87 [0.79, 0.96] (n 200) | 0.23 | 0.27 | 0.28 [0.24, 0.35] (n 50) | not run | 0.28 [0.23, 0.38] |
| 27 °C | 0.59 [0.54, 0.64] (n 300) | 0.16 | 0.17 | 0.18 [0.15, 0.22] (n 50) | 0.17 [0.15, 0.20] (n 100) | 0.13 [0.11, 0.18] |
| 125 °C | 0.35 [0.31, 0.41] (n 100) | 0.09 | 0.10 | 0.10 [0.08, 0.13] (n 50) | 0.09 [0.08, 0.12] (n 50) | 0.10 [0.08, 0.13] |

The simulated σ(ln f) is 1.06 to 1.22 of the linear prediction and within 5 % above the lognormal sum at each
temperature (0.27 / 0.17 / 0.097); at n = 50 to 100 a σ is known only to about ±15 % at 95 % confidence, and every
simulated interval contains the prediction. The prediction carries no fitted parameter: it is the single-device σ(ln I) divided by √14. The
temperature trend, a spread that falls by 2.5 from −40 °C to 125 °C, is the subthreshold slope's, not a change in the
mismatch (σ(vth) is 36 mV at all three).

## 5. Which devices cause the spread

Per group, with the other two switched off by the instance gate, as σ²(ln f):

| T | full | headers only | pfets only | nfets only | paired σ(ln f_full − ln f_header) |
|---|---|---|---|---|---|
| −40 °C | 0.080 [0.056, 0.124] | not run | 0.00001 | not run | no shared samples |
| 27 °C | 0.031 [0.022, 0.048] | 0.030 [0.023, 0.040] | not run | 0.00007 | 0.016 [0.013, 0.020] (n 50) |
| 125 °C | 0.0101 [0.0071, 0.0157] | 0.0088 [0.0061, 0.0136] | not run | not run | no shared samples |

- **At 27 °C the squared contributions add up.** Headers 0.030 plus nfets 0.00007 against full 0.031: a gap of 0.001,
  inside the full run's interval. The pfet-only run was not admitted, but the paired difference bounds it: on the fifty
  samples the full and header-only runs share, the standard deviation of ln f_full − ln f_header is 0.016, so pfets and
  nfets together are 0.8 % of the variance and the pfets alone at most that.
- **At 125 °C the headers alone give 87 % of the full variance** (0.0088 against 0.0101, different shards, n 50 each);
  the two intervals overlap. At −40 °C the header-only run was not admitted: there the attribution rests on the
  prediction of section 4 (0.23–0.27 against 0.28 simulated) and on the pfets alone giving 0.004, a 0.02 % share.
- The nfets and pfets are small for the reason their bias gives: their own threshold spreads are 22–31 mV, larger than
  the nfet's `vth0` term because of `voff`, but they are driven hard into conduction during a transition, where a
  threshold shift moves little current, while the header sits in subthreshold throughout.

The "paired" column is the standard deviation of ln f_full − ln f_header over the samples two runs share. The runs use
one seed and single-point requests, so sample *k* carries the same random numbers in each, and that difference is the
pfet-plus-nfet share on identical header draws. Where the two runs finished different shards there are no shared samples.

## 6. The 0.134 / 0.204 difference at tt / 1.80 V / 27 °C

Both figures reproduce from the committed reports:

| bench | step, window | measurement | n | σ(ln f) [95 % CI] |
|---|---|---|---|---|
| `sim/subthreshold/osc_subth_tb.spice` | `2n 80u` | 8 cycles, edges 3→11 at 0.9 V | 30 | 0.134 [0.107, 0.180] |
| `sim/sensitivity/osc/tb_osc_subth.spice` | `10n 500u` | VDD/2 crossings after 3 edges, to 400 | 20 | 0.204 [0.155, 0.298] |
| `mismatch/osc_flat_tb.spice`, this record | `2n 80u` | 8 cycles, edges 3→11 at 0.9 V | 50 | 0.176 [0.147, 0.219] |
| `osc_mc_full_t27_step10n`, this record | `10n 500u` | same, on the same draws | — | not run (never admitted) |

The two earlier intervals overlap, and a σ from 20 or 30 draws is known only to about ±35 % at 95 % confidence. The rerun
at the committed step lands between them, inside the 0.204 interval and a few thousandths above the 0.134 one. **Sampling
explains the difference; nothing in these numbers needs a bench effect to explain it.** Not shown: that the step itself is
neutral. The paired step check (`10n 500u` against `2n 80u` on the same draws) was submitted and never admitted, so the
numerical effect of the 10 ns step on this 1.7 MHz oscillator stays unmeasured here; the request is committed and
inventoried for whoever gets the capacity.

## 7. What this does not say

- **Agreement with the PDK model is not agreement with silicon.** The model's `*_slope` values are the open PDK's, and no
  measured sky130 matching data or citable published figure is at hand to judge them (searched: this repository and the
  installed `sky130A`, which ships no mismatch documentation). A minimum-size LVT header with σ(Vth) = 36 mV is large for
  a 130 nm process, and whether silicon agrees is open.
- **The divider resistors carry no mismatch.** `Rb0` and `Rb1` are ideal `R` elements; the PDK's poly-resistor
  mismatch applies only to its `sky130_fd_pr__res_*` subcircuits. The simulated spread is MOSFET mismatch alone; a
  drawn poly divider would add its own.
- tt / 1.80 V only. The pooled 0.266 of `2026-11-05-mc-margin.md` is an RMS over five process corners at 27 °C with
  n = 20 each; only its tt member is re-examined here. No other corner, supply or layout was run.
- ngspice-47 here against ngspice-46 for the earlier benches; the two agree where they overlap (the control frequency to
  six digits at 27 °C, the −40 °C spread to three).
- In-circuit the header's drain, not its source, swings; the single-device probes fix |Vds| at 0.90 V. The match of
  sections 4 and 5 shows that difference does not move σ(ln f) at this channel length, but it was not swept.

## 8. The `UNVALIDATED` label

In `2026-11-05-mc-margin.md` the label means the mismatch switch had not been checked in subthreshold. This record
checks it: the switch produces the model's own per-device spreads (sections 2–3), the oscillator's spread is that of one
identifiable device group (section 5), and it follows from the model by first-order physics (section 4). The label
should not stay on that meaning. Replace it, in living text that still carries it, with "validated against the PDK model
(issue #460); not validated against silicon". The dated records keep their wording unchanged.

## Reproduce

    python3 -I sim/subthreshold/mismatch/gen_mismatch.py --check          # the committed decks and requests
    python3 -I sim/subthreshold/mismatch/test_mismatch.py                  # generator, statistics, quoted spreads
    python3 -I sim/subthreshold/mismatch/analyze_mismatch.py               # every table above, from mismatch/runs/

Fleet invocation (not re-run by anything here), three `--batch-set` submissions with `--wait-for-capacity 7200
--capacity-retries 3`; the gated requests need a `klt` that ships the gated copy to the fleet (0.10.13.dev here; the
CI pin 0.10.9 refuses `monte_carlo.instances` on the batch backend and validates them on the local backend only):

    klt sim --batch-set sim/subthreshold/mismatch/requests/dev_mc_*.request.json --max-units-per-job 100 -o <dir>
    klt sim --batch-set sim/subthreshold/mismatch/requests/osc_mc_{full,header}_*.request.json --max-units-per-job 50 -o <dir>
    klt sim --batch-set sim/subthreshold/mismatch/requests/osc_mc_{pfet,nfet}_*.request.json \
        sim/subthreshold/mismatch/requests/osc_mc_control0_t27.request.json \
        sim/subthreshold/mismatch/requests/osc_mc_full_t27_step10n.request.json -o <dir>

## Tables

Verbatim output of `python3 -I sim/subthreshold/mismatch/analyze_mismatch.py` on the committed reports. `N` counts every
unit of a request, finished or `lost_shard`; `n` is the number of samples a spread rests on. "report missing" marks a
request the fleet never admitted. In the device tables `h042x2` / `p084x2` / `n042x2` read their threshold at twice the
reference current, one constant-current point per parallel copy.

```
**Earlier records at tt / 1.80 V, σ(ln f) recomputed from the committed reports with the same interval.** Nothing below rewrites them.

| bench | step, window | T °C | n | σ(ln f) [95 % CI] | ngspice |
|---|---|---|---|---|---|
| sim/subthreshold `osc_subth_tb.spice` | `5n 400u` | -40 | 30 | 0.2827 [0.2251, 0.3800] | 46 |
| sim/subthreshold `osc_subth_tb.spice` | `2n 80u` | 27 | 30 | 0.1341 [0.1068, 0.1803] | 46 |
| sim/subthreshold `osc_subth_tb.spice` | `0.2n 3u` | 125 | 30 | 0.0991 [0.0789, 0.1332] | 46 |
| sim/sensitivity `tb_osc_subth.spice` | `10n 500u` | 27 | 20 | 0.2042 [0.1553, 0.2982] | 46 |

**Devices, -40 °C** (`dev_mc_tm40`, N = 300, ngspice 47, jobs klt-sim-16bdf3681f76,klt-sim-987cf5e718ce). vth100n: Vgs at Id = 100 nA per parallel copy; vth1u: at 1 µA.

| device | what | σ(vth100n) mV [95 % CI] | mean vth100n V | σ(vth1u) mV | σ(ln I at 0.30 V) [95 % CI] | mean I(0.30 V) A | S mean (sd) mV/dec |
|---|---|---|---|---|---|---|---|
| h042 | header as wired: source at vdd (Vsb = 0) | 36.66 [33.39, 40.65] | 0.481 | 39.56 [36.03, 43.87] | 0.869 [0.791, 0.963] | 3.59e-09 | 77.8 (4.7) |
| h042x2 | header, two in parallel | 24.74 [22.53, 27.43] | 0.486 | 26.97 [24.56, 29.91] | 0.587 [0.534, 0.651] | 5.4e-09 | 76.6 (3.0) |
| h084 | header, W doubled | 23.55 [21.44, 26.11] | 0.434 | 25.03 [22.79, 27.75] | 0.564 [0.513, 0.625] | 7.08e-09 | 77.1 (3.0) |
| h042b09 | header, body-biased: Vsb 0.9 V, Vds 0.9 V | 46.61 [42.45, 51.69] | 0.649 | 48.84 [44.48, 54.16] | 1.627 [1.481, 1.804] | 2.02e-11 | 70.7 (16.7) |
| h042b13 | header, body-biased: Vsb 1.35 V, Vds 0.45 V | 52.45 [47.77, 58.17] | 0.728 | 54.97 [50.06, 60.96] | 1.721 [1.568, 1.909] | 1.58e-12 | 177.0 (239.5) |
| p084 | inverter and enable pfet | 22.33 [20.33, 24.76] | 0.669 | 21.97 [20.01, 24.36] | 0.480 [0.437, 0.532] | 1.56e-10 | 102.8 (5.6) |
| p084x2 | inverter pfet, two in parallel | 16.71 [15.22, 18.53] | 0.668 | 16.83 [15.33, 18.67] | 0.335 [0.305, 0.372] | 3.01e-10 | 103.0 (4.3) |
| p168 | inverter pfet, W doubled | 16.39 [14.93, 18.18] | 0.695 | 16.27 [14.81, 18.04] | 0.374 [0.341, 0.415] | 8.44e-11 | 90.9 (3.7) |
| n042 | inverter nfet | 25.77 [23.47, 28.57] | 0.651 | 19.68 [17.92, 21.82] | 1.120 [1.020, 1.242] | 1.61e-12 | 93.1 (21.5) |
| n042x2 | inverter nfet, two in parallel | 20.69 [18.84, 22.95] | 0.654 | 15.32 [13.95, 16.99] | 0.883 [0.804, 0.979] | 1.95e-12 | 94.7 (20.0) |
| n084 | enable nfet = inverter nfet with W doubled | 20.57 [18.73, 22.81] | 0.620 | 16.13 [14.69, 17.88] | 0.833 [0.759, 0.924] | 2.62e-12 | 78.4 (9.2) |

Area controls at -40 °C: σ(twice the area) / σ(once). Expected 1/√2 = 0.707 for every pair (each doubled device lands in a bin whose slopes are the same set).

| pair | σ ratio, vth100n [95 % CI] | σ ratio, ln I [95 % CI] |
|---|---|---|
| h042 → h042x2 | 0.675 [0.511, 0.891] | 0.676 [0.512, 0.892] |
| p084 → p084x2 | 0.748 [0.567, 0.988] | 0.698 [0.529, 0.922] |
| n042 → n042x2 | 0.803 [0.608, 1.060] | 0.788 [0.597, 1.040] |
| h042 → h084 | 0.642 [0.486, 0.848] | 0.649 [0.492, 0.857] |
| p084 → p168 | 0.734 [0.556, 0.969] | 0.779 [0.590, 1.029] |
| n042 → n084 | 0.798 [0.605, 1.054] | 0.744 [0.564, 0.982] |

**Devices, 27 °C** (`dev_mc_t27`, N = 300, ngspice 47, jobs klt-sim-3f713922dedb,klt-sim-81f4f7a1ae7e,klt-sim-ca2e5e9a76b4). vth100n: Vgs at Id = 100 nA per parallel copy; vth1u: at 1 µA.

| device | what | σ(vth100n) mV [95 % CI] | mean vth100n V | σ(vth1u) mV | σ(ln I at 0.30 V) [95 % CI] | mean I(0.30 V) A | S mean (sd) mV/dec |
|---|---|---|---|---|---|---|---|
| h042 | header as wired: source at vdd (Vsb = 0) | 36.23 [33.55, 39.39] | 0.355 | 39.08 [36.19, 42.49] | 0.586 [0.543, 0.637] | 4.92e-08 | 119.2 (7.8) |
| h042x2 | header, two in parallel | 25.94 [24.01, 28.20] | 0.358 | 28.09 [26.00, 30.53] | 0.421 [0.390, 0.458] | 8.73e-08 | 118.2 (5.5) |
| h084 | header, W doubled | 24.04 [22.26, 26.14] | 0.293 | 25.56 [23.67, 27.79] | 0.377 [0.349, 0.410] | 1.2e-07 | 123.2 (5.9) |
| h042b09 | header, body-biased: Vsb 0.9 V, Vds 0.9 V | 46.93 [43.45, 51.02] | 0.537 | 49.54 [45.87, 53.86] | 1.178 [1.091, 1.280] | 1.32e-09 | 81.2 (2.2) |
| h042b13 | header, body-biased: Vsb 1.35 V, Vds 0.45 V | 50.90 [47.12, 55.33] | 0.620 | 53.51 [49.54, 58.17] | 1.399 [1.295, 1.521] | 1.62e-10 | 76.8 (1.4) |
| p084 | inverter and enable pfet | 22.33 [20.68, 24.28] | 0.479 | 21.68 [20.08, 23.57] | 0.336 [0.311, 0.365] | 8.29e-09 | 153.4 (4.3) |
| p084x2 | inverter pfet, two in parallel | 17.41 [16.12, 18.93] | 0.477 | 17.31 [16.02, 18.82] | 0.254 [0.235, 0.276] | 1.66e-08 | 153.8 (3.3) |
| p168 | inverter pfet, W doubled | 16.90 [15.65, 18.37] | 0.490 | 16.55 [15.33, 17.99] | 0.259 [0.239, 0.281] | 6.97e-09 | 143.8 (3.8) |
| n042 | inverter nfet | 29.31 [27.14, 31.86] | 0.584 | 24.37 [22.57, 26.50] | 0.877 [0.812, 0.953] | 8.38e-11 | 84.1 (0.5) |
| n042x2 | inverter nfet, two in parallel | 22.67 [20.99, 24.64] | 0.587 | 18.80 [17.41, 20.44] | 0.677 [0.627, 0.736] | 1.27e-10 | 84.0 (0.4) |
| n084 | enable nfet = inverter nfet with W doubled | 21.80 [20.19, 23.70] | 0.551 | 18.74 [17.35, 20.37] | 0.638 [0.590, 0.693] | 1.52e-10 | 83.8 (0.3) |

Area controls at 27 °C: σ(twice the area) / σ(once). Expected 1/√2 = 0.707 for every pair (each doubled device lands in a bin whose slopes are the same set).

| pair | σ ratio, vth100n [95 % CI] | σ ratio, ln I [95 % CI] |
|---|---|---|
| h042 → h042x2 | 0.716 [0.571, 0.898] | 0.719 [0.573, 0.901] |
| p084 → p084x2 | 0.780 [0.621, 0.978] | 0.755 [0.602, 0.948] |
| n042 → n042x2 | 0.773 [0.617, 0.970] | 0.772 [0.616, 0.969] |
| h042 → h084 | 0.664 [0.529, 0.832] | 0.643 [0.513, 0.807] |
| p084 → p168 | 0.757 [0.603, 0.949] | 0.770 [0.614, 0.966] |
| n042 → n084 | 0.744 [0.593, 0.933] | 0.727 [0.580, 0.912] |

**Devices, 125 °C** (`dev_mc_t125`, N = 300, ngspice 47, jobs klt-sim-be503138b12e). vth100n: Vgs at Id = 100 nA per parallel copy; vth1u: at 1 µA.

| device | what | σ(vth100n) mV [95 % CI] | mean vth100n V | σ(vth1u) mV | σ(ln I at 0.30 V) [95 % CI] | mean I(0.30 V) A | S mean (sd) mV/dec |
|---|---|---|---|---|---|---|---|
| h042 | header as wired: source at vdd (Vsb = 0) | 35.35 [31.04, 41.07] | 0.185 | 38.06 [33.42, 44.21] | 0.354 [0.311, 0.411] | 3.85e-07 | 196.2 (14.9) |
| h042x2 | header, two in parallel | 28.22 [24.78, 32.78] | 0.184 | 30.16 [26.48, 35.03] | 0.283 [0.248, 0.329] | 7.68e-07 | 196.3 (11.8) |
| h084 | header, W doubled | 25.04 [21.98, 29.09] | 0.101 | 26.68 [23.43, 30.99] | 0.231 [0.203, 0.268] | 9.58e-07 | 217.7 (12.7) |
| h042b09 | header, body-biased: Vsb 0.9 V, Vds 0.9 V | 47.35 [41.57, 55.01] | 0.384 | 50.55 [44.38, 58.72] | 0.755 [0.663, 0.878] | 3.61e-08 | 125.0 (7.3) |
| h042b13 | header, body-biased: Vsb 1.35 V, Vds 0.45 V | 47.64 [41.82, 55.34] | 0.471 | 50.07 [43.96, 58.16] | 0.888 [0.780, 1.032] | 7.95e-09 | 110.3 (4.1) |
| p084 | inverter and enable pfet | 21.97 [19.29, 25.53] | 0.205 | 21.13 [18.55, 24.54] | 0.250 [0.219, 0.290] | 3.1e-07 | 197.6 (3.6) |
| p084x2 | inverter pfet, two in parallel | 18.89 [16.59, 21.95] | 0.202 | 18.42 [16.17, 21.40] | 0.216 [0.190, 0.251] | 6.38e-07 | 198.0 (2.6) |
| p168 | inverter pfet, W doubled | 17.64 [15.49, 20.50] | 0.196 | 17.19 [15.10, 19.97] | 0.203 [0.178, 0.236] | 3.41e-07 | 198.3 (2.1) |
| n042 | inverter nfet | 31.03 [27.24, 36.04] | 0.494 | 28.96 [25.43, 33.65] | 0.645 [0.567, 0.750] | 2.61e-09 | 111.9 (0.6) |
| n042x2 | inverter nfet, two in parallel | 22.70 [19.93, 26.36] | 0.494 | 21.15 [18.57, 24.57] | 0.473 [0.415, 0.549] | 4.79e-09 | 111.8 (0.4) |
| n084 | enable nfet = inverter nfet with W doubled | 21.61 [18.97, 25.10] | 0.456 | 20.10 [17.65, 23.35] | 0.450 [0.395, 0.523] | 4.89e-09 | 111.8 (0.4) |

Area controls at 125 °C: σ(twice the area) / σ(once). Expected 1/√2 = 0.707 for every pair (each doubled device lands in a bin whose slopes are the same set).

| pair | σ ratio, vth100n [95 % CI] | σ ratio, ln I [95 % CI] |
|---|---|---|
| h042 → h042x2 | 0.798 [0.538, 1.184] | 0.799 [0.539, 1.185] |
| p084 → p084x2 | 0.860 [0.580, 1.275] | 0.866 [0.584, 1.283] |
| n042 → n042x2 | 0.732 [0.493, 1.085] | 0.732 [0.494, 1.086] |
| h042 → h084 | 0.708 [0.478, 1.050] | 0.653 [0.440, 0.968] |
| p084 → p168 | 0.803 [0.541, 1.191] | 0.813 [0.549, 1.206] |
| n042 → n084 | 0.696 [0.470, 1.033] | 0.697 [0.470, 1.034] |

The model's own one-sigma terms for the oscillator's four geometries, `slope / sqrt(L·W·mult)` with L, W in µm, read from the
installed `sky130A` as `sim/pdk.json` resolves it. An edge geometry takes the bin it is the upper bound of.

| device | geometry | bin: L, W (µm) | σ(vth0) mV | σ(toxe)/toxe % | σ(voff) mV | σ(nfactor) |
|---|---|---|---|---|---|---|
| h042 | pfet_01v8_lvt W 0.42 L 0.5 | 0.35–0.5, 0.42–0.55 | 21.36 | 5.21 | 0.0 | 0.000 |
| h084 | pfet_01v8_lvt W 0.84 L 0.5 | 0.35–0.5, 0.55–1 | 15.10 | 3.69 | 0.0 | 0.000 |
| p084 | pfet_01v8 W 0.84 L 0.15 | 0.15–0.18, 0.64–0.84 | 20.72 | 1.82 | 0.0 | 0.282 |
| p168 | pfet_01v8 W 1.68 L 0.15 | 0.15–0.18, 1.65–1.68 | 14.65 | 1.28 | 0.0 | 0.199 |
| n042 | nfet_01v8 W 0.42 L 0.15 | 0.15–0.18, 0.39–0.42 | 13.37 | 1.37 | 27.9 | 0.000 |
| n084 | nfet_01v8 W 0.84 L 0.15 | 0.15–0.18, 0.74–0.84 | 9.45 | 0.97 | 19.7 | 0.000 |

**Oscillator, -40 °C, tt / 1.80 V** (`osc_flat_tb.spice`, `5n 400u`, f = 8 cycles between rising edges 3 and 11 of v(out) = 0.9 V;
f_avg is a later window of the same sample). σ(ln f) is over the samples that oscillated, with the chi-square 95 % interval for that n.

| run | randomised instances | N | n(f) | median f Hz | σ(ln f) [95 % CI] | σ(ln f_avg) [95 % CI] | s per sample | ngspice / jobs |
|---|---|---|---|---|---|---|---|---|
| full | all 46 MOSFETs | 100 | 50 | 8.065e+04 | 0.2825 [0.2360, 0.3520] | 0.2544 [0.2121, 0.3178] | 25 | 47 / klt-sim-3957a2db92a6 |
| header | 14 pfet_01v8_lvt headers | report missing | | | | | | | |
| pfet | 16 pfet_01v8 | 50 | 50 | 1.082e+05 | 0.0037 [0.0031, 0.0046] | 0.0041 [0.0034, 0.0051] | 26 | 47 / klt-sim-6f6645c24574 |
| nfet | 16 nfet_01v8 | report missing | | | | | | | |

Contributions at -40 °C, as σ²(ln f):

| σ² full [95 % CI] | σ² header | σ² pfet | σ² nfet | Σ groups | full − Σ | paired σ(ln f_full − ln f_header) |
| 0.07981 [0.05569, 0.12394] | not run | 0.00001 | not run | 0.00001 | +0.07980 |  |

**Oscillator, 27 °C, tt / 1.80 V** (`osc_flat_tb.spice`, `2n 80u`, f = 8 cycles between rising edges 3 and 11 of v(out) = 0.9 V;
f_avg is a later window of the same sample). σ(ln f) is over the samples that oscillated, with the chi-square 95 % interval for that n.

| run | randomised instances | N | n(f) | median f Hz | σ(ln f) [95 % CI] | σ(ln f_avg) [95 % CI] | s per sample | ngspice / jobs |
|---|---|---|---|---|---|---|---|---|
| full | all 46 MOSFETs | 100 | 50 | 1.499e+06 | 0.1757 [0.1468, 0.2190] | 0.1767 [0.1476, 0.2202] | 21 | 47 / klt-sim-40aec1e50121 |
| header | 14 pfet_01v8_lvt headers | 100 | 100 | 1.5e+06 | 0.1719 [0.1509, 0.1996] | 0.1724 [0.1514, 0.2003] | 21 | 47 / klt-sim-7995e79f1be6,klt-sim-d9cac0cf0b8a |
| pfet | 16 pfet_01v8 | report missing | | | | | | | |
| nfet | 16 nfet_01v8 | 50 | 50 | 1.7e+06 | 0.0084 [0.0070, 0.0104] | 0.0080 [0.0067, 0.0100] | 22 | 47 / klt-sim-8e53665299d5 |

Contributions at 27 °C, as σ²(ln f):

| σ² full [95 % CI] | σ² header | σ² pfet | σ² nfet | Σ groups | full − Σ | paired σ(ln f_full − ln f_header) |
| 0.03089 [0.02155, 0.04796] | 0.02954 | not run | 0.00007 | 0.02961 | +0.00128 | 0.0157 [0.0131, 0.0196] (n = 50) |

**Oscillator, 125 °C, tt / 1.80 V** (`osc_flat_tb.spice`, `0.2n 3u`, f = 8 cycles between rising edges 3 and 11 of v(out) = 0.9 V;
f_avg is a later window of the same sample). σ(ln f) is over the samples that oscillated, with the chi-square 95 % interval for that n.

| run | randomised instances | N | n(f) | median f Hz | σ(ln f) [95 % CI] | σ(ln f_avg) [95 % CI] | s per sample | ngspice / jobs |
|---|---|---|---|---|---|---|---|---|
| full | all 46 MOSFETs | 100 | 50 | 1.198e+07 | 0.1007 [0.0841, 0.1255] | 0.0979 [0.0816, 0.1223] | 15 | 47 / klt-sim-17f0092a760e |
| header | 14 pfet_01v8_lvt headers | 100 | 50 | 1.197e+07 | 0.0938 [0.0783, 0.1169] | 0.0892 [0.0744, 0.1115] | 15 | 47 / klt-sim-451989a9fb91 |
| pfet | 16 pfet_01v8 | report missing | | | | | | | |
| nfet | 16 nfet_01v8 | report missing | | | | | | | |

Contributions at 125 °C, as σ²(ln f):

| σ² full [95 % CI] | σ² header | σ² pfet | σ² nfet | Σ groups | full − Σ | paired σ(ln f_full − ln f_header) |
| 0.01013 [0.00707, 0.01574] | 0.00879 | not run | not run | 0.00879 | +0.00134 | n/a (n = 0) |

**device control** (`dev_mc_control0`, `mismatch_scale 0`, 5 samples, ngspice 47, job klt-sim-2a46fbda32b2): the largest number of distinct values over any measurement is 1, so the spread is exactly zero: PASS.

**oscillator control** (`osc_mc_control0_t27`, `mismatch_scale 0`): report missing.

**Step check, 27 °C**: report missing.

**First-order prediction.** The header is wired source-at-vdd, so its in-circuit bias is Vsb = 0 and |Vsg| = 0.30 V, the `h042` probe.
Linear: σ(ln f) = σ(ln I) / √14. Lognormal sum: σ of ln(Σ of 14 iid lognormal delays with that σ, 100 000 draws).

| T °C | σ(ln I) h042 [95 % CI] | linear σ/√14 | lognormal sum | measured, header-only [95 % CI] | measured, full [95 % CI] | full / linear |
|---|---|---|---|---|---|---|
| -40 | report missing | | | | | |
| 27 | 0.5862 [0.5428, 0.6373] | 0.1567 | 0.1683 | 0.1719 [0.1509, 0.1996] | 0.1757 [0.1468, 0.2190] | 1.12 |
| 125 | 0.3540 [0.3108, 0.4113] | 0.0946 | 0.0969 | 0.0938 [0.0783, 0.1169] | 0.1007 [0.0841, 0.1255] | 1.06 |

Bias dependence of the same header: σ(ln I at 0.30 V) at Vsb 0.9 V / Vds 0.9 V and at Vsb 1.35 V / Vds 0.45 V, for reference only.

| T °C | h042b09 | h042b13 |
|---|---|---|
| -40 | 1.6266 [1.4813, 1.8038] | 1.7215 [1.5677, 1.9090] |
| 27 | 1.1778 [1.0905, 1.2805] | 1.3991 [1.2954, 1.5210] |
| 125 | 0.7555 [0.6633, 0.8776] | 0.8880 [0.7797, 1.0316] |
```
