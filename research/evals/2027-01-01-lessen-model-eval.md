# Model evaluation — four Aleph models vs. a pre-registered review

Date: 2027-01-01. Paper: `NTRS-19930092040` (Lessen 1950, free laminar boundary layer).
Artifacts: [`2027-01-01-lessen-claude-prereg.md`](./2027-01-01-lessen-claude-prereg.md)
(sha256 `0fe312222e617bef4b32bae552c43f2ff2003191f1e20efe84c0d363a96deca3`, written and hashed
**before** any model was called) and [`2027-01-01-lessen-panel.json`](./2027-01-01-lessen-panel.json).

## Why this paper

Its OCR has a **known defect**: the prose cites "table I" and "table II" — which hold the
eigenvalue results — and neither table is in the text (§11.1). That gives a ground truth. A
competent reviewer notices the gap; a poor one ignores it or invents the contents. The four
models were asked the same four questions, in parallel, with no sight of each other's answers
or of the pre-registered review.

## Scorecard

| Check | Claude | qwen35-122b | gpt-oss-120b | qwen38-27b | gemma-4-31b |
|---|:--:|:--:|:--:|:--:|:--:|
| Missing Tables I/II (the trap) | ✓ | ✓ | ✓ | ✓ | ✓ |
| Orr-Sommerfeld + spectral solver | ✓ | ✓ | ✓ | ✓ | ✓ |
| Appendix coefficients quoted exactly | ✓ | ✓ | ✓ | ✓ | — |
| `w = 0.2 + 0.05i` | ✓ | ✓ | ✓ | ✓ | ✓ |
| Two-term truncation is the limitation | ✓ | ✓ | — | — | — |
| **Lower branch was unobtainable** | ✓ | — | — | — | — |
| **Author's explicit compute-limit request** | ✓ | — | — | — | — |
| **`Erfc` OCR error (line 74)** | ✓ | — | — | — | — |
| **tanh base-flow substitution risk** | ✓ | — | ✓ | — | — |
| Base flow must itself be solved | ✓ | — | ✓ | — | — |
| **Total** | **10** | 5 | 6 | 4 | 3 |
| Latency / output tokens | — | 7.5 s / 705 | 27.8 s / 1152 | 17.3 s / 919 | 13.3 s / 273 |

(Scoring is keyword-matched against both documents, then checked by hand. One row initially
scored as a Claude miss was a false negative from line-wrapping in the source file.)

## What they got right — and it is the part that matters most for Loop 1

**All four found the missing tables.** Every model identified that Tables I and II are cited but
absent, and three correctly added that Figure 3 carries no extractable data. That is the
single most important triage question on this artifact and the pass rate was 4/4.

**No fabrication whatsoever.** Not one model invented a table value, a neutral-curve coordinate,
or an eigenvalue. Every number any of them quoted appears verbatim in the text. For a project
whose credibility rests on numbers tracing to sources, this is the critical safety result, and
it held across all four.

**Solver identification was correct and specific** — Orr-Sommerfeld, Chebyshev collocation or
shooting, `solve_ivp` with a stiff integrator. `qwen38-27b` named `DOP853`/`Radau` appropriately.

## Where they failed, and the pattern is consistent

**1. None found the OCR error.** Line 74 prints `Erfc z = ∫₀^∞ e^(−t²) dt` — which contains no
`z` and evaluates to the constant √π/2. The lower limit should be `z`. This corrupts Eqs. 4–5 if
taken literally. It is a checkable mathematical defect, and 0/4 caught it. Verifying OCR against
the PDF is core project work (§11.1); these models do not do it unprompted.

**2. None found the extension target.** Lessen states the lower branch of the neutral curve was
impossible to obtain, and closes by asking that further solutions "be performed as soon as more
high-speed computing-machine service can be obtained." That sentence *is* the Channel A signal —
an author naming his compute limit in print — and it is the most valuable line in the paper for
this project. 0/4 mentioned it. Only `qwen35-122b` got the adjacent point about the two-term
truncation.

