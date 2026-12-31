# Work Log

Chronological record of merged PRs and closed issues, maintained by the Guide
role. Newest first.

## Entries

## Archives

- [2026-10](work_log/WORK_LOG_2026-10.md)

### 2026-12-31

- **PR #498**: refactor(sim): drop unused contribution result from mismatch analyzer
- **PR #499**: refactor(sim/solve): one request writer for gen_binding_mc.py
- **Issue #491** (closed): Drop the unused contribution result from the osc_subth mismatch analyzer
- **Issue #496** (closed): Use one request writer for the three request sets in gen_binding_mc.py

### 2026-12-29

- **PR #495**: chore(loom): resync installed Loom to v0.20.203
- **PR #494**: docs(readout): record the repo-relative SDF path as a property of the klayout-tools 0.10.9 pin
- **PR #493**: Settle the readout oscillator select before opening the gate
- **PR #492**: chore(loom): resync installed Loom to v0.20.200
- **PR #489**: chore(loom): resync installed Loom to v0.20.199
- **Issue #316** (closed): Committed SDF functional-verification report names a producer-absolute path again at the klayout-tools 0.9.1 pin (upstream klayout-tools#5784 regression)
- **Issue #488** (closed): readout: oscillator clock mux switches on the edge that opens the gate, adding a counter clock edge

### 2026-12-28

- **PR #486**: attest: read the analog item-2 regeneration hash from the manifest
- **PR #483**: chore(loom): resync installed Loom to v0.20.196
- **Issue #485** (closed): Use the manifest digest for the analog layout regeneration check

### 2026-12-27

- **PR #482**: sim(pex): read each PEX frequency request once for grading and provenance (#481)
- **PR #479**: chore(loom): resync installed Loom to v0.20.192
- **Issue #481** (closed): Read each PEX frequency request once for grading and provenance

### 2026-12-26

- **PR #478**: sim: read each off-grid truth report once for frequencies and bench provenance (#477)
- **PR #475**: sim: check osc_subth's mismatch spread against the PDK's own parameters (#460)
- **PR #476**: fix(lvs): stop regenerating the historical osc_subth reduced reference (#463)
- **PR #474**: feat(sim): complete the ff off-grid truth set with the osc_nmos report (#462)
- **PR #472**: feat(sim): complete the off-grid truth set at tt and extend it to ss and ff (#462)
- **PR #473**: chore(loom): resync installed Loom to v0.20.187
- **Issue #477** (closed): Read each off-grid truth report once for frequencies and bench provenance
- **Issue #460** (closed): Find out whether the osc_subth mismatch spread of 0.27 is real or a model artefact
- **Issue #463** (closed): Retire live regeneration of the superseded osc_subth reduced LVS reference (the item-1 comparison is now the cited evidence)
- **Issue #462** (closed): Simulate a small off-grid voltage and temperature set to measure interpolation error in rows 3 and 4
- **PR #299**: feat(sim): sweep osc_subth cold-corner levers; propose the L=0.35 header
- **PR #470**: chore(loom): resync installed Loom to v0.20.186
- **PR #469**: feat(sim): record the tt off-grid interpolation error of rows 3 and 4 (#462, partial)
- **Issue #278** (closed): osc_subth design iteration: at the slow corners and -40 C it runs at about 1-3 kHz or does not resolve, below one count in the default gate

### 2026-12-25

- **PR #468**: chore(loom): resync installed Loom to v0.20.184
- **PR #466**: Remove the unused nested-audit klt PATH shim from attest/regen-item10.sh
- **PR #465**: drc: PDK-native deck verdict with known coverage on the readout layout
- **Issue #448** (closed): Remove the dead nested-audit klt PATH shim from attest/regen-item10.sh: at the 0.10.0 pin the audit never resolves through it
- **Issue #461** (closed): Get a DRC verdict with known coverage from the PDK's own deck on the readout layout

### 2026-12-24

- **PR #457**: chore(loom): resync installed Loom to v0.20.176

### 2026-12-23

- **PR #456**: fix(attest): align klayout-tools pins and recipes with 0.10.9
- **Issue #454** (closed): Documented klayout-tools commands and item-9 inventory pins still say 0.10.0; the workflow pins 0.10.9
- **PR #453**: feat(sim): add analog|digital partition argument to check_env.sh
- **Issue #412** (closed): Remove the analog flows' unused dependency on the digital tool pins: an optional partition argument for sim/check_env.sh so analog item-9 re-attestation needs no cocotb venv
- **PR #451**: feat(sim/pex): record the osc_subth current-layout PEX frequency run and grade rows 2-4

### 2026-12-22

