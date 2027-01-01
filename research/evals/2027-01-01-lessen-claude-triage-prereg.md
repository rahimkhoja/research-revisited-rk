# Pre-registered triage — NTRS-19930092040 (Lessen), same format as the models

VERDICT: accept
KIND: extend
SCORE: 9
COMPUTABLE: The neutral-stability curve in the (alpha, R) plane for the free shear layer with
  U2/U1=0, INCLUDING the lower branch Lessen could not obtain, from the full Orr-Sommerfeld
  equation with no (-i/alphaR) truncation.
SOLVER: Two-stage, both trivial. (1) base flow: shoot ff''+2f'''=0 to recover a=1.23849316.
  (2) stability: Chebyshev-collocation OS generalized eigenvalue solve, scipy.linalg.eig.
  Problem class: 1-D eigenvalue. Cost ~1 core-minute for a full alpha-R sweep. NOT a
  multi-node job. No DNS required or justified.
WHY_NOW: He kept only two terms of the (-i/alphaR) expansion because every eigenvalue was a
  hand-steered trial-and-error integration on the IBM SSEC. He states the result was therefore
  "inaccurate at low values of alpha R" and that "it was impossible to obtain the lower branch
  of the curve of neutral stability", and closes by asking that further solutions be done "as
  soon as more high-speed computing-machine service can be obtained". A direct modern solve
  carries no truncation.
BASELINE: **NOT AVAILABLE IN THIS OCR.** Tables I and II are cited in Results and are absent;
  Fig. 3 is a caption only. The sole verifiable numeric target in the text is the appendix
  coefficient a=1.23849316. Correct seed state: baseline_status=missing, route to table
  recovery from the PDF. Do NOT pre-register a target from this artifact as it stands.
RISK: Base-flow substitution. The profile is the similarity solution of ff''+2f'''=0, not tanh.
  An agent will likely reach for the textbook tanh shear layer and report success with wrong
  eigenvalues. Secondary: the 1949 complex contour (w=0.2+0.05i) is an artifact of avoiding the
  critical layer in the INVISCID expansion and must NOT be reproduced - the full OS equation
  has no division by (f'-c).

# Pre-registered prediction about aggregating the four models

Aggregation will NOT fix the three defects found in Part 2, because all three are systematic
and correlated, not independent noise. Specifically I predict:

P1. Cost: the combined estimate stays inflated by 2-3 orders of magnitude. All four err in the
    same direction (upward), so a median or mean stays wrong. Aggregation fixes variance, not bias.
P2. Commercial software: majority-vote DROPS the ANSYS mention (only 1 of 4 raised it), and a
    union KEEPS it. Neither is the correct behaviour, which is to reject it against an allowlist.
P3. Baseline: all four will assert a baseline exists. Consensus therefore CONFIRMS a
    non-existent baseline with higher apparent confidence than any single model. This is the
    dangerous case: aggregation actively makes it worse by adding false corroboration.
P4. KIND: models will split between revisit/extend, so the consensus label will be the more
    conservative "revisit", losing the extension framing that is the paper's actual value.
P5. The combined verdict WILL correctly be accept, and the combined score will land 6-8,
    below my 9.

Net prediction: aggregation improves coverage of obvious items and does not repair any
systematic error. It should be used to widen recall, never to raise confidence.
