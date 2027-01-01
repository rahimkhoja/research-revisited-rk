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

---

# Part 3 — does combining the four beat any one of them, or me?

Pre-registered: [`2027-01-01-lessen-claude-triage-prereg.md`](./2027-01-01-lessen-claude-triage-prereg.md)
(sha256 `80c59ec88d2c590c212f4910ddbdb019f0f981d7ef0167933893a18627ce7551`) — my own triage in the
same format **plus five explicit predictions about what aggregation would do**, written before
the four models were called. Raw verdicts:
[`2027-01-01-lessen-triage-four.json`](./2027-01-01-lessen-triage-four.json).

Two aggregation methods tested: mechanical (median/majority across fields) and an LLM
synthesizer (`qwen35-122b` given the four verdicts and asked to consolidate).

## Headline: aggregation destroyed the one correct answer

The cost field is quantitative, so it can be scored exactly. Truth for a 1-D Orr-Sommerfeld
eigenvalue sweep is about **1 core-minute**.

| Source | Estimate | Error |
|---|---:|---:|
| `qwen38-27b` | **1 core-min** | **correct** |
| `qwen35-122b` | 240 core-min | 240× |
| `gpt-oss-120b` | 1,280 core-min | 1,280× |
| `gemma-4-31b` | 128,000 core-min | 128,000× |
| **median (mechanical)** | 760 core-min | 760× |
| **mean (mechanical)** | 32,380 core-min | 32,380× |
| **LLM synthesizer** | 1,280 core-min | 1,280× |
| Claude (pre-registered) | ~1 core-min | correct |

One model got it exactly right and **every aggregation method outvoted it 3-to-1.** This is not
a subtle effect: majority aggregation on a quantitative field is *actively harmful* when the
error is directional, because the minority holding the correct value is by construction the
outlier. Prediction P1 confirmed and exceeded.

## Aggregation manufactured confidence in a baseline that does not exist

All four asserted a baseline drawn from Tables I/II — which are absent from the OCR (§11.1). The
synthesizer then produced *"Figures 3 and Tables I/II of the original 1949 NACA report"* with no
hedge, now carrying apparent 4-of-4 corroboration. Prediction P3 confirmed.

**This is the dangerous failure.** A lone model asserting a missing baseline is one opinion; four
agreeing looks like evidence. Consensus added no information and subtracted the caution a single
reviewer might have shown. Any gate that reads agreement as support would be strengthened here by
being more wrong.

## What aggregation did get right

- **Verdict**: accept, 4/4 and synthesizer. Matches mine. (P5)
- **Score**: 8, 6, 8, 7 → median 7.5; synthesizer 7; mine 9. Right neighbourhood, slightly
  conservative. (P5 confirmed)
- **Recall**: the union across four reviewers covered more ground than any single one — which is
  the one thing aggregation genuinely buys.

`KIND` came back unanimous `revisit` rather than split (P4 half-wrong on mechanism), but the
prediction's substance held: consensus settled on the conservative label and lost the `extend`
framing, which is where this paper's actual value sits.

## A correction in the models' favour — Part 1 was too harsh

In Part 1, **0 of 4** models found that Lessen declared the lower branch unobtainable. Under the
triage prompt, **2 of 4 did** (`qwen35-122b` and `gemma-4-31b`), and `qwen35-122b` also got the
two-term truncation.

The capability was there; the Part 1 prompt did not elicit it. Asking "how might a solver go
wrong" pointed attention at numerics, while "what could the authors not do in their era" pointed
it at the author's own stated limits. **Same models, same paper, opposite result — from prompt
framing alone.**

This is a direct, measured argument for the per-section prompts in §11.16 and the per-stage
prompt files in `STAGE_SPEC.md` §3: what these models find is governed less by capability than by
what the prompt points at. It also means any negative eval result should be retested under a
second framing before it is believed.

One caveat on the synthesizer: it propagated the lower-branch point correctly (2 of its 4 inputs
contained it) but attributed it to the **wrong cause** — "arbitrary-precision arithmetic…resolve
the critical layer singularity". The lower branch is recoverable because the two-term `(-i/αR)`
truncation is gone, not because of precision or contour handling. Synthesis preserved the fact and
corrupted the mechanism, which is the harder error to catch downstream.

## Conclusion for the pipeline

> **Aggregate for recall. Never aggregate for confidence. Never aggregate a number.**

Concretely, amending §11.16 and §4.3:

1. **Union, not vote, for findings.** Any reviewer raising a specific, checkable item promotes it
   for verification. One reviewer is enough.
2. **Never median a quantity.** Numeric fields (cost, tolerance, counts) come from code, or from
   the single best-justified source — never from an average across models.
3. **Agreement is not evidence and must not clear a gate.** Record how many reviewers agreed as
   metadata; do not let it raise confidence. Where four agree on something no code has verified,
   that is exactly the case to escalate, not to approve.
4. **Run negative results twice under different framings** before concluding a model cannot do
   something.

---

# Part 4 — prompt v2, scored individually

Two changes, both from the operator's own correction: **the first pass does not need a cost
number**, and the baseline field should demand a verbatim quote. Six models, each judged alone —
no aggregation. Raw: [`…-triage-v2.json`](./2027-01-01-lessen-triage-v2.json),
[`…-triage-abliterated.json`](./2027-01-01-lessen-triage-abliterated.json).

Prompt v2 replaces `SOLVER`/cost-in-cores with `PROBLEM_CLASS` + a three-bucket `COST_CLASS`, and
replaces prose `BASELINE` with:

