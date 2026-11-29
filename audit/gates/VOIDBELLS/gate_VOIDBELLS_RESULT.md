# Gate VOID_BELLS: result

**Verdict: SC-VB-1, the void spectrum stands (triplet PARTIAL).**
The acoustic band top is λ_ac(X) = 9.760 ± 0.004 /a², which is +1.7 % from the claimed 9.6. The gap is complete over the sampled zone. min_K λ₁ = 14.927 ± 0.011 /a² at X and max_K λ₀ = 9.760 ± 0.004 /a² along X–W, so the gap ratio is 1.529, above the 1.20 the card requires. At Γ there is an exactly three-fold T1u level at 46.68 /a², 1.05 % from 46.2. Only **two** of its three branches are flat (bandwidth 5.4 %). The third branch is strongly dispersive (> 40 %), so the "nearly flat three-fold level" is only partly confirmed.
Status: **CONJECTURE (independently anchored)**. This is a same-session result, so it is capped at CONJECTURE.

Run: 29 November 2026, 07:06–08:40 UTC. Scheduled task, model `claude-opus-5-5`. Compute: about 2.5 core-hours on 2 cores, in a 7 GB container. One early band run was OOM-killed by a memory leak in my first eigensolver wrapper. The leak was fixed and the run resumed from its checkpoint.

---

## 0. Hash check

| item | value |
|---|---|
| card fetched | `https://raw.githubusercontent.com/zerofreeparameters-code/BCT-Programme/0bc77a20b20f0d0d2278d7ef198f024e16806496/audit/gates/gate_VOIDBELLS_prompt.md` |
| commit | `0bc77a20b20f0d0d2278d7ef198f024e16806496` |
| SHA-256 (computed) | `2a88fa2d7b8936690e0cfff7dea67ab0fc61379fb6f89eead455f950a7f75007` |
| size | 8042 bytes (expected 8042) |
| pre-registered digest (`audit/gates/PREREG_20261129_VOIDBELLS.sha256`, same commit) | `2a88fa2d7b8936690e0cfff7dea67ab0fc61379fb6f89eead455f950a7f75007` |
| result | **MATCH**. Hash checked before the card was read (`raw/step0_hashcheck.txt`, 07:06:55 UTC). |

## 1. Contamination statement

- **How this run started.** It was a **scheduled task**: an automated firing of a stored prompt, inside the Project "The BCT Superfluid Lattice Model". Nobody opened the thread by hand and nobody was watching live. I can't tell whether Michel's "Search and reference past chats" and "Generate memory from chats" toggles (card §2) were off. They aren't visible from inside the run.
- **Model.** Configured model `claude-opus-5-5` (Claude Opus 5.5), with fallbacks `claude-opus-5[1m]` and `claude-opus-4-8[1m]`. The runtime can switch the serving model without notice, so the model that actually served each turn is not guaranteed to be the configured one.
- **Memory.** The memory tools (`mcp__memory__memory_list/read/write/str_replace/append/delete`) were in the tool list, and the system prompt carried the generic memory instructions. **No memory snapshot, profile, preferences block or memory listing appeared in context.** No memory tool was called.
- **Past chats.** No past-chat tools (`conversation_search`, `read_conversation`, `recent_chats`) were in the tool list, and none were used.
- **Project knowledge base.** The `Projects` tool was available but **never called**. The harness put the *names* of the Project's documents into context automatically: a partial list of the 86 docs and 66 files. The names included `claude/DESK_BUBBLE_BELLS2_RESULT_2026-11-23.md`, `claude/DESK_ICE_PHOTON_RESULT_2026-11-29.md` and several `claude/gate_*` files. I saw titles only and opened none of them.
- **Repository.** The workspace held a clone of the repo at `0bc77a2`. Before Step 2 was written down I opened **nothing** under `audit/desk/` or `audit/gates/BUBBLE_BELLS/`, and I opened nothing there afterwards either. The comparison below uses the card's §1 numbers only. No in-house code was reused. Every script in `scripts/` was written fresh in this run.
- **In-house numbers known.** Only the card's §1 values and α_∞ = 1.64 ± 0.02 (card Step 1).
- **Literature.** Web search and a page-reading sub-agent were used for Step 4 only.

---

## 2. Method (independent of the Cartesian FD staircase)

**Discretisation.** Body-fitted **finite elements** on an unstructured tetrahedral mesh, with **isoparametric P2** (10-node, curved) elements.
- The mesh was made with gmsh 4.15.2 and OpenCASCADE.
- It lives on the **Wigner–Seitz cell** (rhombic dodecahedron), centred on one sphere. The cell is made exactly periodic on its 6 face pairs.
- Basis functions, quadrature (Gauss6) and Jacobians come from the gmsh API. Element node ordering was never hand-coded.

