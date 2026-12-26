# 2026-12-26 — off-grid interpolation error of rows 3 and 4 at ss and ff on the 12-point truth set (issue #462)

**SIMULATED. Schematic-level netlists (`design/osc_bank/`), ss and ff corners, nominal runs with no Monte
Carlo, no layout or parasitics; ngspice-47 on the `klt sim` batch fleet, sky130A. Nothing measured. No estimate
accuracy is quoted.** This record extends the tt set of `2026-12-25-offgrid-tt.md` / `2026-12-26-offgrid-tt.md`
to the two extreme corners, under the rule fixed with the plan: ss and ff are run only if the tt interpolation
error is a visible part of the row 3 or row 4 budget, taken as more than one search step (2 mV, 0.5 °C). It is
(6 mV and 2.5 °C), so they were run. Rows 3 and 4 keep their recorded FAIL verdicts
(`2026-11-05-rows1-4.md`); those are graded with noise on the 3×3 grid and nothing here re-grades them.

What this record measures, with no reading noise: at ss and ff, how far the estimators of `sim/solve/solve.py`
land between the grid points they are built from. For row 3 the model is each corner's own quadratic in V, so
this is that corner's interpolation error. For row 4 the model is the tt temperature-response surface for every
die, so the off-grid residual at ss and ff is a **combined corner-model and interpolation error**: it is not
separated here, and nothing below is attributed to one term or the other except where a same-corner grid
comparison exists and is named.

## 1. What ran

Testbenches `sim/sensitivity/osc/tb_osc_<osc>.spice`; requests `sim/sensitivity/requests/offgrid_{ss,ff}_<osc>.json`
(the same 12 points and 1.80 V / 27 °C control cell as the tt requests, same `tran` settings and window as the
matching `grid_<osc>.json`). Reports are committed as
`sim/sensitivity/records/reports/offgrid_{ss,ff}_osc_<osc>.json.gz`. 130 units requested; 117 ran and passed,
13 (ff `osc_nmos`) were still queued for fleet capacity when this record was closed (section 9).

| Corner | Oscillator | tran | Units pass / total | Fleet job | Instance | Submitted (UTC) | Launched (UTC) | Job elapsed (s) | Capacity wait |
|---|---|---|---|---|---|---|---|---|---|
| ss | osc_hd | `10p 300n` | 13 / 13 | `klt-sim-8282beaa839a` | m6i.4xlarge | 12-26 13:34 | 12-26 13:44 | 53 | 4 attempts, 386 s |
| ss | osc_nmos | `20p 800n` | 13 / 13 | `klt-sim-b8d05657b037` | m6i.4xlarge | 12-26 13:34 | 12-26 13:38 | 61 | 2 attempts, 51 s |
| ss | osc_pmos | `50p 2.5u` | 13 / 13 | `klt-sim-e5ba17fd1310` | m6i.4xlarge | 12-26 13:34 | 12-26 14:33 | 68 | 10 attempts, 3176 s |
| ss | osc_wire | `50p 2.5u` | 13 / 13 | `klt-sim-73e84753798b` | m6i.4xlarge | 12-26 13:34 | 12-26 13:38 | 71 | 1 attempt, 19 s |
| ss | osc_subth | `20n 2m` | 13 / 13 | `klt-sim-ff0400ee2f85` | m6i.4xlarge | 12-26 13:34 | 12-26 13:58 | 278 | 6 attempts, 1143 s |
| ff | osc_hd | `10p 300n` | 13 / 13 | `klt-sim-fe15532a6418` | m6i.4xlarge | 12-26 13:34 | 12-26 13:49 | 60 | 5 attempts, 643 s |
| ff | osc_nmos | `20p 800n` | not run | `klt-sim-c6d84e6d9886` | — | 12-26 13:34 | pending at 15:00 UTC, 13 capacity attempts | — | — |
| ff | osc_pmos | `50p 2.5u` | 13 / 13 | `klt-sim-b986a566953a` | m6i.4xlarge | 12-26 13:34 | 12-26 13:40 | 73 | 3 attempts, 149 s |
| ff | osc_wire | `50p 2.5u` | 13 / 13 | `klt-sim-598bab2fcb76` | m6i.4xlarge | 12-26 13:34 | 12-26 14:31 | 72 | 10 attempts, 3065 s |
| ff | osc_subth | `20n 2m` | 13 / 13 | `klt-sim-e4234d4c8b39` | m6i.4xlarge | 12-26 13:34 | 12-26 13:51 | 2270 | 5 attempts, 799 s |

Points per oscillator: the four cell centres (1.71 and 1.89 V by −6.5 and 76 °C), the two midpoints of the
1.80 V line (−6.5 and 76 °C), and off-grid V at the grid temperatures (1.71 and 1.89 V by −40, 27 and 125 °C),
plus the control cell 1.80 V / 27 °C. Frequency is `analyze.freq_from_crossings` of the rising mid-rail crossings
of `v(out)` (skip 3 edges, at least 5 cycles), as for the grid.

