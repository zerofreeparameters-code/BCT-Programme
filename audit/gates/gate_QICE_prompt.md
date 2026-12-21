# Gate QICE — pre-registration card (v1)

**Programme:** The Lacuna Project (formerly the BCT Superfluid Lattice Model), Cold Ledger
**Card written:** 22 December 2026, Claude Opus 5.6, at Michel's request
**Status:** PRE-REGISTERED, NOT RUN. The digest is in `audit/gates/PREREG_20261222_QICE.sha256`.
**Type:** kill test of a NEW model. Not a test, repair or rescue of BCT as written.
**Source of the question:** `audit/desk/ICE_PHOTON_2026-11-29/` §8 (desk check, CONJECTURE).

## 1. The question

Put a two-state arrow on every window of the FCC void network. Require every void to be neutral (half its arrows in, half out). Let arrows flip together around the four-window loops. At one special coupling, the Rokhsar–Kivelson (RK) point, the ground state is known exactly: it is an equal mix of all ice states. That point is the *edge* of the liquid, where the photon's speed is zero (ω ∝ k², and T1's κ vanishes). A photon with a real speed needs V below that point, which is why the point itself proves nothing here.

**Away from that point, at the pure ring-exchange point V = 0, is the ground state still a U(1) liquid (the state that carries an emergent photon), or does it freeze into an ordered pattern?**

V = 0 matters because it is what the simplest version of the model gives. Any V ≠ 0 is one more free input.

## 2. The model, exactly

- **Graph:** one octahedral void O (8 windows) and two tetrahedral voids T± (4 windows each) per primitive cell; 8 windows (links) and 6 four-window loops O–T–O–T per cell. This is the bond graph of the fluorite structure. The conventional cube holds 32 links and 24 loops.
- **Variables:** E = ±1 on each link, oriented O→T. **Ice rule:** zero divergence at every void.
- **Hamiltonian** (units g = 1, μ = V/g): H = −Σ_loops (flip + h.c.) + μ Σ_loops (1 if the loop is flippable, else 0). Flippable means all four arrows circulate the same way. RK point: μ = 1, where E₀ = 0 in every sector that contains a flippable loop.
- **Sign problem:** none. All off-diagonal elements are ≤ 0.
- **Flux:** W_i = Σ_links E_l d_l,i / L_i on a cubic torus of edge L_i. It is conserved, and takes even integer values.
- **Clusters:** cubic tori of m conventional cubes per side, m = 2, 3, 4, 5 (256, 864, 2048, 4000 links). L means m.

## 3. Protocol

- Fresh thread or scheduled task, this gate only. Memory and past-chat toggles OFF before, ON after.
- Fetch this card by commit-pinned raw URL, hash it, and compare with the `PREREG` line **before reading it**.
- Allowed inputs: this card and `scripts/ice_complex.py` from the desk check (geometry only). Do not open the desk check's result or any other gate result until the verdict is written.
- Write your own simulation code. The card author's prototype exists; do not ask for it.
- **No-fit clause.** No comparison with α, 137, c, any mass or any measured constant, anywhere.
- Record the model name, seeds, and every departure from this card.

## 4. Steps

**Step 1 — is V = 0 really the simplest version?** On paper: hard-core window bosons, charging energy J per void, hopping t_O, t_T between windows of one void. Show whether the second-order diagonal energy is the same for every ice state (so V = 0 at that order). If it is not, report the V it gives and add that μ to Step 4. This step cannot by itself fail the gate.

**Step 2 — exact checks (halt if any fails).** Zero-flux sector, 32 links:

| cluster | ice states | zero-flux states | E₀ at μ = 1 | μ = 0.5 | μ = 0 |
|---|---|---|---|---|---|
| void network, 1 conventional cube | 44,730 | 3,948 | 0 | −4.482714 | −9.451161 |
| diamond control, 2×2×2 primitive cells | 2,970 | 396 | 0 | −4.000000 | −8.000000 |

Reproduce the counts by enumeration, the energies by exact diagonalisation to 10⁻⁵, and then the void-network energies with the Monte Carlo code to within 3σ, with σ ≤ 0.1 %. (The diamond cluster is small enough to be nearly trivial; it checks the geometry code, not the Monte Carlo.)

**Step 3 — the control must be able to say NO.** Method: zero-temperature Green's-function Monte Carlo with a guiding function (tuned on zero-flux energy only), at least two walker numbers N_w with a 1/N_w check, and forward walking for anything that does not commute with H.
Run spin ice (diamond gauge graph, six-link loops) through the *same* code and the *same* tests as Step 4, at:
- μ = 0, which must come out LIQUID;
- μ = −1, which must come out NOT LIQUID.

Published reference: Shannon et al., PRL 108, 067204 (2012), arXiv:1105.4196. It has the liquid at μ = 0 and a crossing to the ordered "squiggle" state at μ = −0.50 ± 0.03, with cluster-dependent results for −0.5 < μ < −0.3. Squiggle order carries net flux and needs a commensurate cell, so choose control clusters that admit it and say which. If either control point comes out wrong, **stop: SC-QICE-0.**

**Step 4 — the void network.** μ = 0.9, 0.5, 0.25, **0**, −0.5, at m = 2, 3, 4, 5. Before the liquid tests, find the maximally flippable ice states (μ → −∞ limit) by annealing, for all flux sectors reached, and record their flux and unit cell. Run each μ from two starts: a disordered zero-flux state and the maximally flippable state. If the ordered pattern does not fit a cluster, add one that it does fit.

