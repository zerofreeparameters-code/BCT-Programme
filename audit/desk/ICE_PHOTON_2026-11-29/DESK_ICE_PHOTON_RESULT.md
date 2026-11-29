# Desk-check ICE_PHOTON: does an ice rule on the FCC void network give a photon?

**Date:** 29 November 2026 (Melbourne). Claude Opus 5.5, chat thread inside the BCT Project.
**Status:** desk-check, **not a gate**. Same-session, one instance, not blind: memory and past-chats were **ON**, and Gate ICE's result, DL-BETA's verdict lines and the 23 Nov desk-check were read before any computation. Everything below is capped at **CONJECTURE**.
**Asked by:** Michel, after a conversation about how one would attempt unification. The suggestion (Claude's) was quantum spin ice. Spins on corner-sharing tetrahedra obey an "ice rule", and an emergent photon comes out. The question was whether the same thing works on the BCT void network. Michel: "Go for it."
**Inputs:** FCC geometry only (a = sphere diameter = ℓ_P; R = a/2). No corpus constant is used. No comparison with α, 137 or any measured number is made.
**Scripts** (`scripts/`): `ice_complex.py` (shared: both cell complexes), `ice1_topology.py`, `ice2_mc.py` (+ `run_mc.sh`), `ice3_bands.py`, `ice4_ring.py`. **Outputs** (`output/`): `ice1_topology.txt`, `ice2_mc_void.txt`, `ice2_mc_pyro.txt`, `ice3_bands.txt`, `ice4_ring.txt`.

## Verdict in one paragraph

**The geometry passes; the physics costs.** Put a two-state variable on every window and require every void to be neutral, meaning exactly half its windows "in" (the ice rule). Then the FCC void network is a classical **Coulomb phase**, on the same footing as pyrochlore spin ice (the established case, run alongside as a control). By the standard Rokhsar–Kivelson argument, the quantum version carries an emergent **photon**: two polarisations, degenerate and isotropic, plus three gapped "optical" gauge branches, one of them perfectly flat. The magnetic (ring-exchange) term arises at second order, one order lower than in spin ice. So in that respect the void network is a *better* host than the real material.

This computes Gate ICE's steelman (CN-ICE-07), which ICE declared and did not run. Two of ICE's statements need amending as a result (§5).

The cost is that none of this comes from the BCT superfluid. It needs:
- a new two-state degree of freedom on every window;
- a void charging energy large enough to enforce the rule, which is an insulating regime, the opposite of the corpus superfluid;
- at least three further ratios. The photon's speed and its fine-structure constant are set by those ratios, not by the geometry.

And it carries a structural defect: the emergent charges outrun the emergent light by a factor of about J/t. Light comes out of this construction. Our electromagnetism, with its single light cone and its α, does not.

## 1. The void network as a gauge complex (`ice1_topology.py`)

The void network is built as a full cell complex (the dual of the tetrahedral–octahedral honeycomb):

| per primitive cell | void complex | pyrochlore control |
|---|---|---|
| nodes (where Gauss's law lives) | 3: O (degree 8), T+ and T− (degree 4) | 2 diamond sites (degree 4) |
| links (where E lives) | 8 windows, all length √6/4 a = 0.6124 a | 4 bonds (pyrochlore spins), 0.6124 a |
| plaquettes (where B lives) | 6 four-window loops O–T–O–T, one per FCC bond | 4 hexagons |
| 3-cells | 1 rhombic dodecahedron per FCC site (12 rhombic faces = 12 bonds) | 2 adamantane cages |

The graph matches Gate ICE's CN-ICE-01 (12 voids, 32 windows, 24 four-loops per conventional cell). It also matches DL-BETA's counts (3 nodes, 8 spatial links per cell).

Checks:
- **Euler characteristic:** n₀ − n₁ + n₂ − n₃ = 0, as a 3-torus requires.
- **Orientations:** consistent, with |d₁d₀| ≤ 1.8×10⁻¹⁵ and |d₂d₁| ≤ 2.6×10⁻¹⁵ over 25 random k.
- **Ranks at generic k:** (d₀, d₁, d₂) = (3, 5, 1), so the complex is **exact**. There is no local zero-energy magnetic mode.
- **At k = 0:** H¹ has dimension 3, the three global flux sectors.

The void complex carries **5 transverse gauge components per cell**. The cubic and pyrochlore lattices carry 2. So there are 2 photon polarisations plus 3 optical branches.

**Pauling estimate** of the ice-rule entropy: S/cell = ln(630/64) = 2.2868, i.e. 0.2858 per window. The pyrochlore control gives 0.2027 per spin = ½ ln(3/2), Pauling's spin-ice value, which confirms the method. The void manifold is extensive and richer than spin ice's.

## 2. The ice manifold is a Coulomb phase (`ice2_mc.py`)

**Ensemble.** Every ice state (E = ±1 on each window, zero divergence at every void: 2-in-2-out at T, 4-in-4-out at O) carries equal weight. This is the large-charging-energy limit. By the RK argument it is also the equal-time ensemble of the quantum ground state at the RK point.

**Algorithm.** Barkema–Newman short loops (PRE 57, 1155 (1998)): walk along outgoing arrows from a random void, choosing uniformly, stop at the first revisited void, and reverse the closed directed cycle. Detailed balance holds with mixed out-degrees. A void on the cycle keeps its out-degree after the flip, and the walk's tail is untouched, so the forward and reverse probabilities match term by term. Loops that wrap the torus change the flux sector, so winding is sampled.

**Runs.** 2,000 sweeps of equilibration plus 10,000 measured, block errors. Each run starts from a fully polarised ice state, and every run passed its first-quarter vs last-quarter equilibration check.

| L (primitive cells per side) | 4 | 6 | 8 | 10 | 12 | 14 |
|---|---|---|---|---|---|---|
| void network ⟨n·n⟩/L | 7.21(6) | 7.22(6) | 7.12(8) | 7.15(15) | 7.22(20) | — |
| pyrochlore control ⟨n·n⟩/L | 4.46(4) | 4.53(3) | 4.48(4) | 4.48(4) | 4.49(3) | 4.48(5) |

- **Flux stiffness.** The winding numbers n are integers, checked every sweep. Their variance grows ∝ L, with ⟨n·n⟩/L constant across a 27-fold change in volume. That is the Coulomb-phase signature (Henley, Annu. Rev. CMP 1, 179 (2010)). An ordered or confined state would send it to zero, and free fluxes would grow ∝ L².
- **Pinch points.** S_long(q) ≈ 0 and S_trans(q) stays finite down to the smallest q at L = 12: 0.196 (void) and 0.258 (control, L = 14). That is the transverse-projector form of a Coulomb phase.
- **Exact ice checks.** Window-pair correlations at a void are −1/7 at O and −1/3 at T, to six figures.
- **Flippable loops** (where ring exchange acts): 29.11 % of four-window loops on the void network, against 17.51 % of hexagons in spin ice.

## 3. The photon (`ice3_bands.py`)

The Gaussian Coulomb-phase theory is H = (U/2) Σ E² + (K/2) Σ B², with Gauss's law. All windows are equivalent by symmetry, and so are all loops, so one U and one K is the general nearest-neighbour form. Cross terms would reshape the optical bands but cannot change the photon count or its leading isotropy, which O_h fixes.

- **Photon.** Two branches, degenerate, linear. v² = 0.2500 along [100], [110], [111] and a random direction, with a spread of 0.001 %. So **c = ½ √(UK) a** (pyrochlore control: c = √2 √(UK) a).
- **Bands** (ω/√(UK)):

  | point | branches |
  |---|---|
  | Γ | 0, 0, 2√2 ×3 |
  | X, W | 2, 2, 2, 2, 2√2 |
  | L | √2, √2, √6, √6, 2√2 |
  | K | 1.848, 1.848, 2.141, 2.141, 2√2 |

  The photon band tops out at ω = 2√(UK) at X and W, where it touches the optical branches.
- **The highest optical branch is exactly flat** at ω = 2√2 √(UK), so it is a localised gauge mode. It is recorded only. No reading is attached.

## 4. Where the magnetic term comes from, and the speed problem (`ice4_ring.py`)

**Microscopic model.** Hard-core bosons on the windows, with n_w = 0 or 1 and E_w = n_w − ½ oriented O→T. A charging energy J Σ_v (N_v − z_v/2)² holds every void at half its windows: the ice rule is "each void neutral". Hopping −t moves a boson between two windows of the same void (t_O in octahedral voids, t_T in tetrahedral).

- **Ring exchange.** One hop breaks the rule at two voids, costing 2J. A second hop around a four-window loop restores it. So the ring term arises at **second order: g = (t_O² + t_T²)/J**. Exact diagonalisation of one loop agrees: the ratio ED/formula is 0.9307 at t/J = 0.2, 0.9951 at 0.05, and 0.9998 at 0.01. Pyrochlore needs third order (g ∝ t³/J²).
- **Speed.** An emergent charge (a void one boson over) moves at first order, v_charge ~ t a/ħ. The photon speed comes from g, so c ~ g a/ħ ~ (t/J) t a/ħ, with the O(1) factor ½√(UK) a from §3. Hence **v_charge/c ~ J/t**, and J/t ≫ 1 is exactly what the hard ice rule needs. **The charges outrun the light.** There is Cherenkov emission and no common light cone. This is the same as in quantum spin ice, whose emergent QED shows copious Cherenkov radiation (Pace, Morampudi, Moessner, Laumann, arXiv:2009.04499, PRL 127 (2021)). The void network softens the mismatch from (J/t)² to J/t but does not remove it.
- **α.** In quantum spin ice the emergent fine-structure constant is more than an order of magnitude larger than 1/137. It can be tuned from zero up to the confinement limit by changing the microscopic Hamiltonian (Pace et al.). Here it likewise depends on V/g and t_O/t_T. **The geometry does not fix α.**

## 5. What this does to the ledger (recommendations, not tier moves)

- **CN-ICE-07 (computed).** ICE declared "the FCC network's short girth and dense ring-exchange plausibly give a geometry-fixed Coulomb photon (CONJECTURE — full ice computation not performed, unnecessary)". Computed here:
  - The Coulomb phase and the photon's **existence, polarisation count and isotropy** are geometry-fixed. That half stands, at CONJECTURE.
  - The photon's **speed and coupling** are not geometry-fixed: c ∝ (t_O² + t_T²) a/(Jħ), and α depends on V/g. "Geometry-fixed Coulomb photon" should read "geometry-permitted Coulomb photon".
- **CN-ICE-05 (amend).** "3D compact-U(1) confines (Polyakov) absent monopole suppression." Polyakov's theorem is for two space dimensions plus time. In three space dimensions compact U(1) has a Coulomb phase at weak coupling. ICE's own deliverable says so ("unlike 3D, 4D/3+1D is not always confining"), and DL-BETA P50 measured where it begins on this very network (β_c = 1.25771 ± 0.00107, CONJECTURE). SC-ICE-1 itself stands on CN-ICE-03/04/06: a neutral double layer is soft, and the soft branch is a superfluid rotor model with one scalar Goldstone mode and no gauge field.
- **CN-ICE-03 is untouched.** A neutral double layer still does not supply the hard rule. Here the hard rule is an *input* (the charging energy J), not a property of the dipole sheet.

## 6. Inputs counted, and how this sits beside DL

| | DL (DL-STIFF: β free) | ice route (this note) |
|---|---|---|
| gauge field | added as a fundamental U(1) link field | emerges from two-state window variables |
| Gauss's law | postulated | emerges from the charging energy (each void neutral) |
| new degrees of freedom | the link field | a two-state variable per window (hard-core window bosons; or a window double-layer polarity, if one could be made two-state) |
| free ratios | β (one) | J/t, t_O/t_T, V/g (at least three) |
| c and α | from β, not derived | from the ratios, not derived; charges faster than light |
| relation to the corpus superfluid | decoupled | rival phases of the same kind of boson: the photon needs the insulating regime (E_C ≫ E_J), while the corpus sits at E_J/E_C = 2n̄²(ξ/a)² ≈ 10.7 n̄² ≫ 1 (CN-ICE-04) |

The ice route is not cheaper in inputs than DL. What it buys is that the gauge structure is a *pattern of the medium in the windows* rather than a field laid on top of it. That is the shape Michel's medium picture asks for. Its price is that the medium must be in the opposite (insulating) phase from the one the corpus describes, or else there must be a second species, which is another input.

## 7. What this does and does not establish

**Established** (CONJECTURE, geometry only, same-session):
- The FCC void network is an exact gauge complex with 2 photon polarisations plus 3 optical branches (§1, §3).
- Its ice manifold is a Coulomb phase, with flux stiffness ∝ L for L = 4–12 against the spin-ice control (§2).
- Ring exchange arises at second order, and the emergent charges are faster than the emergent light by about J/t (§4).

**Not established:**
- The quantum U(1) liquid's extent away from the RK point. At the pure ring-exchange point (V = 0) an ordered state could win. Shannon et al., PRL 108, 067204 (2012), found a quantum-ice U(1) liquid there for spin ice by quantum Monte Carlo, and also identified a competing ordered "squiggle" state, but nothing has been computed for this network.
- Any value of c or α; chiral fermions (Nielsen–Ninomiya untouched; ice-rule defects are bosons); gravity; anything about BCT-as-written.

**References:**
- Hermele, Fisher & Balents, PRB 69, 064404 (2004): the U(1) spin liquid and its photon.
- Henley 2010 (above): the Coulomb phase.
- Rehn & Moessner, Phil. Trans. R. Soc. A 374, 20160093 (2016): review.

## 8. Does it earn a card?

Yes, one, after anything already queued. **Gate QICE (proposed):** quantum Monte Carlo (Green's-function or stochastic-series-expansion) of H = −g Σ_p (O_p + O_p†) + V Σ_p (flippable) on the ice manifold of the void complex.
- **Calibration first:** the diamond control must reproduce Shannon et al.'s U(1) liquid at V = 0.
- **Q1:** is the void network's ground state at V = 0 a U(1) liquid (linear photon, no Bragg peaks, flux stiffness ∝ L)?
- **Q2:** the liquid's extent in V/g.
- **Q3:** c/(g a/ħ) at V = 0.
- **Kill:** an ordered ground state at V = 0 with the liquid confined to a vanishing window at the RK point.
- **No-fit clause:** no comparison with α or 137.

This is heavy computing (a scheduled cloud task, not a chat). It answers the one question this note cannot: does the photon survive away from the special point?

## 9. 🦜 Baby-speak

Imagine every little doorway between the gaps in the ball-stack has a switch that points one way or the other. Add one rule: every gap must have exactly half its doorways pointing in and half pointing out, so no gap ends up "charged". There are still a huge number of ways to set the switches. We checked, with a computer shuffling them around, that this enormous jumble behaves like a liquid of electric field lines. Then, if the switches can quantum-flip around little four-doorway loops, the jumble carries a wave: light, with both of its polarisations, travelling the same speed in every direction. Your void network does this even better than the real crystals where physicists have found it. Its loops are shorter, so the flipping is easier.

The catch is everything we had to add to get there. Something new has to live in the doorways. The rule has to be enforced by a big energy, which means the medium is frozen into a kind of insulator, not the flowing superfluid the BCT papers describe. And the strength of this light, its own "1/137", is a dial set by those added energies, not by the shape of the lattice. Also the charges in this world run faster than its light, which ours never do.

So it's real light from a real lattice. It isn't yet our light, and it isn't the superfluid's. One more computation (Gate QICE) would tell us whether it survives away from the special point where it's guaranteed.