**Model side**: the ten reports the rows 1-4 record pins,
`sim/sensitivity/records/reports/grid_osc_{hd,nmos,pmos,wire,subth}.json.gz` and
`mc_osc_{hd,nmos,pmos,wire,subth}.json.gz` (2026-11-05; worker PDK c6d73a35, ngspice-46). Row 3's model is the
per-corner quadratic in V at each grid temperature, searched jointly over corner and V with the corner unknown.
Row 4's model is the tt tensor-product quadratic of ln f(V,T) − ln f(1.8, 27), and the die is calibrated on
**its own corner's** 1.80 V / 27 °C grid reading (`solve.row4`'s rule), used for both the calibrated response and
its weight. A hermetic test (`test_offgrid.py`, `NonTtCorner`) fails if the tt reading is substituted for it.

**Environment, reported**: every truth report comes from a fleet worker reporting PDK f6eeac7d and ngspice-47,
where the grid reports were produced under c6d73a35 and ngspice-46. The JSON carries both sides
(`environment`, `consistent: false`). The control cells below reproduce the recorded grid frequencies exactly
on eight of the nine (oscillator, corner) pairs that ran, which is the direct evidence that the difference does not reach
those frequencies. The ninth, ss `osc_subth`, misses tolerance (section 2).

## 2. Control: the grid cell 1.80 V / 27 °C, re-run at each corner

SIMULATED, each corner, each oscillator's own testbench. Tolerance fixed before the runs: |Δ ln f| ≤ 0.001.

| Oscillator | ss: f grid (MHz) | ss: f new (MHz) | ss: Δ ln f | ss within tol. | ff: f grid (MHz) | ff: f new (MHz) | ff: Δ ln f | ff within tol. |
|---|---|---|---|---|---|---|---|---|
| osc_hd | 426.438 | 426.438 | +0.00e+00 | yes | 884.410 | 884.410 | +0.00e+00 | yes |
| osc_nmos | 158.994 | 158.994 | +0.00e+00 | yes | — | — | — | not run |
| osc_pmos | 55.9515 | 55.9515 | +0.00e+00 | yes | 106.223 | 106.223 | +0.00e+00 | yes |
| osc_wire | 62.7390 | 62.7390 | +0.00e+00 | yes | 88.1901 | 88.1901 | +0.00e+00 | yes |
| osc_subth | 0.197996 | 0.200687 | **+1.35e-02** | **no** | 9.83468 | 9.83468 | +0.00e+00 | yes |

- **ff: the four oscillators that ran are all within tolerance**; `osc_nmos` was not run (section 9), so its
  control is missing and `offgrid.py` exits 2 on the ff set for that alone, not because a control failed.
- **ss: four of five within tolerance; `osc_subth` is out of tolerance** (Δ ln f = +0.0135, thirteen times the
  tolerance). Every ss estimate whose oscillator set includes `osc_subth` is therefore **unvalidated**: it is
  computed and recorded, and carries `unvalidated: ["osc_subth"]` in the JSON. That is every ss row 4 point
  except 1.71 V / −40 °C (where the ring gave no frequency and is not in the set) and the four ss row 3 points at
  27 and 125 °C. The four ss row 3 estimates at 27 and 125 °C that carry it are marked so in section 5; the
  −40 °C ones (set hd, pmos) are not affected. `offgrid.py` exits 2 on the ss set for that one control.

What differs in the ss `osc_subth` control: the ring oscillates irregularly there. In the 2026-11-05 grid run the
successive periods at this cell run 2.4 µs, 4.8 µs, 26 ns, 4.7 µs … 5.8 µs, 6.1 µs, 5.4 µs, and the run ends
window-limited at 398 crossings; the re-run ends cap-limited at 400 crossings with a different start-up. The mean
frequency over the window is not a stationary quantity for this cell. The two crossing histories establish that
the control missed tolerance. They do not attribute the miss to the oscillator alone: the two runs also differ in
fleet image (PDK stamp and ngspice build, section 1), and no comparison holding the environment fixed was run.
The same ring's tt and ff cells reproduce exactly. This is the ring whose mismatch σ(ln f) = 0.27 is recorded as
unvalidated.

The row 4 estimator gives `osc_subth` a very small weight on that σ (displayed as 0.0 %), but not zero. Re-running
`row4_point` on the committed ss reports with the ring left out moves nine of the twelve estimates by 0.5 to
1.0 °C (for example 1.71 V / −6.5 °C: 14.5 → 15.5 °C); the other three do not change. The unvalidated input
therefore does reach the ss row 4 numbers, and the per-estimate flags stay.

The control cell fed to the row 4 estimator (bank hd, pmos, wire, subth) gives dT = +0.0 °C at both corners; the
recorded in-sample tt value at this cell is 0.0 °C, and at ff the recorded noise-free value at the die's own
calibration cell is also 0.0 °C, so this is the run-to-run offset of the fleet jobs in °C. (The ss control
through row 4 carries the `osc_subth` flag.)

## 3. Simulated against interpolated ln f, per oscillator

SIMULATED, per-oscillator testbench. Error = model − simulated in ln f, written as log points (lp = 100 × Δ ln f). A log point is not a percentage of
frequency when the difference is large: the relative frequency error is 100 × expm1(Δ ln f), so −294.6 lp is a
model frequency 94.8 % below the simulated one.
Row 3 has no model at a
temperature that is not a grid temperature; row 4 has no model for `osc_nmos` (no tt surface in the pinned grid).
The row 4 model at ss and ff is the die's own calibration reading plus the tt surface's delta, so the row 4
error here is the corner-model error combined with interpolation.