- **PR #450**: feat(signoff): verify power delivery for all five oscillators
- **Issue #292** (closed): osc_hd ERC missing_tie on the substrate-complement strip above the PDK n-well overhang: disposition record and what closes it
- **Issue #33** (closed): T1 item 11 (power delivery): klt erc supply specs for both partitions plus readout PDN and power_connectivity evidence
- **PR #447**: feat: verify oscillator bank LVS against all five item-1 schematics
- **PR #446**: feat(sim/pex): record the 2026-12-22 current-layout PEX frequency run
- **PR #445**: chore(loom): resync installed Loom to v0.20.165
- **PR #443**: chore(loom): resync installed Loom to v0.20.164
- **Issue #26** (closed): T1 item 4 (LVS clean): klt lvs for the oscillator bank (vs schematics) and the readout (vs gate-level netlist)

### 2026-12-21

- **PR #442**: docs: refresh the roadmap to 2026-12-21
- **PR #441**: fix: reject --pair-by-seed selectors naming no graded cell
- **PR #406**: feat(sim): top up row-2 ss/sf MC to n >= 368, rerun klt yield
- **Issue #440** (closed): Reject unmatched seed-pairing cells in yield sample generation
- **Issue #31** (closed): T1 item 6 (Monte Carlo): klt yield evidence for the matching-dependent rows 2-4, and a not-applicable statement for the digital partition
- **Issue #190** (closed): klt signoff gate: item 9 pins sim/ source modules, but has no CLAUDE.md warning and no regen script (the item-10 guardrails from #172 have no item-9 sibling)

### 2026-12-19

- **PR #438**: docs(characterization): separate row-4 coverage from stored counts
- **Issue #432** (closed): Analog characterization counts skipped process corners as graded temperature cells

### 2026-12-17

- **PR #436**: Bump Repo Skills 0.26.1 -> 0.29.20

### 2026-12-16

- **PR #434**: chore(loom): resync installed Loom to v0.20.144
- **PR #431**: chore(loom): resync installed Loom to v0.20.136

### 2026-12-13

- **PR #430**: fix(lvs): stop regenerating the historical osc_wire reduced reference
- **PR #426**: chore(loom): resync installed Loom to v0.20.125
- **Issue #429** (closed): Retire live regeneration of the historical osc_wire reduced LVS reference

### 2026-12-12

- **PR #425**: ci: remove the duplicate sized-request drift workflow
- **Issue #146** (closed): Remove .github/workflows/drift.yml: its only step already runs in tests.yml (npm test)

### 2026-12-08

- **PR #424**: chore(loom): resync installed Loom to v0.20.112

### 2026-12-07

- **PR #423**: chore(loom): resync installed Loom to v0.20.108
- **PR #422**: docs(characterization): name the 2026-12-07 yield report as 6.analog
- **Issue #420** (closed): characterization/analog.md calls yield-sized-bank.json "the 6.analog citation"; the citation moved in #419
- **PR #419**: fix(signoff): re-record the item-6 yield report with a repository-relative samples path
- **Issue #416** (closed): T1 tier record renders host-dependently under klt 0.10.0: yield-sized-bank.json names its samples document by a producer-absolute path
- **PR #421**: feat(lvs): compare the extracted osc_subth with its item-1 netlist and pin the diagnostic
- **PR #417**: feat(layout): draw osc_wire wire-resistor markers and MiM shunt loads
- **PR #415**: fix(attest): pin the item-2 layout generator's inputs and move the klt pin to 0.10.0
- **Issue #362** (closed): Item-2 attestation pins no generator inputs: attest/item2_analog.json attests regenerate-byte-identical without hashing the files gen_osc_bank.py reads
- **PR #413**: fix: parse the analyze_power.py CLI with argparse, not index slicing
- **Issue #408** (closed): Replace the hand-rolled CLI dispatcher in sim/power/analyze_power.py with argparse: extract silently drops reports named after -o
- **PR #414**: chore(loom): resync installed Loom to v0.20.103
- **PR #411**: chore: remove the dangling worktree:return script from package.json
- **Issue #409** (closed): Remove the dangling worktree:return npm script from package.json: its target was deleted by the Loom resync in dc5d6e1
- **PR #410**: chore(loom): resync installed Loom to v0.20.101

### 2026-12-06

- **PR #404**: chore(loom): resync installed Loom to v0.20.95
- **PR #295**: fix: settle row 7 idle power with transient-settle benches; add en-gated osc_subth divider candidate
- **Issue #279** (closed): Spec row 7 idle power: settle the nine suspect gated-off operating points (osc_nmos, osc_wire) and study an en-gated osc_subth bias divider

### 2026-12-05

- **PR #402**: chore(loom): resync installed Loom to v0.20.92
- **PR #399**: chore(loom): resync installed Loom to v0.20.87

### 2026-12-03

- **PR #395**: chore(loom): resync installed Loom to v0.20.84
- **PR #392**: fix(power): share active-cell gradability rule in extract and gaps
- **Issue #390** (closed): Share the active-power grading rule so failed gap runs are excluded
- **PR #386**: test(readout): fold four DONE polling loops into one bounded wait
- **Issue #384** (closed): Share bounded DONE polling in the readout bench so the second transfer cannot stall the sequencing test

