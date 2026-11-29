# Gate BELL_MAP — pre-registration card

**Programme:** The Lacuna Project (formerly the BCT Superfluid Lattice Model), Cold Ledger
**Card written:** 29 November 2026, Claude Opus 5.5 (`claude-opus-5-5`), in the thread that ran Gate VOID_BELLS (REP1), at Michel's request.
**Status:** PRE-REGISTERED, NOT RUN.
**Type:** measurement gate. Which bands of the FCC void network, if any, are "bells": flat across the whole zone **and** concentrated in one kind of chamber?
**Depends on:** Gate VOID_BELLS REP1 (SC-VB-1). Result `audit/gates/VOIDBELLS/gate_VOIDBELLS_RESULT.md`, commit `5885b02`; post-gate notes PGN-01…04 in `gate_VOIDBELLS_LEDGER_ENTRY.md` beside it. Run **after** VOID_BELLS REP2 has delivered (§6).

## 0. Conventions (as Gate VOID_BELLS §0)

- **Geometry.** Rigid, mutually touching, impenetrable spheres of radius R on the FCC lattice. The fluid fills the void only.
- **Units.** Length unit a ≡ 2R. The cube edge is a_c = a√2.
- **Operator.** −∇² on the void, Neumann on every sphere surface, Bloch conditions on the FCC translations. λ_n(K) is in 1/a². Brillouin-zone labels Γ, X, L, W, K are standard (b ≡ 2π/a_c).
- **Chambers.** Take the origin at a sphere centre. The octahedral holes (O) sit at (a_c/2)(1,0,0) + lattice, one per primitive cell. The tetrahedral holes (T) sit at ±(a_c/4)(1,1,1) + lattice, two per cell. Partition the void by nearest hole centre (Voronoi on hole centres) and report the volume shares v_O and v_T. REP1 found 0.52 and 0.48 using element centroids; recompute them.
- **Chamber weight** of an eigenstate: w_O(n,K) = ∫_O \|u\|² / ∫_void \|u\|², and w_T = 1 − w_O.
- **Bandwidth** of a branch: (max − min over the sampled K) / (its Γ value).

## 1. What is known (REP1, CONJECTURE; touching limit, 1/a²)

**Sorted bands over the path Γ–X–W–K–Γ–L plus the 89-point grid of REP1:**

| band | range | bandwidth | note |
|---|---|---|---|
| 0 | 0–9.760 | — | acoustic |
| 1 | 14.927–24.916 | — | |
| 2 | 17.403–43.001 | — | |
| 3 | 44.162–46.685 | **5.4 %** | the only band below 50 with a bandwidth under 10 % |
| 4 | 44.162–53.834 | 20.7 % | |

**Γ levels.** Weights are taken at Γ only.

| λ (1/a²) | irrep | weight |
|---|---|---|
| 0 | A1g | — |
| 24.916 | A2u | w_T = 0.96 |
| 43.001 | A1g | w_O = 0.43 |
| 46.685 | T1u | w_O = 0.59 |
| 64.92 | T2g | w_O = 0.34 |

The 24.9 state is tetrahedral at Γ by symmetry, and its band falls to 16.6 at L (PGN-02). The T1u level is one flat band (band 3) plus two dispersive branches (PGN-01).

**Not known:** the chamber weights away from Γ; eigenvector-tracked branches through band crossings, since the ranges above are sorted-index ranges; bands 5–8 over the grid.

**Motivating picture (context only, not a claim under test).** Treat the chambers as cavities and the windows as necks. The window graph is bipartite: every T chamber opens only to 4 O chambers, and every O opens only to 8 T. With two T per O, the graph Laplacian has #T − #O = 1 exactly flat band per cell. That band lives on T chambers with the O chambers at rest, and its Γ state is A2u. REP1 shows the continuum A2u branch is not flat. This gate measures where the flat band went, or whether a different band is the real bell.

## 2. Blinding

REP1's numbers are inputs here and need no blinding. To protect VOID_BELLS REP2:
- do not run BELL_MAP until REP2 has delivered;
- keep this card and its result out of the claude.ai Project until then.

Switch off "Search and reference past chats" and "Generate memory from chats" before the thread, and back on after.

## 3. Steps, in order