### ss

| Point | Osc | Edges | Unit status | ln f simulated | ln f row 3 model | ln f row 4 model | Row 3 err | Row 4 err |
|---|---|---|---|---|---|---|---|---|
| 1.71 V / -6.5 °C | hd | 111 | pass | 19.7368 | — | 19.7620 | — | +2.521 lp |
| 1.71 V / -6.5 °C | nmos | 122 | pass | 18.8510 | — | — | — | — |
| 1.71 V / -6.5 °C | pmos | 112 | pass | 17.6232 | — | 17.6514 | — | +2.824 lp |
| 1.71 V / -6.5 °C | wire | 147 | pass | 17.8923 | — | 17.9188 | — | +2.642 lp |
| 1.71 V / -6.5 °C | subth | 39 | pass | 9.8976 | — | 10.5004 | — | +60.275 lp |
| 1.71 V / 76 °C | hd | 113 | pass | 19.7590 | — | 19.7795 | — | +2.050 lp |
| 1.71 V / 76 °C | nmos | 104 | pass | 18.6897 | — | — | — | — |
| 1.71 V / 76 °C | pmos | 121 | pass | 17.7004 | — | 17.7425 | — | +4.206 lp |
| 1.71 V / 76 °C | wire | 141 | pass | 17.8504 | — | 17.8355 | — | -1.494 lp |
| 1.71 V / 76 °C | subth | 400 | pass | 13.8735 | — | 12.9862 | — | -88.734 lp |
| 1.89 V / -6.5 °C | hd | 142 | pass | 19.9823 | — | 19.9661 | — | -1.621 lp |
| 1.89 V / -6.5 °C | nmos | 151 | pass | 19.0594 | — | — | — | — |
| 1.89 V / -6.5 °C | pmos | 158 | pass | 17.9665 | — | 17.9831 | — | +1.666 lp |
| 1.89 V / -6.5 °C | wire | 173 | pass | 18.0548 | — | 18.0632 | — | +0.837 lp |
| 1.89 V / -6.5 °C | subth | 87 | pass | 10.6710 | — | 11.3869 | — | +71.589 lp |
| 1.89 V / 76 °C | hd | 140 | pass | 19.9660 | — | 19.9498 | — | -1.611 lp |
| 1.89 V / 76 °C | nmos | 125 | pass | 18.8763 | — | — | — | — |
| 1.89 V / 76 °C | pmos | 165 | pass | 18.0104 | — | 18.0085 | — | -0.185 lp |
| 1.89 V / 76 °C | wire | 160 | pass | 17.9777 | — | 17.9446 | — | -3.312 lp |
| 1.89 V / 76 °C | subth | 400 | pass | 14.5099 | — | 13.6126 | — | -89.730 lp |
| 1.80 V / -6.5 °C | hd | 127 | pass | 19.8689 | — | 19.8712 | — | +0.234 lp |
| 1.80 V / -6.5 °C | nmos | 137 | pass | 18.9615 | — | — | — | — |
| 1.80 V / -6.5 °C | pmos | 136 | pass | 17.8194 | — | 17.8268 | — | +0.735 lp |
| 1.80 V / -6.5 °C | wire | 160 | pass | 17.9792 | — | 17.9964 | — | +1.719 lp |
| 1.80 V / -6.5 °C | subth | 58 | pass | 10.2841 | — | 10.8942 | — | +61.005 lp |
| 1.80 V / 76 °C | hd | 127 | pass | 19.8694 | — | 19.8699 | — | +0.054 lp |
| 1.80 V / 76 °C | nmos | 115 | pass | 18.7881 | — | — | — | — |
| 1.80 V / 76 °C | pmos | 143 | pass | 17.8668 | — | 17.8808 | — | +1.402 lp |
| 1.80 V / 76 °C | wire | 151 | pass | 17.9188 | — | 17.8947 | — | -2.411 lp |
| 1.80 V / 76 °C | subth | 400 | pass | 14.1439 | — | 13.2079 | — | -93.604 lp |
| 1.71 V / -40 °C | hd | 109 | pass | 19.7200 | 19.7171 | 19.7515 | -0.290 lp | +3.145 lp |
| 1.71 V / -40 °C | nmos | 133 | pass | 18.9341 | 18.9329 | — | -0.126 lp | — |
| 1.71 V / -40 °C | pmos | 109 | pass | 17.5989 | 17.5947 | 17.6279 | -0.421 lp | +2.897 lp |
| 1.71 V / -40 °C | wire | 149 | pass | 17.9095 | 17.9079 | 17.9538 | -0.168 lp | +4.424 lp |
| 1.71 V / -40 °C | subth | 3 | pass | — | — | 8.6411 | — | — |
| 1.71 V / 27 °C | hd | 112 | pass | 19.7485 | 19.7466 | 19.7706 | -0.189 lp | +2.204 lp |
| 1.71 V / 27 °C | nmos | 114 | pass | 18.7785 | 18.7779 | — | -0.062 lp | — |
| 1.71 V / 27 °C | pmos | 116 | pass | 17.6599 | 17.6593 | 17.6827 | -0.060 lp | +2.285 lp |
| 1.71 V / 27 °C | wire | 144 | pass | 17.8755 | 17.8746 | 17.8844 | -0.092 lp | +0.896 lp |
| 1.71 V / 27 °C | subth | 247 | pass | 11.7227 | 11.7885 | 11.8688 | +6.583 lp | +14.607 lp |
| 1.71 V / 125 °C | hd | 114 | pass | 19.7642 | 19.7631 | 19.7844 | -0.108 lp | +2.014 lp |
| 1.71 V / 125 °C | nmos | 97 | pass | 18.6191 | 18.6184 | — | -0.068 lp | — |
| 1.71 V / 125 °C | pmos | 129 | pass | 17.7670 | 17.7599 | 17.8188 | -0.714 lp | +5.180 lp |
| 1.71 V / 125 °C | wire | 137 | pass | 17.8218 | 17.8212 | 17.7880 | -0.061 lp | -3.380 lp |
| 1.71 V / 125 °C | subth | 400 | pass | 15.9945 | 15.8744 | 13.0534 | -12.012 lp | -294.112 lp |
| 1.89 V / -40 °C | hd | 142 | pass | 19.9858 | 19.9892 | 19.9729 | +0.347 lp | -1.286 lp |
| 1.89 V / -40 °C | nmos | 165 | pass | 19.1514 | 19.1528 | — | +0.146 lp | — |
| 1.89 V / -40 °C | pmos | 161 | pass | 17.9825 | 18.0066 | 17.9899 | +2.411 lp | +0.740 lp |
| 1.89 V / -40 °C | wire | 179 | pass | 18.0887 | 18.0901 | 18.1130 | +0.139 lp | +2.426 lp |
| 1.89 V / -40 °C | subth | 9 | pass | 8.4760 | — | 9.5447 | — | +106.875 lp |
| 1.89 V / 27 °C | hd | 141 | pass | 19.9769 | 19.9787 | 19.9594 | +0.185 lp | -1.748 lp |
| 1.89 V / 27 °C | nmos | 139 | pass | 18.9782 | 18.9793 | — | +0.108 lp | — |
| 1.89 V / 27 °C | pmos | 158 | pass | 17.9664 | 17.9997 | 17.9862 | +3.332 lp | +1.981 lp |
| 1.89 V / 27 °C | wire | 167 | pass | 18.0231 | 18.0240 | 18.0143 | +0.091 lp | -0.882 lp |
| 1.89 V / 27 °C | subth | 400 | pass | 12.5410 | 12.5833 | 12.6871 | +4.233 lp | +14.606 lp |
| 1.89 V / 125 °C | hd | 138 | pass | 19.9530 | 19.9540 | 19.9405 | +0.097 lp | -1.248 lp |
| 1.89 V / 125 °C | nmos | 115 | pass | 18.7922 | 18.7929 | — | +0.077 lp | — |
| 1.89 V / 125 °C | pmos | 169 | pass | 18.0310 | 18.0308 | 18.0519 | -0.019 lp | +2.088 lp |
| 1.89 V / 125 °C | wire | 152 | pass | 17.9290 | 17.9297 | 17.8770 | +0.063 lp | -5.199 lp |
| 1.89 V / 125 °C | subth | 400 | pass | 16.3247 | 16.2540 | 13.3786 | -7.070 lp | -294.614 lp |

