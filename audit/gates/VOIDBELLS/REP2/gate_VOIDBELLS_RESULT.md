# Gate VOID_BELLS — REP2 (blind replication) — RESULT

**Verdict: SC-VB-1 (stands), triplet PARTIAL.** The acoustic top, the complete gap and the Γ value of the three-fold level are all reproduced by an independent plane-wave Ritz method. Of the three branches of the three-fold level, two are flat (5.4 %). The third is strongly dispersive, so the whole triplet's bandwidth is 73 %, not < 10 %.
**Status set by the card:** the spectrum moves to **CONJECTURE (independently anchored)**. The triplet is anchored only as a Γ-point T1u level with a flat doublet.

| | |
|---|---|
| Card | `audit/gates/gate_VOIDBELLS_prompt.md` @ `0bc77a20b20f0d0d2278d7ef198f024e16806496` |
| Run | REP2, blind replication, 29 Nov 2026, 21:53–23:40 UTC |
| Started as | **scheduled task** (automated firing of a stored prompt; no live user in the thread) |
| Model | Claude **Opus 5.5**, model ID **`claude-opus-5-5`**. This is the configured model; the harness lists fallbacks `claude-opus-5[1m]`, `claude-opus-4-8[1m]`, and the serving model is not independently visible. |
| Method | Fourier–Galerkin (plane-wave) Rayleigh–Ritz with the exact sphere indicator (card method 1) |
| Compute | 2 cores, ≈ 1.6 h wall, ≈ 3 core-hours; peak memory 4.6 GB |

---

## 0. Hash check

```
$ sha256sum gate_VOIDBELLS_prompt.md; wc -c gate_VOIDBELLS_prompt.md; cat PREREG_20261129_VOIDBELLS.sha256
2a88fa2d7b8936690e0cfff7dea67ab0fc61379fb6f89eead455f950a7f75007  gate_VOIDBELLS_prompt.md
8042 gate_VOIDBELLS_prompt.md
2a88fa2d7b8936690e0cfff7dea67ab0fc61379fb6f89eead455f950a7f75007  gate_VOIDBELLS_prompt.md
```

Expected digest `2a88fa2d…7f75007`, 8042 bytes: **match**. The PREREG line carries the same digest: **match**. Both files were fetched with curl from the commit-pinned raw URL (commit `0bc77a2…`) and hashed before the card was read. Copies are in this folder (`card_asfetched/`).

## 0b. Contamination statement

* **Model:** Claude Opus 5.5, ID `claude-opus-5-5` (see the table above).
* **How the thread started:** a **scheduled task**, i.e. an automated firing of the stored REP2 prompt, in a fresh cloud session. It was not a hand-opened thread, and no human typed in it.
* **Memory:** no memory snapshot, memory listing, `<profile>` or `<preferences>` block was delivered into the context. The system prompt carried only generic memory instructions. The memory tools (`mcp__memory__*`) were in the tool list and were **never called**.
* **Past-chat tools:** `conversation_search`, `read_conversation` and `recent_chats` were **not in the tool list** and were not called.
* **Project knowledge base:** the Projects tool was available and was **never called**. The harness did inject an automatic "attached project" block into the context. It held the project name and description, the titles of 50 of the 86 project docs and the names of 50 of the 66 project files. Contents were not included. Among the visible titles were `claude/DESK_BUBBLE_BELLS2_RESULT_2026-11-23.md`, `claude/DESK_ICE_PHOTON_RESULT_2026-11-29.md`, `claude/gate_SONO_RESULT.md`, `claude/gate_BULK_RESULT.md`, `claude/gate_CRIT2_RESULT.md` and `claude/gate_SPECTRUM2_RESULT.md`. **No visible title contained VOID_BELLS / VOIDBELLS.** No numbers from any of those documents were visible, and none were sought. The remaining 36 doc titles and 16 file names were not displayed and were not looked up.
* **VOID_BELLS result in context:** **none**. The run is **BLIND**.
* **Step 2 single-commit fetch:** **not used**. Before Step 2 below was written down, the only repository content fetched was the card and its PREREG record, by commit-pinned raw URL. The session's pre-provisioned working directory (a checkout of the repository) was not opened before Step 2 was written. Nothing under `audit/desk/BUBBLE_BELLS2_2026-11-23/`, `audit/gates/BUBBLE_BELLS/` or `audit/gates/VOIDBELLS/` was opened at any time. The delivery-time state of `audit/gates/VOIDBELLS/` is recorded in §8.
* **Web:** used for Step 4 only. It consisted of WebSearch queries (listed in §4) and one fetch sub-agent that read external physics papers (arXiv cond-mat/0110617, cond-mat/0102359, cond-mat/0004303, and the DOI landing page of PRL 88, 104301). No BCT/Lacuna page was searched or read.
* **In-house numbers known:** only card §1, plus α_∞ = 1.64 ± 0.02 (card Step 1).