**Operator.** Bloch's theorem is applied as u = e^{iK·x} w, with w periodic. That gives the Hermitian pencil

  A(K) w = λ M w,  A(K) = S + i Σ_k K_k (D_k − D_kᵀ) + |K|² M.

The no-flow (Neumann) condition on the sphere surfaces is natural, so it needs no constraint.

**Eigensolver.**
- Factorisation: CHOLMOD supernodal Cholesky of A + M (SuiteSparse via scikit-sparse 0.5.1).
- Iteration: ARPACK in shift-invert mode at σ = −1, tolerance 10⁻¹⁰.

**Built-in checks** (all passed):
- The void volume matches the analytic value to 10⁻⁶.
- The FE gradient of the coordinate field equals the identity to 10⁻⁸.
- S·1 = 0 and S is symmetric.
- The Γ degeneracies are exact to 4×10⁻⁶ relative.
- The small-K slope is isotropic: [100] and [111] agree to 10⁻⁵ after K → 0.

**Regularising the point contacts.** Each of the 12 contact points (the cell face centres) gets a coaxial Neumann "plug" of radius r_c. The plug removes the contact film only where ρ < r_c. The sphere radius is kept exact: it is R(1−10⁻⁶), which avoids an OpenCASCADE tangency.
- *Asymptotics, derived before fitting.* In the contact film the gap is g = ρ²/R. Lubrication theory gives local solutions ρ^s e^{imφ} with s(s+2) = m². A Neumann plug therefore shifts an eigenvalue by O(r_c^{2√(1+m²)}): **r_c^{2√2} ≈ r_c^{2.83}** for the m = 1 (dipolar) harmonic, and r_c⁴ for m = 0.
- *Fit model.* λ(r_c) = λ* − A r_c^{2√2} + B r_c⁴.
- *Series.* r_c = 0.10, 0.08, 0.06, 0.045, 0.035 at the high-symmetry points. Free-exponent fits to the three smallest r_c give p = 2.5–2.8, approaching 2√2.
- *Blind test.* A 4-point fit (r_c ≥ 0.045) **predicted the r_c = 0.035 values to ≤ 1.3×10⁻⁴ /a²** for λ_ac(X), λ_ac(L) and λ₁(X), and to ≤ 0.003 for λ₁(Γ) and the triplet (`raw/blind_prediction_rc0.035.txt`).
- *Zone data.* The path and zone samples were run at r_c = 0.08, 0.06 and 0.045, then extrapolated point by point with the same model (exact 3-point solve).
- *Error per value.* The largest spread among the alternatives was taken: AB on all points, AB on the smallest 3, A-only on the smallest 2, and a free-exponent fit. To that I added the mesh error.

**Mesh convergence** (at r_c = 0.06):
- Bulk size h = 0.06, 0.045, 0.035 changes values by ≤ 2.6×10⁻⁴ relative, converging as h².
- The film-sizing factor β = 1.0, 1.5, 2.5 changes values by ≤ 10⁻⁵.
- Mesh error carried: 3×10⁻⁴ relative.
- Production meshes: h = 0.06, β = 1.5. For r_c = 0.045 that is 123,123 complex DOF (74,031 tets). For r_c = 0.035 it is 194,295 DOF.

**Independent cross-check of the touching limit.** I repeated the calculation with a *different* regularisation, a *different* cell and a *different* mesh:
- the primitive rhombohedral cell;
- spheres enlarged to R(1+ε), so they overlap slightly, with ε = 0.02, 0.01, 0.005, 0.0025;
- extrapolation ε → 0 with λ* + c₁ε + c₂ε^{√2} + c₃ε².

It lands on the same touching-limit values to ≤ 0.005 /a² (`raw/overlap_check.txt`):

| quantity | plugs, r_c → 0 | overlap, ε → 0 |
|---|---|---|
| λ_ac(X) | 9.760 | 9.761 |
| λ_ac(L) | 5.814 | 5.815 |
| λ₁(X) | 14.927 | 14.929 |
| λ₁(Γ) | 24.92 | 24.92 |
| λ₂(Γ) | 43.00 | 43.00 |
| triplet | 46.686 | 46.689 |

**Solver check against literature** (`raw/sc_validate.txt`). I ran the same code on the simple-cubic array of sound-hard spheres of Vanel et al. (d = 1.38 cm, a = 1.5 cm). It reproduces the ratio of the ΓX+XM partial-gap edges: 1.0737 here against 14.2/13.2 = 1.0758 quoted. The absolute kHz values come out 3.8 % lower at c = 340 m/s. The cause is unresolved: the full text was not read.