Largest |error| at ss: row 3 model 12.01 lp, row 4 model 294.61 lp.

Per oscillator at ss, error in lp: osc_hd row 3 −0.29 to 0.35, row 4 −1.75 to 3.15; osc_nmos row 3 −0.13 to
0.15 (no row 4 model); osc_pmos row 3 −0.71 to 3.33, row 4 −0.19 to 5.18; osc_wire row 3 −0.17 to 0.14, row 4
−5.20 to 4.42; osc_subth row 3 −12.01 to 6.58, row 4 −294.61 to 106.87.

### ff

| Point | Osc | Edges | Unit status | ln f simulated | ln f row 3 model | ln f row 4 model | Row 3 err | Row 4 err |
|---|---|---|---|---|---|---|---|---|
| 1.71 V / -6.5 °C | hd | 241 | pass | 20.5082 | — | 20.4915 | — | -1.670 lp |
| 1.71 V / -6.5 °C | nmos | 0 | not in the reports | — | — | — | — | — |
| 1.71 V / -6.5 °C | pmos | 225 | pass | 18.3186 | — | 18.2925 | — | -2.612 lp |
| 1.71 V / -6.5 °C | wire | 218 | pass | 18.2857 | — | 18.2593 | — | -2.641 lp |
| 1.71 V / -6.5 °C | subth | 400 | pass | 15.6633 | — | 14.4058 | — | -125.749 lp |
| 1.71 V / 76 °C | hd | 245 | pass | 20.5269 | — | 20.5090 | — | -1.792 lp |
| 1.71 V / 76 °C | nmos | 0 | not in the reports | — | — | — | — | — |
| 1.71 V / 76 °C | pmos | 251 | pass | 18.4252 | — | 18.3835 | — | -4.167 lp |
| 1.71 V / 76 °C | wire | 194 | pass | 18.1682 | — | 18.1760 | — | +0.777 lp |
| 1.71 V / 76 °C | subth | 400 | pass | 17.4197 | — | 16.8916 | — | -52.810 lp |
| 1.89 V / -6.5 °C | hd | 284 | pass | 20.6720 | — | 20.6955 | — | +2.350 lp |
| 1.89 V / -6.5 °C | nmos | 0 | not in the reports | — | — | — | — | — |
| 1.89 V / -6.5 °C | pmos | 314 | pass | 18.6501 | — | 18.6242 | — | -2.592 lp |
| 1.89 V / -6.5 °C | wire | 246 | pass | 18.4054 | — | 18.4037 | — | -0.168 lp |
| 1.89 V / -6.5 °C | subth | 400 | pass | 15.5579 | — | 15.2923 | — | -26.558 lp |
| 1.89 V / 76 °C | hd | 280 | pass | 20.6608 | — | 20.6793 | — | +1.848 lp |
| 1.89 V / 76 °C | nmos | 0 | not in the reports | — | — | — | — | — |
| 1.89 V / 76 °C | pmos | 316 | pass | 18.6569 | — | 18.6496 | — | -0.729 lp |
| 1.89 V / 76 °C | wire | 210 | pass | 18.2508 | — | 18.2851 | — | +3.438 lp |
| 1.89 V / 76 °C | subth | 400 | pass | 18.4079 | — | 17.5180 | — | -88.992 lp |
| 1.80 V / -6.5 °C | hd | 263 | pass | 20.5974 | — | 20.6006 | — | +0.328 lp |
| 1.80 V / -6.5 °C | nmos | 0 | not in the reports | — | — | — | — | — |
| 1.80 V / -6.5 °C | pmos | 263 | pass | 18.4729 | — | 18.4678 | — | -0.507 lp |
| 1.80 V / -6.5 °C | wire | 233 | pass | 18.3510 | — | 18.3369 | — | -1.406 lp |
| 1.80 V / -6.5 °C | subth | 400 | pass | 15.4170 | — | 14.7996 | — | -61.734 lp |
| 1.80 V / 76 °C | hd | 264 | pass | 20.5993 | — | 20.5994 | — | +0.003 lp |
| 1.80 V / 76 °C | nmos | 0 | not in the reports | — | — | — | — | — |
| 1.80 V / 76 °C | pmos | 282 | pass | 18.5442 | — | 18.5219 | — | -2.233 lp |
| 1.80 V / 76 °C | wire | 203 | pass | 18.2137 | — | 18.2352 | — | +2.151 lp |
| 1.80 V / 76 °C | subth | 400 | pass | 18.0704 | — | 17.1133 | — | -95.704 lp |
| 1.71 V / -40 °C | hd | 239 | pass | 20.5001 | 20.4959 | 20.4809 | -0.419 lp | -1.918 lp |
| 1.71 V / -40 °C | nmos | 0 | not in the reports | — | 19.5352 | — | — | — |
| 1.71 V / -40 °C | pmos | 220 | pass | 18.2942 | 18.2841 | 18.2690 | -1.015 lp | -2.526 lp |
| 1.71 V / -40 °C | wire | 229 | pass | 18.3362 | 18.3359 | 18.2943 | -0.036 lp | -4.195 lp |
| 1.71 V / -40 °C | subth | 400 | pass | 14.3261 | 14.3315 | 12.5465 | +0.538 lp | -177.964 lp |
| 1.71 V / 27 °C | hd | 242 | pass | 20.5146 | 20.5207 | 20.5000 | +0.616 lp | -1.455 lp |
| 1.71 V / 27 °C | nmos | 0 | not in the reports | — | 19.4191 | — | — | — |
| 1.71 V / 27 °C | pmos | 227 | pass | 18.3277 | 18.3426 | 18.3238 | +1.494 lp | -0.389 lp |
| 1.71 V / 27 °C | wire | 208 | pass | 18.2380 | 18.2372 | 18.2249 | -0.070 lp | -1.300 lp |
| 1.71 V / 27 °C | subth | 400 | pass | 15.8690 | 15.9600 | 15.7742 | +9.103 lp | -9.479 lp |
| 1.71 V / 125 °C | hd | 246 | pass | 20.5297 | 20.5295 | 20.5138 | -0.017 lp | -1.588 lp |
| 1.71 V / 125 °C | nmos | 0 | not in the reports | — | 19.2946 | — | — | — |
| 1.71 V / 125 °C | pmos | 263 | pass | 18.4728 | 18.4684 | 18.4599 | -0.434 lp | -1.287 lp |
| 1.71 V / 125 °C | wire | 180 | pass | 18.0955 | 18.0948 | 18.1285 | -0.073 lp | +3.296 lp |
| 1.71 V / 125 °C | subth | 400 | pass | 17.9149 | 18.1458 | 16.9588 | +23.090 lp | -95.608 lp |
| 1.89 V / -40 °C | hd | 284 | pass | 20.6725 | 20.6742 | 20.7023 | +0.170 lp | +2.983 lp |
| 1.89 V / -40 °C | nmos | 0 | not in the reports | — | 19.6918 | — | — | — |
| 1.89 V / -40 °C | pmos | 307 | pass | 18.6290 | 18.6103 | 18.6309 | -1.872 lp | +0.192 lp |
| 1.89 V / -40 °C | wire | 263 | pass | 18.4719 | 18.4719 | 18.4535 | +0.003 lp | -1.838 lp |
| 1.89 V / -40 °C | subth | 400 | pass | 14.8170 | 14.7778 | 13.4502 | -3.925 lp | -136.685 lp |
| 1.89 V / 27 °C | hd | 283 | pass | 20.6689 | 20.6697 | 20.6889 | +0.084 lp | +1.995 lp |
| 1.89 V / 27 °C | nmos | 0 | not in the reports | — | 19.5654 | — | — | — |
| 1.89 V / 27 °C | pmos | 314 | pass | 18.6504 | 18.6049 | 18.6273 | -4.547 lp | -2.312 lp |
| 1.89 V / 27 °C | wire | 230 | pass | 18.3416 | 18.3424 | 18.3548 | +0.077 lp | +1.317 lp |
| 1.89 V / 27 °C | subth | 400 | pass | 16.1695 | 16.3014 | 16.5925 | +13.188 lp | +42.294 lp |
| 1.89 V / 125 °C | hd | 277 | pass | 20.6495 | 20.6502 | 20.6700 | +0.063 lp | +2.046 lp |
| 1.89 V / 125 °C | nmos | 0 | not in the reports | — | 19.4238 | — | — | — |
| 1.89 V / 125 °C | pmos | 318 | pass | 18.6628 | 18.6923 | 18.6929 | +2.946 lp | +3.010 lp |
| 1.89 V / 125 °C | wire | 192 | pass | 18.1613 | 18.1620 | 18.2176 | +0.072 lp | +5.624 lp |
| 1.89 V / 125 °C | subth | 400 | pass | 18.7847 | 18.7543 | 17.2840 | -3.044 lp | -150.075 lp |

