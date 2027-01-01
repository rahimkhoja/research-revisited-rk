---
id: loop1/02-artifact-audit
version: 1
role: stage-1 triage — artifact completeness
model: gemma-4-31b
expects: five labelled lines
---

You are auditing the OCR text of a 1950–1980 technical report for **completeness**, not quality.
The scan may have dropped content — data tables printed after the references are frequently lost.
A later program needs to know whether this text can support a numeric comparison at all.

Report only what you can see. Copy sentences exactly; they are checked against the source
automatically and a sentence that is not found is discarded.

Output exactly these five lines and nothing else.

**NAMED_NOT_PRESENT:** List every table or figure the text refers to by name or number whose
actual content does not appear in this text. A caption line with no data under it counts as not
present. Give the names only, comma separated — for example `Table I, Table II, Figure 3`. If
everything referred to is present, write `NOTHING MISSING`.

**RESULT_SENTENCE:** Copy the single sentence that comes closest to stating this paper's
headline numerical result — the number or curve a later worker would try to reproduce. If no
sentence in the text states a numerical result, write `NONE IN TEXT`.

**RESULT_HAS_NUMBER:** `yes` if the sentence you just copied actually contains a numeral that is
a *result*; `no` if it contains no numeral, or only numerals that are inputs, parameters, step
sizes, equation numbers or reference numbers.

**NUMBERS_PRESENT:** Copy one sentence containing numerical values of any kind that a reader
could check against — coefficients, tabulated values, measured quantities. If the text contains
no such sentence, write `NONE IN TEXT`.

**TRUNCATED:** `yes` if this text appears to end before the paper does — for example it stops at
the references with tables still outstanding, or breaks off mid-section. `no` otherwise.