**Step 1 — anchor.** Reproduce λ_ac(X), min_K λ₁ and the Γ T1u value, each within 1 % of REP1's 9.760, 14.927 and 46.685 /a². If any is outside 1 %, the gate halts with SC-BM-0. REP1's scripts (`audit/gates/VOIDBELLS/scripts/`) may be reused; say so if they are. An independent method is welcome, not required.

**Step 2 — band map.**
- Compute bands n = 0…8 with eigenvectors:
  - (a) on the path Γ–X–W–K–Γ–L, with spacing ≤ 0.04 b;
  - (b) on REP1's 89-point grid: K = b(i,j,l)/8, with 0 ≤ l ≤ j ≤ i ≤ 8 and i+j+l ≤ 12.
- Take eigenvalues to the touching limit, using the same contact regularisation, at ≥ 3 regularisation values, with an error estimate.
- Report w_O and w_T at the smallest regularisation, and their largest change between the two smallest.

**Step 3 — tracking.**
- On the path, connect states between neighbouring K by the largest overlap \|⟨u_i(K)\|M\|u_j(K′)⟩\| of the periodic parts. Inside a degenerate set, use the subspace projection.
- Report every tracked branch that leaves a Γ level at or below 65 /a²: its Γ irrep, its bandwidth along the path, and its w_O and w_T along the path.
- On the grid, where tracking is not possible, report sorted-band bandwidths, and state which tracked branch each sorted band coincides with at the grid points on the path.

**Step 4 — bell test**, per tracked branch, or per sorted band if tracking and sorting agree on the path:
- **(B1) flat:** bandwidth < 10 % over both the path and the grid;
- **(B2) chamber-localised:** w_T or w_O ≥ 0.75 averaged over all sampled K, with no sampled K below 0.60.
- Report every band that passes B1, whether or not it passes B2.

**Step 5 — number list.** For each branch that passes B1: its Γ value, irrep, bandwidth, zone-averaged w_O and w_T and their minimum, and its value in units of μ = 1/ξ² with ξ = 2.31754 a (μ = 0.18619 /a²). Also give the A2u branch's bandwidth and weights, whether or not it passes.

## 4. Verdict codes

- **SC-BM-1 (bell found):** at least one branch passes both B1 and B2. Name it: chamber type, Γ irrep, centre value, bandwidth. The name "void bell" is reinstated **for that branch only**.
- **SC-BM-2 (flat but not a chamber mode):** some branch passes B1 and none passes B2. The flat band belongs to the network as a whole. Record it as "the flat band of the void network" and retire the name "void bells".
- **SC-BM-3 (no flat band):** no tracked branch at or below 65 /a² passes B1. For example, band 3's flatness could be an artefact of sorting. Retire the name "void bells".
- **SC-BM-0 (cannot evaluate):** Step 1 fails, or tracking cannot be made unambiguous for a branch that decides the verdict. Say where.

## 5. No-fit clause

The geometry (FCC, touching, Neumann) is fixed. ξ enters only as a unit conversion in Step 5. No comparison with α, 137, any particle mass or any measured constant is part of this gate, and none may be reported. This gate is not evidence for or against the identification of void sound with light. It does not touch Gates VOID_BELLS (either run), BB-ALPHA, ICE, QICE or DL-BETA.

## 6. Forecast and run protocol

**Card author's forecast:**
- SC-BM-2 ≈ 60 %. Band 3 is flat, but w_O = 0.59 at Γ is far from 0.75.
- SC-BM-1 ≈ 15 %.
- SC-BM-3 ≈ 15 %.
- SC-BM-0 ≈ 10 %.

**Protocol.**
- Run in a fresh thread or a scheduled task inside the Lacuna/BCT project, one gate per thread, with the settings step before and after.
- Run only after VOID_BELLS REP2 has delivered.
- Fetch this card by commit-pinned raw URL with curl to disk. Compute its SHA-256 and compare it with the pre-registered digest in `audit/gates/PREREG_20261129_BELLMAP.sha256` **before reading**.
- Budget: a few core-hours.
- Deliverable: `gate_BELLMAP_RESULT.md`, containing:
  - the hash check;
  - a contamination statement, including the model and a memory-listing disclosure;
  - Steps 1–5;
  - the verdict;
  - a plain-language summary.
- Commit it with scripts, raw outputs and a SHA256SUMS file under `audit/gates/BELLMAP/`. Push to branch `gate-BELLMAP-result`, or deliver as a format-patch if push is unavailable.
- Status ceiling: CONJECTURE.
