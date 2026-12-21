# Gate QICE — result

**Verdict: SC-QICE-0. The control did not pass, so the gate stopped at Step 3. No statement about the void network.**
**Run:** 22 December 2026, Claude Opus 5.6 (`claude-opus-5-6`), fresh thread, this gate only.
**Card:** `gate_QICE_prompt.md`, sha256 `99d942e2a448393bcf05a5fb56f42cbe71d9e122b3f8900857f6ab9a58d466c3` (matches PREREG, checked before reading).
**Geometry script:** `ice_complex.py`, sha256 `4c14211833e2d534504b70af309c0162fb60b9619a68d4db59b3d37e4887faf6` (matches).

## 1. What happened, in five lines

1. Step 1: V = 0 **is** the simplest version, for the model the card defines (one hopping number per void type).
2. Step 2: every exact number on the card was reproduced, and the Monte Carlo agrees with them. Pass.
3. Step 3, spin ice at μ = −1: **NOT LIQUID**, as it must. Overwhelming (more than 100σ).
4. Step 3, spin ice at μ = 0: scored **UNDETERMINED**. It had to be LIQUID. Two of the three tests miss the pre-registered rule.
5. The card says: if either control point comes out wrong, stop. Steps 4 to 7 were not run.

**This is a failure of the test as designed. It is not evidence for or against a photon on the void network.**
The likely cause is identified in §5: the smallest control cluster (m = 2, 128 links) is too small to follow the 1/m law.
That reading is post hoc and does not change the code.

## 2. Step 1 — is V = 0 the simplest version?

Hard-core bosons on windows, H₀ = J Σ_v Q_v², hops t_O and t_T between any two windows of one void.
One hop inside a void leaves that void's count alone and puts charge −1 and +1 on the two far voids, so every intermediate state costs 2J.

- **Diagonal part.** Hop and hop back gives −t²/(2J) for each (full window, empty window) pair of a void. The ice rule fixes the number of
  such pairs: 4 × 4 = 16 at an O void, 2 × 2 = 4 at a T void. So the energy is −(16 t_O² + 8 t_T²)/(2J) per primitive cell, **the same for every
  ice state: V = 0 at second order.** Checked on all 44,730 ice states of the 32-link cluster: the spread is zero.
- **Off-diagonal part.** The only two-hop routes to a different ice state are the four-window flips, two orders each through the O voids and through
  the T voids: g = (t_O² + t_T²)/J. Checked by listing every two-hop process from a random 256-link ice state: exactly the 54 flippable loops, nothing else.
- **Caveat.** This needs t_O to be the same for all 28 window pairs of an O void. If only windows that share an edge can swap, the second-order energy
  is *not* constant. The nearest one-number description is V ≈ −0.7 t_O²/J per flippable loop, and it fits poorly (two thirds of the variation is left).
  That is a different model from the card's; it would be one more free input.

## 3. Step 2 — exact checks: PASS

| cluster | ice states | zero-flux | E₀ at μ = 1 | 0.5 | 0 |
|---|---|---|---|---|---|
| void network, 32 links | 44,730 ✓ | 3,948 ✓ | 0 ✓ | −4.482714 ✓ | −9.451161 ✓ |
| diamond, 32 links | 2,970 ✓ | 396 ✓ | 0 ✓ | −4.000000 ✓ | −8.000000 ✓ |

Monte Carlo, void network, 32 links:

| μ | walkers | E₀ | exact | difference | σ/E |
|---|---|---|---|---|---|
| 0.5 | 50 | −4.48340 ± 0.00181 | −4.482714 | −0.4σ | 0.040 % |
| 0.5 | 200 | −4.48010 ± 0.00171 | −4.482714 | +1.5σ | 0.038 % |
| 0 | 50 | −9.44864 ± 0.00268 | −9.451161 | +0.9σ | 0.028 % |
| 0 | 200 | −9.45158 ± 0.00247 | −9.451161 | −0.2σ | 0.026 % |

At μ = 1 the local energy is exactly 0 for every walker.
Extra check, not asked for: forward-walked ⟨N_flippable⟩ and the full link and loop correlation matrices agree with the exact 32-link ground state
at both μ (rms deviation about 1σ for forward times of 4/g and 6/g).

## 4. Step 3 — the control