Largest |error| at ff: row 3 model 23.09 lp, row 4 model 177.96 lp.

Per oscillator at ff, error in lp: osc_hd row 3 −0.42 to 0.62, row 4 −1.92 to 2.98; osc_nmos — (no row 4
model); osc_pmos row 3 −4.55 to 2.95, row 4 −4.17 to 3.01; osc_wire row 3 −0.07 to 0.08, row 4 −4.19 to 5.62;
osc_subth row 3 −3.92 to 23.09, row 4 −177.96 to 42.29.

Reading the two tables together: the three rings that carry the estimates (`osc_hd`, `osc_wire`, and `osc_pmos`
to a lesser degree) are interpolated in V (row 3 model) to within 0.4 / 0.2 / 3.3 lp at ss and 0.6 / 0.1 / 4.5 lp
at ff. Their row 4 residuals are larger than at tt (−1.9 to +3.2 lp for `osc_hd`, −5.2 to +5.6 lp for
`osc_wire`, against at most 0.4 and 0.3 lp at tt). Those ss and ff residuals combine the departure of the die's
temperature response from the tt surface with interpolation, and this set does not separate the two. The
`osc_subth` row 4 residual spans −295 to +107 lp at ss and −178 to +43 lp at ff, against −22 to +55 lp at tt.