**K-sampling.**
- (a) The path Γ–X–W–K–Γ–L: 45 points.
- (b) An **89-point grid covering the irreducible zone**: K = (2π/a_c)(i,j,l)/8, with 0 ≤ l ≤ j ≤ i ≤ 8 and i+j+l ≤ 12.
- (c) 29 extra points next to X, the X–W line and W, at r_c = 0.06. These were used only to look for extrema between grid points, and none were found.

---

## 3. Step 1: sanity anchor (K1)

|K|²/λ₀ at |K| = 0.05 and 0.10 × 2π/a_c, along [100] and [111], extrapolated r_c → 0 and then K → 0 (linear in K²):

**α_∞ = 1.6224 ± 0.0005** ([100]: 1.62244; [111]: 1.62243).
Gate BB-ALPHA gives 1.64 ± 0.02. The difference is −1.1 %, inside BB-ALPHA's own error and well inside the 5 % window. **K1 PASSES.**

## 4. Step 2: independent computation (written down before any in-house file was consulted, and none was)

All values are in the touching limit, in 1/a² (a = sphere diameter). The error is the extrapolation spread plus the mesh error.

| quantity | value | where |
|---|---|---|
| λ_ac(X) | **9.760 ± 0.004** | |
| λ_ac(W) | 9.760 ± 0.004 | degenerate with X. λ₀ is flat along the whole X–W line to ≤ 3×10⁻⁴ |
| λ_ac(L) | **5.814 ± 0.003** | |
| λ_ac(K) | 9.230 ± 0.004 | |
| max_K λ₀ | **9.760 ± 0.004** | on X–W (formally at W, by 3×10⁻⁴) |
| min_K λ₁ | **14.927 ± 0.011** | at **X**. The next-lowest grid points are next to X (15.00 at X + 0.083 b ŷ) |
| λ₁(Γ) (lowest λ₁ at Γ) | **24.916 ± 0.022** | A2u. 96 % of \|u\|² sits in the tetrahedral holes, with the two holes beating in antiphase: a "tetrahedral bell" |
| λ₂(Γ) | 43.00 ± 0.04 | A1g |
| gap | complete over all 45 + 89 (+ 29 local) points | also complete at every finite r_c: ratios 1.553, 1.539, 1.533 at r_c = 0.08, 0.06, 0.045 |
| gap ratio min λ₁ / max λ₀ | **1.529 ± 0.001** | required > 1.20 |

Band 1 rises from X (14.93) to Γ (24.92), as claimed. The full extrapolated path table is in `raw/final_analysis.txt`. The figure is `raw/bands_touching_limit.png`.

## 5. Step 3: the triplet

- **Γ value: 46.685 ± 0.046 /a².** It is exactly three-fold: the spread is 1.7×10⁻⁴ at the finite-r_c meshes, about 4×10⁻⁶ relative.
- **Symmetry label: T1u**, taking the sphere centre as origin. Projection onto (x, y, z) gives 0.23. Every other O_h irrep basis gives < 10⁻⁹. At Γ the label does not depend on choosing a sphere or an octahedral hole as origin.
- \|u\|² weight in the octahedral-hole region is 0.59. That region's volume share is 0.52, so the level is only mildly octahedral.
- Neighbouring Γ levels: 43.00 (A1g) below, 64.9 (T2g) above.
- **Bandwidths**, as max − min over the path divided by the Γ value:
  - *The two transverse branches (E along Δ and along Λ) are flat.* Along Γ–X they go 46.69 → 44.16, a bandwidth of **5.4 %**. Along Γ–L they go 46.69 → 45.40, **2.8 %**. Over Γ–X–L combined: **5.4 %**.
  - *The third, longitudinal branch is not flat.* It is A₁ along Δ and Λ₁ along Λ, and the A1g level at 43.0 repels it. It reaches 48.6 at the first k-step (|K| = 0.083 × 2π/a_c), and 64.5 at the midpoint of Γ–X. After the first step it leaves the ±6 % window and never comes back, along both Γ–X and Γ–L. Counted with all three branches, the level's bandwidth exceeds 40 %.
- **Reading.** The Γ value passes the 3 % test. The "nearly flat three-fold level" is true for 2 of 3 branches only, so the triplet is **PARTIAL**.

## 6. Step 4: literature