**Clusters.** Cubic m = 2, 3, 4, 5. A search of every periodic cell up to 18 primitive cells found the most flippable spin-ice pattern: 40 % of loops, 5 primitive
cells (20 links), flux along a cube axis. Free annealing of the 2000-link cluster over all flux sectors reached the same share and the same flux. This is taken to be the published "squiggle";
the paper itself was not opened. It fits m = 5 but not m = 2, 3, 4, so two cells that admit it were added: sq23 (480 links) and sq35 (1800 links).
Scoring rules were frozen in `ANALYSIS_PLAN.md` (sha256 `67ff5832d3a632ba848365d945e96ee8631ff6a7aa44b25b702b9861bc2eed05`) before any control run.

### μ = 0 — must be LIQUID, came out UNDETERMINED

T1, flux gaps. y = ΔE·m/W² should be one constant.

| m | links | E₀(0) | y(2,0,0) | y(2,2,0) | y(2,2,2) | y(4,0,0) |
|---|---|---|---|---|---|---|
| 2 | 128 | −24.6333(14) | 0.2748(10) | 0.2525(5) | 0.2562(4) | 0.2124(3) |
| 3 | 432 | −81.9656(33) | 0.2040(36) | 0.2151(19) | 0.2176(12) | 0.2117(11) |
| 4 | 1024 | −193.7521(60) | 0.2124(92) | 0.2168(47) | 0.2201(30) | 0.2137(22) |
| 5 | 2000 | −378.167(15) | 0.204(28) | 0.206(13) | 0.2179(89) | 0.2200(65) |

| T1 item | result | rule | met? |
|---|---|---|---|
| all gaps positive, squiggle sector included | yes (squiggle +4.00, +14.91, +16.54) | > 0 | yes |
| one constant, with the 3 % allowance of the plan | χ² = 109 for 15, p = 2×10⁻¹⁶ | p > 0.01 | **no** |
| one constant, statistical errors only | p = 0 | p > 0.01 | **no** |
| power p for (2,0,0), (2,2,0), (2,2,2), (4,0,0) | 1.60(4), 1.33(2), 1.33(1), 1.00(1) | within 0.3 of 1 | **no** (three of four) |
| starts A and B | 25 pairs, χ² p = 0.75 | agree | yes |

T2, order. Values shrink like 1/volume in every item.

| item | m = 2 | 3 | 4 | 5 | infinite size | within 2σ of zero? |
|---|---|---|---|---|---|---|
| A links, q ≠ 0 | 0.01828 | 0.00546 | 0.00236 | 0.00124 | +0.00009(6) | yes |
| B loops, q ≠ 0 | 0.00276 | 0.00124 | 0.00056 | 0.00027 | −0.00004(1) | **no** (slightly *below* zero) |
| C loops, q = 0 | 0.00060 | 0.00016 | 0.00007 | 0.00003 | 0.00000(1) | yes |
| D links, q = 0 | 0 | 0 | 0 | 0 | 0 | yes (the ice rule plus zero flux force it) |

T3, photon signature: **pass.** S_T(q) = A + Bq + Cq³ with A = +0.002 ± 0.021 and B = +0.281 ± 0.039 (nine |q| values, m = 3, 4, 5).
At μ = 1 it goes to a constant instead, A = +0.659 ± 0.013, B = 0.011 ± 0.015, as the card requires.

### μ = −1 — must be NOT LIQUID, came out NOT LIQUID

| cluster | ΔE of the squiggle sector |
|---|---|
| sq23, 480 links | −17.64(4) |
| sq35, 1800 links | −113.3(4) |
| m = 5, 2000 links | −107.0(8) |

T1 fails by far more than 3σ at the two largest sizes. T2 fails too: link order A = 0.1983, 0.1979, 0.1975 on the three clusters, flat with size.
The disordered start at 2000 links froze into the squiggle by itself and reached the same energy as the ordered start.
In the zero-flux sector at m = 4 and 5 the runs are noisy and not fully settled; nothing above depends on them.

## 5. Why μ = 0 missed (post hoc, NOT used for the verdict)

- **Not a coding error, as far as can be checked.** The same code matches exact diagonalisation in 15 flux sectors of three small diamond clusters
  (χ² = 9.0 for 15, worst 1.2σ).
- **The misfit is all m = 2.** Leave out the 128-link cluster and T1 meets every rule with the plan's 3 % allowance: κ = 0.2146(26), p = 0.95, powers 0.90(14), 1.00(7),
  0.97(4), 0.95(3). A straight-line T2 fit through m = 3, 4, 5 gives item B = 0.00001(3).
- **A second design problem.** With statistical errors only, even m = 3, 4, 5 gives p = 10⁻⁵, because the errors are down to 0.5 % and real lattice corrections
  are about 1 to 3 %. "One constant, p > 0.01" with no allowance rejects *any* liquid once the run is good enough.