---

## Method (Step 2 method statement)

**Method used:** a Fourier–Galerkin (plane-wave) expansion with the sphere indicator. This is card method 1, in its Rayleigh–Ritz ("restricted plane waves") form. It shares no discretisation with a Cartesian finite-difference staircase: no grid, no staircase, and no quadrature of the geometry.

* **Trial space at Bloch vector K:** V_N(K) = span{ e^{i(K+G)·r} : |G| ≤ G_max }, restricted to the fluid region Ω_f. The G run over the BCC reciprocal lattice of the FCC sphere lattice, and the same G-set is used for every K.
* **Form:** Rayleigh–Ritz for the Neumann form a(u,v) = ∫_Ω_f ∇ū·∇v, m(u,v) = ∫_Ω_f ū v. Neumann is the natural boundary condition of this form, so no boundary term or penalty is imposed. The spheres enter only through the fluid indicator χ_f.
* **Galerkin matrices.** With normalised plane waves they are exact, with no quadrature and no FFT aliasing:
  B_GG' = χ̂_f(G−G'), A_GG'(K) = (K+G)·(K+G') χ̂_f(G−G'),
  χ̂_f(Q) = δ_Q0 − f · 3 j₁(QR)/(QR), with f = π/(3√2), R = a/2.
  Both matrices are real symmetric, because the sphere centre is an inversion centre. Units follow card §0: a = 2R = 1, cube edge √2, and K_U = 2π/√2 = 2π/a_c.
* **Upper bounds.** The Ritz values are rigorous **upper bounds** on the exact Neumann eigenvalues (min–max) and decrease as the basis grows. α_N = |K|²/λ₀ is therefore a **lower** bound on α.
* **Near-singular Gram matrix.** B is nearly singular, because plane-wave combinations can live almost entirely in the solid. This is handled by canonical orthogonalisation. The constant (G = 0) is kept **exactly**, which makes λ₀(Γ) = 0 exact and the small-K slope clean. The Gram matrix of its B-orthogonal complement is diagonalised and truncated at τ = 10⁻¹⁰: directions with fluid norm² < τ are dropped. This only shrinks the trial space, so the upper-bound property is kept. The reduced eigenproblem is solved in generalised form with the exact reduced Gram matrix, so orthonormality is never assumed. The τ check at N = 3695 (τ = 10⁻⁸, 10⁻¹⁰, 10⁻¹²) moves every reported value by ≤ 4 × 10⁻⁴; for example, λ₀(X) = 9.7644 / 9.7643 / 9.7642.
* **Fixed G-set, so K enters exactly.** The reduced matrices are exactly quadratic in K: C(K) = C₀ + Σ_i K_i S_i + |K|² T. Each K-point is then one dense eigen-solve of size k ≤ 6922.
* **Zone scan.** For the dense 505-point zone scan and the extremum search, a Shirley-type sub-basis is used: the span of the lowest 12 Ritz vectors at the 89 direct IBZ points, 348 vectors in all. It is a sub-space of the Ritz space, so its values are still upper bounds. Against direct solves at all 79 path points it agrees to **< 5 × 10⁻¹⁰** in bands 0–5, at every resolution. **Every number used for the verdict is a direct solve:** the special points, the 89-point IBZ grid, the 79-point path and the verified refined extrema.
* **Γ labels.** The O_h characters are computed from the eigenvectors, using the permutation action of each class representative on the G-set (O_h about the sphere centre).

**Treatment of the touching contacts.** None is needed, and none is applied: the spheres touch exactly (R = a/2).
* The indicator of the union of touching balls equals the sum of the ball indicators almost everywhere, because pairwise overlaps are single points. So χ̂_f is the exact Fourier transform of the touching-sphere void network, contacts included.
* The cusp-shaped thin fluid films around the 6 contacts per primitive cell are integrated exactly in A and B, for every trial function. There is no staircase, no smoothing, no artificial gap and no overlap. The only approximation is the trial space.
* **Why convergence is algebraic.** Near a contact the fluid film has thickness t(ρ) ≈ ρ²/R. The thin-film equation ∇·(t∇u) = 0 then has local solutions u ∝ ρ^s e^{imφ} with s(s+2) = m². For m = 1 this gives s = √2 − 1 ≈ 0.41, a weak singularity. A trial space of resolution δ ∝ 1/G_max misses film energy ∝ δ^{2s+2}. The Ritz error is therefore expected to fall as h^p with p = 2√2 ≈ 2.83, where h = N^{−1/3} ∝ 1/G_max. The fits below give p ≈ 2.2–4.1, consistent with this.
* **Sensitivity check, not part of the verdict.** At N = 2637 the spheres were also shrunk by 0.1 % and 1 %, which opens gaps of 0.001 a and 0.01 a at the contacts. λ₀(X) rises by +1.1 % and +9.3 %, and α falls from 1.621 to 1.609 and 1.532. **The acoustic top is sensitive to the contact geometry at the percent level per 0.1 % of radius.** An exactly touching treatment is therefore essential, and this method has one.

**Resolutions.** Nine plane-wave bases, G_max = 30, 37.5, 45, 52.5, 60, 67.5, 75, 82.5 and 90 /a. That is N = 331 … 8657 plane waves, with k = 330 … 6922 Ritz directions retained.
* Special points, α and the Γ labels were computed at all nine.
* Full zone runs were done at N = 1759, 3695 and 6735: the path, the 89-point direct IBZ grid, the 505-point Shirley grid, the refined extrema and the triplet tracking.

**Extrapolation (stated).** The resolution variable is h = N^{−1/3}.
* **Quoted value, M1:** λ(h) = λ_∞ + c h^{2√2}, linear least squares on the 4 finest resolutions.
* **Cross-checks:**
  * M2: p free in [1.5, 6], fitted on the 5 finest.
  * M3: p = 3, on the 4 finest.
  * M4: exact three-point fit on the 3 finest.
* **Quoted error** = max|M1 − M_i| + rms residual of M1 + 10 % of the extrapolation step.
* **Upper-bound guard:** an extrapolated eigenvalue is never placed above its finest value, and α is never placed below its finest value.
* Every model and every residual is listed in the Annex.

---

## Step 1 — sanity anchor K1

The K → 0 slope is |K|²/λ₀ at |K| = 0.02 and 0.04 /a, Richardson-combined, along [100], [110] and [111]. It is isotropic to 2 × 10⁻⁶.

| N | 331 | 1067 | 2637 | 5029 | 6735 | 8657 | extrapolated |
|---|---|---|---|---|---|---|---|
| α_N (lower bound) | 1.61434 | 1.61974 | 1.62111 | 1.62170 | 1.62189 | 1.62200 | **1.6224 ± 0.0002** |

* BB-ALPHA value: α_∞ = 1.64 ± 0.02. The deviation is **−1.1 %**, inside the 5 % window. **K1 PASSES.** The method resolves the geometry.
* The finest value, 1.6220, is a rigorous lower bound. The extrapolated value sits 0.9σ_BB below the BB-ALPHA centre.

## Step 2 — independent computation (λ_n, n = 0…4)

**(a) Path Γ–X–W–K–Γ–L.** 79 direct points at each full resolution. The values below are at the special points at the finest basis (N = 8657, direct upper bounds) and as extrapolations to N → ∞ (1/a²):

| K | λ₀ | λ₁ | λ₂ | λ₃ | λ₄ |
|---|---|---|---|---|---|
| Γ (N=8657) | 0 | 24.9201 | 42.9976 | 46.6841 | 46.6841 |
| X (N=8657) | 9.7607 | 14.9254 | 20.9262 | 44.1580 | 44.1580 |
| W (N=8657) | 9.7608 | 17.4021 | 17.4023 | 44.1570 | 53.8287 |
| K (N=8657) | 9.2312 | 16.2318 | 19.6346 | 44.5138 | 48.5834 |
| L (N=8657) | 5.8144 | 16.5793 | 27.2289 | 45.3927 | 45.3927 |
| **extrapolated** | λ_ac(X) = **9.758 ± 0.002**; λ_ac(W) = **9.758 ± 0.002**; λ_ac(L) = **5.813 ± 0.001**; λ_ac(K) = 9.229 ± 0.001; λ₁(X) = **14.923 ± 0.001**; λ₁(Γ) = **24.913 ± 0.013** | | | | |

**(b) Zone sampling.** At each full resolution (N = 1759, 3695, 6735) the zone was sampled three ways:
* **89 direct K-points** on the irreducible wedge 1 ≥ x ≥ y ≥ z ≥ 0, x + y + z ≤ 3/2 (step 1/8, units 2π/a_c). These include all faces, edges and corners.
* The 79 direct path points.
* A **505-point** step-1/16 grid on the validated Shirley model.

Nelder–Mead refinement was then run from the 6 best points of each band, and each optimum was **verified by a direct solve**.

| N | max_K λ₀ (at) | min_K λ₁ (at) | min_K λ₁ / max_K λ₀ | complete? |
|---|---|---|---|---|
| 1759 | 9.77038 (W) | 14.93572 (X) | 1.5287 | yes |
| 3695 | 9.76439 (W) | 14.92865 (X) | 1.5289 | yes |
| 6735 | 9.76159 (W) | 14.92611 (X) | 1.5291 | yes |

* **Where the maximum of λ₀ sits.** It is on the zone-face edge X–W. λ₀ is flat along X–W to 1 × 10⁻⁵ relative: at N = 6735 it runs 9.76151 → 9.76159 from X to W. The maximum is at W, which exceeds X by 8 × 10⁻⁵. So X and W are degenerate, as the card states, and the grid, refinement and fine grid all return the same points.
* **Where the minimum of λ₁ sits.** At X at every resolution.
* **No sampled K** (89 + 79 + 505 points + refinement) has an eigenvalue in the gap. The smallest λ₁ − λ₀ over the direct IBZ grid is 5.16.

**Step 2 headline numbers (extrapolated, 1/a²)**

| quantity | value | where |
|---|---|---|
| λ_ac(X) | **9.758 ± 0.002** | X |
| λ_ac(L) | **5.813 ± 0.001** | L |
| λ_ac(W) | **9.758 ± 0.002** | W |
| max_K λ₀ | **9.758 ± 0.002** | on the X–W edge (maximum at W, X equal within 1×10⁻⁴) |
| min_K λ₁ | **14.923 ± 0.001** | X |
| lowest λ₁ at Γ | **24.913 ± 0.013** | Γ (A2u) |
| gap ratio min λ₁ / max λ₀ | **1.5293 ± 0.0003** | |

**A second complete gap** was also found, between λ₂ and λ₃: λ₂ ≤ 42.996 ± 0.001, with its maximum at Γ (A1g); λ₃ ≥ 44.153 ± 0.002, with its minimum at W/X. The ratio is 1.027.

## Step 3 — the flat triplet

* **Γ value:** **46.673 ± 0.004 /a²**. The finest direct value is 46.6841 at N = 8657.
* **Degeneracy:** three eigenvalues equal to ≤ 1 × 10⁻¹⁰ at every resolution, and exactly equal (spread 0.0) at the finest. This is exact by construction, because the spherical G-set is O_h-invariant.
* **Symmetry label:** **T1u** (BSW Γ₁₅), at all 9 resolutions. The characters match the T1u row to 4 × 10⁻¹⁵.
* **Neighbours at Γ:** A1g at 42.996 just below, and T2g at 64.88 above. The full Γ ladder is 0 (A1g), 24.92 (A2u), 43.00 (A1g), 46.68 (T1u), 64.88 (T2g), 130.77 (T1u), 143.79 (Eg), and so on.

**Bandwidth along Γ–X and Γ–L.** The three branches were tracked from Γ by eigenvector overlap, in 200 steps per line, on the validated Shirley model at N = 6735. The end values were checked against direct special-point values at all resolutions.

| branch | Γ–X | Γ–L |
|---|---|---|
| doublet (Δ₅ / Λ₃) | 46.673 → **44.154** at X | 46.673 → **45.386** at L |
| singlet (Δ₁ / Λ₁) | 46.673 → **78.329** at X (monotonic rise) | 46.673 → **63.941** at L (monotonic rise) |

* **All three branches**, over Γ–X ∪ Γ–L: max − min = 78.329 − 44.154 = 34.17. That is **73.2 %** of the Γ value. **Not < 10 %.**
* **Flat doublet alone:** 46.673 − 44.154 = 2.52. That is **5.40 %** (2.76 % along Γ–L alone).
* **Why the singlet disperses.** It repels the A1g level below it: both are Δ₁ along Γ–X. The A1g branch is pushed down to 20.92 at X, while the singlet rises.

**Reading.** The Γ value is within 3 % of 46.2: it is **+1.0 %** (also +0.4 % above the card's 46.0–46.5). The degeneracy is exact, and the label is T1u. But the three-fold level is not "nearly flat" as a whole. **Two branches are flat (≈ 5 %) and one is a fast band.** Under the card's definition — max − min of the three-fold level over Γ–X and Γ–L — the bandwidth is 73 %. The **triplet is therefore PARTIAL**. If the card's "≈ 4 %" was meant to describe only the two degenerate branches, those come out at 5.4 % here, which is under 10 %.

## Step 4 — literature

**Searched** with WebSearch, each query run once:
1. "acoustic band structure rigid spheres in fluid fcc close-packed band gap multiple scattering"
2. "fourth sound superleak packed spheres band structure Neumann Laplacian periodic porous medium eigenvalues"
3. "sonic crystal rigid scatterers high filling fraction touching spheres complete acoustic band gap air"
4. a Yang/Page/Liu/Sheng query: "… tungsten carbide beads water fcc band gap"
5. a Psarobas/Stefanou/Modinos query: "layer multiple scattering fcc spheres fluid … close-packed"
6. "spectral gaps periodic Neumann Laplacian … touching" (Hempel / Lienau / Post)
7. "'rigid spheres' fcc acoustic band structure fluid absolute gap close packing …"
8. "fourth sound packed powder superleak dispersion Brillouin zone band gap"
9. "acoustic band structure opal close-packed spheres air … 'deaf band' OR 'flat band'"

Conversion used throughout: for a reduced frequency Ω = ωS/c with S the sphere radius = a/2, λ = (ω/c)² a² = 4Ω².

| source | system / filling fraction | how obtained | value as given | in 1/a² | this run |
|---|---|---|---|---|---|
| Psarobas, Modinos, Sainidou, Stefanou, "Acoustic properties of colloidal crystals", [arXiv:cond-mat/0110617](https://arxiv.org/pdf/cond-mat/0110617) | FCC silica spheres in **air**, f = 74 % ("non-overlapping", so essentially touching; the impedance contrast ≈ 3×10⁴ makes the spheres effectively rigid) | layer multiple-scattering (layer-KKR) | omnidirectional gap ΩS = 1.59 – 1.95 | **10.11 – 15.21** | 9.758 – 14.923 (−3.5 %, −1.9 %) |
| (same) | (same) | (same) | narrow omnidirectional gap ΩS = 3.30 – 3.34 | **43.56 – 44.62** | 42.996 – 44.153 (second gap; −1.3 %, −1.0 %) |
| (same) | (same) | (same) | doubly-degenerate flat Λ₃ "deaf" band at k∥ = 0, ΩS ≈ 3.426 | **46.95** | T1u doublet at Γ: 46.673 (−0.6 %); flat along Γ–L to 2.8 % |
| (same) | (same) | (same) | "Bragg gaps about ΩS ≈ 1.5 at the zone edges"; "gap ≈ 3.5 at the zone centre" | ≈ 9.0; ≈ 49 | (qualitative) |
| Psarobas, "Viscoelastic response of sonic band-gap materials", [arXiv:cond-mat/0102359](https://arxiv.org/pdf/cond-mat/0102359) | close-packed FCC **rubber** spheres in air; not rigid, and lossy; f not given numerically | layer-KKR with viscoelastic loss | (111) Bragg gap 1.223 – 2.065; lossy omnidirectional gap 1.595 – 1.946 | 5.98 – 17.06; **10.18 – 15.15** | context only |
| Yang, Page, Liu, Cowan, Chan, Sheng, PRL 88, 104301 (2002), ["Ultrasound tunneling through 3D phononic crystals"](https://www.doi.org/10.1103/PHYSREVLETT.88.104301) | close-packed FCC **tungsten-carbide** beads in water | experiment + multiple-scattering theory | the abstract gives no band-edge numbers; the full text was not accessible | — | — |
| Psarobas, Stefanou, Modinos, [arXiv:cond-mat/0004303](https://arxiv.org/abs/cond-mat/0004303) | silica in **ice** (elastic host) | elastic layer-KKR | not applicable | — | — |
| Fourth-sound / superleak literature (e.g. [OSTI 6589988](https://www.osti.gov/biblio/6589988), "Long-wavelength sound propagation in superfluid-filled porous media with novel geometries") | packed powders | long-wavelength theory/experiment | only the long-wavelength index or tortuosity; no band edges found | — | — |
| Periodic-Neumann-Laplacian spectral theory (e.g. [arXiv:1301.2926](https://arxiv.org/pdf/1301.2926), [math-ph/0207017](https://arxiv.org/pdf/math-ph/0207017)) | thin-channel / trap geometries | existence theorems | no touching-sphere values (titles/abstracts only) | — | — |

**Summary.** One independent published calculation matches closely: Psarobas et al., silica in air at f = 74 %, layer-KKR. It finds the same three features: a complete first gap; a narrow second complete gap just below ≈ 44–45; and a doubly-degenerate flat band at Γ near 47. Its numbers sit 0.6–3.5 % above ours. Our values are rigorous upper bounds (§Method), so the true touching-sphere Neumann values cannot be higher than ours at the finest basis (9.7607 and 14.9254). The offset is therefore on the literature side. It is plausibly due to their f = 74 % (slightly non-touching), to which the contact sensitivity above is large; to the angular-momentum truncation of KKR for touching spheres; and to the two-decimal rounding of Ω (±0.6 % in λ). This literature row is recorded, not fitted. No other rigid, close-packed band-edge values were found.

## Step 5 — number list (with propagated errors)

μ = 1/ξ² = 0.18618 /a²; ε(λ) = √(λ(λ + 2μ)), in units ħ²/2m = 1. Errors are propagated linearly.

| quantity | λ (1/a²) | λ/μ | ε(λ)/μ |
|---|---|---|---|
| λ_ac(X) | 9.758 ± 0.002 | 52.41 ± 0.01 | 53.40 ± 0.01 |
| λ_ac(L) | 5.813 ± 0.001 | 31.22 ± 0.01 | 32.21 ± 0.01 |
| λ_ac(W) | 9.758 ± 0.002 | 52.41 ± 0.01 | 53.40 ± 0.01 |
| max_K λ₀ (X–W edge) | 9.758 ± 0.002 | 52.41 ± 0.01 | 53.40 ± 0.01 |
| min_K λ₁ (at X) | 14.923 ± 0.001 | 80.15 ± 0.01 | 81.15 ± 0.01 |
| λ₁(Γ) (A2u) | 24.913 ± 0.013 | 133.81 ± 0.07 | 134.81 ± 0.07 |
| triplet at Γ (T1u) | 46.673 ± 0.004 | 250.69 ± 0.02 | 251.69 ± 0.02 |
| triplet bandwidth, 3 branches (Γ–X ∪ Γ–L) | 34.17 ± 0.01 (**73.2 %**) | 183.6 ± 0.1 | — |
| triplet bandwidth, flat doublet only | 2.520 ± 0.006 (**5.40 %**) | 13.53 ± 0.03 | — |
| gap ratio min λ₁ / max λ₀ | 1.5293 ± 0.0003 | 1.5293 | ε-ratio 1.5195 |
| (extra) 2nd gap: λ₂ max (Γ, A1g) / λ₃ min (W/X) | 42.996 ± 0.001 / 44.153 ± 0.002 | 230.94 / 237.15 | 231.94 / 238.15 |

---

## Verdict (card §4)

| test | requirement | this run | pass |
|---|---|---|---|
| K1 | α within 5 % of 1.64 | 1.6224 ± 0.0002 (−1.1 %) | ✅ |
| kill window | 7.5 ≤ λ_ac(X) ≤ 11 | 9.758 ± 0.002 | ✅ (not killed) |
| gap complete | min_K λ₁ > max_K λ₀ everywhere sampled | yes at all 3 full resolutions (89 + 79 direct + 505 model points + refinement) | ✅ |
| SC-VB-1 (a) | λ_ac(X) within 10 % of 9.6 | +1.6 % | ✅ |
| SC-VB-1 (b) | min_K λ₁ > 1.20 × max_K λ₀ | 14.923 > 11.709 (ratio 1.529) | ✅ |
| triplet value | within 3 % of 46.2 | 46.673 (+1.0 %) | ✅ |
| triplet bandwidth | < 10 % | 73 % (three branches); 5.4 % (flat doublet) | ❌ → PARTIAL |

### **SC-VB-1 (stands) — triplet PARTIAL**

Shifts relative to card §1, recorded for the later comparison:
* λ_ac(X): 9.758 vs 9.6 ± 0.5, +1.6 %.
* min_K λ₁: 14.923 vs 15.1–15.3, −1.2 % to −2.5 %.
* λ_ac(L): 5.813 vs 5.4–5.7, +2 % to +8 %.
* Gap ratio: 1.53 vs ≈ 1.6.
* λ₁(Γ): 24.91, inside "≈ 24–25".
* Triplet at Γ: 46.67 vs 46.0–46.5.
* The card's "maximum at X (degenerate with W)" is confirmed: the band is flat along X–W to 10⁻⁵.

No comparison with α, 137, any particle mass or any measured constant is made (card §5).

---

## 🦜 Baby-speak (for Michel)

Imagine a box of marbles packed as tightly as they can go. The marbles touch. Air fills the little caves between them. Sound can only travel through those caves.

We asked a new computer method, a different one from last time, to work out which sound notes the caves allow. This method can only overestimate the notes, never underestimate them, and it was run 9 times, each time sharper.

What it found:
* **The low notes stop at a ceiling.** The ceiling is at 9.76, and the card predicted about 9.6. ✅
* **Then comes a silent zone** where no note can travel in any direction. It runs from 9.76 up to 14.92. That makes the silent zone about 1.5 times as high as the ceiling. ✅
* **The "three-bell" chord at the centre** is there, at 46.67 (the card said about 46.2), and all three bells ring at exactly the same note. ✅ But when you move away from the centre, only **two** of the three bells keep the same note. The third bell slides up fast, so the chord is "half flat", not fully flat. ⚠️

So the card's main claim **stands** (SC-VB-1). The triplet part is only **half** confirmed. A 2002 paper on glass beads in air found the same picture, within a few percent.

---

## Annex — convergence data and extrapolation detail

### Special-point values vs basis size (direct Ritz values; upper bounds, α lower bounds)

| G_max (1/a) | N | k | α (100) | λ₀(X) | λ₀(W) | λ₀(L) | λ₀(K) | λ₁(X) | λ₁(Γ) | λ₂(Γ) A1g | T1u(Γ) | λ₃(X) | λ₃(L) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 30 | 331 | 330 | 1.61434 | 9.8213 | 9.8225 | 5.8503 | 9.2871 | 14.9748 | 25.1292 | 43.0854 | 46.8980 | 44.2663 | 45.5568 |
| 37.5 | 609 | 599 | 1.61773 | 9.7938 | 9.7942 | 5.8340 | 9.2617 | 14.9490 | 25.0241 | 43.0317 | 46.7991 | 44.2118 | 45.4775 |
| 45 | 1067 | 1026 | 1.61974 | 9.7773 | 9.7776 | 5.8246 | 9.2467 | 14.9381 | 24.9756 | 43.0088 | 46.7431 | 44.1844 | 45.4351 |
| 52.5 | 1759 | 1640 | 1.62052 | 9.7703 | 9.7704 | 5.8205 | 9.2402 | 14.9357 | 24.9514 | 43.0053 | 46.7207 | 44.1725 | 45.4174 |
| 60 | 2637 | 2391 | 1.62111 | 9.7666 | 9.7666 | 5.8181 | 9.2367 | 14.9312 | 24.9377 | 43.0014 | 46.7060 | 44.1666 | 45.4075 |
| 67.5 | 3695 | 3236 | 1.62146 | 9.7643 | 9.7644 | 5.8166 | 9.2346 | 14.9287 | 24.9302 | 42.9996 | 46.6973 | 44.1632 | 45.4016 |
| 75 | 5029 | 4255 | 1.62170 | 9.7628 | 9.7629 | 5.8158 | 9.2332 | 14.9271 | 24.9279 | 42.9986 | 46.6916 | 44.1611 | 45.3980 |
| 82.5 | 6735 | 5534 | 1.62189 | 9.7615 | 9.7616 | 5.8149 | 9.2319 | 14.9261 | 24.9232 | 42.9980 | 46.6869 | 44.1592 | 45.3947 |
| 90 | 8657 | 6922 | 1.62200 | 9.7607 | 9.7608 | 5.8144 | 9.2312 | 14.9254 | 24.9201 | 42.9976 | 46.6841 | 44.1580 | 45.3927 |

### Extrapolation models (M1 quoted)

| quantity | finest (N) | M1 h^2√2 | M2 p free (p) | M3 h^3 | M4 3-pt (p) | quoted ± err |
|---|---|---|---|---|---|---|
| α (100) | 1.6220 (8657) | 1.6224 | 1.6225 (2.55) | 1.6224 | 1.6223 (3.58) | 1.6224 ± 0.0002 |
| λ₀(X) | 9.7607 (8657) | 9.7578 | 9.7566 (2.23) | 9.7581 | 9.7587 (3.98) | 9.7578 ± 0.0016 |
| λ₀(W) = max λ₀ | 9.7608 (8657) | 9.7579 | 9.7567 (2.23) | 9.7582 | 9.7588 (3.98) | 9.7579 ± 0.0016 |
| λ₀(L) | 5.8144 (8657) | 5.8127 | 5.8119 (2.27) | 5.8128 | 5.8130 (3.60) | 5.8127 ± 0.0009 |
| λ₀(K) | 9.2312 (8657) | 9.2285 | 9.2273 (2.25) | 9.2287 | 9.2293 (3.88) | 9.2285 ± 0.0014 |
| λ₁(X) = min λ₁ | 14.9254 (8657) | 14.9228 | 14.9236 (3.54) | 14.9230 | 14.9229 (2.82) | 14.9228 ± 0.0011 |
| λ₁(Γ) | 24.9201 (8657) | 24.9127 | 24.9017 (1.63) | 24.9134 | 24.9086 (2.84) | 24.9127 ± 0.0126 |
| λ₂(Γ) A1g | 42.9976 (8657) | 42.9960 | 42.9968 (4.45) | 42.9961 | 42.9972 (6.25) | 42.9960 ± 0.0014 |
| T1u(Γ) | 46.6841 (8657) | 46.6734 | 46.6713 (2.52) | 46.6743 | 46.6763 (3.73) | 46.6734 ± 0.0041 |
| doublet at X (λ₃) | 44.1580 (8657) | 44.1538 | 44.1527 (2.42) | 44.1542 | 44.1553 (4.07) | 44.1538 ± 0.0020 |
| doublet at L (λ₃) | 45.3927 (8657) | 45.3855 | 45.3833 (2.38) | 45.3862 | 45.3875 (3.86) | 45.3855 ± 0.0031 |
| λ₃(W) | 44.1570 (8657) | 44.1528 | 44.1517 (2.43) | 44.1531 | 44.1543 (4.11) | 44.1528 ± 0.0020 |
| singlet at X (λ₇) | 78.3319 (8657) | 78.3285 | 78.3301 (4.12) | 78.3288 | 78.3305 (5.11) | 78.3285 ± 0.0024 |
| singlet at L (λ₅) | 63.9464 (8657) | 63.9409 | 63.9416 (3.15) | 63.9414 | 63.9411 (3.24) | 63.9409 ± 0.0014 |

**Checks.**
* **Zone extrema.** max_K λ₀ uses the W series and min_K λ₁ the X series. At every full resolution, the refined zone extremum (direct) equals the W or X value to < 2 × 10⁻¹⁰.
* **Tracked singlet maxima.** They equal the special-point values λ₇(X) and λ₅(L) to < 10⁻⁹.
* **Independent re-implementation.** `vb_crosscheck_Kcentred.py` is a separate code. It uses a K-centred set |K+G| ≤ 60, a plain dense generalised Ritz solve, and no constant-mode handling, K-affine reduction or Shirley basis. At G_max = 60 (N ≈ 2550–2590) it gives:
  * λ₀(X) = 9.76663 and λ₁(X) = 14.93003;
  * λ₀(L) = 5.81841;
  * λ₀(W) = 9.76689, with λ₁(W) = λ₂(W) = 17.40958, an exact little-group pair.

  The main code at G_max = 60 gives 9.7666, 14.9312, 5.8181 and 9.7666 respectively. The two agree to ≤ 1 × 10⁻³ (the basis sets differ).

### Run log notes (honest record)

* **Development tests.** The `work/q_*` runs used the first code version, which truncated the Gram matrix *without* keeping the constant exactly. That broke the small-K slope (α was wrong for τ = 10⁻⁶), so the constant-mode fix was made. Those runs are kept but are not used. The `work/q2_*` runs are the τ tests after the fix; `test_free.json` is the free-space check (f → 0 reproduces |K+G|² exactly); `full_test37.json` is a low-resolution dry run.
* **Failed first launch.** The first launch of `run_main.sh` failed instantly (`/usr/bin/time` missing) and left a stale `main.done` flag. Because of that flag, `run_extra.sh` started the N = 8657 run early, in parallel with N = 5029. That run was killed after ≈ 30 s, the flag was removed, and the run was restarted cleanly after the queue. No result was affected.
* **Script versions.** The scripts in this folder are the final versions that produced every number above. `vb_pw.py` has the fix; `vb_extrap.py` holds the final extrapolation models.

### Files

| file | contents |
|---|---|
| `vb_pw.py` | solver: geometry, Galerkin matrices, Ritz reduction, K-points, Γ labels, zone scan, triplet tracking |
| `vb_extrap.py` | extrapolation models |
| `vb_analyse.py` | collects all runs → `vb_numbers.json` and the verdict logic |
| `vb_tables.py` | markdown tables |
| `run_quick_series.sh`, `run_main.sh`, `run_extra.sh` | nohup drivers |
| `vb_numbers.json`, `vb_analyse_output.txt`, `vb_tables_output.md` | final numbers |
| `work/` | raw JSON outputs and logs of every run |
| `card_asfetched/` | the card and its PREREG record as fetched, with `hashcheck.txt` |
| `REP2_prompt_asrun.md` | the scheduled prompt this run executed |
| `SHA256SUMS` | digests of every file in this folder |
