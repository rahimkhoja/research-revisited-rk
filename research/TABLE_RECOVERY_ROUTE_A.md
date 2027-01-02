# Table & formula recovery — Route A evidence (RAGFlow + DeepDOC + VLM re-read)

**Status: EVIDENCE, NOT A DECISION.** This records one route we measured end to end on
2027-01-01. It is not the chosen architecture. Other routes (MinerU, Docling,
OpenDataLoader, MonkeyOCRv2, TCADP, VLM-as-parser, PP-StructureV3 outside RAGFlow)
are untested here and must be measured the same way before anything is chosen.
See "Routes still to test" at the bottom.

All numbers below are measured on this instance, not quoted from docs.

---

## 1. The problem this route addresses

GLM-OCR produced the corpus markdown. On the 13-paper pilot, 6 papers have numbered
tables; **3 of those 6 lost the table entirely** (zero markdown table rows). Position on
the page does not predict the loss — it is per-table extraction failure, not truncation.

A dropped table matters because tables are the **answer key**: the numbers a
re-implementation is checked against. Missing is bad; silently *wrong* is worse.

## 2. What was measured

Dataset `naca-table-test-2` on `ragflow.vulcan.alliancecan.ca` (RAGFlow v0.24.0),
chunk method General, `layout_recognize: DeepDOC`, embedding `bge-m3@OpenAI-API-Compatible`,
chunk_token_num 1024, table/image context 256, toc_extraction on.

### 2.1 DeepDOC detects tables GLM-OCR dropped

| paper | GLM-OCR md table rows | RAGFlow table chunks | RAGFlow table rows |
|---|---|---|---|
| NTRS-19930092017 | 45 | 8 | 108 |
| NTRS-19930092032 | 11 | 4 | 47 |
| NTRS-19930092073 | **0** | 5 | 29 |
| NTRS-19930092114 | **0** | 1 | 26 |

Detection is strictly better than GLM-OCR on all four. **Detection only — see 2.2.**

### 2.2 DeepDOC's *values* are not usable as an answer key

`NTRS-19930092114` Table I (p.10), DeepDOC output vs the printed page:

| printed | DeepDOC read | failure |
|---|---|---|
| `-180 │ 1.996929 │ 1.743190` | `二28 │ (empty) │ 1.743190` | column lost, label garbled |
| `-170 │ 1.987188 │ 1.723708` | `-170 │ (empty) │ .723` | truncated |
| `-140 │ … │ 1.419111` | `419111` | leading `1.` dropped |
| `-130 │ … │ 1.236197` | `1.236167` | **digit error** |
| `-120 │ … │ 1.018664` | `1.018064` | **digit error** (human-confirmed) |
| `-90 │ … │ .199018` | `190078` | scrambled |
| `-70/-50` rows | merged into one row | rows merged, signs dropped |

It also captioned the table `GENERAL ANALYSIS` — the adjacent section heading, not the
caption.

### 2.3 The crop is good; only the reading is bad

RAGFlow stores a cropped image per chunk, retrievable at
`GET /v1/document/image/{image_id}`. That crop for Table I is **clean, tightly bounded and
fully legible**. The detection and cropping are the valuable part of DeepDOC here.

### 2.4 Re-reading the crop with a VLM

Same table, transcribed by a vision model, scored cell-by-cell against the printed page:

| reader | input | exact cells | wrong | missing rows | time |
|---|---|---|---|---|---|
| `qwen38-27b` | PDF re-render @400 DPI | **46/46 (100%)** | 0 | 0 | 23 s |
| `qwen38-27b` | RAGFlow's own stored crop | **46/46 (100%)** | 0 | 0 | 237 s |
| `gemma-4-31b` | PDF re-render @400 DPI | 12/46 (26%) | 30 | 2 | 38 s |

`gemma-4-31b` failures are the dangerous kind — plausible wrong digits (`1.957430` →
`1.965749`), two dropped rows that shift later values onto the wrong angles, and three
invented rows. Nothing about its output looks broken on inspection.

**Ground-truth caveat:** the reference column was itself a careful machine reading of a
300 DPI render. Two rows (`-120`, `-130`) were confirmed against the printed page by a
human. The other 21 rows rest on two independent machine readings agreeing. This is
exactly the limitation the agreement check exists for, and it applies to our own
"truth" too.

### 2.5 Corrections can be written back

`PUT /api/v1/datasets/{ds}/documents/{doc}/chunks/{chunk}` accepts a new `content`.
Demonstrated on the Table I chunk: corrected table written in, provenance header added,
DeepDOC original retained in an HTML comment, `image_id` preserved, keywords set to
`TABLE I / revalidated / qwen38-27b`.

**Caveat: a re-parse destroys the correction.** Chunk edits do not survive re-parsing. If
this route is taken, corrected values must live in the repo / `record.json`, with the
chunk update as a convenience copy — not the other way round.

## 3. Route A as it would work

1. Parse with DeepDOC (detection + cropping only)
2. Pull chunks containing `<table`; fetch each `image_id`
3. Re-read each crop with a VLM; second model as agreement check
4. Cells where readers agree → `verified_2model`; disagree → `uncertain`, flagged, never
   used as a comparison target
