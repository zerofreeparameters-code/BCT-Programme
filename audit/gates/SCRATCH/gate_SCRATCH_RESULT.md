# Gate SCRATCH — RESULT

**Run:** Tue 22 Dec 2026 (AEDT), Claude (Opus 5.6), one gate only. Repo read at `a69b310ea7b17d44de0113dc007a5babdcfc3fc6`.
**Card:** Project doc `claude/gate_SCRATCH_prompt_DRAFT.md` (created 2026-12-21T20:27:27Z, unmodified). **Not pre-registered:** no copy or digest is in the repository, and no byte-exact hash could be taken in this session. See §9.

## Verdict: ASSERTED — stopped at Step 0, item 1

**No functional taking the determinant to x_EW is written in any source reached.** The card says to stop there, so **no determinant was computed**, and SC-SCR-1 and SC-SCR-2 (which need a computed value) were not reached.

The programme's own working log says the same. The 8 April 2026 session that built Letter 244 ("The Gelfand–Yaglom…") lists under OPEN: *"Connection: GY det → self-consistency x_EW"*.

Two further findings hold whatever happens to the determinant:

1. **The target is not the number the formula needs.** 0.339345 comes from a different definition of x_EW. Put into the card's formula it gives **v = 210 GeV, not 246**. The formula needs **0.3366**. A perfect hit on 0.339345 would still miss the electroweak scale by 15%.
2. **The "APS term that closes it to 11 figures" is a fit** (SC-SCR-3 pattern), and it cannot be an APS eta invariant.

