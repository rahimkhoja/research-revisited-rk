# Research Appendix — AI Computational Peer Review

*Prior art, local measurements, and design lessons behind [`MASTER_PLAN.md`](./MASTER_PLAN.md).
Compiled 2026-12-16 from a research deep dive. Reliability notes are inline; `~` marks
claims from search summaries that should be re-verified before quoting, `†` marks secondary
sources.*

## A. Local assets & measurements (verified read-only)

- Corpus: 96,321 manifest docs; CONTRACTOR_REPORT 44,526 + OTHER 26,511 = 74%; REPRINT
  only 711. OCR text totals **~6 GB** → Loop 1 is one cheap pass, no RAG needed at that stage.
- OCR markdown carries `<!-- p=N -->` page markers in every file → free citation anchors.
  Boilerplate: multi-page CASI "General Disclaimer" fronts, and VLM filler on blank pages
  ("The image provided is currently empty…") → need QC stripping. Tables often don't
  survive GLM-OCR (documented in `PROCESS.md`) → two-track grounding is necessary.
- **Full-corpus strict compute-limit census:** 1950–1960 → 325/8,482 (3.8%);
  1961–1970 → 2,552/36,778 (6.9%); 1971–1980 → 3,553/~50,983 (7.0%); total ~6,430 (6.7%).
- **"Digital computer" vocabulary:** 1955 → 23/873 (2.6%); 1965 → 690/4,744 (14.5%);
  1975 → 540/5,278 (10.2%). Pre-1958 NACA slice almost never uses it.
- **Channel B viability:** 1950/1955 → 161/167 docs match analytic-title signals; 526/873
  1955 docs contain table markers. Two-channel design is measurable, not speculative.
- **Most important local asset:** [reference cases](../references/example-using-agenticai/naca-papers/) —
  `PROCESS.md` (per-paper recipe + gotchas ledger, "a green exit code is not a result"),
  13 pre-vetted short NACA papers, and 2 completed end-to-end simulations (Lessen 1950:
  recovered a missing neutral-curve branch; Pekeris 1951: found an arithmetic inconsistency
  in eq. (9), showed the energy argument is regime-specific). **This is the working Loop 2
  prototype — productize it, don't rebuild it.**
- `HANDOFF.md` flagged two open decisions (RAGFlow vs AI-review; Aleph for hosted LLM) and
  the 13-paper queue. This deep dive resolves both.

## B. Infrastructure discoveries (change the cost model)

- **Aleph** (verified via `alliance-docs` RAG API + live catalogue): Vulcan-hosted
  OpenAI/Anthropic-compatible inference gateway, `https://inference.vulcan.alliancecan.ca/v1`,
  Models include `gpt-oss-120b`, `qwen38-27b`,
  `qwen35-122b`, `vl-72b`. Data never leaves the Alliance. PoC, no SLA, shared capacity,
  some models scale to zero (cold start ~minutes). **Use Aleph for Loop 1 triage and
  adversarial review** — no commercial API, no extra GPUs. Add rate-aware backoff.
- **CVMFS solvers (verified `module spider`):** `openfoam/v2406`, `su2/8.4.0`,
  `gmsh/4.13.1`, `paraview/5.13.1`, `scipy-stack/2023b…2026b`. No native
  CalculiX/FEniCS/Elmer — structural FEA needs Apptainer or Python FEM.
  (`PROCESS.md` gotcha: `scipy-stack/2026b` requires `StdEnv/2026`, not 2023.)
- **Multi-cluster git constraint:** compute nodes have no direct internet; only HTTPS via
  the site proxy works; raw TCP/SSH git blocked; `github.com` allowlisted. → HTTPS
  remote + credential helper, shallow/sparse clones. Alliance cloud persistent VMs
  (`system-persistent-cloud`, Arbutus/Fir/Béluga; Nibi persistent-only) give RAGFlow an
  Alliance-native home. Globus sharing confirmed for cross-cluster OCR text staging.
  `api.openalex.org` reachable (HTTP 200).
