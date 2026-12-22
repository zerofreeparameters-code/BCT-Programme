# Gate QICE2 — pre-registration card (v2 of Gate QICE)

**Programme:** The Lacuna Project (formerly the BCT Superfluid Lattice Model), Cold Ledger
**Card written:** 22 December 2026, Claude Opus 5.6, at Michel's request, in the thread that ran Gate QICE
**Status:** PRE-REGISTERED, NOT RUN. Digests in `audit/gates/PREREG_20261222_QICE2.sha256` (this card, and the list of digests of the code in `audit/gates/QICE2_prereg/`).
**Type:** kill test of a NEW model. Not a test, repair or rescue of BCT as written.
**Replaces:** Gate QICE, which returned SC-QICE-0: its spin-ice control did not pass, and the void network was never tested.

## 1. The question (unchanged)

Put a two-state arrow on every window of the FCC void network. Require every void to be neutral. Let arrows flip together around the four-window loops.
**At the pure ring-exchange point V = 0, is the ground state a U(1) liquid (the state that carries an emergent photon), or does it freeze into an ordered pattern?**

## 2. The model (unchanged)

- **Graph:** one octahedral void O (8 windows) and two tetrahedral voids T± (4 windows each) per primitive cell; 8 windows (links) and 6 four-window loops per cell; 32 links and 24 loops per conventional cube.
- **Variables:** E = ±1 on each link, oriented O→T. **Ice rule:** zero divergence at every void.
- **Hamiltonian** (units g = 1, μ = V/g): H = −Σ_loops (flip + h.c.) + μ Σ_loops (1 if flippable, else 0). RK point: μ = 1, where E₀ = 0.
- **Flux:** W_i = Σ_links E_l d_l,i / L_i on a cubic torus. Conserved, even integers.
- V = 0 is the simplest version: Gate QICE Step 1 showed the second-order diagonal energy is the same for every ice state when each void type has one hopping number. Not repeated here.

## 3. What changed from the first card, and why

Every change was learned from spin ice or from points where the answer is known. **No void-network energy at μ < 1, flux gap, order parameter or S(q) above 32 links has been computed by anyone in this programme.**

1. **Sizes m = 3, 4, 5, 6** instead of 2 to 5. The 128-link spin-ice cluster (m = 2) was too small to follow the 1/m law and sank the first control.
2. **An error model.** Each point in T1 gets a 5 % allowance. Without one, "one constant, p > 0.01" rejects any liquid once the run is precise enough.
3. **T1's power is one joint fit** over all sectors and sizes, instead of four separate fits.
4. **T2 is one-sided and measured against the largest cluster.** Order is a positive infinite-size value.
5. **A second engine for the energies.** The void network's trial state is about ten times noisier than spin ice's (weight-variance growth about 100 per 1/g at m = 5, against 12). At that noise the first gate's settings missed known answers: E₀ = 0 at the RK point by up to 4 (m = 5, 6, spoiled trial state), and spin ice at m = 5 by 0.1 to 0.2. Energies now come from a path-integral projector with no walker population (`pigs.c`), read only at the two ends of the time line; its middle settles too slowly to be used for correlations. Correlations still come from the walker code (`gfmc.c`), with 3200 walkers instead of 800; under void-like noise on spin ice it gave the right S_T.
6. **The code and the scoring rules are supplied and hashed.** The blind replication (section 11) must write its own.

## 4. Protocol

- Fresh thread, this gate only. Memory and past chats OFF.
- Fetch by commit-pinned URL or clone, and check every digest **before reading** the card.
- Allowed inputs: this card, `audit/gates/QICE2_prereg/`, and `audit/desk/ICE_PHOTON_2026-11-29/scripts/ice_complex.py`. Do not open any other result, `audit/gates/QICE/` included, until the verdict is written.
- **No-fit clause.** No comparison with α, 137, c, any mass or any measured constant, anywhere.
- Do not edit any supplied file. If one has a bug, stop, say what it is, and fix it only if the fix changes no rule, sector, size, run length or threshold; record it as a departure and rerun section 7 step 2.
- Record the model name, seeds, and every departure.

## 5. The three tests

Sizes m = 3, 4, 5, 6 (864, 2048, 4000, 6912 links for the void network). Small sectors W = (2,0,0), (2,2,0), (2,2,2), (4,0,0). Every zero-flux and flux run starts twice: **A** from a random ice state, **B** from the most flippable state found for that sector. All rules below are what `score2.py` does.