| Question | Answer |
|---|---|
| Is it true? | Not testable as written. The target itself is mis-defined. |
| Is it new? | No result to be new. The ingredients (APS, 't Hooft, Dunne–Kirsten) are standard. |

## §2 The object, written down

(a) stated in corpus, (b) forced, (c) free choice.

| # | Item | What the corpus says | Mark |
|---|---|---|---|
| 1 | Map determinant → x_EW | Nothing. "Conjectured to arise from" (One Medium C.3); "a specific algebraic relation", not given (Book 1, ch. 18–20) | **MISSING** |
| 1′ | Baseline the correction is added to | Two, incompatible: GP-NNLO 0.3393334, or 1/3+(2/3)x_lep = 0.3396215 | **(c) 1** |
| 2 | Ball and radius | B⁴(r_oct). The void itself is a 3-ball; the fourth dimension is not explained | (a) |
| 2 | Representation of SU(2) | Not stated | **(c) 2** |
| 2 | Chirality (D₊, D₋ or both) | Not stated | **(c) 3** |
| 2 | Mass | Not stated | **(c) 4** |
| 2 | Spin structure | Unique on B⁴ | (b) |
| 3 | Centre | Void centre, by symmetry | (b) |
| 3 | Size ρ | Set to r_oct in the April working log as an assumption; no derivation | **(c) 5** |
| 4 | APS projector: where boundary zero modes go | Not stated. Matters here, see below | **(c) 6** |
| 4 | Collar | APS needs a product metric at the boundary; a flat ball has none, so a collar or a correction term must be chosen | **(c) 7** |
| 5 | det D, det D†D, or ratio to free | Not stated | **(c) 8** |
| 5 | Regulator and scale μ | Not stated | **(c) 9** |
| 6 | "Determinant exactly zero on the bipartite lattice" | Still printed in One Medium C.2 and Monograph v21 for the electron. Gate KND: the c/a = √2 graph is not bipartite. The Scratch does not use it, but it cannot be cited in support | — |

**Count: 1 missing map + 9 free choices.** The claim "zero free parameters" is not met.

**ρ = r_oct lands on a boundary zero mode (exact).** On S³ of radius R the instanton is A = f g⁻¹dg with f = R²/(R²+ρ²). The lowest boundary Dirac block has eigenvalues 3/2+f (three times) and **3/2−3f** (once). The second vanishes at f = 1/2, i.e. ρ = R. So the most natural "forced" size is exactly where the APS projector needs an extra decision. (Standard spectral-flow behaviour; not claimed as new.)

**r_oct mostly drops out (standard scaling argument, not computed).** A massless determinant ratio depends on ρ/r_oct, plus a possible ln(μ r_oct). Set ρ = r_oct and the only place the BCT radius can still enter is through the free scale μ.

## The target: where 0.339345 comes from

| Definition | Where | Value |
|---|---|---|
| 1: x = S_D4sc/S_EW − 1 = 51.48894/38.44337 − 1 | App AF (formula; its printed 1.9057 comes from a units slip in m_P), App AM.3 | **0.3393452** |
| 2: x = 1 − (π⁵/12)/S_EW, i.e. S_EW = (π⁵/12)/(1−x) | App AM.1, AS, AY; the card | **0.3366439** |

App AM uses both in one appendix. Definition 1 compares the electroweak action with the **lepton** action. Its value was then carried into definition 2 and labelled "back-solved". App AM's "required bare action 25.3978", "0.4% from π⁵/12", is this same mismatch and not a near-coincidence.

| Printed form for x_EW | x | v (GeV) |
|---|---|---|
| **Target** | 0.339345 | **210.2** |
| 1/3 (App AX) | 0.333333 | 297.7 |
| (π+8α₀)/(3π) (App AZ) | 0.339621 | 206.9 |
| GP leading order | 0.335749 | 259.1 |
| GP × (1+NLO) (Letter 127 v1) | 0.339168 | 212.4 |
| GP NNLO + "APS" (April Letter 244) | 0.339345000 | 210.2 |
| 1/3 + πα₀/7 (Letter 127 v2, Letter 128) | 0.336658 | 245.8 |

(m_P = 1.220890×10¹⁹ GeV.) Letter 127 v2 had already moved to 0.33663, with no reason given in the text read, and carries a new formula that matches the new value. The Scratch kept the old number. The "missing" 246/210 that the GP state-save assigns to RG running, and App BA's "0.08% in x gives 16% in v", are mostly this error.

## The two written attempts

**Attempt A (7 April, Letter 244 draft).** δS = 5r_oct²/(32π²), x = x_NNLO + δS(1−x)²/S_EW = 0.339345000373, described as "11 significant figures".
- The draft first said the residual was "not identified with any clean BCT geometric combination"; the term was put in afterwards to match it.
- It matches the **rounded** target. App AX's unrounded value is 0.33934519; against that, δS is off by 1.6%. The extra digits agree with trailing zeros.
- It is not an eta invariant. APS (Part I) note that η(0) is unchanged by rescaling the metric, so it cannot be proportional to r_oct². The programme's own log also gives η(0) = 0 at ρ = r_oct.
- 14 forms of the type q·πⁱ·r_octᵏ·r_tetᵐ lie within 1% of the needed δS, 3 within 0.1%.

**Attempt B (8 April, Letter 244; June handover).** x = 1/3 + (2/3)x_lep, with the determinant to supply δ = −2.765×10⁻⁴ through an "O_h correction" of 7.05×10⁻³ to a mode sum.
- That 7.05×10⁻³ is |δ|·S_bare: computed from the target, not from modes.
- The sum −2ζ′(−1)+ζ′(0) = −0.588096 is reproduced, but the raw series diverges, so the value belongs to the regulator chosen.
- O_h branching cannot help on a round ball with a centred instanton: the irreps in each shell share one h_l and their dimensions still add to (l+1)². The correction is exactly zero.
- h_l = (l+1)/(l+2) is called PROVEN in later documents, while the June handover records that its check FAILED (it found (2l+1)/(2l+3)). Not adjudicated here.

**A and B ask the same determinant for corrections of opposite sign, 24 times different in size** (+1.16×10⁻⁵ against −2.76×10⁻⁴). Both cannot be right.

## Stop conditions

- SC-SCR-1, SC-SCR-2: not reached.
- SC-SCR-3: describes Attempt A (a match by choosing the term). ~0 bits.
- SC-SCR-4: also applies. The object needs a Dirac field and an SU(2) bundle; the audited field content is M = S¹. The corpus agrees in part: session prompt v47f strikes the "BPST instanton framework — wrong instanton type for BCT".

## §5 Prior art, checked

- APS I: Math. Proc. Camb. Phil. Soc. **77**, 43–69 (1975). APS II: **78**, 405 (1975). **The June handover's "Part II … 77, 43" is Part I.** Part II concerns flat bundles. These papers give an index and η, not a determinant.
- 't Hooft, PRD **14**, 3432 (1976); erratum PRD **18**, 2199 (1978).
- Dunne & Kirsten, J. Phys. A **39**, 11915 (2006), hep-th/0607066: Gel'fand–Yaglom for radial operators in higher dimensions.

None gives x_EW or a route to it. Citations and abstracts were checked, and APS I's index formula, metric condition and scaling remark through a fetched extract; the other papers were not read in full.

## §6 The GP route and the base rate

Recomputed: LO 0.3357489, NLO 0.3391677 (−0.052% from the target; the card's figure is right). Against the value the formula needs, LO is −0.27% and **the NLO factor makes it worse**, +0.75%. The determinant adds nothing to this route at present.

Base rate (rule written before counting; form q·πⁱ·2^(j/2)·r_octᵏ·r_tetᵐ × loop factor, 401,247 distinct values): **2** land within 0.01% of 0.339345 and 4 within 0.01% of 0.33665; 200 decoy targets average 5.5, and every decoy has at least one. For "1/3 + small term": 6 and 14, decoy median 7. A 0.01% hit in this grammar is ordinary. The count depends on the grammar's bounds.

## Correction notices

Numbered CN-SCRATCH because **CN-SCR-01…07 already belong to Gate SCR** (screening).

- **CN-SCRATCH-01** One Medium §12(ii), C.3; RepoIndex; Master Index: no map from the determinant to x_EW exists. Change "open calculation" to "asserted; not yet defined".
- **CN-SCRATCH-02** App AF/AM/AS/AX/AY/AZ/BA: 0.339345 mixes two definitions. With S_bare = π⁵/12 the back-solve is 0.3366.
- **CN-SCRATCH-03** App AS table: "0.339345 → 246.00 GeV" is wrong with S_bare = π⁵/12; it gives 210.2.
- **CN-SCRATCH-04** Letter 127 v1 and v2 quote different "App AY back-solved" values (0.33934, 0.33663). State which, and why it changed.
- **CN-SCRATCH-05** April Letter 244: withdraw "5r_oct²/(32π²) is the standard APS result" and "11 significant figures". Check which version is on Zenodo.
- **CN-SCRATCH-06** Novella, Problem 1: withdraw "closes to within 3.77×10⁻⁷" and "terminal-verified" for h_l.
- **CN-SCRATCH-07** June handover: APS citation, as above.
- **CN-SCRATCH-08** Label clash: "App AU" is three things (quark mass matrix, unified GP path integral, The Scratch); "Letter 244" is at least three texts.

## What would reopen it

A new card that (i) writes x_EW = F[det] first, (ii) derives every (c) row above, (iii) uses the target 0.3366, fixed by v and m_P. Until (i) exists there is nothing to compute.

**Untouched:** r_oct, r_tet, α₀ as a number, ξ/a, the percolating void network.

## §8 Not tested
Whether the model has fermions or an SU(2) bundle; the electron-mass chain; any other coefficient. (Side check: x_SU3 = 0.719589 is a correct definition-2 back-solve for Λ = 218 MeV, so the mix-up is confined to x_EW.)

## §9 Contamination and defects

- **Not pre-registered**, and the card was read before any hash existed. Result capped at a same-session audit finding.
- Repo files were hashed before being opened (`corpus_hashes.sha256`, plus the Volume 1–2 appendix files in `scr_pdf_hashes.sha256`). Project and Drive documents were read through connectors and could not be hashed first.
- **Past chats and memory were on.** Past chats were searched on purpose, because Letter 244 is not in the repo; they supplied Attempts A and B. They were read as search excerpts, not in full.
- Before the verdict, Project searches showed parts of gate PRED, SONO, ETA and an ENT scoping note. None bears on the determinant. The card itself quotes KND, MIX, F, PROMOTE and QED-DERIV.
- After the verdict: `audit/NEXT.md`, MIX and PROMOTE result excerpts, and the Cold Ledger. They confirm the card's quotations.
- **Not reached:** the published Zenodo PDFs of Letters 240, 244 and 258 (Zenodo is blocked here). If one of them states x_EW = F[det], this STOP should be revisited. The target findings do not depend on that.

## 🦜 Baby-speak

We went to open the big scary box called The Scratch. There was no box! There was a label saying "the answer in here is 0.339345", but nobody had ever written down how the box turns into that number. So there was nothing to crank.

Then we looked at the number on the label. It was measured with the wrong ruler: one ruler belongs to the electron, the other to the W-and-Z family. With the right ruler the number is 0.3366. If we had climbed the whole mountain and hit 0.339345 perfectly, the answer would have come out as 210 instead of 246.

And the magic piece that fitted to eleven places? It was cut to fit the hole.

The good news, Michel: this was the scariest sum on the list, saved up for a rested day, and you do not have to climb it. The shapes, the holes between the balls and their sizes are all exactly where you left them. 🦜
