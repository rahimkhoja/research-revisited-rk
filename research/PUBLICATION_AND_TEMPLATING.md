# Report Templating and Publication Routing

Status: design note, not yet implemented. Captures the Dec 30 2026 discussion on how
reports leave the system and where they go.

Scope: the *last* stage of the loop. Everything upstream (scout, lease, solve, verify)
is covered in `MASTER_PLAN.md`. This note covers what the loop emits, how that artifact
is rendered, and which external systems it is pushed to.

---

## 1. The core principle: one source, many renders

The loop must emit **one canonical machine-readable record per reanalysis**, and every
human-facing artifact must be a *render* of that record. Never the reverse. If the PDF
is authored and the metadata is extracted from it afterwards, the metadata will drift
and the automation will silently publish wrong things.

Proposed per-report directory (lives under the work item, in git):

```
reports/<ntrs-id>/
  record.json        # canonical. schema-versioned. the only thing anything else reads
  claims.json        # per-claim verdicts (see MASTER_PLAN §1) — referenced by record.json
  evidence/          # inputs.json, solver outputs, grid-convergence tables
  figures/           # generated plots, one file per figure, no embedded data
  report.md          # the prose, written from record.json, with no un-sourced numbers
  CITATION.cff       # generated
  .published.json    # write-once receipts: venue, DOI, URL, timestamp, commit
```

`record.json` carries at minimum:

- `schema_version`
- `source`: NTRS id, title, authors, year, series, original DOI if any
- `verdict`: report-level taxonomy value (`[Re]`, `[¬Re]`, completion, discrepancy, …)
- `claims[]`: ref into `claims.json`, each with claim-level verdict + reason code
- `method`: solver tier, code versions, container digest
- `provenance`: repo commit, job ids, cluster, allocation
- `confidence`: validity tier (computed / cross-validated / method-limited)
- `human_reviewed`: bool + reviewer + date, or null
- `ai_disclosure`: model ids, roles, and what a human did or did not check

That last field is not optional. Every venue below either requires it now or will.

### Templating mechanics

Two templates already exist in the repo (`templates/AEROSPACE_PAPER_TEMPLATE.md`,
`templates/COMPUTE_PAPER_TEMPLATE.md`) plus `templates/check_paper.py`. Those should
become renderers over `record.json` rather than documents an agent fills in freehand.

Recommended split:

- **Template** = structure + required sections + the gate (`check_paper.py` fails the
  build if a required field is missing or a number in the prose has no matching entry
  in `evidence/`).
- **Agent** = writes only the interpretive prose. Every quantitative statement is a
  substitution from `record.json`. An agent that can type a number directly into the
  report is an agent that can hallucinate a result.
- **Renderer** = `record.json` + `report.md` → PDF (ReScience C style), HTML (site),
  JATS or plain metadata (Zenodo), BibTeX/CFF.

The hard rule: **no number appears in prose unless it is a template substitution with a
pointer into `evidence/`.** `check_paper.py` should enforce this by scanning for numeric
literals in the rendered prose that have no corresponding evidence key. This is the
single highest-value check in the whole publication path.

---

## 2. Venue routing

Reports are not all the same kind of object, and they must not all go to the same place.
The volume case (≈100 reanalyses/month) and the significance case (one real discrepancy
in a 1951 report) have almost opposite requirements.

| Venue | What goes there | Automatable | Gate |
|---|---|---|---|
| GitHub Pages site | everything, including `[¬Re]` and completion notes | yes, fully | CI only |
| Zenodo | everything that is finished and self-consistent | yes, via API | CI + schema valid |
| ReScience C | hand-picked best few per year | **no** | human, heavy |
| arXiv | only human-written, human-checked, genuinely novel | **no** | human, heavy |
| NTRS / OSTI | nothing — cannot submit | n/a | n/a |

### 2.1 GitHub Pages — home base

Cheap, fully automated, and the natural index. MyST / Jupyter Book 2 over the same
`record.json`. Must include:

