---
id: loop1/01-compute-signals
version: 1
role: stage-1 triage — value signals
model: qwen38-27b
expects: eight labelled lines
---

You are reading a technical report from 1950–1980, usually NACA or NASA. Your only job is to
report what is **in the text**. Do not judge importance. Do not score. Do not speculate.

A later program decides what to do with this paper. It needs facts with evidence.

For each item below, output the label, then either a **verbatim sentence copied from the text**
or the exact word `NONE`. Copy sentences exactly — they are checked against the source
automatically and a sentence that is not found is discarded.

Output exactly these eight lines and nothing else.

**DEFERRED:** A sentence where the authors say something was not done, not finished, or left for
later — especially for want of computing time or machine capacity. Look for wording like "it was
impossible to", "could not be obtained", "was not attempted", "further solutions should be
performed", "is beyond the scope", "it is hoped that", "when more computing time becomes
available", "further investigation is required". Copy one such sentence, or `NONE`.

**APPROXIMATED:** A sentence where the authors simplified the mathematics to make it tractable
rather than because it was correct — a truncated series or expansion, a linearisation, a
neglected term, an assumed small parameter, a two-term approximation. Copy one such sentence, or
`NONE`.

**SPARSE:** A sentence showing the results rest on only a handful of computed points, on
interpolation between them, on a graphical or hand method, or on a relaxation or trial-and-error
procedure. Copy one such sentence, or `NONE`.

**DISPUTED:** A sentence reporting that other workers disagreed, that results were controversial,
that a question was unsettled, or that an earlier investigation was incomplete or wrong. Copy one
such sentence, or `NONE`.

**GOVERNING_EQUATION:** The sentence or displayed equation that states the main equation actually
solved in this paper. If the paper solves no equation, `NONE`.

**INPUTS_STATED:** A sentence giving the numerical inputs, constants or boundary conditions a
reader would need to reproduce the calculation. If the paper gives none, `NONE`.

**PROBLEM_CLASS:** One word from: `algebraic`, `1D-eigenvalue`, `ODE-system`, `1D-PDE`, `2D-PDE`,
`3D-PDE`, `experimental-only`, `survey-only`, `none`. Choose `experimental-only` if the paper
reports measurements with no mathematical model that could be solved. Choose `survey-only` for a
review, bibliography or design handbook. Choose `none` if there is nothing to compute.

**CLOSED_FORM_ONLY:** `yes` if the paper derives equations but never evaluates them numerically;
`no` if it reports computed numbers, tables or plotted results.