What was searched (web search, 29 Nov 2026):
- acoustic band structures of rigid spheres in a fluid on FCC at close packing, from multiple-scattering and layer-KKR work;
- sonic crystals of sound-hard spheres;
- periodic Neumann-Laplacian spectral results;
- fourth sound and superleak dispersion in packed powders;
- Laplacian eigenmodes of the pore space in periodic sphere packings (diffusion NMR).

What was found:
1. **Kushwaha, Djafari-Rouhani, Dobrzynski, Vasseur, *Eur. Phys. J. B* 3, 155 (1998), "Sonic stop-bands for cubic arrays of rigid inclusions in air."** Rigid spheres in air. Abstract: "Complete stop bands are obtained for the face-centered-cubic (fcc) structure; … no gap for the bcc and sc"; gaps open at f ≈ 54 % "exhibiting a maximum at the close-packing." This *qualitatively* supports a complete gap at f = 0.74. The full text is paywalled, so no numbers were obtained.
2. **Psarobas, arXiv cond-mat/0102359, "Viscoelastic response of sonic band-gap materials".** Close-packed FCC of *rubber* spheres in air, by layer multiple scattering (l_max = 7). Rubber is nearly sound-hard to air, but this is not the rigid limit. The lossless (111) Bragg gap at k_∥ = 0 is quoted as ωS/c_air = 1.223 to 2.065, with S the sphere radius. Converted with λ = (2ωS/c)² /a², that is **5.98 and 17.06 /a²**. This calculation gives λ_ac(L) = 5.81 and λ₁(L) = 16.58: the same edges, both +2.9 %. Their lossy omnidirectional gap, 1.595–1.946, converts to 10.2–15.1 /a². This calculation gives 9.76–14.93.
3. **Dupont, Movchan, Enoch, Guenneau, arXiv:1802.02043.** Simple-cubic rigid spheres: "does not support any complete stop band, even in the densely packed configuration." That agrees with item 1 for SC.
4. **Vanel et al., arXiv:2301.09973 / *New J. Phys.* 26, 073021 (2024).** Simple-cubic sound-hard spheres in air, partial gap 13.2–14.2 kHz. Used as the solver check in §2.
5. Psarobas, Sainidou, Stefanou, Modinos, *PRB* 65, 064307 (2002), on elastic colloidal crystals and opal; Moutal et al., arXiv:2005.06975, on diffusion NMR with a Robin condition; Dunn & Bergman, *J. Chem. Phys.* 102, 3041 (1995). None gives numbers for this geometry.

**Not found:** any published value for a localised void-chamber ("bell") mode, or for the T1u triplet, in a touching rigid-sphere FCC packing. The search was limited: several sources were read as abstracts only, and items 2 and 4 were read through a sub-agent.

## 7. Step 5: number list

μ = 1/ξ² = 0.18619 /a², with ξ = 2.31754 a (CN-C1-04). ε(λ) = √(λ(λ+2μ)).

| quantity | λ (1/a²) | λ/μ | ε(λ)/μ |
|---|---|---|---|
| λ_ac(X) | 9.760 ± 0.004 | 52.42 ± 0.02 | 53.41 ± 0.02 |
| λ_ac(L) | 5.814 ± 0.003 | 31.23 ± 0.02 | 32.21 ± 0.02 |
| λ_ac(W) | 9.760 ± 0.004 | 52.42 ± 0.02 | 53.41 ± 0.02 |
| max_K λ₀ (X–W line) | 9.760 ± 0.004 | 52.42 ± 0.02 | 53.41 ± 0.02 |
| min_K λ₁ (at X) | 14.927 ± 0.011 | 80.18 ± 0.06 | 81.17 ± 0.06 |
| λ₁(Γ) | 24.916 ± 0.022 | 133.83 ± 0.12 | 134.82 ± 0.12 |
| triplet (Γ, T1u) | 46.685 ± 0.046 | 250.74 ± 0.25 | 251.74 ± 0.25 |
| triplet bandwidth, flat pair (Γ–X–L) | 5.4 % (Γ–X), 2.8 % (Γ–L) | — | — |
| triplet bandwidth, all 3 branches | > 40 % | — | — |
| gap ratio min λ₁ / max λ₀ | 1.529 ± 0.001 | 1.529 | 1.520 (in ε) |
| α_∞ (K1) | 1.6224 ± 0.0005 | — | — |

## 8. Comparison with card §1 (made after §4 was written)

