# 0007. Shorten the osc_subth header channel from 0.50 to 0.35 µm

- Status — **proposed**, pending ratification.
- Date — 2026-11-21, comparison corrected 2026-12-26.
- Issue — #278, following item 3 of [decision 0002](0002-q1-verdict-proposal.md).

## Proposal

Advance L = 0.35 µm for the 14 `pfet_01v8_lvt` headers in `osc_subth`, retaining
W = 0.42 µm and the 300 kΩ / 1.5 MΩ divider. This is the shortest length in the
fleet PDK's model bins. All oscillator results below are **simulated** with the
schematic-level sensitivity bench on sky130A. The variant reports used ngspice 47
and open_pdks `f6eeac7d`. The baseline grid and nominal mismatch MC used ngspice 46
and `c6d73a35` (the sf / 1.98 V cold fill: ngspice 46, `f6eeac7d`), so comparisons
with the baseline also carry that difference.
The per-cell frequencies, noise inputs and comparison procedure are in the
[iteration record](../../sim/sensitivity/records/2026-11-21-osc-subth-cold-iteration.md).

At the five cold slow cells the baseline yields 0.041–0.312 expected counts
at k = 10. Its settled minimum at sf / 1.62 V / −40 °C is 404.46 Hz, or 0.0414
counts at k = 10 and 0.6627 at k = 14 (PR #297, `71950612d64a`). The shorter
header (`hl35`) spans 12.4–277 kHz there and clears one expected count in
all five, with a minimum of **1.271 at sf / 1.62 V / −40 °C**. All 45
schematic cells resolve. Refining the limiting cell from a 20 ns timestep to
10 and 5 ns gives 1.273 and 1.270 expected counts. The header DC probe at the
divider's drives (|Vgs| = 0.27 / 0.30 / 0.33 V, |Vds| = 0.90 V) is tabulated in
§3 of the record. At sf / −40 °C `hl35` draws 0.238 / 0.606 / 1.46 nA against
0.0018 / 0.0050 / 0.0140 nA for the baseline (105–132×). At the 0.27 V drive of
the ss / 1.62 V / −40 °C cell, the shorter header draws 2.32 nA against 0.0229 nA.
The probe holds the drain voltage fixed. The stage-count sweep changes both ring length and
total load, so the simulations cannot isolate the per-stage capacitance contribution.

Both divider variants also clear one expected count everywhere in the five-cell
set. Their minima at k = 10 are 30.825 (2/3 VDD) and 1,827.795 (1/2 VDD).
The proposed header keeps the original divider drive and gives a higher
calibrated ratio margin than either divider at 1.62 and 1.80 V / 27 °C.
Both dividers give higher margins at 1.98 V / 27 °C. This preference is
provisional pending timestep refinement of the fast cells feeding the comparison.

## Costs and timing

- At tt / 27 °C the scaled dT slope falls by **27.6%, 17.2% and 68.5%** at
  1.62, 1.80 and 1.98 V respectively, reaching 0.586 at the highest supply.
  At 125 °C it increases at all three supplies.
- For 20 matching tt / 1.80 V / 27 °C mismatch seeds, σ(ln f) rises from
  0.20416 to 0.31384. These are the populations used for all sizing comparisons.
  The full 30-draw candidate spread is 0.31648. The historical baseline spread
  of 0.26613 pools five process corners.
- The **§2 calibrated ratio margin falls in five of the six cells valid for both**.
  At 1.62 V / 125 °C it falls from 2.111 to 0.726 (absolute log-frequency margin
  3.355 to 0.632). No comparison is made at 1.98 V / −40 °C: the baseline is under
  one count there, outside the counter model's range.
- The reported fastest cell rises from 151 to 351 MHz at ff / 1.98 V / 125 °C.
  The grid maxima and rankings derived from fast cells are provisional. For
  example, the 1/2-divider grid reports 795 MHz at ff / 1.98 V / 27 °C. A
  600 ns replay at that cell gives 366–368 MHz with 25 and 12.5 ps steps. Counter sizing
  requires a converged frequency and STA at the same PVT. [Timestep replay, §2](../../sim/sensitivity/records/2026-11-21-osc-subth-cold-iteration.md#2-inputs-and-reproduce)
- Five k = 10 gate windows occupy **512 µs**. For `hl35` at sf / 1.62 V /
  −40 °C, the full five-oscillator RTL read at the bench's deterministic phase
  took **693.8 µs** from first CTRL to fifth DONE, inside the §6 <1 ms target
  for that cell. Other PVT cells, phases and the SDF leg still require timing
  verification.

Increasing header width threefold improves the simulated ratio margin at all six
valid shared cells and gives a matched σ(ln f) of 0.08416. Its scaled dT
falls from 4.134 to 2.313 at 1.98 V / −40 °C, and four cold cells remain
below one count at k = 10. Eleven stages leave all five below one. At sf / 1.62 V /
−40 °C the last five complete periods give 626.79 Hz, or 1.027 counts at k = 14.
The Gear replay gives 1.019 counts, so the headroom is provisional. Either
alternative needs k = 14 on `osc_subth`, for which the five gate windows
alone occupy 2.048 ms.

## Verification before adoption and downstream re-runs

1. Refine the transient timestep at the decision-driving fast cells and repeat
   the cell-matched sensitivity and margin comparison. Check the counter at
   matching PVT with the STA procedure in decision 0003. Replay full reads
   with the candidate frequencies on the RTL and SDF benches for §6.
2. If accepted, update `design/osc_bank/osc_subth.spice`, its schematic and
   `design/osc_bank/gen_schematics.py`. Regenerate the layout and repeat DRC,
   LVS, PEX and the #117/#275 extraction check on the new geometry.
3. Repeat the sensitivity grid and mismatch MC, re-grade rows 1–4, refresh
   the gate-sizing sweep and #277 table, and rerun the row-7 idle-power bench.