- **Sensitivity gate:** sampled NACA Research Memoranda carry "CLASSIFIED DOCUMENT /
  CLASSIFICATION CHANGED TO UNCLASSIFIED" cover pages (e.g. `NTRS-19630002632`). Record
  classification status from p=1; human review before text leaves the Alliance boundary.

## C. Prior art — autonomous science agents & AI review

*Legend: ✓ verified against arXiv abstract this session; ~ from search summaries, re-check numbers.*

| System | Demonstrated | Failure → design lesson |
|---|---|---|
| ✓ [AI Scientist v1](https://arxiv.org/abs/2408.06292) ([code](https://github.com/SakanaAI/AI-Scientist)) | End-to-end idea→paper→auto-review, <$15/paper | ~fabricated citations, tables not matching code, reviewer judged by *its own* automated reviewer, loop drifted to reviewer-pleasing prose → **never let an LLM reviewer be the acceptance gate/optimization target** |
| ✓ [AI Scientist-v2](https://arxiv.org/abs/2504.08066) | Template-free tree search; 3 workshop submissions, 1 above avg human acceptance | n=3, workshop only, still VLM-reviewer-dependent → **"passed peer review" is meaningless**; use binary executable baseline-match |
| ✓ [Agent Laboratory](https://arxiv.org/abs/2501.04227) ([code](https://github.com/AMD-AI-Lab/agent-laboratory)) | 84% cheaper; **human Co-Pilot beats full autonomy** | weak baselines, brittle long-horizon execution → **explicit human approval at phase boundaries** |
| ✓ [PaperQA2](https://arxiv.org/abs/2409.13740) ([code](https://github.com/Future-House/paper-qa)) | Superhuman lit QA; **2.34±1.99 contradictions/paper, 70% expert-validated** | ~30% false positives → **the closest precedent to "diamonds" is a discrepancy finder, not a discovery finder**; adjudicate every flagged delta |
| ✓ [Google AI co-scientist](https://arxiv.org/abs/2502.18864) | Multi-agent hypothesis tournament, in-vitro AML validation | small scale, humans ran the lab → **ranking (and OpenAlex) is triage, never evidence** |
| ✓ [STORM](https://arxiv.org/abs/2402.14207) | +25% outline organization | abstract names **"source bias transfer" + "over-association of unrelated facts"** → need page/equation-level provenance + **entailment check** |
| ~ [PaperBench](https://arxiv.org/abs/2504.01848) | 20 ICML papers, 8,316 rubric tasks; best agent **21.0%** vs ~41.4% human PhD | ~80% replication failure, LLM-judge grading → **strongest support for baseline-match**; binary executable rubric items |
| ~ [CORE-Bench](https://arxiv.org/abs/2409.11363) | 270 tasks/90 papers; 60% Easy, ~20% Hard | **environment/dependency setup is the dominant failure** → pin modules, solver builds, container digests (critical for multi-cluster) |
| ~ [MLE-bench](https://arxiv.org/abs/2410.07095) | 75 Kaggle comps; ~16.9% medal at 24h/8 attempts | gains come from pass@k → **multiple attempts against one fixed baseline; log ALL failures** |
| ~ [RE-Bench](https://arxiv.org/abs/2411.15114) | agents ~4× human at 2h, humans ahead at 8h | short-horizon speed only → **time-boxed bounded Slurm jobs, no open-ended discovery loop** |
| ~ [AgentReview](https://arxiv.org/abs/2406.12708) | simulates author/reviewer/AC | prestige bias, leniency, **herding in discussion** → **independent parallel reviewers, no shared discussion** |
| ~ [A-Lab](https://www.nature.com/articles/s41586-023-06734-w) / [Coscientist](https://www.nature.com/articles/s41586-023-06792-0) | 41/58 compounds in 17 days; GPT-4 lab automation | A-Lab graded predictions with the same proxy used to generate them → **a loop that self-validates confirms itself**; gate must be independent of generator AND reviewer |
| ~ ICLR 2025 covert AI-review experiment (Nature news, URL unconfirmed) | LLM reviews injected into live cycle | ethics backlash; fluent but generic/lenient → **log every LLM contribution with disclosure metadata** |

**Gap finding:** no mature production system maps arbitrary paper claims → executable
artifacts → claim-level verdicts. The field splits into reproduction benchmarks (grade
agents), textual claim verification (never executes code), and artifact replay (human-run).
**The novel contribution is the combination** — archival claim → grounded extraction →
executable re-simulation → programmatic physics gate → structured verdict — with
`Unverifiable` as a first-class, reason-coded output. Position against PaperBench/CORE-Bench.

**Framing verdict:** evidence strongly supports **"audit first, diamonds emerge"** over
"discovery finder" — generation is cheap, verification is the unsolved bottleneck, LLM
judging actively corrupts it. Agents *do* excel on bounded tasks with a programmatic oracle
(RE-Bench, MLE-bench pass@k, PaperQA2) — exactly what the baseline-match gate provides.
**Cautions:** (1) novelty/LLM filters are the weakest links → recall-oriented triage with a
generous shortlist, not precision filters; (2) the 4-verdict taxonomy only works if the
physics gate is computed from raw residuals/conservation and immutable before LLM review.

## D. Prior art — document intelligence

*Reliability note: several WebSearch calls in this environment returned synthesized results;
claims below were anchored on direct WebFetch of primary GitHub/arXiv pages. Items marked †
rest on secondary sources and should be re-verified before quoting. **No dedicated
RAGFlow/DeepDoc peer-reviewed accuracy paper was found — that absence is itself a finding.***
(Also: arXiv:2408.02637 is a command-line obfuscation paper, not RAGFlow.)*

- **[RAGFlow](https://github.com/infiniflow/ragflow)** (Apache-2.0, [docs](https://ragflow.io/docs/dev/)):
  "Grounded citations with reduced hallucinations"; DeepDoc = YOLO-style layout + OCR +
  table structure recognition, **CPU inference only** in the 1.0 release; Docker ≥24,
  Compose ≥v2.26 + ES/Infinity, MySQL, MinIO, Redis.
  **Critical limitation:** citations carry a `positions` array (page + bbox) from the DeepDoc
  PDF parser, but **granularity is chunk-level, not sentence/cell-level**; boxes are
  PDF-parser-only, with known Y-origin/scale misalignment and overlapping boxes. A "cited
  exact crop" therefore does **not** verify that the number in the answer equals the number
  in the image. † Community reports: reading-order breakage on skewed scanned pages,
  axis-aligned boxes only (bad for rotated tables), TSR failures on borderless/merged-cell/
  wide/multi-page tables and low-DPI scans. **Verdict: two-track design is correct, with one
  correction** — PDF is a *geometry-only* source (page/table-cell/figure boxes), GLM-OCR
  markdown is the *sole* text/LaTeX authority, joined by `page+bbox`; DeepDoc's own OCR/TSR
  text must never enter the indexed content.
- **[Docling](https://github.com/docling-project/docling)** (IBM → LF AI & Data, **MIT**):
  unified `DoclingDocument` with page numbers, bboxes, reading order; DocLayNet/RT-DETR
  layout, **TableFormer** (borderless-table trained), pluggable OCR, `docling-serve` + MCP,
  air-gapped execution. **Strongest geometry-track candidate** — better provenance than
  DeepDoc without a CPU-only general-purpose OCR in the loop.
- **[PaddleOCR / PP-StructureV3](https://github.com/PaddlePaddle/PaddleOCR)** (Apache-2.0):
  PP-DocLayoutV4 handles **four-corner regions**, page-warp/skew/illumination correction,
  explicitly names "tables, **old documents**, rare symbols"; emits **cell-level**
  coordinates. Best of the surveyed tools for faded, skewed, hand-ruled wind-tunnel tables —
  use as a geometric cross-check and cell-bbox source.
- **[MinerU](https://github.com/opendatalab/MinerU)**: scanned PDFs, tables, formulas;
  **stable locators** `doc:{id}/tier:{t}/page:{n}/block:{n}`; auto-falls back to a layout
  model on ~7% difficult pages; DocLayout-YOLO + UniMERNet LaTeX + RapidTable/TableMaster.
  License now a "MinerU Open Source License" (Apache-2.0-based with extra conditions;
  older 1.x was AGPL-3.0 †) — check bundled model weights. Good citation keys, but its
  layout/TSR models are also modern-doc-trained.
- **[olmOCR](https://github.com/allenai/olmocr)** / **[olmOCR-Bench](https://arxiv.org/abs/2502.18443)**
  (Allen AI, Apache-2.0): 7B VLM trained on 260k pages incl. "poor quality scans";
  **document anchoring** (page image + extracted text with coordinates). Bench = ~1,400
  PDFs / ~7,000 unit tests with explicit **"Old scans", "Old scans math", "Tables"**
  categories. Closest published harness to our corpus.
- **[OmniDocBench](https://github.com/opendatalab/OmniDocBench)** (OpenDataLab, Apache-2.0):
  1,651 PDFs, 10 doc types, TEDS (tables) / CDM (formulas) / CER / layout mAP metrics,
  has a "blurry/fuzzy scan" attribute, and **its leaderboard already evaluates GLM-OCR** —
  our exact OCR engine — alongside MinerU, olmOCR, Docling, PaddleOCR-VL, Nougat, Mathpix.
  **Action: reproduce TEDS/CDM on a hand-labeled sample of our own 1950s pages.**
- **[Nougat](https://github.com/facebookresearch/nougat)** ([arXiv:2308.13418](https://arxiv.org/abs/2308.13418)):
  MIT code but **CC-BY-NC weights** (no commercial use); trained on clean born-digital
  arXiv/PMC; generative end-to-end → can **silently transcribe/hallucinate numbers**.
  Archetype of what to avoid as a sole authority. **[GOT-OCR 2.0](https://github.com/Ucas-HaoranWei/GOT-OCR2.0)**
  similar (non-commercial data license, no batch multi-page inference).
- **[GROBID](https://github.com/kermitt2/grobid)** (Apache-2.0, production since 2011,
  used in S2ORC): TEI reference-string parsing + citation callouts + PDF coordinates.
  **But** trained on modern STM/PMC; NACA/NASA reports use agency report numbers, no DOIs,
  footnote styles. Use a **(report-number, page) tuple** — NACA TN/RM/TR numbering — as the
  cross-document join, not parsed bibliographic strings or DOI matching.
- **TSR evaluation gap:** TableBank, PubTabNet (TEDS), FinTabNet, PubTables-1M are all
  **born-digital renders with zero scan artifacts**; the only historical/archival set is
  † cTDaR / ICDAR 2019 Track B (~600 images), tiny. **No large eval set exists for 1950s
  technical-report tables** → assume TSR output on this corpus is unverified; build our own.
- **Equation OCR risk:** silent symbol substitution (`C_L` vs `C_l`, subscript loss,
  `×10⁻³` → `×10³`) invisibly corrupts simulation parameters. Store the LaTeX string
  **and** its source crop; re-render and visually compare before trusting a parameter.
- **Plot digitization:** [WebPlotDigitizer](https://automeris.io/WebPlotDigitizer)
  (AGPL-3.0 †, validated in Drevon et al. 2017) is the de-facto baseline;
  [DePlot](https://arxiv.org/abs/2212.10505) (Google, ACL 2023) linearizes a plot into a
  table for a frozen LLM (+24% over ChartQA baseline). **No mature DL tool is specialized
  for vintage hand-drawn wind-tunnel plots** — hand-drawn curves, log axes, handwritten
  legends need human-in-the-loop calibration.
- **[ALCE](https://arxiv.org/abs/2305.14627)** — the quantified version of our central risk:
  even the best models lack **complete citation support ~50% of the time**. Prescribes
  page-bounded retrieval, verbatim span offsets for every value, structured extraction with
  per-field confidence + bbox, dual-OCR agreement, and physics sanity post-filters.
  RAGFlow's chunk-level `positions` alone does not satisfy this.

**Bottom line from this thread:** keep two-track ingestion but make the division explicit
(PDF → geometry only; OCR markdown → all text/LaTeX). The unaddressed gap in the published
literature is precisely our problem — **numeric fidelity in typewriter-era technical tables
and hand-drawn plots** — so a small hand-labeled gold set (~200 cells + 30 curves) scored
with numeric exact-match + TEDS/CDM/CER is a genuine, citable contribution in itself.

## E. Prior art — simulation credibility & provenance

*Reliability note: the third research thread was stopped after 47 min (stalled web fetches);
this section was assembled instead from direct fetches of the canonical standard pages
(NASA NPARC, W3C PROV, RO-Crate all confirmed live this session) plus well-established
V&V practice. ASME V&V 20 / AIAA GCI are standards references to look up in full before
citing precise clause numbers; the operational gates derived from them are standard.*

- **[NASA NPARC CFD V&V site](https://www.grc.nasa.gov/www/wind/valid/validation.html)** —
  canonical verification/validation cases; justifies the "known-answer case first" gate
  already in `PROCESS.md`.
- **ASME V&V 20** — validation uncertainty framework: compare simulation to experiment
  with combined numerical + experimental uncertainty → baseline tolerance as a band.
- **AIAA CFD guidelines / Grid Convergence Index (Roache)** — Richardson extrapolation
  from ≥2 grids, observed vs formal order → make the 2-level check quantitative.
- **Method of Manufactured Solutions** — solver code verification, once per template.
- **[W3C PROV](https://www.w3.org/TR/prov-overview/)**, **[RO-Crate](https://www.researchobject.org/ro-crate/)** —
  machine-readable provenance → lightweight RO-Crate-like `env.json`/`manifest.json` per
  bundle (doc_id, source sha256, solver version, job id, Aleph model/prompt, lineage).
- **Apptainer + pinned CVMFS modules** — CORE-Bench lesson makes container digests and
  version pins first-class artifacts. **Do not adopt AiiDA/Snakemake/DVC/MLflow**: the
  git claim protocol + `env.json` is sufficient across clusters.

**Minimal defensible automated check set:** (1) solver code verification (known answer),
(2) baseline-match within an uncertainty band, (3) residual convergence + 2-level
refinement with GCI, (4) conservation / independent sanity, (5) artifact completeness +
provenance, (6) only then independent parallel LLM reviewers with disclosure metadata.

## F. Improvements to the original idea (consolidated)

1. Productize the proven `PROCESS.md` pilot instead of designing a new agent.
2. **Two-channel Loop 1** — measured: keyword-only would erase the pre-1958 diamond slice.
3. Cheap page-level grounding already in the data (`<!-- p=N -->`); **defer RAGFlow**.
4. Use **Aleph** for all LLM work (in-cluster, no commercial API, no extra GPUs).
5. QC gate before Loop 1 (disclaimer pages, VLM filler, short/empty markdown).
6. Separate generation from verification; **claim→evidence ledger** with entailment checks
   and reason-coded `Unverifiable` as a first-class output.
7. **PDF → geometry only, OCR markdown → sole text/LaTeX authority**, joined by page+bbox.
   RAGFlow's chunk-level citations cannot validate a numeric cell; add a dedicated
   structured numeric-extraction gate (verbatim spans, confidence, dual-OCR agreement).
8. **Build a hand-labeled gold set** (~200 cells + 30 curves) and measure numeric exact-match
   + TEDS/CDM/CER using olmOCR-Bench / OmniDocBench templates — GLM-OCR is already on that
   leaderboard. This closes a real literature gap and calibrates the baseline-match gate.
9. Physics gates mirror `PROCESS.md`'s three bars + known-answer case; **tolerance as an
   uncertainty band**, GCI instead of an eyeball convergence check.
10. Digitize vintage plots into numeric baseline targets (DePlot first pass + WebPlotDigitizer
    human calibration); fail-closed when no target can be established.
11. **Multi-cluster git work queue** for work passes; initial OCR pass stays single-cluster
    (user's own caveat confirmed correct). HTTPS-only git, claim leases, unique result dirs.
12. Pin environments (`env.json`, re-run manifest, container digests); log all failed attempts.
13. Independent parallel reviewers, no discussion phase, full disclosure metadata.
14. Treat "audit" framing as a publication-strategy asset against AI-generated-paper skepticism;
    log all LLM contributions with disclosure metadata.
15. Sensitivity gate for declassified-marked NACA docs; human gate on all external pushes.