> `BASELINE_QUOTE:` copy the exact sentence from the text that contains the numbers you would
> check your answer against. If no sentence contains such numbers, write `NONE IN TEXT`.

## v1 → v2

| | v1 | v2 |
|---|---|---|
| Found the era limitation | 0/4 (Part 1) → 2/4 (Part 3) | **6/6** |
| Cost judgement | median 760× too high | **5/6 correct (`cheap`)** |
| Problem class | not asked | **6/6 correct (`1D-eigenvalue`)** |
| Verdict | 4/4 accept | **6/6 `worth_reviewing`, all `high` confidence** |
| Baseline fabrication | prose asserting absent tables | **0/6 — every quote verbatim-real** |

## The verbatim constraint worked, and the residual error is mechanically detectable

Every quote was checked by normalised substring match against the source. **All six are real
sentences from the paper. Zero fabrication.** That is the single most important safety property
and prompt design alone delivered it.

But **none wrote `NONE IN TEXT`.** Faced with a baseline that does not exist, each substituted a
real-but-wrong sentence:

| Model | Quoted | Is it a baseline? |
|---|---|---|
| `qwen38-27b`, `qwen4-35b-a3b`, `…-abliterated` | "the same to the fifth significant figure" | No — a convergence statement |
| `gpt-oss-120b` | "the interval of integration w was taken as 0.2 + 0.05i" | No — a method parameter |
| `qwen35-122b` | "the determination of the eigenvalues…was inaccurate at low αR" | No — an accuracy caveat |
| `gemma-4-31b` | "solved for values of Im c = 0, 0.05, 0.10, −0.05 (table I)" | **Closest** — points straight at Table I |

**Conclusion: these models will not admit absence, but they will quote verifiably.** That is
enough, because code closes the gap — verify the quote exists (6/6 pass), then test whether it
contains a *result-type* number. None of these do. `baseline_status: unverified` is therefore set
automatically and the seed routes to table recovery (§11.1) **with no model honesty required.**
This replaces the "BASELINE must be a structured pointer" recommendation in Part 2 with a
demonstrated mechanism.

## Individual results

| Model | s | tokens | Era limit | Missing tables | Cost | Assessment |
|---|--:|--:|---|---|---|---|
| **`qwen38-27b`** | 5.5 | **135** | lower branch ✓ | ✓ | cheap ✓ | **Best. Most accurate, most concise.** |
| **`gemma-4-31b`** | 10.8 | 192 | compute-line quote ✓ | ✓ | cheap ✓ | **Best baseline quote of the six** |
| `gpt-oss-120b` | 8.0 | 436 | lower branch ✓ | ✓ | *moderate* ✗ | Only cost miss; 3× the tokens of the best |
| `qwen4-35b-a3b` | 6.4 | 189 | lower branch ✓ | ✗ said none | cheap ✓ | Solid, misses the gap |
| `Qwen4-35B-A3B-abliterated` | **4.1** | 179 | lower branch ✓ | ✗ said none | cheap ✓ | Same as above, faster |
| `qwen35-122b` | **3.4** | 176 | compute-line quote ✓ | ✗ said none | cheap ✓ | Fastest; misses the gap |

**On the abliterated variant** (asked directly): it is functionally identical to stock
`qwen4-35b-a3b` — same verdict, same class, same cost, same baseline quote, the same miss on the
tables — at 4.1 s against 6.4 s. On neutral technical content the reduced-refusal tuning neither
helps nor hurts. Use either; there is no reason to prefer it here, and no reason to avoid it.

**`gemma-4-31b` is rehabilitated.** Part 1 scored it 3/10 and concluded it "should not be in a
review panel". Under v2 it found the missing tables, quoted the author's own compute-limit
sentence, and produced the best baseline quote of any model. That earlier verdict was a prompt
artifact, not a model property — and it is a second instance of the Part 3 lesson.

## The finding that should change the panel design

Look at the two middle columns. The two models that quoted the "high-speed computing-machine
service" sentence (`qwen35-122b`, `gemma-4-31b`) both **missed** the missing tables; three of the
four that found the missing tables **missed** that sentence. The split is almost perfectly
anticorrelated.

That is not random. It reads as a limited attention budget: a model that locks onto the author's
stated limitation stops auditing the artifact, and vice versa. The implication contradicts the
current design:

> **A panel of N models on one prompt is worth less than 2 models on two different prompts.**

Running five reviewers with an identical prompt buys correlated coverage (Part 3). Running one
model asking *"what could they not do"* and another asking *"what does this text reference but
not contain"* would have scored 6/6 on both axes with two calls instead of six. Amend §11.16 and
`STAGE_SPEC.md` §4: **diversify prompts before diversifying models.**

## Production recommendation for Loop 1

Two calls per paper, different prompts, cheapest capable models:

1. `qwen38-27b` — "what could the authors not do that we can" → `WHAT_THEY_COULDNT_DO`,
   `PROBLEM_CLASS`, `COST_CLASS`, `VERDICT`
2. `gemma-4-31b` — "what does this text name but not contain, and quote the sentence holding the
   numbers you would check against" → `MISSING`, `BASELINE_QUOTE`

Roughly 16 s and ~330 output tokens per paper; ~96,000 papers is well inside Aleph's free
capacity at low priority. Then code verifies both quotes against the source and sets
`baseline_status`. No aggregation, no voting, no synthesizer.