## 4. Noise-free dT: row 4 (T solved, V known) at each point

SIMULATED, no noise added to the simulated frequencies. The estimators' own weights are kept (reading noise =
counter quantization at the simulated frequency + the pooled mismatch σ(ln f)), on the 0.5 °C search grid. The
oscillator set is row 4's bank, the oscillators with a complete tt surface (hd, pmos, wire, subth), minus any
without a frequency at that point.

| Point | ss: set | ss: T est. (°C) | ss: dT (°C) | ff: set | ff: T est. (°C) | ff: dT (°C) |
|---|---|---|---|---|---|---|
| 1.71 V / -6.5 °C | hd, pmos, wire, subth † | 14.5 | +21.0 | hd, pmos, wire, subth | -26 | -19.5 |
| 1.71 V / 76 °C | hd, pmos, wire, subth † | 59.5 | -16.5 | hd, pmos, wire, subth | 86.5 | +10.5 |
| 1.89 V / -6.5 °C | hd, pmos, wire, subth † | -1.5 | +5.0 | hd, pmos, wire, subth | -7 | -0.5 |
| 1.89 V / 76 °C | hd, pmos, wire, subth † | 53 | -23.0 | hd, pmos, wire, subth | 100.5 | **+24.5** |
| 1.80 V / -6.5 °C | hd, pmos, wire, subth † | 6 | +12.5 | hd, pmos, wire, subth | -16.5 | -10.0 |
| 1.80 V / 76 °C | hd, pmos, wire, subth † | 56.5 | -19.5 | hd, pmos, wire, subth | 94 | +18.0 |
| 1.71 V / -40 °C | hd, pmos, wire (reduced) | -2 | **+38.0** | hd, pmos, wire, subth | -45 | -5.0 |
| 1.71 V / 27 °C | hd, pmos, wire, subth † | 33 | +6.0 | hd, pmos, wire, subth | 16 | -11.0 |
| 1.71 V / 125 °C | hd, pmos, wire, subth † | 90.5 | -34.5 | hd, pmos, wire, subth | 130 | +5.0 |
| 1.89 V / -40 °C | hd, pmos, wire, subth † | -24.5 | +15.5 | hd, pmos, wire, subth | -45 | -5.0 |
| 1.89 V / 27 °C | hd, pmos, wire, subth † | 20.5 | -6.5 | hd, pmos, wire, subth | 36.5 | +9.5 |
| 1.89 V / 125 °C | hd, pmos, wire, subth † | 87.5 | -37.5 | hd, pmos, wire, subth | 130 | +5.0 |