5. Write verified tables to the paper's folder in the repo as markdown + provenance
6. Optionally mirror back into the RAGFlow chunk for search

Equations are untested but the same shape applies: crop, re-read, diff against GLM-OCR,
flag disagreement. Note GLM-OCR has at least one known formula error in the pilot
(an error function printed with the wrong lower integration limit), so its equation
fidelity is **unmeasured**, not good.

## 4. Operational numbers measured on this instance

- Queue concurrency: 2 picked up, ~1 genuinely parsing at a time. Not FIFO.
- `NTRS-19930092114` end to end: 33 min. Real extraction ≈ 2.5 min (OCR 91 s, layout 17 s,
  table analysis 30 s, merge 2 s). **Figure captioning by the vision model: 13.5 min.**
  Queue wait 10 min. Unexplained trailing gap 7.5 min.
- Table analysis completes *before* the visual model is invoked, every time. Confirmed
  twice: by log ordering on all four documents, and by an earlier run where the vision
  model returned 503 on every call and **87 table rows were still produced**.
  → **The vision/img2txt slot does not read table cells.** It only captions figures.
- Documents can wedge indefinitely in "Task has been received" (7 h observed). Recovered
  by `DELETE .../chunks` then `POST .../chunks` — OCR started within seconds after.
- `run=FAIL` is not a reliable failure signal: a document flagged FAIL had 121 chunks and
  a correctly extracted table.

## 5. API findings (RAGFlow v0.24.0)

| field | readable | writable via API |
|---|---|---|
| `parser_config.layout_recognize` | yes | **yes** — accepts `DeepDOC`, `Naive`, or a configured model name, e.g. `qwen38-27b@OpenAI-API-Compatible` |
| `parser_config.llm_id` | yes | no — `Extra inputs are not permitted` |
| `table_context_size`, `image_context_size` | yes | no (UI only) |
| img2txt / vision model | **no** — not exposed anywhere | no |
| `pipeline_id` + `parse_type` | yes | yes — accepted and persisted; pipelines are built in the UI |
| chunk `content` | yes | yes |
| chunk image | `GET /v1/document/image/{image_id}` | n/a |

No model-provider endpoint exists; models are registered in the UI only. Docs confirm the
PDF parser dropdown offers DeepDoc, Naive, MinerU, Docling and any configured third-party
VLM, and that third-party VLMs are marked Experimental.

`glm-ocr` on Aleph **cannot** be registered in RAGFlow: it is task-only
(`POST /v1/tasks`), and the gateway rejects `/v1/chat/completions` with
`code: task_only_model`. It remains the best OCR engine available (0.9B, 94.62 on
OmniDocBench V1.5) but must be called directly from our own pipeline.

## 6. Routes still to test

None of these have been measured. Each needs the same cell-by-cell scoring against the
same papers before any comparison is meaningful.

- **MinerU** as PDF parser. `mineru_*` keys already present in config
  (`mineru_formula_enable`, `mineru_table_enable`, `mineru_parse_method: auto`). Built for
  formulas and tables; scored best in our earlier parser review. Needs a MinerU server;
  `http-client` backend talks to an OpenAI-compatible endpoint but expects MinerU's own
  vision model behind it, so a general model will not substitute. Small model — would fit
  on Aleph cheaply.
- **VLM as the PDF parser** (`layout_recognize` = model name). Started on `NTRS-19930092114`;
  early timing ≈ 2.5 min/page, so ~35 min for a 14-page paper. Result pending.
- **Docling, OpenDataLoader, MonkeyOCRv2, TCADP** — in the parser dropdown, untested.
- **PP-StructureV3 outside RAGFlow** — benchmarked best on tables in the earlier review.
- **GLM-OCR direct via `/v1/tasks`** with page-range control, compared against its
  existing corpus output.
- **No vision model at all** — would remove 13.5 of 33 minutes per paper with no effect on
  tables, on the evidence in §4.

Scripts to run these comparisons do not exist yet and should be written so each route
produces the same scoring artifact.

## 7. Corpus gaps blocking better measurement

- All 13 pilot PDFs are 9–18 pages. **No large documents available locally.** Corpus p99 is
  534 pages, max 3,580. Need a few large reports to measure page-count scaling.
- All pilot papers are early-1950s scans — typewriter text, hand-drawn tables, the hardest
  case. **Need papers from later years** (1970s–80s) to see whether cleaner typesetting
  materially improves extraction. If it does, the recovery queue may be much smaller than
  the pilot implies.
- `ntrs.nasa.gov` is not reachable from this session, so these must be supplied.

## 8. Outstanding

- **Nothing in this fork has been PR'd to `ualberta-rcg/research-revisited`.** Upstream has
  none of this work. Still to do.
- `NTRS-19930092040` (Lessen) and `NTRS-19930092119` had not completed at time of writing.
- Bulk re-read of all 22 table chunks in `naca-table-test-2` was running at time of writing.

## 9. Scratch state on the RAGFlow instance

Created during this work, safe to delete: `naca-table-test`, `naca-table-test-2`,
`zz-vlm-parser-probe`. `Test Rag` and `alliance-docs` were not modified.
