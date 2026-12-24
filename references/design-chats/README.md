# Design chats

The conversations in which this project's corpus, OCR pipeline and autonomous reanalysis process were designed, exported from claude.ai and kept here as a design record.

They are kept as message-by-message transcripts, in order, so the reasoning behind each decision, and the decisions that were later reversed, can be traced. Where a later chat overrode an earlier idea, an italic *(Later revised: …)* note marks the spot.

| # | Date | File | What it covers |
|---|------|------|----------------|
| 01 | 2026-07-28 | [01-2026-07-28-revisiting-classic-simulations.md](01-2026-07-28-revisiting-classic-simulations.md) | The original idea; prior art; grey-literature corpus; scaling-exponent and precision filters; fairshare vs agent loops; retrieval vs RAG; ledger schema; reproduce-the-original gate |
| 02 | 2026-08-01 | [02-2026-08-01-corpus-and-ocr-design.md](02-2026-08-01-corpus-and-ocr-design.md) | Corpus sizes (NTRS/OSTI/DTIC); funnel; OCR model choice (GLM-OCR primary, olmOCR-2 second opinion); `/v1/documents/parse` on Aleph; flat `.md` files + manifest; Hugging Face for publication; frozen targets; terminal states; source links |
| 03 | 2026-10-13 | [03-2026-10-13-ocr-closeout-and-loop-design.md](03-2026-10-13-ocr-closeout-and-loop-design.md) | NACA 1952–60 OCR close-out; heartbeat/brain/hands/memory mapping; frozen-spec pattern; document lifecycle; triage cost; git across two clusters; 21-step process |
| 04 | 2026-10-21 | [04-2026-10-21-workflow-pipeline.md](04-2026-10-21-workflow-pipeline.md) | Review of existing repos; project-atlantis code review; gated funnel; plain-language process; anti-drift loops; tools and services needed |
| 05 | 2026-11-15 | [05-2026-11-15-reanalyse-process-and-reviews.md](05-2026-11-15-reanalyse-process-and-reviews.md) | Prep vs loop status; scout + worker loops; model-per-stage; venues; project case; "simulate every good paper"; per-paper directory; related systems; staged process; review points R1–R7 |
| 06 | 2026-12-20 | [06-2026-12-20-catchup-naming-multicluster.md](06-2026-12-20-catchup-naming-multicluster.md) | Consolidated status; naming; input report series vs output report types; multi-cluster process without cron (self-chaining ticks, one-writer rule, leases); reanalysis vs peer review; project name |

## Where things stand (end of chat 06)

- **Corpus and OCR:** NTRS harvest (~96k docs, 1950–1980); NACA 1952–1960 OCR'd with GLM-OCR to flat markdown plus manifest; the 1960s were in progress.
- **Proven by hand:** two papers (Lessen 1950, Pekeris 1951) in [`../example-using-agenticai/naca-papers/`](../example-using-agenticai/naca-papers/); a queue of 13 staged papers.
- **Not yet built:** the ledger repo and `state.json` schema, scout, worker, verifier, review loops, gate, templates, and the tick job.
- **Key decisions:** novelty is not the selection criterion; one ledger repo, one directory per paper; hard-coded shell around agentic stages; review at every stage by a different model family; human gate on anything claiming an error or a new result; self-chaining `sbatch --begin` ticks instead of cron; one-writer-per-file git coordination with leases.

## Editing notes

- **Removed:** personal and employment details, named individuals other than authors of published work, internal account names, and conversations about publicity posts.
- **Summarized:** tool calls (web searches, page fetches) appear as one-line notes; inline diagrams are replaced by short text descriptions.
- **Not included:** files attached to the original chats.
- **User messages** are kept as typed, typos included.
- Figures and claims about third-party systems, benchmarks and policies are as stated in the chats on those dates and have not been re-checked since.