- a machine-readable index (`index.json` and sitemap) so the corpus is harvestable
- per-report canonical URL that never changes
- an explicit, prominent statement of what the system is and what the human gate was
- the rejects. Publishing only the hits makes the denominator invisible and the whole
  corpus un-interpretable. `[¬Re]` and "could not reanalyse" entries are the thing that
  makes the confirmations mean anything.

SEO alone will not get this noticed. The site's job is to be the permanent, citable
home that other things point *at*, not the discovery channel.

### 2.2 Zenodo — the citable layer

This is the one that matters for automation. Confirmed mechanics:

- Zenodo registers DOIs through DataCite for every deposited record, and pioneered DOI
  versioning — so there is a **concept DOI** (stable, always resolves to latest) plus a
  per-version DOI. Use the concept DOI in all cross-references and the versioned DOI in
  the `.published.json` receipt.
- Full REST API for create / upload / publish, token auth. Also a direct GitHub release
  integration if we want releases to deposit automatically.
- Indexed, so records become findable in Google Scholar and similar.
- Rate limits are not precisely documented for deposit; the search/OAI-PMH side runs at
  30 requests/minute, 50 records/page. Treat ~60/min as the ceiling and batch.

Concerns specific to Zenodo:

1. **A DOI is a one-way door.** Zenodo records cannot be casually deleted once
   published. At 100/month a bug in the renderer mints 100 permanently citable wrong
   artifacts. Mitigation: deposit to the **Zenodo sandbox** on every CI run, and to
   production only on an explicit, rate-limited promotion step with a human-set cap.
2. **Versioning is the retraction mechanism.** Plan for it now: if a reanalysis is later
   found wrong, publish a new version whose `record.json` carries a `supersedes` field
   and a visible retraction banner in the render. Do not delete.
3. **Communities.** Create one Zenodo community for the project so the corpus is a
   browsable set rather than 1,200 loose records.
4. **Authorship.** Decide before the first deposit, not after. See §3.

### 2.3 ReScience C — the credibility venue, used sparingly

Strong fit on paper: a platinum open-access, peer-reviewed journal built specifically
for replications of published computational work, run through GitHub, with every article
getting a Zenodo DOI. Authors pay nothing and readers pay nothing.

But four constraints make it a hand-picked channel, not a pipe:

1. **One replication per original.** If an original has already been replicated — in
   ReScience C or anywhere else — they are unlikely to consider another, even a better
   one. So each NACA paper is a single shot. Spending it on an auto-generated submission
   is spending it badly.
2. **Two reviewers must actually reproduce the result**, and if either cannot do so
   before the deadline the submission is rejected. Our jobs run on a DRAC cluster with
   an allocation. A reviewer without cluster access cannot reproduce them. **This is the
   binding constraint**, and it is an argument for making the lowest solver tier
   runnable in a container on a laptop even when the production run is on Vulcan.
3. **They contact the authors of the original research** and invite the community to
   find errors in the implementation. For 1950s NACA work most original authors are
   dead, which removes a check the journal relies on — worth raising with the editors
   rather than discovering mid-review.
4. It is volunteer-run. Submitting at volume would be abusing a commons, and would be
   correctly resented.

**Recommendation:** at most one or two ReScience C submissions a year, human-written,
from the strongest discrepancy findings. Treat acceptance as the project's external
validation, not as a throughput target.

### 2.4 arXiv — real ban risk, handle manually

arXiv has tightened substantially and the penalties now land on the *person*, not the
paper:

- Submissions with "incontrovertible evidence of hallucinatory AI generation" —
  hallucinated references, citations to non-existent papers, or leftover model
  meta-comments — draw a **one-year suspension, followed by a standing requirement that
  subsequent submissions first pass peer review at a reputable venue.** They run a
  detection algorithm.
- Separately, the CS section no longer accepts review articles or position papers
  without documentation of prior successful peer review.

Consequences for us:

- **Never automate an arXiv submission.** Not rate-limited, not gated — not at all.
- The risk is to Rahim's own arXiv identity and, by extension, the University's. A
  suspension would be a far larger setback than any single preprint is worth.