### 2026-12-02

- **PR #375**: refactor(osc_bank): drop unread NFET/PFET constants and Sheet.title from gen_schematics
- **PR #372**: refactor(power): derive active-power candidate benches from SPECS, gen_requests and the committed decks
- **Issue #374** (closed): Remove dead symbol constants NFET/PFET and unread Sheet.title in design/osc_bank/gen_schematics.py
- **Issue #371** (closed): Simplify sim/power/gen_candidates.py: derive decks, request envelopes, and base ring geometry from their upstream owners

### 2026-12-01

- **PR #356**: chore(loom): resync installed Loom to v0.20.59
- **PR #365**: test: discover tracked test_*.py suites in npm test instead of a hand-maintained chain
- **Issue #363** (closed): Remove the hand-maintained 15-suite test chain in package.json: discover tracked test_*.py files like scripts.lint
- **PR #361**: refactor: derive the oscillator stage/W/L table from gen_schematics.py SPECS
- **PR #360**: refactor: drop two dead constants from test_inventory_inputs.py
- **Issue #359** (closed): Remove the hand-copied oscillator stage/W/L table: layout/gen/gen_osc_bank.py::stages_for and check_connectivity.py restate design/osc_bank/gen_schematics.py SPECS in nm
- **Issue #358** (closed): Remove two dead constants in attest/test_inventory_inputs.py: INVENTORY_GLOB and _TRIGGER_SUFFIXES are defined, documented, and never read

### 2026-11-30

- **PR #354**: fix: accept *(held)* and *(held: <reason>)* in plan-body guard
- **PR #349**: chore: resync installed Loom surfaces
- **Issue #352** (closed): attest/test_work_plan_region.py rejects *(held)* and *(held: …)* suffixes emitted by resynced Guide render_plan_body()

### 2026-11-26

- **PR #346**: refactor: remove the readout bench's always-running clk_ref counter
- **PR #343**: fix: pin the PEX frequency helper in analog item 9
- **Issue #345** (closed): Remove the always-running reference-clock counter from the readout test host
- **Issue #321** (closed): Pin sim/pex/measure_frequency.py in the item-9 analog inventory (run-time import of the pinned grader)

### 2026-11-25

- **PR #341**: refactor: share power candidate measurements and close input files
- **Issue #340** (closed): Simplify sim/power/gen_candidates.py: deduplicate measurement builders, remove LEVERS indirection, and close leaked file handles

### 2026-11-24

- **PR #338**: refactor: share report loading and identity parsing in power iteration analysis
- **PR #335**: fix: pin item-10's nested audit klt through a temporary PATH shim
- **PR #333**: refactor: share regen preflight/install/check boilerplate in regen-common.sh
- **PR #329**: fix: ignore .loom/account-ranking.codex in the loom-managed block
- **PR #327**: docs: drop drift-prone prose suite-size counts from README tables
- **PR #326**: docs(characterization): state 7.analog met under decision 0006 in item-7 passage and item-8 summary
- **PR #314**: docs(sta): mark the exploratory osc-probe STA run superseded
- **Issue #337** (closed): Deduplicate report loading, identity parsing, and single-corner extraction in sim/power/analyze_iteration.py
- **Issue #332** (closed): Live item-10 re-attest (attest/regen-item10.sh) fails its circular bootstrap on dispatch workers
- **Issue #330** (closed): Consolidate duplicated install and signoff-check boilerplate in attest/regen-item9.sh and attest/regen-item10.sh into attest/lib/regen-common.sh
- **Issue #328** (closed): bug: loom daemon writes .loom/account-ranking.<runtime> that the loom-managed .gitignore block does not cover, tripping check-main-clean.sh
- **Issue #325** (closed): characterization/analog.md still states 7.analog is NOT met after decision 0006
- **Issue #323** (closed): Prose test counts still drift-prone in two docs after #320 dropped the solve-row figure
- **Issue #165** (closed): Mark the exploratory osc-probe STA run as superseded in sta/README.md
- **Issue #32** (closed): T1 item 7 (post-layout verification): klt pex re-run of the oscillator benches and SDF-annotated readout re-run

### 2026-11-23

