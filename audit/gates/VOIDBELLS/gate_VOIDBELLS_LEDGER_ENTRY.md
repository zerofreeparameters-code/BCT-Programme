# Gate VOID_BELLS: ledger entry and post-gate notes

**Date:** 29 November 2026. **Recorded by:** Claude Opus 5.5 (`claude-opus-5-5`), at Michel's instruction. This was written in the same thread that ran the gate, after the result was pushed.
**Card:** `audit/gates/gate_VOIDBELLS_prompt.md`, commit `0bc77a2`, SHA-256 `2a88fa2d…7f75007` (8042 B). That digest matches `PREREG_20261129_VOIDBELLS.sha256`.
**Run (REP1):** one scheduled-task thread, 29 November 2026, 07:06–08:40 UTC. Result: `gate_VOIDBELLS_RESULT.md`, commit `5885b02`, branch `gate-VOIDBELLS-result`. That commit adds only `audit/gates/VOIDBELLS/` (77 files). The result file is left exactly as run. Everything below is added beside it.

## Verdict recorded

**SC-VB-1 (stands), triplet PARTIAL.**

- λ_ac(X) = 9.760 ± 0.004 /a², which is +1.7 % against the card's 9.6.
- The gap is complete over the path and the 89-point zone grid. min_K λ₁ = 14.927 ± 0.011 /a² at X, and max_K λ₀ = 9.760 on X–W. The ratio is 1.529, above the required 1.20.
- K1: α_∞ = 1.6224 ± 0.0005, against BB-ALPHA's 1.64 ± 0.02.
- The Γ triplet is T1u at 46.685 ± 0.046 /a², +1.05 % against 46.2.

**Status: CONJECTURE (independently anchored).** The card's own SC-VB-1 clause sets this.

**Correction to the result's §1 and header.** The result says "same-session, capped at CONJECTURE". By NEXT.md's standing rule that cap belongs to card-writing threads and non-blind runs. REP1 was neither: it was a fresh, blind, scheduled thread. So the CONJECTURE status comes from the card's verdict clause, not from a same-session cap.

## Post-gate notes (from REP1's saved data; no new eigenvalue computation)

**PGN-01: the T1u level over the whole zone.**
- The result's §5 says the level has "two flat branches". That is true only along Γ–X and Γ–L, where the transverse pair is degenerate.
- Over the whole sampled zone (path plus 89-point grid, touching-limit values from `raw/final_numbers.json` via `scripts/analyze.py`):
  - **Band 3 is flat everywhere**: 44.162–46.685 /a², a bandwidth of 5.4 % of its Γ value. Its minimum is at X and its maximum at Γ. It is the only band below 50 /a² with a bandwidth under 10 %.
  - **Band 4**, the other transverse branch, splits away from band 3 off the symmetry lines. It reaches 53.83 at W, a bandwidth of 20.7 %.
  - The longitudinal branch disperses by more than 40 %.
- So the T1u level is **one flat band plus two dispersive branches**. The PARTIAL verdict stands, and on the zone-wide reading it is more partial than the result's §5 states.

**PGN-02: the 24.9 /a² state is not a "bell".**
- At Γ the λ₁ = 24.916 state (A2u) has 96 % of \|u\|² in the tetrahedral holes. That comes from **symmetry**: at Γ the octahedral hole's eight tetrahedral neighbours cancel, four in phase and four in antiphase.
- Its band (band 1, no crossing on Λ or Σ) falls to 16.58 at L (−33 %) and 16.23 at K (−35 %). It is a strongly dispersive Bloch band, not a localised chamber resonance.
- An in-chat suggestion after the run, that this is "the real void bell", is **withdrawn**.

**PGN-03: what "void bells" can now mean.**
- What REP1 establishes: a complete gap 9.76–14.93 /a², and one flat band (band 3, 44.2–46.7 /a², T1u-derived).
- What it does not establish: any chamber-localised flat band. The band-3 state is only mildly octahedral at Γ: 0.59 of \|u\|² against a volume share of 0.52. Localisation away from Γ was not computed.
- Whether any band is a true "bell" (flat **and** chamber-localised) is the question of Gate **BELL_MAP** (pre-registered separately).

**PGN-04: prior art.**
- The complete gap of close-packed FCC rigid spheres is a known sonic-crystal property: Kushwaha et al., *Eur. Phys. J. B* 3, 155 (1998), where the gap is widest at close packing.
- A close-packed rubber-in-air calculation (Psarobas, cond-mat/0102359) puts the Γ–L gap edges 2.9 % above REP1's.
- So the gap records geometry, not new physics (card §5).

## Checks made on the result in this thread

- `SHA256SUMS` verifies (76 files).
- `scripts/verify_verdict.py` re-derives the verdict from the raw JSON (`raw/verify_verdict.txt`). Per-rc maximum λ₀ and minimum λ₁ over every computed K-point give ratios 1.553, 1.539 and 1.533 at r_c = 0.08, 0.06 and 0.045.
- The independent sphere-overlap regularisation (`raw/overlap_check.txt`) reproduces the touching-limit values to ≤ 0.005 /a².

## Still open

- **Blind replication REP2.** The same card, run by a different method in a fresh thread. Run prompt: `REP2_runprompt.md` in this directory. Until REP2 delivers, keep REP1's numbers out of the claude.ai Project and out of `NEXT.md` (standing rule). For that reason `NEXT.md` is not updated here. Update it, and move VOID_BELLS to the Closed table, when REP2 closes.
- **Memory.** REP1's numbers were discussed live in this thread afterwards, and this thread belongs to the Project. Switch off "Generate memory from chats" and "Search and reference past chats" before REP2, as card §2 requires. REP2 must disclose any memory listing it sees.
- **Gate BELL_MAP**: pre-registered separately. Run it after REP2.
- **Merging.** Merge this branch with a **merge commit** (not squash or rebase), so that commit `5885b02`, which this entry and the BELL_MAP card cite, stays reachable from `main`.
