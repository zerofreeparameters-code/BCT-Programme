# Gate VOID_BELLS — pre-registration card

**Programme:** The Lacuna Project (formerly the BCT Superfluid Lattice Model), Cold Ledger
**Card written:** 29 November 2026, Claude Fable 5.1, at Michel's request (next step after Gate BB-ALPHA)
**Status:** PRE-REGISTERED, NOT RUN.
**Type:** verification gate — test, by an independent method, the void-network spectrum found in desk-check BUBBLE_BELLS2: an acoustic band with a geometry-fixed top, a complete band gap, and localised chamber ("void bell") modes.
**Depends on:** Gate BB-ALPHA (SC-BBA-1, `audit/gates/BBALPHA/`): α_∞ = 1.64 ± 0.02 for the FCC void network. Desk-check `audit/desk/BUBBLE_BELLS2_2026-11-23/` (same-session, CONJECTURE) is the source of the numbers in §1 and is **not** to be opened until Step 2 is written down (§2).
**Sources pinned at:** commit `61a4d8c` of `zerofreeparameters-code/BCT-Programme`.

## 0. Conventions (read before anything else)

- Geometry: rigid, mutually touching, impenetrable spheres of radius R on the FCC lattice; the fluid fills the void network only; porosity φ = 1 − π/(3√2) = 0.259520.
- **Length unit:** a ≡ 2R = the nearest-neighbour spacing = the sphere diameter. The FCC conventional cube then has edge a√2 and holds 4 spheres. (Every "1/a²" below is in this unit. Do not use the cube edge as a.)
- Operator: −∇² on the void region with the Neumann (no-flow) condition on every sphere surface and Bloch conditions on the FCC translations. Eigenvalues λ_n(K) in 1/a². Hydrodynamic sound: ω² = c_s² λ. Bogoliubov energy, where quoted: ε(λ) = √(λ(λ + 2μ)) in units ħ²/2m = 1, with μ = 1/ξ² and ξ = 2.31754 a carried as given (CN-C1-04); so μ = 0.18618 /a².
- Brillouin-zone labels are the standard FCC ones (Γ, X, L, W, K). With a_c = a√2 the cube edge, X = (2π/a_c)(1,0,0) so |K|² = 4π²/a_c² = 2π²/a² = 19.739 /a²; L = (π/a_c)(1,1,1), |K|² = 14.804 /a²; W = (2π/a_c)(1,½,0), |K|² = 24.674 /a². Free-space λ₀(K) = |K|².

## 1. The claims under test (in-house FD values, N = 160 finest grid, 1/N-extrapolated)

1. **Acoustic band top.** λ₀(K) reaches its maximum at X (degenerate with W): λ_ac(X) = 8.82 /a² at N = 160, **extrapolated 9.6 ± 0.5 /a²**; at L, 5.4–5.7 /a². The K → 0 slope is 1/α_∞ (Gate BB-ALPHA).
2. **A complete gap.** The second band's minimum over the whole zone is at X: λ₁(X) = 14.50 /a² at N = 160, **extrapolated 15.1–15.3 /a²**. No eigenvalue anywhere in the zone lies between the acoustic top and this value; gap ratio bottom/top ≈ 1.6.
3. **Chamber bands.** The second band rises from X to Γ (≈ 24–25 /a² at Γ, the lowest void-chamber mode). A **three-fold degenerate, nearly flat** level sits at Γ at ≈ 46.0–46.5 /a² (44.4 at N = 160), with bandwidth across Γ–X–L ≈ 4 % of its value.

These are claims about the Neumann spectrum of a classical geometry. Nothing here says the void fluid is light; nothing here is observable.

## 2. Blinding

Switch off "Search and reference past chats" and "Generate memory from chats" before the thread; on after. Do **not** open `audit/desk/BUBBLE_BELLS2_2026-11-23/` (scripts, outputs, result) or `audit/gates/BUBBLE_BELLS/` until Step 2 below is written down. The numbers in §1 are the only in-house input and are the thing being tested.

## 3. Steps, in order

**Step 1 — sanity anchor (K1).** Compute the K → 0 slope |K|²/λ₀ of the acoustic band with the independent method of Step 2 and compare with α_∞ = 1.64 ± 0.02 from Gate BB-ALPHA. K1 passes if within 5 %. A K1 failure halts the gate (SC-VB-0): the method is not resolving the geometry.