† unvalidated: `osc_subth`'s ss control is out of tolerance (section 2). Twelve of twelve points gradable at
each corner.

Worst |dT|: **ss +38.0 °C** at 1.71 V / −40 °C (reduced set hd, pmos, wire), **ff +24.5 °C** at 1.89 V / 76 °C.

- **ss row 4 grid baseline: unavailable.** The pinned rows 1-4 record marks ss row 4 `gradable: false`, because
  `osc_subth` has no ss frequencies at 1.62 and 1.80 V / −40 °C in the grid, so there is no same-corner
  noise-free `systematic_err_c` to compare these twelve numbers with. The JSON records this as an empty map and
  a null worst value (`row4_systematic_err_c_ss: {}`). The off-grid ss estimates exist because their truth comes
  from the new reports and the calibration cell (ss, 1.80 V / 27 °C) is present for all four bank oscillators;
  eleven of them are unvalidated (above) and one, at 1.71 V / −40 °C, is a **reduced-bank result** on
  hd, pmos, wire because the ss `osc_subth` ring gave only 3 edges there (section 7). It is not comparable with
  the four-oscillator bank of every other point.
- **ff row 4**: the same-corner grid baseline exists. Recorded noise-free systematic error at the nine ff grid
  cells: −5, +5, −13.5 °C (1.62 V); −5, +5, 0.0 °C (1.80 V); −2.5, +5, +16 °C (1.98 V), worst 16 °C at
  1.98 V / 27 °C. The off-grid ff residuals here run −19.5 to +24.5 °C. At the grid points the tt surface passes
  through the tt data, so the recorded ff figure is a corner-model residual at those points; the off-grid figure
  is a combined residual at different points. The two are reported side by side on their own terms: they are not a
  same-point decomposition, and no share is assigned to either term.
- Against `solve.BOUNDS` (row 4 target 5 °C, fallback 10 °C, stretch 2 °C): at ss 11 of the 12 points exceed
  the target, 9 the fallback and all 12 the stretch; at ff 7 exceed the target, 5 the fallback and 11 the
  stretch; the worst point at each corner is more than double the fallback. That is the recorded row 4 FAIL
  (`2026-11-05-rows1-4.md`, binding cell ff / 1.62 V / 27 °C, p99 19 °C **with noise**), seen between the
  grid points; it is not a new verdict.
  The 2.5 °C tt interpolation result does not measure the interpolation error at ss or ff.

## 5. Noise-free dV: row 3 (V solved, T known, corner unknown) at off-grid V and grid T

SIMULATED, no noise added. Joint search over corner and V on the estimator's 2 mV grid, as graded. The
oscillator set is `solve.py`'s rule for that temperature: at −40 °C only `osc_hd` and `osc_pmos` have all five
corners at all three voltages. The corner was picked correctly (ss for the ss die, ff for the ff die) at every
point, and the corner-given diagnostic equals the joint search everywhere.

| Point | ss: set | ss: V est. (V) | ss: dV (mV) | ff: set | ff: V est. (V) | ff: dV (mV) |
|---|---|---|---|---|---|---|
| 1.71 V / -40 °C | hd, pmos | 1.712 | +2 | hd, pmos | 1.714 | +4 |
| 1.71 V / 27 °C | hd, nmos, pmos, wire, subth † | 1.710 | +0 | hd, pmos, wire, subth | 1.708 | -2 |
| 1.71 V / 125 °C | hd, nmos, pmos, wire, subth † | 1.712 | +2 | hd, pmos, wire, subth | 1.712 | +2 |
| 1.89 V / -40 °C | hd, pmos | 1.884 | **-6** | hd, pmos | 1.894 | +4 |
| 1.89 V / 27 °C | hd, nmos, pmos, wire, subth † | 1.886 | -4 | hd, pmos, wire, subth | 1.896 | +6 |
| 1.89 V / 125 °C | hd, nmos, pmos, wire, subth † | 1.890 | +0 | hd, pmos, wire, subth | 1.882 | **-8** |

† unvalidated: `osc_subth`'s ss control is out of tolerance (section 2). Six of six points gradable at each
corner. Row 3 has no model at −6.5 or 76 °C, so the other six points carry no dV.

Worst |dV|: **ss 6 mV** at 1.89 V / −40 °C, **ff 8 mV** at 1.89 V / 125 °C. Against `solve.BOUNDS` (row 3
target 20 mV, fallback 50 mV, stretch 10 mV): 30 % and 40 % of the target, and within the 10 mV stretch bound at
all six sampled points of each corner. The same quantity at tt is 6 mV (`2026-12-26-offgrid-tt.md`), so each
corner's own V interpolation is of the same size.

The same-corner noise-free grid baseline exists for both corners: the rows 1-4 record's held-out 1.80 V cells
(linear across the held-out point) give 26 / 24 / 24 mV at ss and 32 / 28 / 28 mV at ff for −40 / 27 / 125 °C,
with 0 mV at the in-sample 1.62 and 1.98 V cells. That is a different quantity from a quadratic between two
grid points, and neither is an accuracy; the recorded worst p99 **with noise** is 62 mV (tt / 1.62 V / −40 °C).