**T1, flux energy** (line engine, time line 16/g, energy read at its two ends; first 2000 sweeps or 10 % discarded, whichever is more; errors from 15 blocks). y = ΔE·m/W².
- (a) No gap below −2σ; if the most flippable pattern carries flux, its sector lies above zero flux by more than 3σ.
- (b) y is one constant over the 16 points: p-value > 0.01 with a 5 % allowance per point, and the constant is positive by more than 3σ. The p-value with statistical errors only is printed beside it.
- (c) Joint fit ΔE ∝ W² m^−p: |p − 1| < 0.3, p > 3σ, σ_p ≤ 0.15.
- **PASS** needs all three. **FAIL**: ΔE < −3σ in the same sector type at both of the two largest sizes that have it; or the power fit gives p + 3σ_p < 0.3 (confinement: the gap does not fall with size). At μ = −1 only the ordered-flux sector is asked for; there the lower of the two starts is used and the zero-flux difference between starts counts as error.

**T2, no order** (walker engine, forward walking 6/g, zero-flux sector). Four numbers, each about 1 for perfect order and about 1/volume in a liquid: A, the largest link structure factor at q ≠ 0; B, the same for flippable loops; C, flippable loops at q = 0 with the uniform part removed; D, the link matrix at q = 0. A straight line in 1/volume through the three largest clusters gives the infinite-size value a₀.
- **PASS**, for every number: a₀ < 2σ or a₀ < 0.30 of the value at the largest cluster, with σ < 0.35 of it.
- **FAIL**, for any number: a₀ > 3σ and a₀ > 0.50 of the value at the largest cluster.

**T3, photon signature** (walker engine, forward walking 6/g). Transverse S_T(q) for |q| < 2/a, all four sizes, fitted by A + Bq + Cq³, with A + Bq + Cq² as the cross-check that enters the errors.
- **PASS**: |A| < 2σ or |A| < 5 % of S_T at |q| = 2/a; B > 3σ; σ_A < 25 % of S_T at |q| = 2/a.

**Must also hold for LIQUID:** starts A and B agree (energies: no pair beyond 4σ and χ² p-value > 0.001; correlations: none beyond 5σ); time line 16/g and 24/g agree at m = 4 within 4σ; forward times 4/g and 6/g agree within 4σ; 800 and 3200 walkers agree at m = 5 within 4σ.

**LIQUID** = T1, T2 and T3 pass and those checks hold. **NOT LIQUID** = T1 or T2 fails. **UNDETERMINED** = anything else.

**One extension is allowed.** If the void network at some μ is UNDETERMINED and σ_p > 0.15, or the constant in (b) is not resolved at 3σ, run the energies four times longer, once (`jobs2.py void MU x4` continues the same runs), and score again. The decision uses the size of the errors only. Nothing else may be extended, shortened or repeated.

## 6. Verdict codes

| code | condition | meaning |
|---|---|---|
| **SC-QICE2-1** | μ = 0 is LIQUID | The photon survives in the simplest version. Model lives, CONJECTURE (independently tested). |
| **SC-QICE2-2** | μ = 0 NOT LIQUID, but LIQUID at μ = 0.25 or 0.5 | The photon needs an added potential V > 0. Model lives with one more free input. |
| **SC-QICE2-3** | NOT LIQUID at μ = 0, 0.25 and 0.5 | **KILL.** The photon exists only close to the tuned point. The ice route on this network is retired. |
| **SC-QICE2-4** | anything else with a passed control | Not settled. Report what would settle it. No tier move. |
| **SC-QICE2-0** | step 2 or 3 below fails | Code or method not trusted. No statement about the void network. |

No threshold, size, sector or run length may be changed after step 3 begins.

## 7. Steps

Folder: put `ice_complex.py` in `~/qice2/` and the files of `QICE2_prereg/` in `~/qice2/work/scripts/`. Run everything from the scripts folder. `runq.py` works for the number of seconds given, then stops; every job checkpoints every 2 minutes and resumes. Repeat it until it says all jobs are finished.