- **PR #324**: feat: close T1 item 7 analog via decision 0006 cold-cell PEX pairs
- **PR #322**: docs(manifests): drop stale test counts from item-9 solve-suite row
- **PR #319**: fix(sim): inject the row-4 yield defect on the measurement draw only
- **PR #305**: feat(sim/pex): re-grade spec rows 2-4 on measured extracted frequencies (issue #282)
- **PR #301**: feat(power): row-7 active-power iteration — decomposition, lever sweeps, decision 0004 (proposed), six gap cells graded
- **PR #300**: chore: ignore worktree-local PDK install (/.pdk/)
- **PR #298**: test(readout): record spec §6 conversion time at surface-derived oscillator periods
- **PR #296**: fix(sim): gate yield cell eligibility on the analyzer's per-cell sigma
- **Issue #320** (closed): manifests/README.md still says the sim/solve suites run 13 and 12 tests (actual: 20 and 12)
- **Issue #317** (closed): Row 4 yield negative control cannot fail: the seeded defect cancels in the one-point calibration
- **Issue #288** (closed): Use one per-cell sigma check for Monte Carlo yield eligibility
- **Issue #287** (closed): Add a .gitignore rule for a worktree-local PDK install (.pdk/)
- **Issue #282** (closed): Re-grade spec rows 2–4 on extracted frequencies for all five oscillators using klt pex --measure-command
- **Issue #281** (closed): Record and grade spec section 6 conversion time at surface-derived oscillator periods (8.digital 'not recorded' row)
- **Issue #280** (closed): Spec row 7 active power: record what sets each oscillator's power and iterate the over-target ones
- **Issue #264** (closed): Close T1 item 7 [analog] using the two accepted #102 cold-cell PEX records
- **Issue #312** (closed): sim/README.md: stale unittest counts and request-set coverage for the two solve/ suites
- **PR #313**: docs: fix stale solve/ suite test counts and request-set coverage in sim/README.md
- **Issue #283** (closed): Share the six repeated checks in the binding and sized Monte Carlo request drift tests
- **PR #290**: refactor: share the six drift checks in test_gen_binding_mc.py via a mixin

### 2026-11-22

- **Issue #310** (closed): Generate the item 10 evidence file during the classification pass
- **PR #311**: refactor(attest): reuse the classifying attestation pass for the item 10 envelope
- **Issue #306** (closed): erc/README.md: cite klayout-tools#5597 where the deferred 11.analog citation is explained, and don't frame it as a 0.9.1-only limit
- **PR #309**: docs: cite klayout-tools#5597 for the deferred 11.analog citation
- **Issue #307** (closed): Remove the unused gate-channel intersection and empty net traversal from the connectivity checker
- **PR #308**: refactor: drop unused gate-channel intersection and net traversal from connectivity checker
- **Issue #276** (closed): T1 item 11 (analog): klt erc supply spec and report for the oscillator bank
- **PR #294**: erc: per-oscillator klt erc supply-spec evidence for the analog bank
- **Issue #275** (closed): osc_subth: verify the original LVS report and one-corner ring start on klayout-tools 0.9.2
- **PR #291**: docs(pex): verify the osc_subth vh-split fix on released klayout-tools 0.9.2

### 2026-11-21

- **PR #286**: fix(sim): parse the analyze.py CLI with argparse so a report after -o is kept
- **Issue #293** (closed): osc_hd per-cell ERC finding: psub missing_tie on the PDK row's top substrate sliver (blocks 11.analog's ERC half when #33 cites the LVS)
- **Issue #285** (closed): Simplify sensitivity CLI parsing so extraction cannot silently drop a report

### 2026-11-20

- **PR #284**: fix: name the PEX grader in the item-9 analog gate message
- **PR #274**: docs: align extracted-side §1 and item-7 paragraphs with dev2493 osc_subth records
- **PR #273**: docs(pex): disclose the 2026-11-20 osc_subth report's PDK compatibility mismatch
- **PR #271**: fix: pin sim/pex/grade_pex.py in the item-9 analog attestation inventory
- **Issue #272** (closed): signoff.yml's item-9 failure message still enumerates the analog inventory without the PEX grader
- **Issue #268** (closed): Disclose the osc_subth PEX report’s PDK compatibility mismatch
- **Issue #267** (closed): sim/pex/grade_pex.py is not in the item 9 inventory, so a grader change can silently stop reproducing a committed record
- **Issue #266** (closed): characterization/analog.md still says osc_subth has no valid extraction and attributes a 0.8 us window to all four oscillators
- **Issue #117** (closed): osc_subth: 14 series-header nets (vh1..vh14) are split in the extraction, ring stage PFET sources float
- **PR #265**: docs(pex): record osc_subth full-box pex run on the net-split-fixed extractor; cite it under 7.analog

### 2026-11-18

- **PR #259**: fix: check every pull_request filter key and refuse sequence/quoted on: shapes in the trigger guard
- **Issue #257** (closed): attest/test_workflow_triggers.py: pull_request filter check misses the *-ignore forms; two on:-shapes error instead of failing cleanly
- **PR #256**: ci: declare merge_group triggers on all workflows and guard them
- **Issue #254** (closed): Merge queue: add the merge_group trigger to the required-check workflow(s)
- **PR #251**: test: guard WORK_PLAN.md generated region against hand-written bullet suffixes
- **Issue #250** (closed): WORK_PLAN.md generated region keeps re-acquiring hand-written tokens the Guide generator cannot emit — no guard catches it

