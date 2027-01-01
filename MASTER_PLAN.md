# Research Revisited — Unified Master Plan

*Status: Comprehensive architecture & execution plan (December 2026). Supersedes the earlier partial draft in [`research/MASTER_PLAN.md`](./research/MASTER_PLAN.md) by integrating the full design-chat archive ([`references/design-chats/`](./references/design-chats/README.md)), implementation review ([`research/REVIEW_FINDINGS.md`](./research/REVIEW_FINDINGS.md)), prior-art deep dives ([`research/RESEARCH.md`](./research/RESEARCH.md), [`research/SLURM_AGENTIC_PRIOR_ART.md`](./research/SLURM_AGENTIC_PRIOR_ART.md)), the proven per-paper prototype ([`references/example-using-agenticai/naca-papers/PROCESS.md`](./references/example-using-agenticai/naca-papers/PROCESS.md)), and a direct audit of the 96,321-document NTRS corpus. Companion open decisions & recommendations live in [`QUESTIONS.md`](./QUESTIONS.md). This document is intentionally structured into modular sections so it can later be split into focused sub-plans (see [Section 10](#10-planned-sub-plan-breakdown)).*

---

## 1. Mission, Philosophy & Output Taxonomy

### 1.1 Reanalysis First — Not Just "Discovery Hunting"

**Research Revisited** is an open, multi-site, agent-assisted pipeline for **systematic computational replication, reanalysis, and extension** of historical 1950–1980 US federal technical reports (starting with NASA NTRS/NACA).

A central lesson from earlier design discussions is that **retesting hypotheses and confirming "boring" valid work is first-class science**, not a consolation prize:

- **Computability, not novelty, is the selection criterion.** Asking an agent to "find missed discoveries" induces sycophancy, goalpost drift, and hallucinated breakthroughs. Asking *"can we cleanly re-run this paper's equations, hypotheses, or deferred calculations on modern solvers and verify every number against the scan?"* produces a defensible scientific artifact for every attempted paper.
- **Confirmed replications (`[Re]`) matter.** Re-running classic analytic or hand-integrated results with open, reproducible solvers validates historical baselines, builds a reusable solver-template library, and establishes honest error bars.
- **Discrepancies and extensions ("diamonds") emerge from verified baselines.** When a modern solver disagrees with a printed equation (as in the Pekeris 1951 pilot) or completes a calculation the original authors explicitly deferred (as in the Lessen 1950 pilot), the finding is credible *precisely because* the pipeline treats agreement, discrepancy, and inability to verify with equal rigor.
- **Framing:** Externally, the project produces **computational reanalyses and replications** — not "AI peer review of NASA." Internal multi-model review gates (`R1`–`R7`) review *our own* work before humans or external venues ever see it.

### 1.2 Four Non-Negotiable Engineering Invariants

1. **Physics before prose.** Deterministic programmatic checks on raw solver outputs (known-answer verification, baseline comparison within an uncertainty band, grid/step convergence, conservation/invariants, provenance completeness) are computed and **immutable** before any LLM reviewer sees a case. No LLM vote can override a failed quantitative gate.
2. **Source scan over OCR transcript.** GLM-OCR Markdown is the fast search transcript; **rendered PDF page crops** (with headers, units, signs, exponents, and captions) are the authority for load-bearing historical numbers.
3. **Hard-coded shell around agentic stages.** Fixed, deterministic code owns scheduling, leases, token/compute budgets, retry caps, schema validation, page rendering, Git state transitions, and gate enforcement. AI agents operate *inside* bounded stages (reading, formulating questions, writing solvers, debugging cluster runs, independent verification, and drafting reports).
4. **Human gate & institutional rigor.** Empirical replication experiments (including the PNAS 288-researcher RCT summarized in [`research/SLURM_AGENTIC_PRIOR_ART.md`](./research/SLURM_AGENTIC_PRIOR_ART.md)) show autonomous AI-led teams lag AI-assisted/human teams sharply (37% vs. 91–94%). All outputs during Pilot Phases 0–2 require human sign-off; post-pilot, human PR approval remains mandatory for every Discrepancy, Completion, or Exploration claim, and nothing is ever auto-submitted to arXiv.

### 1.3 Two-Level Verdict Model & 6+1 Output Taxonomy

A single paper often contains multiple testable claims with different outcomes (for example, confirming an asymptotic limit while uncovering an arithmetic error in one printed equation). We therefore separate **claim-level audit verdicts** from the **report-level output type**:

- **Claim-level verdicts** (stored as an array in `evidence/claims.json` and `state.json`):
  - `Confirmed` — reproduces the historical target within the pre-declared combined uncertainty band.
  - `Refined-Discrepancy` — independently verified mismatch against a printed number, equation, or approximation after ruling out OCR, unit, and solver errors.
  - `Extended` — completes a calculation the original authors deferred or tests a pre-registered extension beyond their compute envelope.
  - `Unverifiable` — first-class outcome with mandatory reason code: `ocr-illegible`, `unanchored-ocr`, `missing-geometry`, `missing-bc`, `missing-inputs`, `solver-divergence`, `environment-failure`, `no-baseline-target`, or `rights-hold`.

- **Report-level 6+1 output taxonomy** (modeled on ReScience C `[Re]` / `[¬Re]`):

| Output Type | When Assigned | Target Template | Post-Pilot Gate *(Pilot = All Human-Gated)* |
|---|---|---|---|
| **Replication `[Re]`** | Primary baseline claims `Confirmed`; no discrepancy or extension claimed | [`templates/AEROSPACE_PAPER_TEMPLATE.md`](./templates/AEROSPACE_PAPER_TEMPLATE.md) or [`templates/COMPUTE_PAPER_TEMPLATE.md`](./templates/COMPUTE_PAPER_TEMPLATE.md) | Auto-publish after CI + R6 pass |
| **Failed replication `[¬Re]`** | Primary baseline unresolved or `Unverifiable` after bounded retries; full failure record preserved | Lightweight `[¬Re]` note template *(to add under `templates/`)* | Auto-publish after CI + R6 pass |
| **Completion note** | Baseline `Confirmed` + authors' explicitly deferred calculation `Extended` | Full paper template (`AEROSPACE` or `COMPUTE`) | **Human PR gate** |
| **Discrepancy note** | Independently verified `Refined-Discrepancy` (scan, units, and solver double-checked) | Full paper template (`AEROSPACE` or `COMPUTE`) | **Strict human PR gate** |
| **Exploration note** | Creative/`explore` mode hypothesis (pre-registered in `card.md`) `Extended` | Full paper template (`AEROSPACE` or `COMPUTE`) | **Human PR gate** |
| **Assessment record** | Paper determined non-simulatable at Intake/Card (e.g., purely empirical test report) | Short assessment card template *(to add under `templates/`)* | Auto-publish after CI pass |
| **Digest** *(+1 periodic)* | Meta-science synthesis across cohorts ("1950s: N scouted, M simulated, K confirmed, funnel costs…") | Digest template | **Human PR gate** |

Every output carries a standardized provenance frontmatter/footer block (`doc_id`, agency report series, `output_type`, `claim_verdicts`, `corpus_index_version`, `models_used`, `git_commit`, `job_ids`, `site`, AI disclosure). [`templates/check_paper.py`](./templates/check_paper.py) — which already enforces required sections, word limits, conclusion citation rules, and SC26 `C1..Cn` ↔ `A1..An` artifact traceability — will be extended in Phase 0 to validate provenance frontmatter and the lightweight templates.

---

## 2. Verified Dataset & Producer-to-Consumer Input Contract

### 2.1 Measured Corpus Baseline (NASA NTRS/NACA, 1950–1980)

Direct audit of the existing harvest manifest (`manifest.jsonl`) and OCR campaign artifacts establishes the exact starting dataset:

| Metric | Verified Value |
|---|---|
| Source harvested | **100% NASA NTRS/NACA** (0 DOE OSTI harvested yet; `harvest_osti.py` is future Phase 4 scope) |
| Unique documents (`doc_id`) | **96,321** (0 duplicate `doc_id`s in manifest) |
| Harvest status | **96,277** `status="ok"`, **44** `status="pdf_corrupt"` |
| Era span | **1950–1980** (1950–1963: 397–1,003 docs/yr; 1964: 2,159; 1965–1980: 4,175–6,342 docs/yr) |
| Raw PDF volume | **774.47 GiB** (~937 GB total on disk including 100-page `.chunks/` and OCR files) |
| Total PDF pages | **6,870,260 pages** (~71 pages/doc average) |
| Flat GLM-OCR Markdown volume | **~6 GB** total across the corpus (fits in a single cheap CPU/LLM Loop 1 pass) |
| Top manifest categories | `CONTRACTOR_REPORT` (44,526; 46.2%), `OTHER` (26,511; 27.5% — includes many NACA RMs/TNs), `TECHNICAL_MEMORANDUM` (12,266; 12.7%), `CONFERENCE_PAPER` (7,784; 8.1%), `PREPRINT` (1,323), `SPECIAL_PUBLICATION` (1,100), `TECHNICAL_PUBLICATION` (746), `REPRINT` (711 — 0.7%, skipped by Scout) |

**Manifest JSONL schema:** `{doc_id, source, year, url, native_id, sha256, bytes, pages, status, category}`. Note that `subtype` is absent in ~80% of rows and must **never** be treated as a required field.

### 2.2 Critical OCR Producer Caveats (From Audit + `REVIEW_FINDINGS.md`)

Downstream code must never assume that `status="ok"` + a nonempty `.md` file + a shard `COMPLETE` marker means a clean, page-anchored transcript:

1. **Two distinct OCR producers ran over the corpus:**
   - **Legacy `ocr_run.py` (host-torch GLM-OCR, early docs):** Concatenated pages with **zero** `<!-- p=N -->` page markers and wrote `<!-- ocr_failed: ... -->` on document-level error. Real counterexample verified in our curated sample set: `NTRS-19930092073` (15-page PDF, 38,054 bytes of Markdown, **0 page markers**).
   - **Production `ocr_vllm.py` (vLLM serving `zai-org/GLM-OCR`):** Writes `<!-- p=N -->` and `<!-- p=N OCR failed -->` markers, slices documents >100 pages into 100-page `.chunks/` files, and writes final `.md` atomically. Across 275 shard failure logs, it logged 13,942 failure entries touching 12,285 docs, with **55 documents hitting ≥3 counted failures** (deferred even where every year shard touched `COMPLETE`).
2. **Reused chunks lose truncation telemetry:** When `ocr_vllm.py` resumes a >100-page document, existing nonempty chunk `.md` files are concatenated without restoring prior truncation/failure counters. Absence of a truncation warning therefore means `truncation_status = "unknown"`, never "proven untruncated."
3. **Pagination convention:** All programmatic joins, bounding boxes, and page crops use **1-indexed physical PDF page numbers**. Printed report page numbers (which often differ from physical PDF pages due to CASI disclaimers or unnumbered covers — e.g., 48 vs. 49, 30 vs. 28, 17 vs. 18 in our sample set) are used only in human-facing prose and always explicitly labeled.
4. **Known OCR boilerplate & artifacts:** Multi-page CASI "General Disclaimer" fronts, microfiche notices on `p=1`, VLM filler text on blank pages, and degraded 1950s typewriter tables/subscripts.

### 2.3 Versioned Input Index Contract (Phase 0 Deliverable)

The science pipeline does **not** operate or modify the upstream OCR campaign. Instead, Phase 0 produces a read-only, dated **`corpus_index.v1.jsonl`** (plus `.meta.json` with generation timestamp and summary counts) reconciling every manifest row by `doc_id`:

```json
{
  "doc_id": "NTRS-19680027714",
  "year": 1968,
  "category": "TECHNICAL_MEMORANDUM",
  "series": "NASA TM",
  "pdf_relpath": "1968/orig/TECHNICAL_MEMORANDUM/NTRS-19680027714.pdf",
  "md_relpath": "1968/ocr/TECHNICAL_MEMORANDUM/NTRS-19680027714.md",
  "pdf_sha256": "...",
  "md_sha256": "...",
  "pdf_pages": 24,
  "marker_scheme": "p_comment",
  "failed_pages": [],
  "missing_pages": [],
  "duplicate_or_oob_pages": [],
  "truncation_status": "unknown",
  "producer": "ocr_vllm",
  "ocr_coverage": "complete"
}
```

- Every Loop 1 and Loop 2 run pins `corpus_index_version` and `md_sha256` / `pdf_sha256`.
- Documents with `marker_scheme: "none"` remain searchable in Loop 1, but are tagged **`unanchored`** and blocked from numeric citations until physical page alignment or targeted re-OCR succeeds.
- Never invent page numbers by dividing text evenly.

### 2.4 Why the Corpus Stays Off GitHub (and What Enters the Repo)

GitHub enforces strict repository limits (50 MiB file warning, 100 MiB hard file cap, 2 GB push cap, degraded UI/perf above ~3,000 entries per directory). Accordingly:

- **NEVER in GitHub:** The 774.47 GiB PDF archive, the ~6 GB full OCR Markdown dump, raw `.chunks/`, and large solver outputs (>~50 MiB meshes, restart files, trajectories).
- **HOW sites get the corpus:** The ~6 GB OCR Markdown + `corpus_index.v1.jsonl` is small enough to mirror once per Scout site (via Globus, Hugging Face archive, or local staging). Worker sites running Loop 2 do **not** even need a 774 GiB local PDF mirror — they can fetch the single claimed paper's PDF on demand from a local mirror, Hugging Face archive, or the public NTRS URL, verifying `pdf_sha256` against the pinned index.
- **WHAT enters GitHub:** Only **selected candidate and completed paper bundles** sharded by year under `papers/<year>/<doc_id>/` — containing lightweight state, rationale, locked problem cards, grounded numeric JSON, load-bearing page PNG crops, solver code, templated job scripts, verbatim logs, compact CSVs/figures, reviews, and reports. Any artifact >~50 MiB stays at the producing site (or Hugging Face / GitHub Release) referenced in Git via `pointer.json` + `sha256`.

---

## 3. Portable Two-Zone Site Workspace (Site-Agnostic Architecture)

The pipeline is built to run on **any** participating compute environment — university HPC clusters, national Alliance clusters, cloud VMs, or local workstations — without assuming a single institution's filesystem or scheduler.

### 3.1 Two-Zone Separation Convention

Every participating site initializes a local working directory wherever its storage policies dictate (**Zone 1**), and maintains a clean checkout of the public repository nested inside it (**Zone 2**):

```text
<site-workspace>/                     # ZONE 1 — Site-private, NEVER committed to Git
├── config/
│   └── site.local.yaml               # Local paths, scheduler account/QOS, proxy URL, corpus root
├── secrets/                          # chmod 700; keys chmod 600 (repo PAT/deploy key, AI API keys, HF/Globus tokens)
├── corpus/                           # Local mirror, read-only symlink, or on-demand PDF/OCR cache
├── cache/                            # Python venvs, Apptainer .sif images, matplotlib/model caches
├── scratch/                          # Ephemeral solver working dirs and large (>50 MiB) binary outputs
├── logs/                             # Site tick and dispatcher logs
├── orphans/                          # Preserved local work if a worker loses its Git lease mid-run
└── repo/
    └── research-revisited/           # ZONE 2 — Clean public GitHub clone (100% PII-free, portable)
```

- **Why this works everywhere:** Secrets, local paths, scheduler account names, raw corpus storage, and personal scratch stay strictly in Zone 1. Zone 2 stays identical, portable, and safe to share publicly across every collaborating site.
- A pre-commit hook and CI gate enforce Zone 2 hygiene (rejecting local absolute paths, account codes, secret patterns, and files >50 MiB).

### 3.2 Pluggable Site Adapters (`sites/<site>.yaml`)

Each participating site registers a non-secret public profile in `sites/<site>.yaml` (combined at runtime with Zone 1 `site.local.yaml`):

| Adapter Layer | Supported Backends |
|---|---|
| **Scheduler** | `slurm` (self-chaining `sbatch --begin` ticks where cron/scrontab are disabled), `pbs`, `cron`/`systemd` (cloud VM / workstation), `manual-local` |
| **Software Environment** | `cvmfs-lmod` (discovered dynamically via `module spider`), `apptainer` (pinned `.sif` digests), `docker` (cloud/workstation), `venv` |
| **Git & Network Transport** | `direct-https` (workstation/cloud), `https-proxy` (e.g., proxy-gated HPC compute nodes where SSH/raw TCP is blocked), `push-relay` (login-node/edge relay), `globus-compute` (Academy/Globus Compute outbound adapter for air-gapped national HPC clusters) |
| **Corpus Access** | `local-mirror`, `readonly-shared-fs`, `on-demand-fetch` (by verified `pdf_sha256` from mirror/HF/NTRS) |

---

## 4. Two-Stage / Two-Loop Pipeline

The architecture decouples cheap, exhaustive corpus scanning (**Loop 1**) from deep, solver-verified reanalysis (**Loop 2**), using **GitHub as the asynchronous bus** between them. No stage talks directly to another; each stage reads and writes structured, versioned state.

```text
Pinned Corpus Index (96,321 NTRS docs, ~6 GB OCR MD)
  │
  ▼
[LOOP 1: SCOUT / SEEDER]  (CPU + cheap/local LLM, sharded by year)
  ├─ Pre-scan QC: strip CASI boilerplate (keep physical pages), skip REPRINT, parse p=1 rights/declassification
  ├─ Two-Channel Filter: Channel A (compute-limit language) + Channel B (equation/table-dense analytic work)
  ├─ Computability Triage (fixed rubric, verbatim quotes + physical page numbers, OpenAlex context-only)
  ├─ R1 Audit: independent cross-family review of stratified accepts, rejects, and neither-channel sample
  └─ Emits: papers/<year>/<doc_id>/{seed.md, state.json (status: candidate)}  +  seed/<year>.rejects.jsonl
  │
  ▼  (Any site claims one candidate via atomic Git lease)
[LOOP 2: WORKER / REANALYSE]  (Hard-coded shell around agentic stages + R2–R7 reviews)
  ├─ Stage 2: Intake (verify sha256, rights gate, pdftoppm crops, optional ephemeral DocumentService/RAGFlow)
  ├─ Stage 3: Questions + R2 (propose 2–4 questions -> independent model ranks -> extras to tangent.md)
  ├─ Stage 4: Deep Read & Pre-registered Card + R3 (grounded evidence/inputs.json -> hash-locked card.md)
  ├─ Stage 5: Build + R4 (solver + known-answer test -> independent code review against card.md)
  ├─ Stage 6: Run (pure solver job under Slurm/local — NO git inside compute jobs; checkpoint + --requeue)
  ├─ Stage 7: Immutable Programmatic Physics Gates (fail-closed: verification, baseline band, convergence, invariants)
  ├─ Stage 8: Independent Verify / 2nd Solve + R5 (different model family, card.md + crops only)
  ├─ Stage 9: Report + R6 (templated report.md + claim-to-evidence entailment audit)
  └─ Stage 10: CI Gate (check_paper.py + bundle checks) -> Human Gate -> Publish -> Retire Workbench -> R7
```

### 4.1 Loop 1 — Scout / Seeder (Two-Channel Computability Triage)

- **Claim unit:** One year at a time via `seed/<year>.json` lease, walking oldest to newest (1950 → 1980). Rejected documents are appended to `seed/<year>.rejects.jsonl` with reason codes so they are never rescanned unless rules change.
- **Why two channels are mandatory:** Full-corpus census measurements show strict compute-limit phrases match ~6,430 docs (6.7%) overall, peaking in 1965–1975 — while 1955 uses `"digital computer"` vocabulary in only **2.6%** of papers. A keyword-only filter would erase the richest pre-1958 NACA analytic slice.
  - **Channel A:** Explicit compute-limit / deferral / hand-calculation vocabulary (e.g., relaxation methods, prohibitive degrees of freedom, desk-calculator truncation, named historical computers).
  - **Channel B:** Equation-dense and table-dense analytic papers lacking experimental-apparatus dominance (and flagging experimental reports separately when they provide clean baseline targets rather than blind exclusion).
- **Selection rubric:** "No quote, no promotion." Every candidate ticket (`seed.md`) must quote the specific equations, tables, or deferred calculations with physical PDF page numbers, estimate the solver tier (`scipy`, `su2`, `openfoam`, `fem`), and assign an initial `kind` (`replication`, `completion`, `revisit`, `explore`).
- **OpenAlex role:** Recall-oriented context & prior-work lookup only — **never** a novelty rejection gate (an absent OpenAlex hit does not prove novelty, and a known citation does not disqualify a clean replication).
- **Sensitivity gate on `p=1`:** Sampled NACA Research Memoranda carry historical classification/declassification cover stamps. Loop 1 records cover-page markings; ambiguous records are tagged `sensitivity: review-required`, blocked from external commercial AI APIs, and routed to human review.
- **R1 Scout Review:** A different model family periodically audits a stratified sample of accepted, rejected, and **neither-channel** papers (reporting true denominators and recall estimates rather than mistaking queue size for screening accuracy).

### 4.2 Loop 2 — Worker / Reanalyse (Split-Phase, Anti-Drift, HPC-Native)

Loop 2 enforces a strict **hard-coded outer shell** around isolated agentic stages, adopting five proven patterns from recent 2025–2026 HPC-agent research ([`research/SLURM_AGENTIC_PRIOR_ART.md`](./research/SLURM_AGENTIC_PRIOR_ART.md)):

1. **Split-phase compressed handoffs (*HPC-AutoResearch*):** Each stage reads only the compact, structured artifacts produced by prior stages (`intake.md`, `card.md`, `evidence/inputs.json`, `RESULTS.md`, `env.json`) rather than carrying an ever-growing transcript across build/debug retries.
2. **Pre-registered locked goal (`card.md`) + `tangent.md`:** Once R3 passes, `card_sha256` is committed to `state.json` *before* any solver code runs (verifiable via `git merge-base --is-ancestor`). Workers cannot silently move goalposts; interesting side questions are recorded in `tangent.md` and recycled into future Intake tickets.
3. **No Git inside Slurm compute jobs (*DataLad Slurm*):** Compute jobs run clean, unmodified solver scripts writing outputs to declared Zone 1/scratch directories. Only the lightweight coordinator/finish step validates outputs and commits to Git — preventing Lustre Git lock races and simplifying air-gapped compute nodes.
4. **Checkpoint + Slurm `--requeue` (*RASER*):** Multi-hour CFD/FEA templates checkpoint state periodically and handle preemption/walltime signals cleanly.
5. **Good HPC citizenship (*Harvard FASRC* & *ASCEND*):** Zero heavy agent/Python execution on login nodes; pre-submission syntax (`py_compile`) + site-policy validation before `sbatch`; strict per-tick job-submission caps; bundle sweeps into throttled Slurm arrays (`--array=1-N%K`); bounded retry budget (`max_attempts = 3` solver builds, ≤1 review bounce-back per stage before human escalation).

### 4.3 Independent Multi-Model Review Gates (`R1`–`R7`)

Every review gate enforces **strict information isolation** and **different model families** (`reviewer.family != author.family`):

| Gate | Stage | Reviewer Sees | Reviewer Does NOT See | Failure Action |
|---|---|---|---|---|
| **R1** | Scout sample | Stratified sample of picks, rejects, neither-channel | Scout prompt internals | Calibrate Loop 1 rubric |
| **R2** | Questions | Paper + 2–4 proposed questions | — | Ranks top question; extras → `tangent.md` |
| **R3** | Card (Pre-reg) | `card.md` + `evidence/inputs.json` + PDF crops | Any solver code | Bounce once → escalate to human |
| **R4** | Build | `sim/` code + known-answer test + locked `card.md` | Simulation results | Explain-it-back equation/unit/sign check |
| **R5** | Verify / 2nd Solve | Locked `card.md` + PDF crops ONLY | Solver 1 code/logs | Independent 2nd solve (ideally cross-site); disagreement escalates to human |
| **R6** | Interpretation | `report.md` + `results/` + `evidence/` + physics gate JSON | Solver 1 prose chain | Claim-to-evidence entailment check; downgrades overclaims |
| **R7** | Retrospective | Full paper history post-finish | — | Logs failure patterns + reviewer pass rates (flags >95% rubber-stamping) |

---

## 5. Hybrid Document Grounding & Ephemeral RAGFlow Workbench

### 5.1 Honest Assessment & Recommended Role of RAGFlow

Based on our design-chat archive and document-intelligence research ([`research/RESEARCH.md`](./research/RESEARCH.md), [`research/REVIEW_FINDINGS.md`](./research/REVIEW_FINDINGS.md)):

- **Where RAGFlow is the WRONG tool:**
  1. **Loop 1 corpus screening:** Scanning ~6 GB of flat OCR Markdown with regex + structured LLM triage is orders of magnitude faster and exhaustive, whereas cosine similarity destroys lexical deferral signals (~0.97 similarity with or without compute-limit phrasing) and only returns top-k matches.
  2. **Sole numeric source of truth:** RAGFlow's DeepDoc parser is CPU-only, trained on modern born-digital PDFs, lacks a peer-reviewed archival accuracy evaluation, and emits chunk-level `positions` (not verified cell-level numeric spans) with known skew/rotated-table/merged-cell failure modes.
- **Where RAGFlow adds real value (Hybrid Ephemeral Workbench):**
  - Long **100–400 page NASA Contractor Reports** (46% of the corpus) where full-text context windows choke, and **cross-paper citation chasing** (resolving *"airfoil coordinates from NACA TN 1234"* across multiple reports).
  - Because RAGFlow runs as a multi-service Docker Compose stack (Elasticsearch/Infinity, MySQL, MinIO, Redis), it cannot run on HPC login/compute nodes — it runs off-cluster (e.g., an institutional/cloud persistent VM) and is queried via HTTPS API from Loop 2.

### 5.2 Abstracted `DocumentService` Interface

To keep the pipeline clean and swap-ready (whether backed by RAGFlow or a lighter custom doc-service later), Loop 2 interacts with documents through a narrow interface:

```text
DocumentService:
  ingest(doc_id, pdf_path, ocr_md_path) -> handle
  query(handle, question, page_range?)  -> passages[]
  get_layout_bboxes(doc_id, page)       -> boxes[]
  render_crop(doc_id, page, bbox)       -> png_path + sha256
  retire(handle)                        -> void
```

- **Default lightweight backend (short papers ≤50 pp):** Direct physical-page slicing on `<!-- p=N -->` + `pdftoppm` crops + geometry-only layout extraction via **Docling** (MIT, TableFormer, air-gapped capable) or **PaddleOCR PP-StructureV3** (Apache-2.0, four-corner skew/warp correction for old scans), addressed with MinerU-style locators (`doc:{id}/page:{p}/block:{b}`).
- **Optional RAGFlow backend (long reports >50–100 pp & cross-paper lookup):** Loaded ephemerally at Loop 2 **Intake** and **deleted on paper Retirement** while all durable artifacts remain in Git. DeepDoc's extracted text is **never** allowed to overwrite or bypass the numeric grounding gate.

### 5.3 Strict Two-Track Numeric Extraction Gate & Gold Set

Every load-bearing historical number entering a solver (`evidence/inputs.json`) must pass a dedicated extraction gate:

```json
{
  "name": "scale_height_H",
  "raw_string": "7.87 km",
  "normalized_value": 7870.0,
  "unit": "m",
  "source_type": "assumed",
  "physical_page": 6,
  "printed_page": "5",
  "bbox": [120, 410, 380, 442],
  "coord_system": "pdf_points_top_left",
  "crop_path": "source/crops/p006_eq9.png",
  "crop_sha256": "...",
  "ocr_span_match": true,
  "verifier_engine": "vlm_crop_check",
  "confidence": 0.99,
  "adjudicated_by": "automated_dual_agree"
}
```

- Keep `measured`, `assumed`, `fitted`, and `solver_derived` quantities strictly distinct; computed values cite run artifacts, never fictitious historical pages.
- **Vintage plot digitization:** First-pass chart-to-table (DePlot-style) + mandatory **human-calibrated WebPlotDigitizer** for load-bearing curves used as CFD/PDE baseline targets, with digitization uncertainty recorded inside the acceptance band.
- **Calibration Gold Set (Phase 2 milestone):** Build a small, independently hand-labeled benchmark of **~200 typewriter-era table cells + ~30 digitized vintage curves** from our own 1950–1980 pages, scored on **numeric exact-match rate** plus TEDS / CDM / CER (following olmOCR-Bench & OmniDocBench).

---

## 6. Multi-Provider AI Token & Model Routing

The system is intentionally **multi-provider and gateway-agnostic** — supporting commercial and donated API tokens across multiple AI providers (Claude, GLM, OpenAI, Google, etc.) alongside local/institutional OpenAI-compatible gateways (such as Vulcan's **Aleph** or self-hosted vLLM).

- **Repo-side routing table (`config/models.yaml`, non-secret)** maps abstract stage roles to ordered provider/model fallback lists, while Zone 1 `secrets/` supplies the site's available keys:
  - `scout` (Loop 1 bulk triage): low-cost / local hosted models (e.g., Aleph Qwen/OSS models) — keeps 96k-doc scanning effectively zero-cost.
  - `planner` & `writer` (Questions, Deep Read, `card.md`, `report.md`): frontier reasoning models.
  - `builder` (Solver implementation & cluster debugging): strong coding models (e.g., Claude / GLM / Codex-tier APIs — subject to unattended ToS verification).
  - `reviewer` & `second_solver` (R1–R7, independent 2nd solve): **hard-coded shell enforces `reviewer.family != author.family`** before dispatching any call.
- **Operational resilience:** Rate-aware exponential backoff and cold-start handling (critical for scale-to-zero gateways like Aleph, which carries no SLA); hard per-paper token/dollar caps (exhaustion pauses cleanly rather than silently downgrading model quality).
- **Provenance & Data-Label Routing:** Every transition records `{provider, model_id, prompt_hash, tokens_in, tokens_out}` in `state.json` and `env.json`. Any document tagged `sensitivity: review-required` from `p=1` cover inspection is **blocked from leaving the local/institutional inference boundary** until cleared by a human.

---

## 7. GitHub as Coordinator, Client/Server Plugins & Multi-Cluster Operations

### 7.1 Pull-Based Coordinator Architecture (Git as LaunchPad)

Modeled on FireWorks' pull architecture (with Git replacing MongoDB) and Concourse's pool/janitor separation, GitHub serves as the single shared state store while every site runs independent outbound workers:

- **One-writer-per-file invariant** (eliminates merge conflicts on shared logs):

| Repo Path | Sole Authorized Writer |
|---|---|
| `sites/<site>.yaml` | Human PR (non-secret site profile) |
| `sites/<site>.status.json` | That site's heartbeat tick only |
| `seed/<year>.json`, `seed/<year>.rejects.jsonl` | Site holding that year's seeder lease |
| `papers/<year>/<doc_id>/**` | Site holding that paper's active UUID `lease_token` |
| `site/` generated outputs & badges | Read-only GitHub Actions only |

- **Canonical repository layout** (year-sharded so every directory stays well under GitHub's ~3,000-entry limit; fixed paths so `github.io` URLs never break; portable `jobs/` folder instead of Slurm-only `slurm/`):

```text
research-revisited/
├── MASTER_PLAN.md                  # This unified plan
├── QUESTIONS.md                    # Open decisions, trade-offs & suggestions
├── config/models.yaml              # Provider-agnostic stage routing (non-secret)
├── schemas/                        # JSON Schemas for state.json, env.json, inputs.json, site.yaml
├── sites/
│   ├── <site>.yaml                 # Public site profile (tick spacing, capacity, adapters)
│   └── <site>.status.json          # Heartbeat: last_tick, active leases, free capacity
├── seed/
│   ├── <year>.json                 # Year-level seeder lease & cursor
│   └── <year>.rejects.jsonl        # Rejected doc_ids + reason codes
├── papers/<year>/<doc_id>/
│   ├── state.json                  # status, stage, kind, owner, lease_token, lease_until, card_sha256, attempts, history[]
│   ├── seed.md                     # Loop 1 selection rationale & verbatim quotes
│   ├── intake.md                   # OpenAlex context, p=1 rights check, doc-service metadata
│   ├── card.md                     # Hash-locked pre-registered problem card
│   ├── tangent.md                  # Optional side-channel creative ideas for future Intake
│   ├── source/                     # pointer.json (sha256, index version) + crops/*.png (NO raw multi-MB PDFs)
│   ├── evidence/                   # inputs.json (verbatim-span grounded numbers), claims.json, digitized CSVs
│   ├── sim/                        # Solver code + known-answer unit tests
│   ├── jobs/                       # Scheduler scripts + verbatim logs (all attempts, failures retained)
│   ├── results/                    # Compact CSVs, PNGs, RESULTS.md (+ pointers for artifacts >50 MiB)
│   ├── review/                     # R2–R7 review outputs + independent 2nd-solve artifacts
│   ├── report.md                   # Templated final report
│   └── env.json                    # Provenance: site, module versions/digests, models, commits, job IDs
├── templates/                      # AEROSPACE, COMPUTE, lightweight templates, check_paper.py
├── site/                           # MyST / Jupyter Book 2 source for github.io
└── .github/workflows/              # ci-gate.yml, pool-boy-janitor.yml, pages.yml
```

### 7.2 Atomic Claim-by-Push Leases & Split-Brain Protection

- **`state.json` lifecycle:** `candidate` → `claimed` → `working` → `needs-human` | `finished` (with side exits `blocked` and `abandoned`).
- **Claim:** Set `owner`, a fresh UUIDv4 **`lease_token`**, and `lease_until = now + 2 × tick_spacing`, commit, and execute a fast-forward `git push` (never `--force`). If rejected, fetch and reset cleanly (`git fetch && git reset --hard origin/main` — never `git stash`, avoiding stash-loss bugs), then pick another candidate. Always **re-read `state.json` after push** to confirm `lease_token` matches.
- **Renew / Steal / Orphan:** Every site tick renews `lease_until` on its active papers. Another site may steal a paper only after `now > lease_until + tick_spacing`. Before pushing any stage commit, a worker checks that `origin/main` still carries its `lease_token`; if stolen, it aborts without pushing and saves local artifacts to Zone 1 `<workspace>/orphans/`.
- **Cluster pinning vs. cross-cluster verification:** A paper stays pinned to one site from Build through Run (since job IDs and scratch outputs are site-local), **except Stage 8 (`verify`)**, which any other site can claim and run purely from the committed repo bundle.
- **Important warning on fork mirroring:** The existing `.github/workflows/mirror-to-upstream.yml` mirrors a personal fork's `main` to upstream `main`. Multi-site atomic claim-by-push requires a **single canonical coordination remote/branch** — operational leases must not split across fork + upstream simultaneously (see [`QUESTIONS.md` #1](./QUESTIONS.md#tier-1--blocking-decisions-settle-before-phase-01-code)).

### 7.3 Site Heartbeat (Self-Chaining Ticks & Non-Slurm Timers)

- On Slurm clusters where `cron` and `scrontab` are disabled, each site runs a tiny **self-chaining tick job** (`tick.sh`: 1 CPU, ~5–10 min, light QOS, site admin approval flagged in `sites/<site>.yaml`):
  1. Dedupe check: if another tick job for this site is already pending/running, exit cleanly.
  2. **Queue the next tick FIRST** (`sbatch --begin=now+<spacing> tick.sh`, e.g., 1 h on small dedicated clusters, 6–12 h on busy national clusters) so crashes never break the chain.
  3. Clean sync (`git fetch && git reset --hard origin/main`).
  4. Update `sites/<site>.status.json` (`last_tick`, free capacity, active leases).
  5. Renew active leases → poll `sacct` on site-owned jobs → run finish/validation on completed runs (DataLad pattern) → claim up to capacity (prioritizing `verify`, then `candidate`) → submit separate bounded worker/solver jobs → push with bounded random backoff (max 5 attempts; next tick retries on transient failure).
- On cloud VMs or workstations, standard `cron` or `systemd` timers drive the exact same worker script.

### 7.4 GitHub Actions Ecosystem, Plugins & Scale Fallbacks

- **Adopt (strictly repo-side, read-only / safe-outputs):**
  1. **CI Physics & Bundle Gate (`ci-gate.yml`):** Validates file size (<50 MiB), PII/secret hygiene, JSON schemas (`state.json`, `env.json`, `inputs.json`), immutable physics-gate JSON pass, `templates/check_paper.py`, and claim-to-locator integrity.
  2. **"Pool Boy" Janitor (`pool-boy-janitor.yml` — `gh-aw` GA candidate):** Scheduled read-only workflow that detects expired leases and silent sites (>2× tick spacing) and opens GitHub Issues via scoped `safe-outputs`. **Never** mutates leases itself.
  3. **Public Presentation Site (`pages.yml`):** Builds **MyST / Jupyter Book 2** (`github.io`) on push to `main` — front-page counts, per-paper pages with side-by-side figures and provenance, outcome feeds (Discrepancies strictly filtered to post-human-gate approvals), and live site board from `sites/*.status.json`.
- **Explicitly reject:** **Never** attach self-hosted GitHub Actions runners on shared/national HPC clusters to a public repository.
- **Ready scale & network fallbacks:**
  - *Push contention (>~3 pushes/min across many sites):* Switch from main-branch pushes to **DataLad-style per-job branches + octopus merge**.
  - *Air-gapped national HPC compute nodes (no outbound internet):* Keep Git strictly out of compute jobs (Section 4.2) and pair with either a permitted login-node push-relay or an **Academy / Globus Compute** outbound endpoint adapter.

---

## 8. Solver Stack, Hardware Constraints & Physics Verification

### 8.1 Verified Solver Ladder & Reusable HPC Tooling

Always start with the smallest adequate solver before escalating to heavy 3D CFD/FEA:

1. **Tier 1 — Analytic / ODE / Eigenvalue / Spectral / Quadrature:** Python (`scipy-stack`, NumPy 2.x — note `np.trapezoid` replaced `np.trapz`), proven on Lessen (1950) and Pekeris (1951).
2. **Tier 2 — Verified CVMFS CFD & Meshing:** `su2/8.4.0`, `openfoam/v2406`, `gmsh/4.13.1`, `paraview/5.13.1` (always discovered at runtime via `module spider` and pinned in `env.json`; note `scipy-stack/2026b` requires `StdEnv/2026`, not `StdEnv/2023`).
3. **Tier 3 — Structural FEA & Specialized Codes:** CVMFS lacks native `FEniCS`, `CalculiX`, and `Elmer`. Use pure Python FEM (`scikit-fem`) for 1D/2D cases and pinned **Apptainer `.sif` digests** (FEniCSx / CalculiX) for 3D structural cases (e.g., Skylab modal synthesis).
4. **Reusable MCP / Skill Tooling (Phase 1–2 evaluation):** Leverage open-source HPC wrappers instead of reinventing plumbing — **IOWarp CLIO Kit** (`clio-kit`: Slurm, Lmod, HDF5, ParaView MCP servers), **Purdue `rcac-mcp`** (SSH-tunneled Slurm/quota MCP for remote supervision), and **KalarisLabs `hpc-slurm`** (`make_sbatch.py` / `parse_sacct.py` failure & OOM diagnostics).
5. **Constrained templates:** Agents fill structured parameters into reviewed job templates (`MPLCONFIGDIR` under `$SLURM_TMPDIR`, no `--partition` on Lua auto-routed clusters) — never freehand scheduler directives.

### 8.2 Hardware Reality (FP64 vs. GPU)

L40S GPUs deliver weak double-precision throughput (**1/64 FP64:FP32**, ~1.4 TFLOPS, no NVLink). Route stiff PDEs, eigenvalue problems, and FP64-sensitive CFD/FEA solves to **CPU nodes**; reserve GPUs for VLM/layout grounding, ML-native surrogates, or explicitly FP32-safe workloads.

### 8.3 Five Immutable Programmatic Physics Gates

Computed by plain code on raw solver outputs *before* R5/R6 LLM reviewers run:

1. **Solver code verification:** Known-answer textbook test (e.g., Poiseuille Orr–Sommerfeld) or Method of Manufactured Solutions (MMS), verified once per reusable solver template.
2. **Pre-frozen baseline comparison:** Compare solver output against the locked target in `card.md` within the combined uncertainty band (historical precision + digitization error + numerical uncertainty). Unexplained misses block extensions; confirmed scan/formula discrepancies are preserved verbatim and **never** tuned away.
3. **Model-appropriate convergence:**
   - PDE meshes: **≥3 systematically refined grid levels** for an observed-order Grid Convergence Index (GCI), reporting refinement ratios, asymptotic range, and oscillation. Two levels demonstrate sensitivity only and are permitted only when pre-registered in `card.md` with formal order explicitly labeled as *assumed*.
   - Analytic identities, spectra, time integrations, stochastic runs: exact algebraic residuals, two-grid spurious-mode filters, step-size refinement, or multi-seed variance as appropriate.
4. **Conservation / invariant / physical sanity check:** Mass/energy/momentum balance, symmetry, boundary-condition residuals, or independent literature analogue.
5. **Artifact completeness & provenance:** Inputs, code revision, `env.json` (exact modules/digests, models, commits, job IDs), verbatim logs including every failed attempt, and `sha256` checksums.

### 8.4 Regression Fixtures (Must Preserve Actual Limitations)

- **Lessen (1950), `NTRS-19930092040`:** Recovered the missing lower branch of the neutral stability curve via Chebyshev collocation, but its Fig. 3 comparison was **topological only** (tables did not survive OCR). Regression replays must preserve this qualitative scope and must **not** silently upgrade it to a numeric baseline pass.
- **Pekeris (1951), `NTRS-19930082992`:** Identified an internal arithmetic inconsistency in printed Eq. (9) and bracketed US76 breakdown at 35–90 km. Regression replays must preserve the discrepancy and its scan evidence rather than tuning parameters to match the printed number.

---

## 9. Phased Pilot-to-Scale Roadmap & Acceptance Tests

Scale only when each phase clears its fail-closed acceptance tests. Shortlist volume alone is never a reason to scale.

### Phase 0 — Corpus Index, Schemas & Workspace Skeleton
- **Deliverables:** Read-only `corpus_index.v1.jsonl` reconciling all 96,321 manifest rows (surfacing the 44 corrupt PDFs, 55 ≥3-failure docs, legacy `ocr_run.py` unanchored docs, and `unknown` truncation); JSON Schemas under `schemas/`; `config/models.yaml`; Zone 1/Zone 2 `bin/bootstrap-workspace.sh`; `ci-gate.yml` + extended `templates/check_paper.py`.
- **Acceptance test:** CI gate rejects synthetic malformed `state.json`, >50 MiB file, secret/path pattern, and missing `env.json` fields.

### Phase 1 — Input-Contract Negative Controls & Regression Harness (Single Site)
- **Deliverables:** Test harness over the 10 curated multi-tier fixtures (`examples/`) + Lessen & Pekeris fixtures.
- **Acceptance tests:**
  1. Reject an unanchored numeric citation on `NTRS-19930092073` (0 page markers), a synthetic `<!-- p=N OCR failed -->` page, and a wrong-unit input; distinguish `missing`, `partial`, and `unknown` coverage cleanly.
  2. Replay Lessen and Pekeris preserving their exact documented limitations.
  3. **Fail-closed physics controls:** Inject a wrong BC and a non-converged grid run; programmatic gates must reject both even when the job exits 0.

### Phase 2 — Loop 1 Audit, Gold Set & 5–10 Paper Supervised Pilot
- **Deliverables:**
  - Run Loop 1 two-channel Scout on 1950–1959 first, then 1950–1980. Perform manual stratified audit of **50 accepted + 50 rejected + 50 neither-channel** docs; verify **both channels yield 1950–1959 papers**.
  - Hand-label the **~200-cell + ~30-curve gold set** and publish numeric exact-match + TEDS/CDM/CER calibration.
  - Complete **5–10 new papers** end-to-end under human supervision: start the positive physics path on a cleanly anchored numeric benchmark (e.g., Hansen radiative transfer `NTRS-19680027714`), unblock `NTRS-19930092073` via explicit physical-page alignment, and cover every solver tier (SciPy → SU2/Gmsh e.g. `NTRS-19760012994` → OpenFOAM e.g. `NTRS-19650003953` → Apptainer/Python FEM e.g. `NTRS-19720017272`).
  - Validate the **ephemeral RAGFlow `DocumentService`** backend on ≥1 long Contractor Report (>100 pp).
- **Acceptance tests:** An independent second worker replays a held-out comparison purely from the committed repo bundle; R2–R6 disagreement rates and cost-per-defensible-claim metrics are logged; human review lead explicitly decides whether to enter Phase 3.

### Phase 3 — Multi-Site Federation, Janitor & Public `github.io` Site
- **Deliverables:** Onboard ≥2 sites (e.g., Vulcan + Eureka + a non-Slurm workstation/cloud site) with self-chaining ticks / timers; enable read-only **Pool Boy** janitor (`gh-aw` candidate) and **MyST / Jupyter Book 2 `github.io`** site; enable tiered auto-publish for `[Re]`, `[¬Re]`, and `Assessment record` while keeping strict human PR gates on `Completion`, `Discrepancy`, and `Exploration`.
- **Acceptance tests:** Simultaneous two-worker claim-race test confirms atomic loser backoff and zero state corruption; simulated expired-lease steal + orphaned worker abort into Zone 1 `orphans/`; chain-break alarm issue fires cleanly.

### Phase 4 — Scale-Out, Archival & Future Corpus Expansion (Post-Pilot Only)
- **Deliverables:** Publish the OCR corpus + reviewed bundles to Hugging Face; mint Zenodo DOIs for human-approved papers; publish the first periodic meta-science **Digest** (and target ReScience C / NeurIPS MLRC / domain venues).
- **Deferred triggers:** Enable DataLad per-job branches only if push rate exceeds ~3 pushes/min; onboard air-gapped national clusters via push-relay or Academy/Globus Compute; evaluate post-1980 NTRS or DOE OSTI (`harvest_osti.py`) / NIST / DTIC harvests only after Phase 3 economics justify expansion.

---

## 10. Planned Sub-Plan Breakdown

This master plan is designed to be broken into six focused implementation sub-plans once the Tier 1 questions in [`QUESTIONS.md`](./QUESTIONS.md) are resolved:

| Sub-Plan | Source Sections | Primary Deliverables |
|---|---|---|
| `01-corpus-index-and-qc` | §2 | `corpus_index.v1.jsonl` generator, OCR caveat taxonomy, repair-request protocol, NTRS on-demand fetcher |
| `02-loop1-scout` | §4.1 | `scan1_filter.py`, two-channel regex + LLM rubric, `seed/<year>.*` schemas, R1 stratified audit harness |
| `03-grounding-and-ragflow` | §5 | `DocumentService` interface, Docling/PP-StructureV3 cropper, ephemeral RAGFlow adapter, `inputs.json` gate, 200-cell/30-curve gold set |
| `04-loop2-worker-and-solvers` | §4.2, §4.3, §6, §8 | Hard-coded worker shell, `config/models.yaml`, R2–R7 review runners, CVMFS/Apptainer solver templates, 5 physics gates |
| `05-github-coordinator-and-sites` | §3, §7 | Zone 1/2 bootstrapper, `sites/<site>.yaml`, atomic `lease_token` git client, self-chaining tick & air-gapped fallback adapters |
| `06-verification-templates-and-pages` | §1.3, §7.4, §9 | Extended `templates/` + `check_paper.py`, `ci-gate.yml`, `pool-boy-janitor.yml`, MyST `github.io` site, Phase 1–3 test suite |

---

## 11. Under Discussion (Dec 30–31 2026)

Decisions reached in design discussion but not yet folded into the sections above. Each
names the section it will amend. Where an item contradicts §1–§10, **the section above is
still authoritative until this item is merged into it.** Supporting evidence lives in
`research/DOCUMENT_PARSING_EVIDENCE.md`, `research/COORDINATION_DECISION.md`,
`research/STAGE_SPEC.md` and `research/PUBLICATION_AND_TEMPLATING.md`.

### 11.1 Data tables are missing from the OCR — amends §2.2, §4.1, §5.3

**The most consequential finding of the review.** A bounded check of all 13 pilot examples
in `references/example-using-agenticai/naca-papers/` found that the OCR text quality is
excellent — clean prose, correct inline LaTeX, intact headings and references — but the
**printed data tables are largely absent from the Markdown.**

- Only 3 of 13 files contain any Markdown table rows at all; only 1 contains a substantial
  amount of numeric tabular data.
- `NTRS-19930092040` (Lessen 1950) cites "table I" and "table II" in its prose — those
  tables hold the eigenvalue results — and the PDF has a `TABLE` heading on its final page
  (p. 9 of 9). The Markdown has **zero table rows, no `TABLE` heading, and ends at the
  references.** The back matter did not survive OCR.
- Several other files reference tables in prose that do not exist in their Markdown
  (`NTRS-19930092073`: 5 references, 0 rows; `NTRS-19930092114`: 3 references, 0 rows).

**Correction (2027-01-01): this is not back-matter truncation.** The paragraph above implies the
OCR stops early and loses trailing pages. Measured across all 13 pilot PDFs, that is wrong.

Of the 6 pilot papers whose PDF contains a numbered `TABLE` heading, **3 lost it and 3 kept it —
a 50% drop rate — and position does not predict which.** A table on the *final* page survived in
`NTRS-19930092017` (p14 of 14, 45 rows extracted) and was dropped in `NTRS-19930092040` (p9 of 9,
0 rows). Drops occurred 8 and 4 pages from the end as well as on the last page.

So the failure is **per-table extraction**, not truncation. Two consequences:

1. A longer OCR output budget or a re-run will not fix it; table-structure extraction
   (PP-StructureV3, §11.2) is required, which is what §11.2 already recommends — but for the
   right reason, and with a different scope: affected papers **cannot be predicted from page
   position**, so every paper that references a table must be checked.
2. **The data is not lost, only un-extracted.** The PDFs still hold it. This is a recovery job,
   not a re-scan, and therefore cheap.

**Detecting it corpus-wide costs nothing and needs no model.** A paper whose OCR text contains a
`table <N>` reference but zero Markdown table rows has dropped a table. That is a regex over
96,321 files — minutes of CPU — and it sizes the problem exactly instead of estimating it.
**Run this before any Loop 1 pass**; it also produces the work queue for table recovery.

Consequences, each of which changes a plan assumption:

1. **This, not retrieval, is the real justification for the geometry track in §5.** Baseline
   targets in NACA reports are printed in back-matter tables. If those tables are not
   extracted, there is frequently nothing to pre-register a target *from*.
2. **It explains the Lessen regression fixture.** §8.4 records that the Lessen pilot
   compared Fig. 3 topology only, not numeric values. That was not a weaker check chosen
   for convenience — the numbers were not in the OCR to compare against.
3. **Channel B in §4.1 will under-select.** A filter seeking "table-dense analytic work"
   cannot see tables that are missing from the text it filters. Channel B must key on prose
   cues ("see table II", "computed values", "tabulated below") rather than table density,
   until table extraction is in place.
4. **Add to the Phase 1 acceptance tests:** for a paper whose prose cites a table, assert
   that the table exists in the extracted artifacts, and fail closed if not.

### 11.2 Drop Docling; use PP-StructureV3 or MinerU — amends §5.2, §5.3, sub-plan `03`

`DESIGN_HISTORY.md` §4 and sub-plan `03` present Docling and PP-StructureV3 as
interchangeable. On OmniDocBench they are not: Docling 2.14.0 scores **0.589** overall edit
distance against PP-StructureV3 **0.145** and MinerU **0.133** (lower is better) — roughly
4× worse. Drop Docling from the recommendation.

PP-StructureV3 additionally ships element-specific models directly relevant here:
**PP-TableMagic** (tables — see §11.1), **PP-FormulaNet_plus** (formulas),
**PP-Chart2Table** (charts, a purpose-built alternative to prose VLM description for the
plot-digitization problem in `DESIGN_HISTORY.md` §4), and a seal/stamp model that may
assist the `p=1` classification-marking parse in §4.1.

Caveat preserved: **DeepDoc has no public benchmark result** on OmniDocBench, olmOCR-Bench
or comparable leaderboards that this review could locate, so RAGFlow's parsing accuracy
remains unevidenced while PP-StructureV3's is measured. Also note the field has moved
quickly (OmniDocBench v1.6 with a hard subset; MinerU2.5-Pro, PaddleOCR-VL-1.8, Dolphin-v2,
Infinity-Parser2), so **re-benchmark before building** and treat the 200-cell/30-curve gold
set in §5.3 as an early deliverable rather than a late one.

### 11.3 RAGFlow's role: finder, not authority — refines §5.1

Corpus evidence justifies retrieval for part of the corpus: `research/CORPUS_AUDIT_1950_1980.md`
measures **19.03% of documents at 101–500 pages and 1.20% over 500** — about **19,500 files**
— with p90 = 174, p95 = 261 and a maximum of 3,580 pages. Those do not fit in context. The
median document (35 pages) does, and 61.39% are under 50 pages.

RAGFlow is also stronger on figures than §5.1 credits: since 0.19.0 it supports a
configurable `image2text` multimodal model selectable as a PDF parser alongside DeepDoc,
extracts and indexes embedded figures separately as retrievable objects, and emits tables
with cropped images. Its extraction prompt is appropriately conservative (apply structure
strictly from image layout; do not create a table unless one exists in the image).

The chunk-level vs. cell-level citation limitation in §5.1 **still stands and is unaffected
by this** — better figure *reading* is not cell-level *provenance*. Settled role:

> RAGFlow (or any retriever) locates the relevant pages. GLM-OCR Markdown remains the text
> authority. Every number entering a report is re-verified verbatim against the OCR text of
> that specific physical page by deterministic code. RAGFlow is never the proof.

### 11.4 VLM-read figure values are hypotheses — amends §5.3

VLM chart reading measurably works (NVIDIA's RAG blueprint reports a chart-value question
going from 38% answered at accuracy 0.0 to 64% at accuracy 1.0 once VLM inference was
enabled) **and** measurably hallucinates (published flowchart-QA work finds VLM diagram
summarization "prone to hallucinations, difficult to quantify accuracy", with worked
examples of incorrect GPT-4-Vision descriptions).

Therefore: a value read from a figure by a VLM enters `evidence/inputs.json` only with its
physical page, bbox and crop, and must clear the same two-track numeric gate as any other
extracted number. A digitized curve point corroborated by no printed value and produced by
only one engine is **`method-limited` at best, and never a baseline target**.

### 11.5 Storage: link, hash and crops — amends §2.4

§2.4 establishes that the corpus stays off GitHub but does not say what replaces it inside
a paper folder. Resolved: **do not host the PDFs.**

NASA's STI API documentation explicitly requests that for full-text sharing one should
"use the citation URL for a record whenever possible (i.e. `ntrs.nasa.gov/citations/{id}`),
rather than a full-text copy or download link." Redistributing the PDFs therefore cuts
against the publisher's stated request, independently of cost. Content is free to the
public, so a reviewer retrieves the identical file from the authoritative source.

Each paper folder carries instead:

| Item | Why |
|---|---|
| NTRS citation URL (`ntrs.nasa.gov/citations/<id>`) | Publisher-sanctioned pointer; permanent |
| `sha256` of the exact PDF processed | Proves reviewer and worker hold the same bytes |
| OCR Markdown | Small; already in git |
| Extracted tables as files | Survives RAGFlow/parser being decommissioned (see §11.1) |
| **Page crops of only the cited pages** | ~200 KB each; a reviewer can verify every cited number without the full scan |

Programmatic download pattern, where needed:
`ntrs.nasa.gov/api/citations/<id>/downloads/<id>.pdf`. Suggested attribution: "Data
provided by NASA Scientific and Technical Information Program."

This is strictly better than Git LFS: no 100 MB ceiling, no storage cost, survives forks.
Note that **compression will not help** — these are already-compressed image scans inside a
PDF container.

**Open data gap:** the corpus audit reports page-count buckets but **no file-size buckets**,
so the count of PDFs over 100 MB is not yet known. The mean is ~8.2 MiB across 774.47 GiB,
but the top ten by size all exceed 800 MiB (max 1,794.07 MiB across only 202 pages). The
audit script should be extended with size buckets (>100/50/25/10 MiB, plus size p50/p90/p95/p99).

### 11.6 Split long volumes at intake — new, affects §4.2 Stage 2

The longest documents are predominantly `SPECIAL_PUBLICATION`, `CONFERENCE_PAPER`,
`CONFERENCE_PROCEEDINGS` and `OTHER`. A 3,460-page special publication or a 1,008-page
proceedings is almost certainly **many separate papers bound together, not one argument**.
For those, an intake-time document splitter is cheaper and more useful than retrieval across
the whole volume, and yields a citable ~20-page constituent paper instead of a gigabyte
container. **Check the top 20 by page count for this before sizing any retrieval stack.**

### 11.7 Seed-time plan vs. locked card — amends §4.1, §4.2, §4.3

The seeder should produce a plan, because ranking a queue requires a view of the approach,
and because planning should only be paid for on survivors (~thousands, not 96,321). But the
pre-registration guarantee in §4.2.2 requires the target to be frozen before any solver
exists. Both are satisfied by two artifacts rather than one:

- **`plan.md`** — written at seed time, advisory, revisable, used for ranking. **States no
  target value**, only where the target lives (e.g. "Table 2, physical page 14"). A target
  value written here would defeat R5 blinding before Loop 2 begins.
- **`card.md`** — written at Stage 4, hash-locked by R3 before solver code exists, unchanged
  from §4.2.2. `plan.md` is an *input* to Stage 4, never a replacement. Stage 4 may override
  a stale plan and records why.

The deep multi-model argument-to-consensus happens at the **per-paper pass**, not at seed
time; the seeder writes only a rough README (why this paper, roughly how).

**Model-bouncing rule:** converge at plan time, stay isolated at review time. More
independent proposals genuinely improve plans, but `DESIGN_HISTORY.md` §6.3 cites AgentReview
showing discussion rounds between reviewers cause herding and leniency — so R1–R7 remain
strictly independent with no shared discussion and no visibility of each other's verdicts.

### 11.8 R5 is not currently blind — amends §4.3

§4.3 grants R5 "Locked `card.md` + PDF crops ONLY", but `card.md` holds the pre-registered
target. The independent second solver is therefore shown the number it is meant to
independently reproduce — the exact failure the lock exists to prevent.

**Fix:** split `card.target.json` (target value, comparator) out of `card.md` (method,
inputs, boundary conditions, tolerance rationale, evidence pointers). Hash both into
`card_sha256`. R5 receives `card.md` + crops and never `card.target.json`; the comparison
runs in `check_physics.py` after the second solve lands.

**Related, from `REVIEW_FINDINGS.md`:** re-check the `lease_token` at **acceptance**, not
only at claim. A worker that hit walltime can return after reassignment and push over the
live worker's results.

### 11.9 Coordination: build it; adopt three ideas — amends §7.1, §7.2, sub-plan `05`

All eight surveyed candidates were researched for current status
(`research/COORDINATION_DECISION.md`). Verdict: **build the ~200–300 line coordination
layer; adopt none as a dependency.** Globus Compute is moot now that every participating
site can reach GitHub; `signac-flow` is unmaintained upstream (successor: `row`); Balsam's
current release is `balsam-flow 0.7.0a17`, an alpha; FireWorks requires MongoDB and shows
thin maintenance. Three things to take:

1. **Claim by git ref, not by pushing to main** (per `dnd-it/action-lock`): a ref can only be
   created once and returns 422 if it exists — a true atomic compare-and-set, with no commit
   and no contention against content pushes. This also avoids a starvation mode §7.2 does not
   address: with enough concurrent writers on one branch, workers can spiral in
   fetch/merge/push/retry indefinitely. Note even the push-based mutex actions push to a
   dedicated lock branch, never to main.
2. **Liveness from the scheduler, not a clock.** Concourse's Pool Boy queries the CI server to
   decide whether a lock-holder is alive; our equivalent is `sacct`/`squeue`. A long queue wait
   and a dead worker are indistinguishable to an expiry timeout and obvious to `sacct`.
3. **No git inside compute jobs** (already §4.2.3) — reinforced by `datalad-slurm`, whose
   `slurm-reschedule` command is effectively the third/revalidation loop and is worth
   evaluating at Phase 2, bearing in mind its git-annex dependency.

Remaining gap: a janitor can only query its own site's accounting, so cross-site liveness
still needs either a per-site janitor or a heartbeat written into the lease ref.

Also: `.github/workflows/mirror-to-upstream.yml` is stale and should be deleted — upstream
has advanced past the fork, so a mirror run would now fail non-fast-forward. Deleting it
resolves `QUESTIONS.md` Q1 in favour of a single canonical remote.

### 11.10 Publication routing — new, see `research/PUBLICATION_AND_TEMPLATING.md`

One canonical `record.json` per reanalysis; every human-facing artifact is a *render* of it,
never the reverse. Templates become renderers plus a gate, not documents an agent fills in.
**No number appears in prose unless it is a template substitution with a pointer into
`evidence/`**, enforced by `check_paper.py`.

| Venue | Automatable | Note |
|---|---|---|
| GitHub Pages | Fully | Must publish the rejects too, or the denominator is invisible |
| Zenodo | Yes, via API | **Sandbox in CI; production capped and promoted by hand — a DOI cannot be deleted.** Use the concept DOI for cross-references; retraction is a new version with `supersedes`, never a delete |
| **ReScience C** (`resciencec.theoj.org`) | **No** | One replication per original, ever; two reviewers must *reproduce* the result — satisfied by the `run.sh` / `job.sbatch` split over public CVMFS, no container needed (§11.14). Hand-pick 1–2/year |

**Correction — two clusters does not satisfy ReScience C.** These are two separate
requirements and were conflated in discussion:

- **R5's independent second solve, ideally cross-site (§4.3)** is *our own* anti-error check:
  a different model family re-solves the problem, preferably on different hardware and a
  different software stack, and disagreement escalates to a human. This is internal.
- **ReScience C requires two of *their* reviewers to reproduce the result**, and rejects the
  submission if either cannot do so before the deadline. Those reviewers are volunteers with
  no DRAC allocation and no access to Vulcan. Running on ten of our own clusters does nothing
  for this.

The actual requirement is therefore a **laptop-runnable container for the lowest solver
tier**, even when the production run uses CVMFS on an HPC system. That is a design constraint
on the solver ladder (§8.1), not a publication detail, and it should be settled before any
ReScience C submission is contemplated. It also pays off twice: the same container is what
makes the third/revalidation loop runnable anywhere.
| arXiv | **Never** | Unchecked LLM output risks a **one-year suspension plus a standing prior-peer-review requirement**, landing on a named person. Reference-resolver checking in `check_paper.py` is worth doing for this reason alone |
| NTRS / OSTI | n/a | Read-only; no external deposit path. NASA's errata mechanism is internal |

### 11.11 Corpus audit corrections — amends §2.1

- **OCR Markdown is 8.922 GiB (9.56 billion characters), not ~6 GB.** Update §4's pipeline
  diagram, `DESIGN_HISTORY.md` §5 and the per-cluster Globus staging estimate. Loop 1's token
  budget scales with this.
- **Page-marker fidelity is better than §2.2 assumed and the defect is sharply localized:**
  all 93,010 anchored `ocr_vllm.py` files match their physical PDF page counts **100.00%**,
  with only 287 failed pages across 13 files (1965–1969). The 3,225 unanchored legacy files
  are almost entirely **1950–1953 (3,220)** plus 5 in 1970. Treat 1950–1953 as a known
  unanchored block requiring `unanchored` citation handling, and 1954 onward as anchored.
- **OCR coverage is 96,235 / 96,277 (99.96%)**; 42 valid PDFs lack an OCR file.

### 11.12 The pilot fixtures cannot test the anchored path — amends §8.4, Phase 1

**All 13 example papers have zero page markers** — the entire fixture set is legacy
unanchored output, including both flagship results (Lessen `NTRS-19930092040`, Pekeris
`NTRS-19930082992`). None of the 93,010 cleanly anchored files is represented. Phase 1
therefore cannot exercise the anchored citation path with the current fixtures. **Add 2–3
anchored papers (1954+) as fixtures before Phase 1.**

Characterization of the existing set, for fixture selection:

- **Representative:** `NTRS-19930092119` (Mayo, hydrodynamic impact) — 17 pp, 55 KB, 26
  figure references, 5 table references, 54 table rows actually extracted.
- **Stress case:** `NTRS-19930092017` — 14 pp but 47 KB with 41 numeric table rows and 27
  figure references; the densest numeric test of the extraction gate.
- **Atypical:** `NTRS-19930082992` (Pekeris) — 14 KB over 11 pp, **no tables at all**, 6
  figure references; almost pure equations. Note that the project's discrepancy finding came
  from this paper, and nothing about it would have revealed the table-extraction problem in
  §11.1 — a caution against generalizing from it.

Incidental: Lessen's closing paragraph asks that further solutions be performed "as soon as
more high-speed computing-machine service can be obtained" — a textbook Channel A hit inside
an existing fixture, usable as a positive control for §4.1.

### 11.13 Research-integrity context — positioning, and a risk

2026 saw a wave of AI-driven fraud detection in the literature, and this project will be
read against it. The scale is real:

- An AI-powered audit by Blacklight Science and the Metascience Observatory detected
  **13,555 papers with duplicated images and statistical anomalies between October and
  December 2026**, concentrated in medicine (5,465) and biology (4,600).
- A 2026 *BMJ* study trained on known retracted paper-mill papers flagged roughly **261,000
  of 2.6 million cancer-research papers (~10%)** as stylistically similar.
- More than **400,000 papers** suspected of paper-mill origin have been published in the last
  20 years. Paper mills are estimated to double every ~18 months, while retractions and
  PubPeer flags double every 3–4 years — the gap is widening.
- Only **28.7%** of suspected paper-mill papers have been retracted (34.1% for suspected image
  duplication), so detection is far ahead of correction.

**Why this helps us:** it establishes that verification, not generation, is the binding
constraint on the literature — the same premise as §1.1. The audience for execution-verified
reanalysis is larger than it was a year ago.

**Why it is also a risk, and what distinguishes us.** That wave is drawing criticism on
exactly the axes this project is built to avoid, and we could be mistaken for part of it:

| Their failure mode | Our corresponding invariant |
|---|---|
| **363 papers that passed an AI screen had not been reviewed by a human** (Metascience Observatory, Dec 16 2026) | Human gate on all external publication (§1.2) |
| Statistical/stylistic screening with **no execution** — a flag is a suspicion, not a result | Five immutable programmatic physics gates on real solver output (§8.3) |
| **Very low recall**: a general-purpose model found image problems in only **1 of 46** retracted papers; Blacklight's scan covers only some generators and seeds | R1 stratified audit over accepts, rejects *and* neither-channel samples, reporting true denominators (§4.1) |
| Detectors poorly matched to the artifact — e.g. AI detectors shown to be poor Western-blot classifiers, with the authors calling for purpose-built models | Purpose-built element models (§11.2) and a hand-labelled gold set (§5.3) rather than a general VLM asked to judge |
| Flags published without the denominator, so the false-positive rate is unknowable | Publish the rejects (§11.10); `[¬Re]` and "could not reanalyse" are first-class outputs (§1.3) |

**Framing consequence.** This project is *not* fraud detection and should never be described
as such. These are 1950–1980 federal technical reports whose authors were working with slide
rules and desk calculators and who frequently *said in print* what they could not compute.
A discrepancy here is almost always an era limitation, not misconduct, and §1.3's verdict
vocabulary (`Confirmed` / `Refined-Discrepancy` / `Extended` / `Unverifiable`) deliberately
carries no accusatory register. Most of these authors are dead and cannot respond; the
`Refined-Discrepancy` path must stay strictly human-gated (§11.8) for that reason as much as
for correctness. Where an author is living, route to a human regardless of verdict.

### 11.14 Revalidation defined; laptop container dropped — decided, amends §8.1, §11.10

**Decided:** no laptop/Docker container requirement. The lowest solver tier is not required to
run off-cluster. Revalidation means: **the job scripts produced on cluster A are re-run
unchanged on cluster B, and the results must match within tolerance.** It is called the
*revalidation step*, never peer review.

**The container is unnecessary because CVMFS is public.** An earlier draft of this section
claimed that dropping the container forecloses ReScience C. **That was wrong and is retracted.**
The Alliance software stack is openly accessible off-cluster:

- The Alliance's own CVMFS material states open access to the Compute Canada repos, "available
  out of the box thanks to global config repo", via
  `source /cvmfs/soft.computecanada.ca/config/profile/bash.sh`.
- There are published instructions for accessing the repositories **on your own computer** by
  installing and configuring the CVMFS client; `cvmfs-config-computecanada` configures a client
  with the config repository, which makes the other repositories available.
- The stack is **identical on all new clusters**, rooted at `/cvmfs/soft.computecanada.ca` with
  `gentoo/2023` loaded by default.
- Third parties already do this: CANFAR mounts the Alliance stack for all its sessions, and
  Vanderbilt's ACCRE R9 cluster — in the United States — provides Alliance software via CVMFS.

**Therefore the architectural rule (decided):** the science script and the Slurm submission are
**two separate files**.

- `run.sh` — the science. Sources the CVMFS profile, `module load`s pinned versions, runs the
  solver. No `sbatch`, no `#SBATCH`, no scheduler assumptions, no site paths. Runnable on any
  machine with the CVMFS client mounted.
- `job.sbatch` — a thin Slurm wrapper that sets resources and calls `run.sh`. Nothing
  scientific in it.

This makes every reanalysis reproducible by anyone who can mount CVMFS, works automatically on
our clusters, and **keeps ReScience C open** — their reviewers need no allocation. Restore
ReScience C to "hand-pick 1–2/year" in §11.10.

Three real constraints on what the reviewer-reproducible tier may use:

1. **Public repo only.** Commercial software lives in `restricted.computecanada.ca` behind group
   permissions. The base case must use only openly distributed software — SU2, OpenFOAM, Gmsh
   and `scipy-stack` all qualify (§8.1), but verify per solver before promising reproducibility.
2. **No GPU and no interconnect-dependent MPI in the base case.** CVMFS deliberately excludes the
   OS kernel, drivers, `libcuda` and anything privileged, and the Slurm, Lustre and
   InfiniBand/OmniPath client libraries are a documented grey area — present in the Gentoo layer
   but overridable via `PATH`/`LD_LIBRARY_PATH`. A base case that is serial or shared-memory, or
   uses plain TCP MPI, reproduces anywhere; one that needs IB or CUDA does not. This aligns with
   §8.2 routing FP64 work to CPU anyway.
3. **Record the architecture.** The stack ships multiple architectures (`x86-64-v3`,
   `x86-64-v4`); `env.json` must record which was used, since a reviewer on different hardware
   gets a different build.

Practical note for reviewers: a cold CVMFS cache makes the first run slow. Say so in the report's
reproduction instructions rather than letting a reviewer conclude the job is hung.

One consequence remains unchanged:

1. **Two DRAC clusters sharing one CVMFS stack is a weaker test than it appears.** It does
   genuinely catch: hard-coded paths, non-determinism in the solver or in thread/rank ordering,
   unpinned module versions, scratch-layout assumptions, and uninitialised-memory bugs that
   happen to be benign on one machine. It does **not** test stack independence — the same
   compiler, MPI and library builds come down from CVMFS at both sites, so a bug in the stack
   itself reproduces perfectly and silently.

   **Recommendation (cheap, large payoff):** vary exactly one axis between A and B — different
   CPU architecture, or a different compiler/MPI toolchain for the same solver version. One
   varied axis turns "the script is portable" into "the result is not an artifact of this
   build". Record the varied axis in `env.json` so the report can state precisely what the
   revalidation did and did not establish.

**Report wording:** "Independently re-run on <site A> and <site B> (job IDs …, CVMFS stack …,
varied axis: …). Internal replication, not external peer review." That claim is accurate, is
more than most published computational work carries, and does not overstate.

### 11.15 Paper directory contract and the report template — amends §3.1, §7.1, sub-plan `06`

**Directory contents at completion** (Zone 1, working): source PDF, source OCR Markdown,
`source.json` (NASA provenance — see below), `README.md` (the seeder's reasoning and the
review of it), job and `sbatch` scripts *including the module loads*, extracted tables, test
definitions and results, `results/`, `evidence/`, `record.json`, and the templated report.

**What is published (Zone 2, public):** everything except the PDF directory, which is
`.gitignore`d. The OCR Markdown is small and goes in git. The CI gate in sub-plan `06` must
**fail closed on an accidentally committed PDF or any large binary** — a `.gitignore` alone is
not a control, because one `git add -f` or a mis-scoped `git add -A` defeats it.

**`source.json` per paper** — the NASA provenance file, validated like any other artifact:

| Field | Purpose |
|---|---|
| `ntrs_id`, `citation_url` | `ntrs.nasa.gov/citations/<id>` — the publisher-sanctioned pointer (§11.5) |
| `download_url` | `ntrs.nasa.gov/api/citations/<id>/downloads/<id>.pdf` |
| `sha256`, `bytes`, `page_count` | Proves the reviewer holds the bytes we processed |
| `retrieved_at` | When we fetched it |
| `attribution` | "Data provided by NASA Scientific and Technical Information Program" |
| `rights_note` | Cover-page markings parsed in §4.1, incl. declassification status |

`check_paper.py` resolves `citation_url` and verifies `sha256` against the local PDF before a
report is eligible to publish. A dead or mismatched source link fails the gate.

**GitHub Pages carries the reports**, generated from `record.json` (§11.10), with the rejects
published alongside so the denominator stays visible.

#### Report template — a caution and a different shape

The stated intent is "a massive template with every possible part in it", a prompt per section,
and possibly an MCP that adds and removes sections. The first and third parts of that are
risky in a specific way, and the risk is the same one §1.2 and §11.8 exist to prevent:

- **A template containing every possible section invites a model to fill sections that do not
  apply.** A `Discrepancy` heading sitting in the skeleton is a standing invitation to produce
  a discrepancy. This is the most reliable way to generate confident, well-formatted,
  unsupported prose.
- **An MCP that lets the model add or remove sections hands section selection to the model.**
  A model that can add a `Discrepancy` section can decide it has a discrepancy — which is
  exactly the judgment the physics gates and R6 are supposed to own.

**Recommended shape instead — conditional assembly, selected by code:**

1. A **small required core** every report has: source and provenance, the pre-registered card,
   method, what was run where, results, verdict, limitations.
2. A **library of optional sections**, each with a machine-checkable precondition evaluated
   from `record.json` / `claims.json` / `gates.json` — not from a model's opinion. E.g. the
   grid-convergence section renders only when ≥3 refinement levels exist; the discrepancy
   section only when a claim carries verdict `Refined-Discrepancy` *and* the physics gates
   passed; the digitization section only when a figure-derived value is actually cited.
3. **A prompt per section is a good idea** — keep that. Each section's prompt sees only its own
   inputs, which also preserves the split-phase isolation in §4.2.1.
4. Section selection is therefore **deterministic and auditable**: the same record always yields
   the same section set, and the renderer can explain why each section is present or absent.

If an MCP is wanted, scope it to *rendering* — give the model a tool that reports which
sections the record has made eligible, and lets it draft within them. Never a tool that
changes eligibility.

This keeps the one rule that matters from §11.10: **no number appears in prose unless it is a
template substitution with a pointer into `evidence/`.** A freely-editable section list breaks
that guarantee at the structural level, before any number is even written.

### 11.16 Report assembly: section library + gated MCP — decided, supersedes the caution in §11.15

Agreed design, combining the comprehensive template with the eligibility guarantee:

**A. Build the full section library.** A large catalogue covering every section these review
reports might need, since reports will differ substantially from each other. Each section is a
directory, not a heading in one monolithic file:

```
templates/sections/<section-id>/
  meta.yaml      # id, title, order, requires (precondition expression), fill-once vs repeatable
  prompt.md      # the drafting instruction for THIS section only
  skeleton.md    # the substitution skeleton; every number is a {{placeholder}}
```

**B. Three section classes, by who decides:**

| Class | Who adds it | Examples |
|---|---|---|
| **Fixed** — always present, pre-filled by code, never model-chosen | Renderer | Attribution (operators per site), model/provider versions, validated NASA source block (§11.15), compute environment incl. architecture, summary scaffold, results tables, verdict, provenance footer |
| **Gated** — eligible only when its precondition evaluates true | MCP, after the gate check | Discrepancy, grid convergence, figure digitization, extension/sweep, sensitivity, unverifiable-reason |
| **Free** — always addable, carries no claim | MCP, freely | Background on the original work, method narrative, related reports, limitations, notes for future re-scan |

**C. The MCP contract.** Start from a blank report. The agent may:

- `list_sections()` → every section in the library with its title, class, and — for gated
  sections — **whether its precondition currently evaluates true, and why or why not**.
- `add_section(id)` → appends it, **but refuses with the failed precondition** if the section is
  gated and not eligible. The refusal is the point: a model that asks for a discrepancy section
  on a paper with no recorded discrepancy gets told exactly which gate said no.
- `remove_section(id)` → permitted for free sections only. **Fixed sections cannot be removed and
  gated sections cannot be removed once their precondition is true** — a real discrepancy cannot
  be dropped by deciding not to mention it.
- `fill_section(id, …)` → drafts within that section's skeleton, seeing only that section's
  inputs (preserving §4.2.1 isolation).

Preconditions are expressions over `record.json` / `claims.json` / `gates.json` only — never a
model's opinion. Examples: discrepancy requires `any(claim.verdict == "Refined-Discrepancy")`
**and** `gates.all_passed`; grid convergence requires `len(refinement_levels) >= 3`;
digitization requires `any(input.source == "figure")`.

**D. Why this satisfies both goals.** Every report looks the same and follows the same
instruction set, because the fixed sections and ordering come from code. The agent can compose
the variable middle. And a section making a claim can only appear once the evidence for it
exists. The MCP is a *gate with a catalogue*, not a free section editor.

**E. Test it.** The section library is the most testable part of the system: for a given
`record.json`, the eligible set is deterministic. Phase 1 should include fixtures asserting that
a clean replication cannot produce a discrepancy section, that a 2-level run cannot produce a
grid-convergence section, and that a figure-free paper cannot produce a digitization section.

### 11.17 Re-review: gaps still open before implementation

A deliberate second pass over everything discussed, looking for what is *not* covered anywhere
in §1–§11 or the research notes. Ordered by how expensive they are to fix after work starts.

**1. Revalidation has no pass criterion.** §11.14 says results must match "within tolerance" but
no tolerance is defined. Two runs on different architectures will differ in the last digits, and
an iterative or chaotic solver may differ much earlier. Without a declared comparison metric per
solver tier, the revalidation step cannot pass or fail — it can only be argued about. **Needs:
a per-tier comparison spec (which quantities, relative or absolute, what epsilon, what to do
about non-deterministic reductions) committed before the first revalidation run.** This is the
largest hole in the design as it stands.

**2. No stated action when the two clusters disagree.** §4.3 escalates R5 disagreement to a
human; §11.14 says nothing about a revalidation mismatch. Is the paper blocked, published with a
mismatch note, or re-run a third time? Define it, or the first mismatch becomes an ad-hoc
decision made under pressure.

**3. The agentic path is not reproducible, and the plan should say so.** The science is
reproducible — that is what §11.14 buys. But the models that wrote the plan, the card and the
report will not exist in their current form in two years, and no amount of version recording
changes that. **State plainly: the solver path is reproducible, the agentic path is replayable
only in outline, and this is acceptable precisely because the physics gates are deterministic
and the evidence is pinned.** Better to assert this than to have a reviewer notice it first.

**4. Output licensing is undeclared.** Zenodo deposit requires a license choice, and it is
effectively irrevocable once DOIs are minted. Reports (text), derived data (tables, digitized
curves) and code may want different licenses. US federal works are generally not copyrightable,
but our derived artifacts are ours. **Decide before the first deposit, not at deposit time.**

**5. Authorship and accountability are unresolved.** §11.10 raised it; it is still open, and it
now has a concrete shape from discussion: per-site operator attribution, with the system named as
an instrument. Still needed: who is the accountable author of record, what institutional
affiliation is used (this requires University sign-off, not just a decision here), and **who
retracts a report found to be wrong**. A published DOI with no named responsible party is a
liability.

**6. OCR re-generation invalidates derived artifacts.** `REVIEW_FINDINGS.md` notes that an OCR
correction invalidates derived spans, crops and cases. `record.json` must pin the OCR producer
version and the `.md` hash, and `check_paper.py` must fail when the pinned OCR no longer matches
the corpus index. Otherwise an upstream fix silently falsifies published reports.

**7. The human-gate queue arithmetic still does not close.** `QUESTIONS.md` Q4 caps pending human
review at ~10; the aspiration is ~100 reanalyses/month. Even if only discrepancy and extension
claims are gated, that is plausibly 10–30 per month needing a human. **Either the cap rises, the
intake rate falls, or a second reviewer is recruited — and that is a staffing question, not an
architecture one.** It should be answered before scale-out, not discovered at it.

**8. No per-paper resource budget.** §4.2.5 caps submissions per tick and retries per stage, but
nothing caps total cost for one paper across all stages and attempts. A pathological paper can
consume unbounded core-hours and tokens across repeated builds. **Add a per-paper budget in
`state.json` — core-hours, GPU-hours, tokens — checked before each stage, which when exceeded
parks the paper for human review rather than failing it.**

**9. Allocation authorization is assumed, not recorded.** This runs on a national cluster under
PAICE/DRAC. §4.2.5's good-citizenship rules are necessary but not sufficient: sustained
unattended use at scale needs explicit allocation approval and a named project, and operating
the cluster is not the same as being authorized to consume it this way. Record the allocation
under which this runs, and the approval, in the repo. Given that outputs will carry institutional
affiliation (gap 5), this and the attribution question should be settled together.

**10. Seeder is a single point of failure.** Loop 1 is deliberately single-writer on one cluster
(§4.1). If that site is down the queue stops growing. Low severity — the queue is deep — but
worth a line saying so rather than discovering it during an outage.

**11. Channel B yield is still unmeasured.** Carried forward and unchanged: it determines whether
gap 7 is survivable. This remains the single most important number to obtain before building.

**12. Audit script needs size buckets.** Carried forward: the count of PDFs over 100 MB is still
unknown (§11.5).

**Of these, three change the architecture and should be settled first: gap 1 (revalidation
tolerance), gap 7 with gap 11 (queue arithmetic and Channel B yield), and gap 5 (authorship and
affiliation, because it gates publication entirely).** The rest can be resolved during Phase 0–1
without rework.

### 11.18 Aleph verified against the live gateway — amends §5.1, §6, §11.3

Full findings in [`research/ALEPH_API_SURFACE.md`](./research/ALEPH_API_SURFACE.md); tooling in
[`tools/`](./tools/README.md) (`aleph.py` for models/ask/panel, `aleph_probe.py` for measurement).
Verified by authenticated calls, not inference from docs.

#### Retraction: §11.3's retrieval argument no longer holds

Three always-on chat models carry a **524,288-token context** (`qwen4-35b-a3b`, `qwen38-27b`,
`Qwen4-35B-A3B-abliterated`); `gemma-4-31b` has 262,144. Measured against the corpus
(9.56 G characters / 6,870,260 pages ≈ **348 tokens/page**), a 512K window holds ~1,500 pages:

| | Pages | Tokens | Fits? |
|---|---:|---:|---|
| median | 35 | 12K | yes |
| p95 | 261 | 91K | yes |
| p99 | 534 | 186K | yes |
| max | 3,580 | 1,245K | no |

**Over 99% of the corpus fits whole in context**, including the ~19,500 documents §11.3 said
needed retrieval. Those need a long-context model, which is already running. Retrieval drops from
prerequisite to optimisation — still useful for *cross-paper* lookups ("airfoil coordinates from
Ref. 3") and cost, but not required. `bge-m3` (75 ms on an L40S) and `bge-reranker-v2-m3` are
served if wanted. **This does not touch §11.1:** missing tables are a parsing problem, not a
retrieval one, and remain the real gap.

#### Hard limits on the async task API — constrains §4.1

| Limit | Value | Consequence |
|---|---|---|
| `max_pages_per_pdf` | **500** | The 1,159 documents over 500 pages cannot be submitted whole — independently forces the splitter in §11.6 |
| `retention_hours` | **24** | **Task results are deleted after a day.** The tick job must collect within 24 h or the work is lost — this bounds tick cadence |
| `max_active_tasks_per_user` | 10 | Per-user concurrency cap; multi-operator attribution (§11.15) also raises throughput |
| `max_files_per_task` | 200 | Loop 1 over 96,321 docs is ≥482 tasks |
| `timeout_seconds` | 3600 | One hour per task |

`loop_mode: "pdf_pages"` exists for per-page PDF work and `continue_on_item_error` defaults true
with per-item failures in `error.log` — the right shape for Loop 1. `glm-ocr` is currently the
**only** task-enabled model.

#### `/v1/capacity` is the back-off signal

Returns live per-GPU reservation state (node, UUID, reserved vs total bytes, shares) with an
`age_seconds` and an `advisory` flag. This closes the open item in `research/STAGE_SPEC.md` §7 and
gives §4.2.5's good-citizenship rules a concrete inference-side mechanism to match the Slurm-side
caps.

#### The truncation trap — affects every review gate

Reasoning models default to `reasoning_effort: "high"` and **the output budget covers the thinking
as well as the answer**. A request can spend its whole budget reasoning and return an empty string
with HTTP **200** and `finish_reason: "length"`. A first probe run scored `gpt-oss-120b` and
`gpt-oss-20b` as *wrong*; they had returned nothing at all.

**Every R-gate runner and `check_paper.py` must check `finish_reason`/`stop_reason` and treat
`length` as incomplete, never as a verdict.** Use `reasoning_effort: "none"` for extraction and
scoring; reserve `high`/`xhigh` for genuine reasoning with a large budget.

#### Model aliasing is real, and it silently breaks §4.3

`qwen25-vl-72b`'s own card states it is *"served by qwen25-vl-72b-awq"*. Two nominally distinct
reviewers resolving to one backing model satisfies `reviewer.family != author.family` on paper
while violating it in fact. **Verify distinctness at the gateway, from the `served_by` field in
each response, not from model names.** `tools/aleph.py panel` warns when panel members share a
`served_by`.

#### Measured capability, and where these models belong

14 ready chat models all responded; **12 of 14** got a checkable arithmetic question right (only
`tiny-aya-global` and `tinyllama-1-1b` failed — a useful negative control). `gpt-oss-120b` is
fastest at ~70 tok/s. Some models showed 16–53 s first-call latency despite reporting `ready`, so
warm-up persists past the readiness flag.

Routing guidance for §6:

| Use | Models | Why |
|---|---|---|
| Loop 1 triage, plan swarm (§11.7), R1–R7 review | Aleph open models | Cheap, wide, and genuinely multi-family — which is what review isolation requires |
| Solver authoring (Stage 5), final interpretation (R6) | Strongest available model | Highest-consequence reasoning |
| **Any numeric judgement** | **None — code only** | The physics gates (§8.3) and the two-track extraction gate (§5.3) own this. No model verdict substitutes |

The division is the project's own thesis applied to itself: the AI drives, the solvers do the
science, and the numbers are checked by code.

#### First panel run — three independent confirmations of gap 1

Asked `qwen35-122b`, `gpt-oss-120b` and `qwen38-27b`, in isolation, for the strongest objection to
calling a same-stack two-cluster rerun "independent revalidation". All three independently
identified **common-mode failure through the shared CVMFS stack**, and each proposed a variant of
the same remedy (different compiler, different stack snapshot, differing binary hashes). That is
three independent confirmations of §11.14's caution and §11.17 gap 1, and a working demonstration
that cheap open models are useful for review here.

#### Operator note

`GET /metrics` and `/readyz` answer **without authentication**, exposing all 109 model names and
per-model usage counters across 17 metric families. No credentials or user data, and much is
public anyway — but it discloses what is served and how much traffic each model takes. Worth a
deliberate decision rather than a default. Separately, the gateway's `/openapi.json` declares no
`securitySchemes`, so generated clients will omit auth and fail confusingly.
