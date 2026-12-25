# 2026-12-25 — off-grid (V,T) truth set: choice and cost, written BEFORE the runs (issue #462)

Nothing has been simulated for these points at the time of writing. The results go in a separate, later file.

- **Points (13 per oscillator, tt only, nominal, no Monte Carlo):**
  - cell centres: V = 1.71, 1.89 V x T = -6.5, 76 C (4);
  - 1.80 V line: T = -6.5, 76 C (2);
  - off-grid V at grid T: V = 1.71, 1.89 V x T = -40, 27, 125 C (6);
  - control: the grid cell 1.80 V / 27 C (1).
- **Testbenches:** `sim/sensitivity/osc/tb_osc_{hd,nmos,pmos,wire,subth}.spice`; requests
  `sim/sensitivity/requests/offgrid_tt_<osc>.json`, with the same `tran` settings and window as the
  `grid_<osc>.json` requests the rows 1-4 model is built from (`osc_hd`: `10p 300n`, not the 5 ps run).
- **Cost:** 5 x 13 = 65 units on the batch fleet. From the recorded grid reports' per-unit runtimes: about
  45-60 s per unit for hd/nmos/pmos/wire and 50-420 s per tt unit for osc_subth, so roughly 80 unit-minutes.
- **Control tolerance:** at 1.80 V / 27 C each oscillator's new frequency must be within |d ln f| <= 0.001
  (0.1 %) of the recorded grid value.
- **ss/ff:** not run at first. They are added only if the tt interpolation error is a visible part of the
  row 3 (20 mV target) or row 4 (5 C target) budget.