### 2026-11-17

- **PR #245**: fix: name sim/_siblings.py in the item-9 analog gate message
- **Issue #244** (closed): signoff.yml / regen-item9.sh / CLAUDE.md analog item-9 descriptions omit sim/_siblings.py (post-#221)
- **PR #243**: fix: name the sim/ env files in the item-9 digital gate message
- **PR #242**: fix: check xschem via the binary on PATH, pin fleet 3.4.7
- **PR #239**: chore(loom): resync installed Loom to v0.19.1306
- **Issue #241** (closed): xschem pin migration: migrate sky130-process-monitor to the fleet 3.4.7
- **Issue #230** (closed): signoff.yml CI error echo describes the item-9 digital inventory incompletely (post-#224)

### 2026-11-16

- **PR #149**: ci: enable the local buildGate on npm run check:ci
- **PR #234**: docs: scope ROADMAP blocked-work claim to the page, not the live query
- **PR #233**: fix: pin the shared sibling-module loader in the item-9 analog attestation inventory
- **PR #228**: ci: chain npm run lint into the check:ci and check:all aggregate gates
- **PR #225**: docs: document the osc_subth divider owner JSON in layout and lvs READMEs
- **PR #224**: fix: pin the sim environment files in the item-9 digital attestation inventory
- **PR #220**: fix: derive osc_subth res_high_po device variant from poly_w_nm
- **PR #205**: ci: run shellcheck as the npm run lint gate and in CI, clearing 6 pre-existing findings
- **Issue #135** (closed): loom-daemon preflight runs nothing: .loom/config.json has no buildGate block
- **Issue #226** (closed): npm run check:ci / check:all do not include the new shellcheck lint gate
- **Issue #223** (closed): ROADMAP 'Blocked and waiting' still asserts a static property of the live loom:issue set
- **Issue #221** (closed): sim/_siblings.py is neither inventoried in attest/item9_analog.json nor named in manifests/README.md's omission list
- **Issue #218** (closed): attest/item9_digital.json does not pin sim/check_env.sh, sim/pdk.json or sim/toolchain.json, which its own cold start depends on
- **Issue #208** (closed): osc_subth_divider.json owns poly_w_nm, but the res_high_po_0p35 device variant it must agree with is still a literal
- **Issue #204** (closed): layout/README.md enumerates layout/gen/ file by file and omits the new owner file osc_subth_divider.json
- **Issue #188** (closed): No shellcheck gate in CI: 15 tracked shell scripts, several driving simulations, are unlinted
- **PR #214**: docs: drop ROADMAP's completed Now list and cite the sized osc_subth gate
- **PR #202**: docs: add erc/ to the README tree; bring ROADMAP up to the 14-met record
- **Issue #203** (closed): ROADMAP.md '## Now' list is stale: all 4 of its items are closed, completed work
- **Issue #194** (closed): README Repo layout tree omits erc/, the one remaining tracked content directory
- **PR #227**: docs: name the four shell entrypoints and owner data files in the item-9 hazard clause
- **Issue #206** (closed): Item-9 hazard docs name "the four sim/**/run*.sh entrypoints", but sim/check_env.sh is the fourth and matches no named class

### 2026-11-15

