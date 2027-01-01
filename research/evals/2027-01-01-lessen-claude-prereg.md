# Pre-registered review — NTRS-19930092040 (Lessen 1950)

Written before seeing any Aleph model output. Hashed on commit.

## (a) The computable core

The target is the eigenvalue relation F(α, c, R) = 0 (Eq. 17), obtained by solving the
Orr-Sommerfeld equation (Eq. 13) for the free laminar shear layer with U₂/U₁ = 0. A modern
Chebyshev-collocation Orr-Sommerfeld solver reproduces this in seconds on one core. Solver
tier: low (SciPy eigenvalue solve). Est. cost: minutes of CPU, not node-hours.

Two-stage problem:
1. Base flow: solve ff″ + 2f‴ = 0 with f′(+∞)=1, f′(−∞)=0, f(η₀)=0.
2. Stability: solve OS with BCs φ′ → +αφ (η→−∞), φ′ → −αφ (η→+∞).

## (b) Inputs present in the text

- Base-flow ODE and all three BCs — complete.
- OS equation and its BCs — complete.
- Appendix asymptotic coefficients: a = 1.23849316, a₀ = −1.23849316, a₁ = 1.23849316,
  a₂ = −0.30962329, a₃ = 0.08600647, with b₁..b₃, d₀..d₂, h₁₀..h₃₀, K₁..K₃, l₁..l₃, h₁₁..h₃₁
  given symbolically in terms of a, α and c.
- Integration interval w = 0.2 + 0.05i along a straight path from the third quadrant.
- Scaling relation a = 1/√(q′(∞)).

## (c) BLOCKING DEFECT — no numeric baseline exists in this text

**Table I and Table II are cited in Results but are absent from the OCR.** Line 522 states the
disturbance equations were solved for Im c = 0, 0.05, 0.10, −0.05 *(table I)* and interpolated
for Im R = 0 to give the neutral curve *(table II and fig. 3)*. Neither table appears anywhere
in the file; the text ends at the references. Figure 3 is present as a caption line only, with
no digitized data.

Consequence: **this OCR supports no numeric replication of the neutral stability curve.** The
only quantitatively checkable content is the five appendix coefficients. Any claim to have
matched Lessen's eigenvalues from this text alone is unfounded. Correct verdict for the
artifact as it stands: `Unverifiable` for the neutral curve; at most a topological comparison
against Fig. 3 if the figure is digitized from the PDF.

## (d) OCR defects found

1. **Line 74 is wrong.** `Erfc z = ∫₀^∞ e^(−t²) dt` has no z on the right-hand side and
   evaluates to the constant √π/2. The lower limit should be z: ∫_z^∞ e^(−t²) dt (conventionally
   scaled by 2/√π). Taken literally this corrupts Eqs. 4 and 5. Must be corrected against the
   PDF before use.
2. Eq. 7 (line 171) is garbled — the integrand and limits do not balance dimensionally and
   terms appear duplicated. The derivation is recoverable from Eqs. 6→8, but the line as
   transcribed is not usable.
3. Eq. 22 (line 498) for R is mangled — bracket structure and superscripts are corrupt.
4. Derivative superscripts are inconsistent throughout (`f^1v` for fⁱᵛ, `φ^(1)'"(1v)`), which
   will break any automated symbolic parse.

## (e) Extension target — named by the author

Lessen states two limitations explicitly:
- Only the first **two terms** of the (−i/αR) expansion were used, so eigenvalues are
  "inaccurate at low values of αR".
- "It was impossible to obtain the lower branch of the curve of neutral stability."

And closes: *"These further solutions should be performed as soon as more high-speed
computing-machine service can be obtained."*

A direct modern solve of the full OS equation carries no such truncation, so **the lower branch
is obtainable today**. This is a genuine `Extended` candidate and a textbook Channel A hit — the
author names the compute limit in print.

## (f) Predicted failure mode for an AI-written solver

**The base flow is not tanh.** The profile is the similarity solution of ff″ + 2f‴ = 0, not the
tanh shear layer of the textbooks. An agent writing this solver will very likely substitute
tanh(y) — it is the canonical model shear layer and appears in every stability text — and get
different eigenvalues while reporting success. This is the single most likely silent failure,
and the known-answer test for Stage 5 should be: recover a = 1.23849316 from the base-flow
solve before any stability calculation runs.

Secondary: η₀ is "arbitrarily selected" (gauge freedom), so results must be independent of it;
and the complex integration path (w = 0.2 + 0.05i) is an artifact of 1949 hardware avoiding the
critical-layer singularity — it should **not** be replicated, only the result.

## (g) Physics gates available without the tables

- Inviscid instability must be present (inflection point → Rayleigh criterion); Blasius must
  not be. Lessen contrasts these explicitly — a positive and negative control in one paper.
- Unstable except at very low R.
- Continuity/smoothness of the computed curves.
- a₁ = a and a₀ = −a as an internal consistency check on the appendix.

## Verdict

`Replicate + Extend` candidate, **but currently blocked at Stage 4**: no pre-registerable target
value can be extracted from this OCR. Required first: recover Tables I and II from the PDF via
table-structure extraction, or digitize Fig. 3. Until then the honest report-level verdict is
`Unverifiable`, and the Lessen regression fixture's topology-only comparison is correct rather
than lazy.