Three tests. **LIQUID needs all three.**

- **T1, flux energy.** For at least four sectors with small W, measure ΔE(W) = E₀(W) − E₀(0).
  Pass: ΔE > 0 in every sector sampled; ΔE·m/W² is constant across sizes and sectors (fit p-value > 0.01); and, for fixed W, ΔE ∝ m^−p with p = 1 within 0.3 and p > 0 at 3σ. (Confinement gives an energy growing with m, p → −1. Flux-carrying order gives ΔE < 0.)
- **T2, no order.** The largest value of S(q)/N over all allowed q ≠ 0, and the flippable-loop order found in the annealing, extrapolate to zero with size within 2σ.
- **T3, photon signature.** The transverse equal-time S_T(q), by forward walking, falls linearly to zero as q → 0. (At μ = 1 it goes to a constant instead. Check that too.)

**NOT LIQUID:** T1 or T2 fails by more than 3σ at the two largest sizes. **UNDETERMINED:** anything else, including starts that disagree.

**Step 5 — where does the liquid end?** If μ = 0 is not liquid, bracket the edge μ_c between the grid points to ±0.1. If μ = −0.5 is still liquid, say so; do not chase the lower edge.

**Step 6 — report only, no verdict.** In the liquid at μ = 0: the flux stiffness κ = ΔE·m/W², the photon speed in units of g·a/ħ from κ and the slope of S_T, and its spread over [100], [110], [111].

**Step 7 — is it new?** Search for quantum dimer, loop or ice models with ring exchange on the fluorite graph (coordination 8 and 4). The card author's quick search found the pyrochlore work and nothing on this graph; that is not a novelty claim.

## 5. Verdict codes

| code | condition | meaning |
|---|---|---|
| **SC-QICE-1** | μ = 0 is LIQUID | The photon survives in the simplest version. Model lives, CONJECTURE (independently tested). |
| **SC-QICE-2** | μ = 0 NOT LIQUID, but LIQUID at μ = 0.5 or 0.25 | The photon needs an added potential V > 0. Model lives with one more free input. |
| **SC-QICE-3** | NOT LIQUID at μ = 0, 0.25 and 0.5 | **KILL.** The photon exists only close to the tuned point. The ice route on this network is retired. |
| **SC-QICE-4** | μ = 0 UNDETERMINED | Sizes or statistics too small. Report what would settle it. No tier move. |
| **SC-QICE-0** | Step 2 or 3 fails | Code or method not trusted. No statement about the void network. |

If μ = 0 is NOT LIQUID and 0.25 or 0.5 is UNDETERMINED with none LIQUID, the code is SC-QICE-4. Thresholds may not be moved after Step 3 begins.

## 6. What no outcome can show

Even SC-QICE-1 is not "BCT gives light". The model still needs a two-state arrow on every window, an insulating medium instead of the corpus superfluid, and free ratios (J/t, t_O/t_T) that set the photon's speed and coupling. The desk check found its charges outrun its light by about J/t. It contains no gravity, no fermions and no prediction of any measured number. Gates PROMOTE, QED-DERIV, LINK, ICE and STIFF, which concern the written theory, are untouched either way.

## 7. Forecast (disclosed)

SC-QICE-1 ≈ 50 %, SC-QICE-2 ≈ 20 %, SC-QICE-3 ≈ 10 %, SC-QICE-0 or 4 ≈ 20 %. For: the spin-ice liquid is robust, and a larger share of loops can flip here (29 % against 17.5 % in the RK ensemble). Against: short loops also favour ordered patterns, and nobody appears to have checked.

## 8. What the card author has seen

Written in a thread with memory and past chats ON, after the ICE_PHOTON desk check was read. A prototype was run to check feasibility, only on: the 32-link clusters in Step 2, and the RK point (μ = 1, where E₀ = 0) at m = 2, 3, 4. **No flux gap, order parameter, S(q), or energy at μ < 1 beyond 32 links was computed.** One caution: at m = 4 with only 50 walkers and a short projection the RK energy came out +0.04 ± 0.015 instead of 0, so short runs are not to be trusted.

## 9. Cost

Prototype speed is about 2×10⁵ flips per second per core at m = 4. Estimate, not a measurement: 8–20 hours on 2 cores for Steps 3–5, of which the control is roughly a third. **The run must checkpoint and resume.** If the budget runs out, finish μ = 0 first, then 0.5, 0.25, 0.9, −0.5.

## 10. Deliverables

`audit/gates/QICE/`: `gate_QICE_RESULT.md` (verdict first; hash check; contamination statement; table of all three tests at every μ and size; departures), scripts, raw outputs, `SHA256SUMS`; notices CN-QICE-01…; a `NEXT.md` entry; a format-patch on branch `gate-QICE-result`. End with 🦜 baby-speak. Then a **blind replication by a different model**, before any tier above CONJECTURE.

## 11. 🦜 Baby-speak

Every doorway between the gaps has a little arrow. Half in, half out, at every gap. When four arrows chase each other round a loop, they can all flip together. At one magic setting of the dial we know exactly what the jumble does: it sloshes, but its light only just stands still. This test turns the dial off the magic setting, to plain zero, and looks: is the jumble still sloshing like a liquid, or has it frozen into wallpaper? Sloshing means light that moves. Wallpaper means no light, and we say so and close the shed.
