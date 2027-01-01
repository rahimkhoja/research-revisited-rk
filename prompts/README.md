# prompts/

Versioned prompt files, one per stage-and-role. A prompt is an input to a measurable result, so
it is version-pinned like code: `<nn>-<role>.v<N>.md`. `record.json` stores the filename and its
sha256, so any score always ties back to the exact wording that produced it. **Never edit a
prompt in place** — add `.v2` and leave `.v1` for reproducibility.

```
prompts/
  loop1/
    01-compute-signals.v1.md    what the era prevented — the value signals
    02-artifact-audit.v1.md     what the text names but does not contain
```

## Why two prompts and not one panel

Measured on 2027-01-01 (`research/evals/2027-01-01-lessen-model-eval.md`): models that quoted the
author's own compute-limit sentence **missed** the absent data tables, and models that found the
absent tables **missed** that sentence — almost perfectly anticorrelated across six models. It
reads as a limited attention budget: lock onto the author's stated limitation and you stop
auditing the artifact.

So Loop 1 runs **two prompts, not N reviewers on one prompt.** Five models on one prompt gave
correlated coverage; two models on two prompts would have scored 6/6 on both axes with two calls
instead of six.

Production pairing:

| Prompt | Model | Why |
|---|---|---|
| `01-compute-signals` | `qwen38-27b` | Best accuracy-per-token measured (135 tokens, 5.5 s) |
| `02-artifact-audit` | `gemma-4-31b` | Produced the best baseline quote of six models |

Both always-on, both free on Aleph. ~16 s and ~330 output tokens per paper.

## Design rules, each earned from a measured failure

1. **Ask for signals and quotes, never for a score.** These models judge unreliably and quote
   reliably. Asked for a cost in cores × minutes, the median answer was 760× too high and one
   model that got it right was outvoted. Asked for a three-bucket class, 5 of 6 were correct.
   **Scoring happens in code, from the signals.**
2. **Every claim carries a verbatim quote.** With a quote demanded, fabrication went to zero —
   6 of 6 quotes verified as real sentences by substring match. Without it, models asserted
   baselines drawn from tables that are not in the artifact.
3. **Expect substitution, not admission.** No model will write `NONE IN TEXT`; it will quote a
   real-but-irrelevant sentence instead. That is acceptable — code verifies the quote exists and
   then tests whether it is the right *kind* of sentence. No model honesty is required.
4. **Never aggregate.** Union findings for recall; never vote, never average, never synthesize.
   Consensus across four models once confirmed a baseline that does not exist.
5. **Novelty is not a selection criterion** (decided Nov 2026). These prompts do not ask whether
   work is novel. They ask what is computable and what completing it would yield.