| step | commands | time on 2 cores |
|---|---|---|
| 1. Digests | `sha256sum -c` on the PREREG file and on `QICE2_prereg/SHA256SUMS` | seconds |
| 2. Exact checks | `bash checks.sh` (four lines, all must say PASS) | 6 min |
| 3. Control | `bash setup.sh dia; bash setup.sh void; python3 jobs2.py control; python3 jobs2.py rk`, then `python3 runq.py ../jobs_control.json 570` and `python3 runq.py ../jobs_rk.json 570` until finished, then `python3 score2.py control` | 2.8 h |
| 4. Void network, μ = 0 | `python3 jobs2.py void 0`, then `runq.py ../jobs_void_0.json 570` until finished, then `python3 score2.py void 0` | 4 h |
| 5. Only if μ = 0 is not LIQUID | the same with 0.25, then 0.5 | 5 to 8 h each |
| 6. Report only | in a liquid at μ = 0: κ; the single-mode photon energy ħω(q) = 24 κ S_T(q) g on the void network (12 κ S_T(q) g on spin ice) and the speed from its slope, in g·a/ħ; the spread of S_T over [100], [110], [111] | minutes |
| 7. Is it new? | search for quantum dimer, loop or ice models with ring exchange on the fluorite graph (coordination 8 and 4) | minutes |

**Step 3 must end with `CONTROL PASSED`.** That means spin ice (diamond gauge graph, six-link loops) through the same code and rules is LIQUID at μ = 0 and NOT LIQUID at μ = −1, and S_T goes to a constant at the RK point on both graphs. Its ordered state carries flux and has a 20-link cell; clusters sq23 (480 links), sq35 (1800) and m = 5 (2000) admit it. Published reference: Shannon et al., PRL 108, 067204 (2012), arXiv:1105.4196. **If it says FAILED, stop: SC-QICE2-0.** Do not score or start step 4.

Times are measured for spin ice. For the void network they are extrapolated from its speed at the RK point. If μ = 0 comes out LIQUID, the total is about 7 hours. If the budget runs out, finish μ = 0 first, then 0.25, then 0.5.

## 8. What no outcome can show (unchanged)

Even SC-QICE2-1 is not "BCT gives light". The model still needs a two-state arrow on every window, an insulating medium instead of the corpus superfluid, and free ratios (J/t, t_O/t_T) that set the photon's speed and coupling. The desk check found its charges outrun its light by about J/t. It contains no gravity, no fermions and no prediction of any measured number. If hopping inside an O void depends on which two windows are involved, V = 0 is no longer the simplest version (CN-QICE-02).

## 9. Forecast (disclosed)

SC-QICE2-1 ≈ 45 %, -2 ≈ 15 %, -3 ≈ 10 %, -0 or -4 ≈ 30 %. For: the spin-ice liquid is robust. Against: short loops favour ordered patterns, and the void network's trial state is unusually noisy, which could be a sign of nearby order or nothing at all.

## 10. What the card author has seen

- All of Gate QICE, including the full spin-ice control. **The new rules were chosen after seeing that control**, and applied to its m = 3, 4, 5 data they call μ = 0 a liquid in all three tests and μ = −1 ordered. So the new control is a check of the new code and sizes, and only a weak check of the rules. The rules were also tried on made-up liquids, crystals and confining data (`score2.py selftest`).
- For the void network: the exact 32-link energies; the most flippable pattern, by classical search (two thirds of the loops, one primitive cell, zero flux; flux raises its cost in proportion to the length of the flux line); trial-state energies in the zero-flux sector at m = 3 (−0.157, −0.333, −0.527 per loop at μ = 0.5, 0, −0.5; −0.339 at μ = 0 for a richer trial state) and the spread of the local energy in that trial state at m = 3, 4, 5; and RK-point runs at m = 2 to 6, where the answer is known.
- A rehearsal of the control at about one tenth of its length. It exposed two faults in the draft rules, corrected before this card was hashed: error blocks too short for the settling time, and an
  error rule at μ = −1 that penalised the frozen state for being stable. Full-length spin-ice energies were then run for eight sectors at m = 4 and 5: starts A and B agreed (rms 0.7σ) and matched the first gate.
  The new control uses other seeds.

## 11. Deliverables

`audit/gates/QICE2/`: `gate_QICE2_RESULT.md` (verdict first; digests; contamination statement; the printed tables of `score2.py` for every μ; departures), raw outputs (`../raw/`, the `score2.py` printouts, and per-run block energies), `SHA256SUMS`; notices CN-QICE2-01…; a `NEXT.md` entry; a format-patch on branch `gate-QICE2-result`. End with 🦜 baby-speak. Then a **blind replication by a different model with its own code**, before any tier above CONJECTURE.

## 12. 🦜 Baby-speak

Last time the kitchen scales were wobbly, so we never weighed the parcel.
We found out why. One bag of sugar was too tiny to weigh, and the parcel jiggles so much that the old scales would have got it wrong as well.
So here are new scales. We checked them on things we already know the weight of.
Same question as before: are the little arrows sloshing, or have they frozen into wallpaper?
The parcel is still wrapped. Nobody has peeked.