- **PR #219**: docs: correct ROADMAP item-8 reason token from no_evidence to check_failed
- **PR #210**: refactor: drop dead need_all_proc policy from yield_samples usable()
- **PR #200**: test(sim): byte-drift suites for the sensitivity and binding request sets; re-attest item-9 analog
- **Issue #212** (closed): ROADMAP:27 item-8 reason token is stale: no_evidence should be check_failed in both columns
- **Issue #193** (closed): Remove the dead need_all_proc parameter in sim/solve/yield_samples.py: its A.PROCESS branch is unreachable
- **Issue #183** (closed): Add byte-drift suites for sim/sensitivity/requests/ and sim/solve/mc/requests/ (pattern exists only for requests-sized/)
- **PR #217**: docs: add characterization/ to README repo-layout tree, re-pad to col 20
- **PR #216**: test: guard all three corner-box lists against literal re-statement in tracked *.py
- **PR #215**: fix: pin the sim owner data files in the item-9 analog attestation inventory
- **PR #211**: docs: drop hand-maintained npm test suite enumerations
- **Issue #209** (closed): README repo-layout tree is missing characterization/ (pre-existing on main)
- **Issue #201** (closed): Owner data files (sim/pdk.json, sim/corner_box.json) are load-bearing for attested generators but pinned by no attest/ inventory
- **Issue #198** (closed): Hard-coded test-suite enumerations in README.md and tests.yml go stale every time a suite is added
- **Issue #192** (closed): Collapse the five ambiguous sibling-module loads in sim/ into one shared by-path loader (sim/_siblings.py)
- **Issue #191** (closed): Corner-box single-source guard misses sim/subthreshold/analyze.py (not importable, so the new test cannot reach it)
- **Issue #189** (closed): ROADMAP.md is stale after 11.digital grades met (met count and the item-11 row)
- **Issue #179** (closed): Remove four dead declarations in layout/gen/gen_osc_bank.py: an unused import, a pdk parameter always passed None, a never-drawn layer, and a discarded return value
- **Issue #178** (closed): Remove two of the three hand-copied mismatch-MC request blocks: mc(), mc_offnom() and gen_binding_mc.request() each restate the monte_carlo settings
- **Issue #177** (closed): Remove the hand-copied osc_subth divider geometry: lvs/make_reduced_refs.py restates RB from layout/gen/gen_osc_bank.py, and klt lvs cannot catch a drift
- **Issue #174** (closed): Remove the duplicated PVT corner box: sensitivity's generator and analyzer each define PROCESS/VDD/TEMP, and V_HALF/T_HALF restate their spans
- **Issue #173** (closed): Remove the last hand-copied oscillation threshold: sim/power/analyze_power.py restates SKIP_EDGES/MIN_CYCLES and is off by one
- **Issue #171** (closed): manifests/README.md says only items 10 and 2.analog are cited; the manifest cites sixteen evidence keys
- **Issue #170** (closed): Size the osc_subth gate: counts and cold-cell margin versus gate exponent k
- **Issue #169** (closed): T1 item 8: characterization report for both partitions, cited through the generic evidence envelope
- **PR #207**: refactor: collapse six hand-rolled sibling-module loaders in sim/ into one shared by-path helper
- **PR #199**: refactor: read osc_subth divider geometry from one owner JSON both generators share
- **PR #197**: feat: item-9 re-attest guardrails - regen-item9.sh, shared pin lib, gate remedy
- **PR #196**: docs: list all 17 cited evidence keys in manifest Files section
- **PR #187**: refactor(layout): drop four dead declarations from gen_osc_bank.py
- **PR #185**: refactor: single-owner PVT corner box (sim/corner_box.json) with derived V_HALF/T_HALF
- **PR #184**: refactor: collapse the three hand-copied mismatch-MC request blocks into mc_request()
- **PR #182**: docs: aggregate both partitions' spec-row verdicts into T1 item-8 reports
- **PR #180**: fix(power): grade active cells on the #8 oscillation rule, not a local 8-edge literal
- **PR #176**: feat: parameterise the counter gate in analyze.py and record the osc_subth gate sizing
- **Issue #175** (closed): Collapse the duplicated sibling-module loaders in sim/ to one mechanism

### 2026-11-14

- **PR #186**: erc: cite the readout supply-spec run as T1 11.digital evidence
- **PR #181**: feat: add attest/regen-item10.sh for pinned item-10 re-attestation
- **PR #167**: docs: roadmap as of 2026-11-13
- **Issue #168** (closed): T1 item 11 (digital): klt erc supply spec and report for the routed readout
- **Issue #172** (closed): Guide docs PRs that touch README.md red the klt signoff gate: README is an inventoried item-10 hygiene input
- **PR #164**: refactor: read the open_pdks pin from sim/pdk.json in the subthreshold analyzer
- **Issue #163** (closed): Read the open_pdks pin from sim/pdk.json in sim/subthreshold/analyze.py instead of two hardcoded copies

### 2026-11-13