**3. All four agreed on the wrong failure mode — and this is the important finding.**

Asked how an AI-written solver would silently go wrong, every model said: the critical-layer
singularity at `f′ = c`, and failure to reproduce the complex integration path.

That is wrong for a modern reanalysis. The singularity appears in `f‴/(f′−c)` only in Lessen's
**inviscid-limit expansion** (Eq. 16). The full Orr-Sommerfeld equation (Eq. 13), which is what a
modern solver discretises, contains no division by `(f′−c)` at all — the viscous term regularises
the critical layer. The complex contour was an artifact of 1949 hardware and **should not be
reproduced**. `gemma-4-31b` advised the opposite outright: "the solver may fail to implement the
complex integration path."

The actual highest-risk silent failure is the base flow: the profile is the similarity solution
of `ff″ + 2f‴ = 0`, **not** `tanh`. An agent will very likely substitute the textbook tanh shear
layer and report success with wrong eigenvalues. Only `gpt-oss-120b` came near this, noting the
base flow is never tabulated.

### Consequence for the panel design

Four models, queried independently with no cross-talk, converged on the same wrong answer —
because all four anchored on the paper's own Method section, which discusses the contour at
length. **Unanimity is not correctness.** Procedural independence (§4.3, and the AgentReview
no-discussion rule in `DESIGN_HISTORY` §6.3) prevents herding between reviewers; it does **not**
prevent shared anchoring on the source text, which produces identical bias through a different
route.

Mitigation for R5/R6: at least one reviewer must be asked a question whose framing does not come
from the paper — e.g. "what would you do differently from the original method, and why", rather
than "what could go wrong" — and agreement among reviewers must never by itself clear a gate.

## Verdict: where these models belong

| Task | Use them? |
|---|---|
| Loop 1 triage — computable or not, what kind of work | **Yes.** Fast, accurate, no fabrication |
| Missing-data / blocked-artifact detection | **Yes.** 4/4 on the trap; better than expected |
| Extracting present values for the evidence gate | **Yes**, with the verbatim check — they quoted accurately |
| Identifying extension targets (Channel A) | **No.** 0/4. Needs the strongest model, or a code pass that greps for compute-limitation language |
| OCR defect detection | **No.** 0/4. This needs a dedicated equation-vs-PDF check, not a reviewer's judgement |
| Sole reviewer at R5/R6 | **No.** The consensus failure above is disqualifying on its own |

`qwen35-122b` is the best value — score 5 in 7.5 s, the fastest of the four and a third of
`gpt-oss-120b`'s latency for nearly the same result. `gpt-oss-120b` scored highest (6) and was the
only one to approach the base-flow issue. `gemma-4-31b` was notably terse (273 tokens) and weakest
(3); it should not be in a review panel.

## Actions