## 6. Summary against the bounds

| Quantity | tt (`2026-12-26-offgrid-tt.md`) | ss (this record) | ff (this record) | Bounds target / fallback / stretch |
|---|---|---|---|---|
| Row 3, worst noise-free \|dV\| | 6 mV | 6 mV | 8 mV | 20 / 50 / 10 mV |
| Row 4, worst noise-free \|dT\| | 2.5 °C | 38 °C (reduced bank, one point; 37.5 °C on the full bank) | 24.5 °C | 5 / 10 / 2 °C |
| Row 3 same-corner grid baseline, worst | 30 mV (held-out) | 26 mV (held-out) | 32 mV (held-out) | — |
| Row 4 same-corner grid baseline | 0 °C (in-sample) | **unavailable** | 16 °C | — |
| Controls within tolerance | 5 of 5 | 4 of 5 (`osc_subth` out) | 4 of 4 run (`osc_nmos` not run) | — |

Row 3's interpolation error is each corner's own and is small and similar at all three corners. Row 4's worst
residual is 2.5 °C at tt (interpolation alone), and 38 °C at ss and 24.5 °C at ff (corner model and interpolation
combined, not separated). The ff grid residual (worst 16 °C) is at different points from the off-grid ones, and
ss has no graded row 4 grid baseline. The record's p99 values are not quoted here: nothing in this record is with
noise. Rows 3 and 4 keep their recorded FAIL verdicts.

## 7. Cells without a frequency

- ss, `osc_subth`, 1.71 V / −40 °C: 3 edges in the 2 ms window (`too few edges`; the extraction needs 9). The
  unit passed, the ring did not run long enough. Consistent with the grid, where the ss `osc_subth` cells at
  1.62 and 1.80 V / −40 °C are missing altogether; 1.89 V / −40 °C gave 9 edges and a frequency. Not filled in;
  the JSON lists the cell. The row 4 estimate at that point is the reduced-bank result of section 4.
- ff, `osc_nmos`, all twelve points: see section 1 and section 9. Not filled in.

Every other cell gave a frequency: 59 of 60 at ss, 48 of 48 on the four ff oscillators that ran.

## 8. What this does and does not say

- It measures the interpolation error of the estimators as they are built from the 2026-11-05 coarse-step grid, at ss and ff,
  noise-free, on the twelve sampled points. For row 4 the off-grid residual cannot be separated into corner-model and
  interpolation error by this set; the ff grid comparison of section 4 is at different points and does not do so either.
- The ss `osc_subth` control is out of tolerance, so every ss estimate that uses that ring is unvalidated. The row 4
  estimates do depend on it, weakly: leaving it out moves nine of twelve by 0.5 to 1.0 °C (section 2). Its weight
  rests on a mismatch σ that was already recorded as unvalidated.
- The set is too small to bound the error everywhere between the grid points; it samples twelve places per corner. The `tran`
  step's effect on each ring (`osc_hd` 10 ps, `2026-11-05-osc-hd-step-refined.md`) is included and not separable here.
- It is not an accuracy for the block. No off-grid accuracy is claimed with noise, and none for sf or fs, which were not run.
- The truth runs and the model runs come from different fleet images (section 1); the eight exact controls are what make the
  comparison one of interpolation and corner rather than of environment.

## 9. Run notes (reported, not hidden)

- The ten requests went in at 13:34 UTC on 2026-12-26 as one `klt sim --batch-set --max-in-flight 10
  --wait-for-capacity 5400 --capacity-retries 3`. The fleet's shared vCPU budget was over-subscribed for the whole
  session (a stale 160 vCPU of launch reservations throughout), so every job waited; the waits are in the table.
  `osc_subth` at ff took 2270 s, one unit (`ff/1.890V/125C`, 2001 s) dominating.
- **ff `osc_nmos`**: its job was still pending for capacity when this record was closed. The ff section is therefore
  on four oscillators for the per-cell table and for row 3 at 27 and 125 °C; row 4 does not use `osc_nmos` at any
  corner (no tt surface), so the ff row 4 column is complete. `offgrid.py` exits 2 on the ff set for that one
  missing control alone. The request is committed; the report lands in a follow-up.
- The grid reports the model is built from were produced by runner klt 0.9.0; the truth reports by runner klt
  0.10.0 (client 0.10.13). Both grade the same decks with the same `crossings` measurement.
- Frequency is taken from the first 400 crossings at most (`crossings.max`), as for the grid.

## Reproduce

Post-processing of committed reports; no simulator and no PDK are needed. One corner per invocation; the corner is
read from the reports. `offgrid.py` exits 0 on ff once `osc_nmos` is in, and 2 on ss (one control out of tolerance).

```
R=sim/sensitivity/records/reports
python3 -I sim/solve/offgrid.py $R/offgrid_ss_osc_{hd,nmos,pmos,wire,subth}.json.gz --json out.json
cmp out.json sim/solve/records/2026-12-26-offgrid-ss.json          # identical
python3 -I sim/solve/offgrid.py $R/offgrid_ff_osc_{hd,pmos,wire,subth}.json.gz --json out.json
cmp out.json sim/solve/records/2026-12-26-offgrid-ff.json          # identical
python3 -I sim/solve/test_offgrid.py                               # hermetic controls (synthetic surfaces)
```