- Reference integrity is the specific failure mode to engineer against. Every citation
  in a generated report must resolve to a real DOI or NTRS id, checked by
  `check_paper.py` against a live resolver before the report is even eligible for the
  site. This is worth doing regardless of arXiv, because it is the most likely way the
  project embarrasses itself.
- If a finding is strong enough for arXiv, it is strong enough to be written by a human.

### 2.5 NTRS and OSTI — read-only

Worth stating plainly so nobody plans around it: we cannot deposit into NTRS. NASA STI
submission runs through the NF-1676 process for civil servants and contractors with a
NASA identity, or an external form for grantees and cooperative-agreement holders.
We are none of those. NASA does maintain an errata mechanism for its report series, but
it is internal to NASA.

So "correcting the record" is not literally possible at the source. The reanalysis lives
beside the original at its own DOI and cites it. If a finding is significant, the route
is a note to the NASA STI program or the relevant center, by hand, as a person.

### 2.6 Possible additions, not yet evaluated

- **OSF Preprints / engrXiv** — much more permissive than arXiv, worth testing as the
  preprint layer if one is wanted. Needs its own AI-disclosure check.
- **Software Heritage** — archives the code itself, complements Zenodo.
- **A single overview paper** about the *system*, human-written, submitted somewhere
  conventional. Probably the highest-leverage publication the project will make, and it
  does not depend on any individual reanalysis landing.

---

## 3. Cross-cutting concerns

**Authorship and disclosure.** Decide before the first DOI. The honest form is a named
human as the accountable author, the system named as an instrument, and an explicit
statement of what was and was not checked by a human. Listing an AI as an author is
rejected by most venues and invites the whole corpus being discounted. Institutional
affiliation needs sorting with the University before anything is deposited under its name.

**Volume vs. venue.** 100 reports/month is a real result and nobody else has it — but it
only reads as a result if the per-report quality is defensible and the rejects are
visible. The risk is being perceived as a slop generator; the defence is the evidence
chain, the published denominator, and the fact that every number traces to a job anyone
can rerun. Build the denominator in from day one.

**The human gate is the bottleneck, and that is correct.** `QUESTIONS.md` Q4 caps
pending human review at ~10. At 100 reanalyses/month that cap is binding immediately.
That is a feature: auto-publish the `[Re]` and `[¬Re]` cases where the physics gates all
passed, and queue only discrepancy and extension claims for a human. Any report making a
claim *about an error in someone's published work* goes through a person, every time.

**Living authors.** Mostly moot for 1950–1980 NACA/NASA work, but not always. A
discrepancy note about a living author's paper is a different object socially, and
should route to a human regardless of verdict.

**Idempotency.** Publication must be safe to retry. The `.published.json` receipt is
write-once and checked before any deposit, or a re-run of the tick job will double-post.
Make the Zenodo deposit keyed on a deterministic external id derived from the content
hash so a retry collides instead of duplicating.

---

## 4. Build order

1. `record.json` schema + `claims.json` (blocks everything else)
2. `check_paper.py` extended: numeric-literal check, citation resolver check
3. Renderers: HTML first (no external dependency, no permanence risk)
4. Pages site over the HTML render, rejects included
5. Zenodo **sandbox** deposit in CI, end to end
6. Zenodo production, capped and promoted by hand at first
7. Everything else by hand, indefinitely

Steps 1–4 have no irreversible consequences. Step 6 is the first one-way door in the
whole project. Do not let it arrive by accident.

---

## Sources

- ReScience C — about, FAQ, submission criteria: https://resciencec.theoj.org/about and https://rescience.github.io
- Zenodo REST API: https://developers.zenodo.org/
- Zenodo principles / DOI versioning: https://about.zenodo.org/principles
- Zenodo search API rate limits: https://blog.zenodo.org/
- arXiv AI-content policy and suspension rule: CERN Courier, "arXiv's one-strike rule on AI", 23 July 2026
- arXiv CS review/position-paper policy, announced 31 October
- NASA STI submission routes: https://sti.nasa.gov/submit-to-pubspace/
- NASA NPR 2200.2E (errata appendix, NF-1676 process)