- Leaving out m = 2 was a choice open before Step 3 and was not made. Making it now, having seen the numbers, would be moving a threshold.

## 6. What this does and does not say

- It says nothing about the void network. **No flux gap, order parameter, S(q) or projected energy at μ < 1 was computed for the void network above 32 links**, so that question is still blind.
- No tier moves. No comparison with α, 137, c, a mass or any measured constant was made anywhere.
- It does not show spin ice is not a liquid at μ = 0. The published result stands; this scoring rule could not confirm it.

## 7. If the gate is to be run again

It needs a new card (v2) with its own PREREG line and a fresh thread. Suggested changes, all learned from the control and none from the void network:

1. T1 fits use m ≥ 3 for both graphs, with m = 6 added; m = 2 reported only.
2. State the error model on the card (for example a 3 % allowance per point).
3. T2 is one-sided: order means a *positive* infinite-size value.
4. The author of v2 should say they have seen this control.

The code runs at 5×10⁵ (diamond) to 2×10⁶ (void) flips per second per core, so Step 4 looks like a few hours on two cores. That is an estimate.

## 8. Departures and contamination

1. **Out of order (my slip).** Before the control finished I ran two pieces of Step 4 preparation on the void network: the classical search for its most flippable
   ice state (best 2/3 of loops, one primitive cell, zero flux) and test-tuning of the guiding function on m = 2, 3 at μ = 0.5, 0, −0.5 (variational zero-flux energies only,
   −0.157, −0.333, −0.527 per loop at m = 3). A few-second speed test was also run at m = 2, μ = 1, where E₀ = 0 is known. A v2 author who reads this has seen those numbers.
2. The 3 % allowance in T1 is my addition, fixed before Step 3 because the card gives no error model. It did not change the outcome; both versions fail.
3. After μ = 0 was first scored, a crash in the T3 script was fixed (a clash of array labels). No definition changed.
4. One S(q) file (m = 5, squiggle sector, μ = −1, start A) was dropped: its weights overflowed while the walkers were still freezing. Its energy is used.
5. Steps 4, 5, 6 and 7 were not run. The literature search of Step 7 was not done.
6. **Contamination.** Memory was off and no past chats were searched. The thread was attached to the project, so the *names* of project files were visible, including
   a draft of this card. None was opened. No other gate result and no ICE_PHOTON result was read before this verdict was written.

## 9. Reproduce

`scripts/README.md` has the commands. Seeds: 30001 to 30153 for the control (one per job, in `raw/jobs3.json`), 51 to 59 and 77 for Step 2, 901 to 906 for the flux-sector check.
Walkers 800 and 200, resampling step 0.05/g, 30/g discarded, 400/g or 1600/g measured. Total 9.0×10⁹ flips, 2 h 10 min on two cores.

## 10. Notices

- **CN-QICE-01 — PROVEN.** With one hopping number per void type, the second-order diagonal energy is the same for every ice state, so V = 0 at that order, and g = (t_O² + t_T²)/J.
- **CN-QICE-02 — PROVEN.** If the hopping inside an O void depends on which two windows are involved, V = 0 no longer follows, and the extra term is not of the form V × (flippable loops).
- **CN-QICE-03 — PROVEN (numerical).** The card's Step 2 table (counts and energies, both graphs) is reproduced by independent code, and the Monte Carlo and its forward walking match it.
- **CN-QICE-04 — PROVEN (numerical).** Under the rules frozen before Step 3, the μ = 0 control scores UNDETERMINED and the μ = −1 control NOT LIQUID. Code SC-QICE-0.
- **CN-QICE-05 — CONJECTURE (post hoc).** The μ = 0 miss comes from the 128-link cluster alone; with m ≥ 3 and a 3 % allowance the control meets T1.
- **CN-QICE-06 — ASSERTED.** The card's T1 rule "one constant, p > 0.01" has no error model and rejects any liquid at high enough precision. A v2 card needs one.

## 11. 🦜 Baby-speak

Before weighing the mystery parcel, you weigh a bag of sugar you already know. That is the control.
One bag was supposed to say "frozen", and it said "frozen", very loudly. Good.
The other was supposed to say "sloshing". It sloshed, and its light even moved the way light should. But one rule said "all four sizes of bag must line up", and the tiniest
bag was too tiny to line up.
We wrote the rule down before we looked, so we do not get to cross out the tiny bag now. Scales not trusted. Parcel stays shut.
Nobody peeked inside, so we can fix the scales, write a new rule, and weigh again.