**Step 2 — independent computation.** Compute λ_n(K) for n = 0…4 by a method that shares no discretisation with a Cartesian finite-difference staircase: a Fourier–Galerkin (plane-wave) expansion with the sphere indicator, a boundary-element / Nyström solve of the Neumann problem, or a finite-element solve on a body-fitted (unstructured) mesh. Use ≥ 2 resolutions and a stated extrapolation with an error estimate. Evaluate (a) along the path Γ–X–W–K–Γ–L and (b) on a sample of ≥ 50 K-points covering the irreducible zone, so that "complete gap" is tested over the zone, not only along the path. Report λ_ac at X, L, W; max_K λ₀; min_K λ₁ and where it occurs; the lowest λ₁ at Γ.

**Step 3 — the flat triplet.** Report the Γ value of the three-fold level near 46 /a² and its bandwidth along Γ–X and Γ–L (max − min over the path, as a fraction of the Γ value). Confirm the degeneracy (three eigenvalues equal to the method's precision at Γ) and its symmetry label if the method gives it.

**Step 4 — literature.** Search for published Neumann (rigid-wall) acoustic band structures of a fluid in a close-packed or near-close-packed array of rigid spheres: sonic/phononic crystals of rigid spheres in a fluid at high filling fraction (multiple-scattering and layer-KKR results), fourth-sound or "porous FCC" superleak band structures, and periodic-Neumann-Laplacian spectral results for touching-sphere geometries. Record any value for the acoustic top, the first gap, or a localised chamber mode, with the source's filling fraction and how the value was obtained. "None found" is an acceptable result; say what was searched.

**Step 5 — number list.** Tabulate, in 1/a² and in Bogoliubov units of μ: λ_ac(X), λ_ac(L), max_K λ₀, min_K λ₁ (and its K), λ₁(Γ), the triplet value and bandwidth, the gap ratio. Propagate the method's error estimate to each.

## 4. Verdict codes

- **SC-VB-1 (stands):** Step 2's λ_ac(X) lies within 10 % of 9.6 /a² **and** the gap is complete over the sampled zone with min_K λ₁ > 1.20 × max_K λ₀. Append "(with triplet)" if Step 3 gives the Γ value within 3 % of 46.2 /a² and a bandwidth < 10 %; otherwise the triplet is PARTIAL and said so. Spectrum moves to **CONJECTURE (independently anchored)**.
- **SC-VB-2 (stands with a shift):** the gap is complete but λ_ac(X) or min_K λ₁ sits 10–25 % from the §1 values. Record the corrected numbers; the desk-check's are superseded.
- **SC-VB-3 (fails):** the gap closes anywhere in the sampled zone (min_K λ₁ ≤ max_K λ₀), **or** λ_ac(X) falls outside the pre-registered kill window **7.5–11 /a²**. The "void bells" reading is retired as a property of this model.
- **SC-VB-0 (cannot evaluate):** K1 fails, or no independent method is implemented to a stated error.

## 5. No-fit clause

The geometry (FCC, touching, Neumann) is fixed by the model as written; ξ enters only as a unit conversion in Step 5. No comparison with α, 137, any particle mass or any measured constant is part of this gate, and none may be reported. This gate is not evidence for or against the identification of void sound with light, and does not touch Gates PROMOTE, JHF, TWIST, KL, QED-DERIV or BB-ALPHA's number.

## 6. Forecast (disclosed before the run)

Card author's forecast: SC-VB-1 ≈ 60 %, SC-VB-2 ≈ 30 % (the FD acoustic top converged at first order with an irregular early history and may be biased by more than 10 %), SC-VB-3 ≈ 10 %, SC-VB-0 ≈ small. A plane-wave method will converge slowly at the contact points (Gibbs); a body-fitted FEM mesh is the expected workhorse.

## 7. Run protocol

Fresh thread (or a scheduled task) inside the Lacuna/BCT project, one gate per thread, settings step before and after. Fetch this card by commit-pinned raw URL with curl to disk, compute SHA-256, compare with the pre-registered digest in `audit/gates/PREREG_20261129_VOIDBELLS.sha256` **before reading**. Budget: a few core-hours. Deliverable `gate_VOIDBELLS_RESULT.md` (hash check; contamination statement incl. model and memory-listing disclosure; Steps 1–5; verdict; plain-language summary) + scripts + raw outputs, committed under `audit/gates/VOIDBELLS/` and delivered as a format-patch for Michel to apply (or pushed to a branch `gate-VOIDBELLS-result` if the run has push access). Same-session results capped at CONJECTURE.
