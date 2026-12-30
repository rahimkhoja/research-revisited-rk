# Design chats

The conversations in which this project's corpus, OCR pipeline and autonomous reanalysis process were designed, exported from claude.ai and kept here as a design record.

They are kept as message-by-message transcripts, in order, so the reasoning behind each decision — and the decisions that were later reversed — can be traced. Where a later chat overrode an earlier idea, an italic *(Later revised: …)* note marks the spot.

## Background — the system this runs on

| # | Date | File | What it covers |
|---|------|------|----------------|
| 00 | 2026-06-15 | [00-2026-06-15-autonomous-researcher-brief.md](00-2026-06-15-autonomous-researcher-brief.md) | Where it began: the Aleph model catalog as the action space; the generator/verifier split; "persist research state, not context"; in-silico verifiers and validity tiers; five example loops; writing the concept brief |
| 00b | 2026-07-29 | [00b-2026-07-29-system-architecture-brief.md](00b-2026-07-29-system-architecture-brief.md) | The system brief: Vulcan, Aleph, the composed stack, federation as the strategic direction, and an honest running/designed/aspirational status table |
| 00c | 2026-08-27 | [00c-2026-08-27-landscape-and-gap-review.md](00c-2026-08-27-landscape-and-gap-review.md) | Who else does this (AlphaEvolve, FunSearch, A-Lab, Sakana, Genesis), the shared architecture pattern, the reproducibility critiques — and the specific gaps in this design |
| 00d | 2026-08-31 | [00d-2026-08-31-storage-provenance-and-data-labels.md](00d-2026-08-31-storage-provenance-and-data-labels.md) | Git for what changes, iRODS for what's produced; the verdict as promotion gate; durable result bundles; scratch as a labelled cache; model routing by data label |

## The corpus, the pipeline, and the process

| # | Date | File | What it covers |
|---|------|------|----------------|
| 01 | 2026-07-28 | [01-2026-07-28-revisiting-classic-simulations.md](01-2026-07-28-revisiting-classic-simulations.md) | The original idea; prior art; grey-literature corpus; scaling-exponent and precision filters; fairshare vs agent loops; retrieval vs RAG; ledger schema; the reproduce-the-original gate |
| 02 | 2026-08-01 | [02-2026-08-01-corpus-and-ocr-design.md](02-2026-08-01-corpus-and-ocr-design.md) | Corpus sizes (NTRS/OSTI/DTIC); the funnel; OCR model choice (GLM-OCR primary, olmOCR-2 second opinion); `/v1/documents/parse` on Aleph; flat `.md` files + manifest; Hugging Face for publication; frozen targets; terminal states; source links |
| 03 | 2026-10-13 | [03-2026-10-13-ocr-closeout-and-loop-design.md](03-2026-10-13-ocr-closeout-and-loop-design.md) | NACA 1952–60 OCR close-out; heartbeat/brain/hands/memory mapping; the frozen-spec pattern; document lifecycle; triage cost; git across two clusters; the 21-step process |
| 04 | 2026-10-21 | [04-2026-10-21-workflow-pipeline.md](04-2026-10-21-workflow-pipeline.md) | Review of the existing repos; project-atlantis code review; the gated funnel; the plain-language process; anti-drift loops; tools and services needed |
| 05 | 2026-11-15 | [05-2026-11-15-reanalyse-process-and-reviews.md](05-2026-11-15-reanalyse-process-and-reviews.md) | Prep vs loop status; scout + worker loops; model-per-stage routing; publication venues; the project case; "simulate every good paper"; the per-paper directory; related systems; the staged process; review points R1–R7 |
| 06 | 2026-12-20 | [06-2026-12-20-catchup-naming-multicluster.md](06-2026-12-20-catchup-naming-multicluster.md) | Consolidated status; naming; input report series vs output report types; the multi-cluster process without cron (self-chaining ticks, one-writer rule, leases); reanalysis vs peer review; the project name |
| 07 | 2026-12-24 | [07-2026-12-24-github-coordination-and-prior-art.md](07-2026-12-24-github-coordination-and-prior-art.md) | GitHub as the coordinator: the Concourse pool resource, git-push mutexes, DataLad FAIRly big, signac/row; GitHub's limits; the seeder/worker state model; the Pages site; and similar systems — gh-aw WorkQueueOps, Autoloop, FireWorks, Balsam, Globus Compute, runners on Slurm, Jacamar CI |

## Where things stand (end of chat 07)

- **Corpus and OCR:** NTRS harvest (~96k docs, 1950–1980); NACA 1952–1960 OCR'd with GLM-OCR to flat markdown plus manifest; the 1960s were in progress.
- **Proven by hand:** two papers (Lessen 1950, Pekeris 1951) in [`../example-using-agenticai/naca-papers/`](../example-using-agenticai/naca-papers/); a queue of 13 staged papers.
- **Not yet built:** the ledger repo and `state.json` schema, the seeder/scout, the worker, the verifier, the review loops, the gate, the templates, the tick job, and the Pages site.
- **Key decisions:** novelty is not the selection criterion; one ledger repo, one directory per paper, sharded by year; a hard-coded shell around agentic stages; review at every stage by a different model family; a human gate on anything claiming an error or a new result; self-chaining `sbatch --begin` ticks instead of cron; one-writer-per-file git coordination with leases and a read-only janitor.

## Editing notes

- **Removed:** personal and employment details, named individuals other than authors of published work, internal account names, IP addresses, and conversations about publicity posts.
- **Summarized:** tool calls (web searches, page fetches, repo reads) appear as one-line notes; inline diagrams are replaced by short text descriptions; long generated documents are excerpted rather than reproduced whole.
- **Not included:** files attached to the original chats, and the PDF/HTML artifacts generated in chat 00.
- **User messages** are kept as typed, typos included.
- Figures and claims about third-party systems, benchmarks, funding and policies are as stated in the chats on those dates and have not been re-checked since.