| claim (§1) | §1 value | this gate | difference |
|---|---|---|---|
| λ_ac(X), extrapolated | 9.6 ± 0.5 | 9.760 ± 0.004 | +1.7 % (inside ±10 %, inside the kill window 7.5–11) |
| λ_ac(L) | 5.4–5.7 | 5.814 | 2 % above the top of the range |
| max at X, degenerate with W | yes | yes; flat along all of X–W | ✓ |
| min λ₁ at X, extrapolated | 15.1–15.3 | 14.927 ± 0.011 | −1.1 % to −2.4 % |
| complete gap | yes, ratio ≈ 1.6 | yes, ratio 1.529 | ✓ (ratio 4 % lower) |
| λ₁(Γ) | ≈ 24–25 | 24.92 | ✓ |
| triplet at Γ | 46.0–46.5 | 46.685 ± 0.046 | +1.05 % vs 46.2 |
| triplet bandwidth | ≈ 4 % | 5.4 % for 2 branches; third branch dispersive | **partial** |
| K → 0 slope 1/α_∞ | 1.64 ± 0.02 | 1.6224 | −1.1 % |

## 9. Verdict

- **SC-VB-1 (stands).**
  - λ_ac(X) = 9.760 is within 10 % of 9.6 (+1.7 %).
  - The gap is complete over the sampled zone, and min_K λ₁ = 14.927 > 1.20 × max_K λ₀ = 11.71. The actual ratio is 1.529.
- **Triplet: PARTIAL.** The Γ value, 46.68, is within 3 % of 46.2. The level is three-fold (T1u). But only its two transverse branches are flat (5.4 %); the longitudinal branch disperses by more than 40 %.
- Spectrum: **CONJECTURE (independently anchored)**. Same-session cap: CONJECTURE.
- Nothing in this gate bears on α, 137, particle masses, or the void-sound-as-light identification (card §5).

---

## 🦜 Baby-speak

Picture a box packed full of marbles, all touching. The air left in the gaps between them can ring like a bell.

We asked three things: how high does the lowest kind of ringing go, is there a silent stretch of notes in the middle, and is there a special note that stays put?

I worked it out a completely new way. I cut the empty space into tiny curved pieces of glass (finite elements) rather than little cubes, and I did it twice, two different ways, so the answers could check each other.

- The lowest ringing tops out at **9.76**. The old guess was 9.6, so it was very close. ✅
- There **is** a silent stretch: no sound at all between 9.76 and 14.93, in every direction. ✅
- The special note at **46.7** is there, and it really is three notes stacked together. But only **two** of them stay put when you move around. The third one runs away upward. ⚠️ So that part is "half right".

The verdict is **SC-VB-1**: the void bells pass, and the triplet gets a "partial".

---

## Files (`audit/gates/VOIDBELLS/`)

- `gate_VOIDBELLS_RESULT.md`: this file.
- `SHA256SUMS`: digests of everything below.
- `scripts/`:
  - `mesh_rd.py`: Wigner–Seitz cell plus contact plugs; the production mesher.
  - `mesh_fcc.py`: primitive cell plus overlap, for the cross-check.
  - `mesh_sc.py`: the SC validation case.
  - `fem.py`: P2 assembly and Bloch eigensolver.
  - `study.py`, `run_conv.sh`: convergence series.
  - `bands.py`, `chain2.sh`, `chain3.sh`: path, IBZ grid and local points.
  - `extrap.py`, `tab_extrap.py`, `tab_study.py`, `analyze.py`, `step5_table.py`, `plot_bands.py`: extrapolation and tables.
  - `gamma_sym.py`: Γ symmetry and localisation.
  - `overlap_check.py`, `sc_validate.py`: cross-checks.
  - `verify_verdict.py`: re-derives the verdict from the raw JSON (`raw/verify_verdict.txt`).
- `raw/`:
  - every JSON and log: `study_*`, `bands_*`, `conv.log`, `extrap_highsym.json`, `final_numbers.json`, `final_analysis.txt`, `step5_numbers.*`, `gamma_*`, `overlap_check.*`, `sc_validate.txt`, `blind_prediction_rc0.035.txt`, `step0_hashcheck.txt`;
  - mesh logs;
  - the band figure.
- Meshes (`.msh`, 141 MB) are **not** committed. `mesh_rd.py`, `mesh_fcc.py` and `mesh_sc.py` regenerate them, and `bands.py` and `study.py` call the mesher themselves.

To reproduce, with gmsh 4.15.2 (pip), scikit-sparse 0.5.1 (SuiteSparse), SciPy 1.18 and NumPy 2.5:
- run `scripts/run_conv.sh`;
- run `bands.py <rc> 0.06 1.5 {path|ibz} {8|6}` for rc ∈ {0.08, 0.06, 0.045};
- then `analyze.py` and `step5_table.py`.