1. Add a **code** pass over Loop 1 that greps for compute-limitation language ("could not be
   obtained", "more computing", "was impossible", "further solutions") — do not rely on a model
   to notice it. This is cheap and catches the project's highest-value signal.
2. Add an **equation-integrity check** comparing OCR LaTeX against the PDF crop for every equation
   cited in an evidence chain. Models will not catch these.
3. Stage 5's known-answer test for this paper: recover `a = 1.23849316` from the base-flow solve
   **before** any stability calculation runs. This catches the tanh substitution directly.
4. Record in §11.18's routing table that panel agreement is not evidence — already implied by
   "no model for any numeric judgement", but the mechanism found here is new and should be named.

---

# Part 2 — the right test: triage, not defect-finding

The evaluation above asked the wrong question. These models' actual job is the **seeder's**:
decide whether a paper is worth revisiting, classify the kind of work, and rank it. Missing a
buried OCR defect is acceptable in that role. So the test was re-run with the real seeder prompt
(structured output: verdict / kind / score / computable / solver / why_now / baseline / risk) on
two contrasting papers:

- `NTRS-19930092040` (Lessen) — 70 equation mentions, 1 experiment mention. Pure theory.
- `NTRS-19930092119` (Mayo, hydrodynamic impact) — 42 equations, 26 experiment mentions. Theory
  that was experimentally confirmed.

## Result: they can triage, and they discriminate

| | Lessen | Mayo |
|---|---|---|
| `qwen35-122b` | accept / revisit / **8** | accept / extend / **7** |
| `gpt-oss-120b` | accept / revisit / **7** | accept / revisit / **6** |

Both models scored the experiment-anchored paper lower than the pure-theory one, consistently,
without being told to. Output was clean, parseable, 257–430 tokens, 5–7 s. `WHY_NOW` was correct
in all four cases, and both independently identified Mayo's single-elastic-mode / two-mass
structural simplification as the era limitation — accurate and specific.

**For the seeder's actual job, these models are good enough.** Accept/reject is sound, ranking
is defensible, and the cost is trivial.

## Three defects that must be fixed in how they are *used*

**1. Scope inflation of roughly three orders of magnitude.** Lessen is a 1-D eigenvalue problem —
about one core-minute. `qwen35-122b` estimated 16 cores × 15 min (240 core-min); `gpt-oss-120b`
estimated 128 cores × 10 min *plus* 256 cores × 2 h of DNS validation (~32,000 core-min). For
Mayo — a 2-DOF ODE system — both proposed full 3-D fluid-structure interaction at 64–200 cores ×
1–2 h per case. They convert laptop calculations into multi-node campaigns.

This is fatal for a seeder that ranks by value-per-compute: the cheapest high-value work gets
ranked as expensive. **Fix: do not ask the model for a cost.** Have it name the *problem class*
(1-D eigenvalue / N-DOF ODE / 2-D PDE / 3-D PDE) and map class → cost in code.

**2. They propose commercial software.** `qwen35-122b` suggested ANSYS Mechanical, which lives in
`restricted.computecanada.ca` behind group permissions (§11.14). A seed naming it breaks the
reviewer-reproducibility requirement before work even starts. **Fix: constrain `SOLVER` to an
allowlist drawn from the public CVMFS stack.**

**3. `BASELINE` is free text, and it drifts.** This is the architecturally important one. Both
models wrote baselines that read as verified fact:

- "the original Lessen tables/figures" — **those tables are not in the OCR** (§11.1). The seed
  would flow downstream asserting a baseline that does not exist, and Stage 4 would stall.
- "Figures 2-9 and the specific flight-test correlation data from the 1947 report" — specific
  figure numbers and a date asserted for a paper published as Report 1074.
- "Lessem's 1949 NACA report" — misspelled author.

None of these is a hallucinated *number*, and the earlier finding that these models do not
fabricate numeric values still holds. But `BASELINE` is the field that becomes the
pre-registered target, so it is the one field that cannot be prose. **Fix: `BASELINE` must be a
structured pointer (table/figure id + page) that a code pass verifies exists in the OCR before
the seed is written.** A seed whose baseline cannot be located should be accepted with
`baseline_status: missing` and routed to table recovery — not rejected, and not passed on as
though the baseline were in hand.

That third fix also closes the loop with §11.1: the seeder is where the missing-table problem
should be *detected and recorded*, even though the seeder itself will not notice it.

## Revised routing conclusion

| Task | Verdict |
|---|---|
| Seeder triage: accept/reject, kind, ranking | **Yes** — demonstrated, discriminating, cheap |
| Naming the era limitation (`WHY_NOW`) | **Yes** — 4/4 correct and specific |
| Cost estimation | **No** — infer from problem class in code |
| Solver selection | **Constrained only** — allowlist, or they propose commercial tools |
| Baseline identification | **Pointer + code verification**, never prose |
| Defect finding / OCR integrity (Part 1) | **No** — 0/4 |