- **PR #154**: chore: drop five .gitignore rules for flow/ and sim-harness paths this repo never had
- **Issue #147** (closed): Remove stale .gitignore rules for flow/, sim harness and corners paths that never existed in this repo
- **PR #162**: refactor: attest the analog item-2 envelope with klt signoff --attest 2
- **Issue #157** (closed): Remove layout/gen/attest_item2.py: klt signoff --attest 2 now exists and the digital partition already uses it
- **PR #161**: refactor(sim): share one negative-control pass rule; subthreshold no longer passes with klt missing
- **Issue #159** (closed): Share one expect_fail helper across the negative-control scripts: the subthreshold one passes with klt missing
- **PR #160**: docs: disclose the two SDF-run logs cited by hash but not retained
- **Issue #156** (closed): SDF functional-verification report cites two log files by sha256 that are not in the repo
- **PR #155**: chore: untrack regenerated SDF scaffolding under verification/readout/.fv-sdf
- **Issue #152** (closed): Untrack two uncited generated files in verification/readout/.fv-sdf
- **PR #151**: docs: narrow three claims to the runs and records that back them
- **Issue #142** (closed): README post-layout osc_subth wording and solve.py MC docstring are broader than the records
- **PR #150**: docs(manifests): name the three uninventoried sim/ scripts in the item-9 scope list
- **Issue #138** (closed): manifests/README.md item-9 scope list omits sim/pex/gen_requests.py
- **PR #145**: ci: put every workflow on one CPython 3.12 floor and enforce it repo-wide
- **Issue #144** (closed): Put drift.yml, signoff.yml and the README on the CPython >= 3.12 floor that #140 sets for tests.yml
- **PR #143**: test(solve): pin each committed sim/solve output to an explicit input report list
- **Issue #140** (closed): The rows 1-4 record's Reproduce line does not name its input report set
- **PR #115**: chore: remove superseded digital smoke flow
- **Issue #114** (closed): Remove digital smoke flow (rtl/smoke, verification/smoke): superseded by readout flow
- **PR #141**: refactor: define each row 2-4 estimator once in solve.py and share it
- **Issue #136** (closed): Share the row 2-4 estimators between solve.py and yield_samples.py (duplicated solve logic)
- **PR #133**: docs: give each README result class a verified reproduce command
- **Issue #131** (closed): README Reproduce section still says no simulated result is recorded, and every result-class row reads 'no recorded results yet'
- **PR #139**: refactor(pex): derive the klt pex testbenches from the sensitivity benches
- **Issue #137** (closed): Generate the sim/pex/osc testbenches from the sensitivity benches instead of keeping hand copies
- **PR #128**: evidence: attest T1 item 9 testbench inventories for both partitions
- **Issue #27** (closed): T1 item 9 (testbenches shipped): testbench inventories and klt signoff --attest 9 for both partitions
- **PR #134**: test: run the stdlib unit tests from npm test and in CI
- **Issue #127** (closed): Wire package.json test/check:ci stubs to the real unit tests (they exit 0 having run nothing)
- **PR #132**: docs: state actual artifact and sign-off status in README header
- **Issue #129** (closed): README status line is stale: 'no design, testbench or recorded result exists yet' is false on all three counts
- **PR #124**: sim: cold subthreshold cells at 2 ms, gmin/abstol floor sweep, 5 MHz step audit
- **Issue #44** (closed): Follow-on from PR #43: subthreshold Q2 bench follow-ups (cold-cell re-run, pfet S(T) reference, leakage floor)

### 2026-11-12

- **PR #122**: Bump Repo Skills 0.25.10 -> 0.26.1

### 2026-11-11

- **PR #119**: docs(pex): classify osc_subth vh net split as an extraction defect
- **PR #118**: docs(pex): diagnose osc_subth non-start as split vh header nets, not vbp or parasitics
- **Issue #116** (closed): osc_subth: diagnose why the extracted oscillator does not start (single-corner discriminating probe)
- **PR #113**: docs(pex): record osc_subth 45-cell pex run on divider-bearing GDS
- **PR #111**: feat(layout): draw osc_subth vbp bias divider as PDK poly resistors
- **Issue #109** (closed): osc_subth layout: draw the vbp bias divider (Rb0/Rb1) so the extracted oscillator can run
- **PR #108**: docs(pex): record osc_subth 45-cell pex run on a klt dev build, extracted side does not oscillate
- **PR #106**: docs(pex): record osc_subth LVT over-classification traced to the extractor
- **PR #104**: docs(pex): record osc_subth re-extraction on klt dev632 and aborted sharded submit
- **PR #102**: docs(pex): grade extracted oscillator values and record the two cold-cell probes
- **PR #100**: docs(pex): correct finding 6, LVT marker is drawn; klt extraction gap
- **Issue #98** (closed): Follow-on from PR #96: osc_subth layout lacks LVT marker (klt pex model_mismatch)
- **PR #99**: refactor(sim): single-source report loading and oscillator list
- **PR #96**: docs(pex): record osc_subth sharded re-run and LVT extraction mismatch
- **Issue #97** (closed): Consolidate duplicated sim report-loading helpers and OSCS lists

### 2026-11-10

- **PR #94**: test(solve): add CI drift check for committed sized MC request set
- **Issue #71** (closed): Stop committing 139 unrun, regenerable sized-MC request files (sim/solve/mc/requests-sized)
- **PR #93**: feat(verification): post-layout klt pex reports and SDF-annotated readout re-run
- **PR #91**: feat(sta): corner-matched oscillator STA for the readout counter and draft max-input-frequency decision
- **PR #88**: feat(sta): add multi-corner STA and functional-verification evidence for T1 item 5 digital
- **PR #87**: feat(drc): commit klt drc reports and fix analog generator DRC violations
- **Issue #89** (closed): Readout counter: time the oscillator clock domain per corner (STA completeness)
- **Issue #30** (closed): T1 item 5 (corner verification, digital): multi-corner klt sta plus klt functional-verification for the readout
- **Issue #25** (closed): T1 item 3 (DRC clean): klt drc reports for the oscillator bank and readout layouts with coverage disclosed
- **PR #86**: feat(lvs): LVS readout and oscillators, fix poly and diffusion widths
- **PR #85**: feat(layout): route readout with klt place-and-route and attest T1 item 2 digital
- **PR #84**: feat(signoff): synthesized readout netlist and T1 item 1 attestation
- **PR #83**: test(readout): phase-sweep short gate windows and document minimum k
- **PR #18**: feat(rtl): add saturating gated readout counter and register file with cocotb tests
- **Issue #24** (closed): T1 item 2 (layout, digital): placed-and-routed readout GDS from a committed klt place-and-route flow
- **Issue #22** (closed): T1 item 1 (design sources): synthesized readout netlist plus item-1 attestation covering both partitions
- **Issue #19** (closed): readout: read hangs busy if window is shorter than one oscillator period
- **Issue #82** (closed): readout: read can stay busy if no osc edge lands inside a very short gate window
- **Issue #16** (closed): Readout RTL: 24-bit saturating gated counter and register file, with cocotb tests in verification/readout/

