# Loop 1 as a structured question engine

Status: design, 2027-01-01. Supersedes the fixed two-prompt approach in
`prompts/README.md` as the *target* design; the two-prompt version stays as the working
implementation until this is built.

The problem with the current triage: it asks two good questions. There is no way to know whether
they are the *right* two, or whether a third would find more. This note describes a first pass
that can tell us which questions work, and improve its own list — while staying code-driven and
cheap enough for 96,321 papers.

---

## 1. Shape: an application, not an agent

For the full-corpus pass the control flow is **code**, not a model deciding what to call next. An
agent choosing its own tool sequence across 96,321 papers is slow, variable, and produces records
that cannot be compared with each other. Agentic tool use belongs on the **shortlist** (a few
hundred papers), where the extra calls are worth it and where an MCP fits — see §6.

But within the code-driven loop, the *question set* is not fixed. That is the part worth making
adaptive.

## 2. The record: every answer is a Q&A row with provenance

One JSONL record per paper, containing a list of question-answer rows. Every row, core or
generated, carries the same structure:

```json
{
  "qid": "core.deferred",
  "origin": "core",
  "prompt_version": "loop1/01-compute-signals.v1",
  "prompt_sha": "a1b2c3d4e5f6",
  "model": "qwen38-27b",
  "question": "Does the paper state something was not done for want of computing capacity?",
  "answer": "yes",
  "quote": "These further solutions should be performed as soon as more high-speed…",
  "quote_verified": true,
  "classification": "compute_limited",
  "latency_s": 5.5
}
```

For a model-generated question, two extra fields:

```json
{
  "qid": "gen.7f3a",
  "origin": "generated",
  "reason": "The paper repeatedly cites disagreement between Heisenberg, Pekeris and Lin on
             plane Poiseuille flow, which suggests an unsettled question a computation could
             decide.",
  "generated_by": "qwen38-27b",
  "...": "same fields as above"
}
```

**The `reason` field is mandatory for generated questions.** A question without a stated reason
cannot be evaluated later, and evaluating them is the whole point.

## 3. Core set: fixed, versioned, asked of every paper

Comparability across the corpus requires that some questions are asked identically of everything.
The current core, each demanding a verbatim quote or `NONE`:

| qid | Asks |
|---|---|
| `core.deferred` | Something not done for want of computing capacity |
| `core.approximated` | A simplification made for tractability, not correctness |
| `core.sparse` | Results resting on few points, interpolation, or a graphical/hand method |
| `core.disputed` | Disagreement, controversy, or an earlier incomplete investigation |
| `core.governing_equation` | The main equation actually solved |
| `core.inputs_stated` | The numerical inputs needed to reproduce it |
| `core.named_not_present` | Tables/figures referenced but absent from the text |
| `core.result_sentence` | The headline numerical result, if stated |

Candidates for the core set, not yet added, from the kinds of work worth revisiting:

- `core.measured_data` — tabulated measurements that could serve as a **benchmark** for a modern
  solver (wind-tunnel reports are the large class here; the paper need not compute anything
  itself to be valuable as validation data)
- `core.shelved_design` — a configuration described and then set aside, especially where the
  reason given is that it could not be analysed
- `core.hand_integrated` — trajectories or orbits integrated by hand, cheap to check and a
  plausible place to find arithmetic error
- `core.cross_reference` — a specific quantity attributed to another report, which makes
  paper-to-paper comparison possible at corpus scale

## 4. Generated questions, and how they get promoted

After the core set, one call asks the model: *given this paper, what else should be asked that the
core set does not cover? State each question and why it matters here.* Those answers are then
asked and recorded like any other row.

This is where self-improvement comes from, and it is **outcome-driven, not opinion-driven**:

1. Log every generated question with its reason.
2. Periodically cluster them — recurring questions will be near-duplicates across papers.
3. For each recurring cluster, check correlation with downstream outcome: did papers where this
   question got a substantive answer more often reach a completed reanalysis, or a discrepancy?
4. A cluster that recurs **and** correlates with good outcomes is promoted into the core set as a
   **new prompt version** (`…v2`), never an edit in place. The old version stays, so earlier
   scores remain interpretable.

That loop answers the question "are we asking the right things?" empirically. Nothing else does —
a reviewer's opinion about a question is worth much less than its track record.

**Guard:** generated questions must not be allowed to drift the verdict on their own. Until a
question is promoted, its answer is recorded but carries **zero weight** in tiering. Otherwise a
model invents a question, answers it favourably, and promotes its own paper.

## 5. The decision: Kev reads the record

Tiering today is a hand-written rule over verified signals. The intended replacement is to hand
the whole Q&A record to a decision model — `kev-9b` is on Aleph — and have it return
keep / skip / shortlist.

**Calibrate before trusting it.** Build a hand-labelled set of 50–100 papers with known verdicts,
and require Kev to match on that set before it replaces the rule. Until then run both and record
the disagreement; the disagreements are the most informative papers in the corpus. Keep the
rule-based tier in the record permanently, even after Kev takes over, so any later drift is
visible.

## 6. Where the agentic version belongs

Two stages, not one:

| | Full corpus (96,321) | Shortlist (hundreds) |
|---|---|---|
| Control flow | code | agentic, MCP |
| Questions | core set + generated | free-form follow-up |
| Cost | ~20 s/paper, free models | minutes/paper, acceptable |
| Purpose | is there anything here | is it *actually* runnable |

The shortlist stage is where `module spider` belongs — check that the solver the paper needs is
genuinely on CVMFS, try a small smoke run, and record what worked. That converts "this looks
computable" into "we checked, the tools exist", and kills false positives before real compute is
spent. It is also where a tiny trial run can replace a guessed cost class with a measured one.

## 7. Models

Measured 2027-01-01 (`research/evals/2027-01-01-lessen-model-eval.md`): **different questions beat
different models.** Six models on one prompt gave correlated coverage; two models on two prompts
covered both axes. Voting made results worse — one model had the cost exactly right and was
outvoted three to one.

So: one model per question-group, chosen for that group, never a panel on one question, and never
a vote.

- `qwen38-27b` — compute-signals group. Best accuracy-per-token measured.
- `gemma-4-31b` — artifact-audit group. Best at spotting what the text names but does not contain.
- `kev-9b` — the decision, once calibrated.

## 8. Build order

1. Restructure `tools/triage.py` output into the Q&A row format above (no behaviour change).
2. Add the generated-question call, recorded with zero weight.
3. Add the candidate core questions from §3 as `v2` prompts and measure the change on a
   1,000-paper slice.
4. Hand-label 50–100 papers. This is the gating artifact for everything else and there is no way
   around doing it by hand.
5. Run Kev against the labelled set; adopt only if it matches.
6. Build the shortlist MCP with `module spider` and smoke runs.
