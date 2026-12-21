# QICE - analysis plan, fixed before Step 3 begins

Written 22 Dec 2026 by Claude Opus 5.6 after Steps 1-2 and before any projection (GFMC) run above 32 links.
The card sets the thresholds. This file only fixes what the card leaves open: estimators, run design, fit forms, error model.

## Seen before this file was fixed (disclosed)
- Classical (no quantum) cell search for the control: best flippable share 0.400, 5 primitive cells (20 links), flux 0.8 per cell along a cube axis.
- OUT OF ORDER, my slip: the same classical search was also run for the void network (best share 2/3, one primitive cell, zero flux),
  and the guiding function was test-tuned on void m = 2, 3 at mu = 0.5, 0, -0.5 (variational zero-flux energies only).
  Both belong to Step 4. No flux gap, order parameter, S(q) or projected energy of the void network above 32 links has been computed.

## Estimators
- H, units and mu as in the card. Continuous imaginary time; resampling every 0.05/g; guiding function exp(sum a_k O_k), O_k = number of
  loops with k or n-k arrows circulating the same way; a_k tuned on the zero-flux variational energy at m = 3 and used in every sector.
- E0: mixed estimator, population-control correction over the last 60 steps (3/g) (the choice validated in Step 2). Jackknife errors.
- Each (mu, cluster, sector): start A (random ice state of that sector) N_w = 800; start B (most flippable state found for that sector) N_w = 800;
  start A' N_w = 200 with 4x the length. 30/g discarded. E0 = linear 1/N_w extrapolation = (4*mean(A,B) - E(200))/3.
- Run length: 400/g at N_w = 800 and 1600/g at N_w = 200 at every size.
- Forward walking 0, 2, 4, 6, 8 /g; the value used is 6/g; it must agree with 4/g within 3 sigma, else longer runs.
- S(q), loop correlations: zero-flux sector (A and B averaged) and the ordered-flux sector.

## Clusters and sectors
- Step 3 control: cubic m = 2, 3, 4, 5 (same as Step 4). The squiggle cell fits m = 5 but not m = 2, 3, 4, so two cells that admit it are added:
  sq23 (480 links) and sq35 (1800 links): h cubes along the flux, n*(0,3/2,1/2), n*(0,-1/2,3/2) across it, (n,h) = (2,3), (3,5).
  The two largest control clusters, sq35 and m = 5 (2000 links), both admit squiggle.
- Small-W sectors: (2,0,0), (2,2,0), (2,2,2), (4,0,0). Plus the sector of the most flippable pattern wherever it fits and has flux.

## T1
- (a) dE > 0 in every sampled sector, the ordered-flux sector included.
- (b) y = dE*m/W^2 over the 16 cubic small-W points: generalised least squares to one constant with the shared E0(0) covariance; p-value > 0.01.
  Error model: the card does not give one. Even a perfect Maxwell liquid is only constant up to lattice corrections of relative order (W/W_max)^2
  and 1/m^2, so an unlimited-precision run would reject every liquid. A flat 3 % of the fitted constant is added in quadrature to each point.
  The p-value with statistical errors only is always printed next to it, and any case where the two disagree is reported at the top of the result.
- (c) for each fixed W, weighted fit log dE = const - p log m over m = 2..5: |p - 1| < 0.3 and p > 3 sigma_p.
- FAILS by > 3 sigma at the two largest sizes: dE < -3 sigma in the same sector type at both, or p < 1 - 0.3 - 3 sigma_p and dE*m/W^2 rising by > 3 sigma
  between the two largest sizes for at least three of the four sectors.

## T2 (each scaled so perfect order = O(1), liquid ~ 1/N)
- A: max over q != 0 of the largest eigenvalue of the link structure-factor matrix, / N_links.
- B: the same for flippable-loop indicators, / N_loops. C: the q = 0 loop matrix with the uniform part projected out (orientational order).
- D: the q = 0 link matrix (sublattice order at zero flux).  D is used only in the zero-flux sector.
- Extrapolation: x = 1/volume. a0 = quadratic fit in x to all sizes; a0' = straight line through the two largest sizes.
  sigma0^2 = stat^2 (scaled by chi2/dof if > 1) + (a0 - a0')^2.
- PASS: |a0| < 2 sigma0 for A, B, C, D. FAIL by > 3 sigma: a0' > 3 sigma0' for any of them, sigma0' built the same way about a0'.
- Taken in the sector of lowest energy; for the control's ordered sector the sizes are sq23, sq35, m = 5 (a0 = straight-line fit there).

## T3
- S_T(q) = transverse part of <E(-q)E(q)>/(2 N_links), forward walked, link midpoints, star-averaged, all q with |q| < 2.0/a from m = 3, 4, 5.
- Fit A + B q + C q^3; alternative A + B q + C q^2; sigma_A includes the difference; errors scaled by sqrt(chi2/dof) if > 1.
- PASS: |A| < 2 sigma_A and B > 3 sigma_B. At mu = 1 (exact guiding function) A must be > 3 sigma_A.

## Starts and verdict
- Starts A and B disagree if any same-sector energy pair differs by > 4 sigma or the chi2 over all pairs has p < 0.001. Then UNDETERMINED,
  unless T1 or T2 already fails by > 3 sigma.
- LIQUID = T1 and T2 and T3 pass. NOT LIQUID = T1 or T2 fails by > 3 sigma at the two largest sizes. Else UNDETERMINED.
- Control passes only if mu = 0 is LIQUID and mu = -1 is NOT LIQUID.