### 2026-11-07

- **PR #79**: Bump Repo Skills 0.25.1 -> 0.25.10

### 2026-11-06

- **PR #77**: feat(layout): repack osc_wire serpentines under the stage column
- **Issue #75** (closed): Pack the osc_wire serpentines toward the met1 area floor and record what limits them
- **PR #76**: docs(sim): correct sensitivity MC coverage claim, collapse osc_subth override
- **Issue #53** (closed): Fix sensitivity README MC coverage claim and collapse duplicated osc_subth override in gen_requests.py
- **PR #73**: feat(sim): pool four-oscillator sized MC at row-2/4 cells and rerun klt yield at n=210
- **PR #72**: feat(sim): pool sized osc_subth binding-cell MC and rerun klt yield with a registering negative control
- **PR #69**: docs(sim): fill osc_wire sf cold cell with relaxed solver options and record the 1.98 V/-40 C margin
- **PR #68**: feat(sim): chunked sized-MC request generator and first osc_subth n=50 chunk
- **Issue #48** (closed): sim: run mismatch MC at the off-nominal (V,T) cells and explain osc_hd ff zero spread
- **PR #66**: feat(sim): complete nmos/wire binding-cell MC and rerun klt yield on the full bank
- **PR #65**: docs(sim): cold-cell sf osc_subth grid and MC on the fleet; osc_wire sf still missing
- **PR #64**: refactor(sim): derive power-bench box and windows from the sensitivity generator
- **Issue #59** (closed): Dedupe sim/power/gen_requests.py: PVT box and windows hand-copied from the sensitivity generator
- **PR #63**: docs(sim): cold-cell osc_subth off-nominal MC record (Part of #48)
- **PR #62**: docs(sim): record off-nominal MC for osc_nmos and osc_wire and hot-cell margin
- **PR #61**: feat: yield samples and klt yield evidence for rows 2-4 binding cells; digital not-applicable statement
- **PR #58**: feat(sim): complete row 7 power coverage and cite 5.analog as a failing model-run
- **Issue #29** (closed): T1 item 5 (corner verification, analog): sim/solve estimation benches graded over the 45-cell PVT box as klt sim envelopes for rows 1-4 and 7

### 2026-11-05

- **PR #56**: feat(sim): step-refined (5 ps) osc_hd grid and MC with coarse-vs-refined record
- **Issue #54** (closed): Follow-on from PR #52: step-refined osc_hd grid/MC (20 ps max-step bias)
- **PR #52**: docs(sim): partial off-nominal MC record and osc_hd ff zero-sigma timestep explanation
- **PR #51**: feat(sim): grade spec rows 1-4 and add oscillator-bank power benches (partial)
- **PR #47**: docs(sim): add fleet mismatch MC, discrimination margin and Q1 verdict proposal
- **PR #46**: feat(sim): five-oscillator grid sensitivity matrix and sf/fs mapping, MC pending
- **Issue #8** (closed): Sensitivity matrix and conditioning across the PVT corner box (spec Q1)
- **PR #43**: feat(sim): subthreshold oscillator grid, device probe and mismatch MC for spec Q2
- **PR #41**: feat(layout): generate five-oscillator bank GDS with item-2 evidence
- **PR #40**: feat(sim): add five-oscillator bank schematics, netlists and tt benches
- **PR #6**: feat: add pinned analog and digital toolchain smoke flows
- **Issue #10** (closed): Subthreshold oscillator: model-limited vs design-limited across temperature (spec Q2)
- **Issue #23** (closed): T1 item 2 (layout, analog): drawn GDS for the four custom oscillators and the hd baseline chain
- **Issue #17** (closed): Oscillator bank: schematics for the five spec oscillators and a tt frequency bench in sim/osc_bank/
- **Issue #3** (closed): Bring up both flows: pinned sky130 + ngspice smoke and a digital cocotb/Yosys skeleton (T1 item 9 groundwork)

### 2026-11-01

- **PR #38**: Bump Repo Skills 0.24.7 -> 0.25.1

