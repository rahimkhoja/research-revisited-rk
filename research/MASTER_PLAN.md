# Master Plan — AI Computational Peer Review

Read [the implementation review](REVIEW_FINDINGS.md) alongside this original plan; it qualifies the OCR coverage, citation and convergence assumptions. For worker dispatch and leases, see the [coordination design](../references/design-chats/07-2026-12-24-github-coordination-and-prior-art.md).

*Simple, phased build plan. Companion prior-art appendix: [`RESEARCH.md`](./RESEARCH.md).*

**One-line goal:** turn ~96,000 OCR'd 1950–1980 NASA/NACA reports into an open,
machine-verified **computational audit** of the pre-CFD era, using real solvers on HPC,
where new results ("diamonds") emerge from honest verification rather than being hunted.

## Guiding rules
1. **Audit first, diamonds emerge.** Verdicts: Confirmed / Refined-Discrepancy / Extended /
   Unverifiable. Every paper produces a defensible artifact.
2. **Prove on 5–10 papers before scaling.** Reuse the already-proven per-paper recipe
   ([per-paper process](../references/example-using-agenticai/naca-papers/PROCESS.md)); do not invent a new agent.
3. **Physics before prose.** Programmatic gates on raw solver output are computed and
   *immutable* before any LLM reviewer sees the case.
4. **Human gate** before any external push. **Never stop or alter the OCR campaign.**

## Pipeline

```
Harvest (done) → OCR (nearly done)
 → Loop 1 / Scan 1: two-channel filter over OCR markdown → candidate registry + parking lot
 → Grounded evidence: page crops + stable locators (MinerU-class) + plot digitization
 → Loop 2: multi-cluster workers claim work via git → real solvers on Slurm/CVMFS
 → Physics-gated AI Peer Review (automated checks → independent LLM reviewers)
 → verdict + per-paper bundle committed to git (human-gated publish)
```

## Phase 0 — Finish OCR

Let the last 1975/1976 shards drain; one final `--accept-partial` sweep for deferrals.
Output: 96,321/96,321 markdown docs. *Leave the running campaign completely alone.*

## Phase 1 — Loop 1 / Scan 1 (CPU-only, single pass over ~6 GB)

- `scan1_filter.py` — strip CASI disclaimer pages, QC blank/VLM-filler pages, parse the
  `<!-- p=N -->` markers already present in every OCR file, extract p=1 title. Skip REPRINT.
- **Two channels (measured necessity):** (A) explicit compute-limit language; (B)
  equation/table-dense analytic work with no experimental-apparatus language. Channel A
  peaks 1965–1975; pre-1958 NACA papers almost never use computing vocabulary — a
  keyword-only filter would erase the oldest, richest slice.
- Aleph LLM triage on the ~6,430 regex hits (and a sample of channel B) with a fixed rubric
  to reject hardware/manufacturing noise; coarse OpenAlex novelty check as **recall-oriented
  triage only, not a precision filter**.
- Output: `candidates.jsonl` (~3–4k), `parking_lot.jsonl`, classification status from p=1
  (some NACA docs carry declassified markings → route ambiguous ones to human review).

## Phase 2 — Grounded evidence (pilot only)

- **Strict two-track division:** PDF → **geometry only** (page/cell/figure boxes);
  **GLM-OCR markdown is the sole textual/LaTeX authority**. Join by `page + bbox`. Never let
  a second OCR engine's transcription enter the indexed content — that re-introduces an
  unvalidated second source of numbers.
- Geometry layer: prefer **Docling** (MIT, explicit bboxes) or **PaddleOCR
  PP-StructureV3** (four-corner regions, skew/warp correction, explicitly names "old
  documents", cell-level coordinates) over RAGFlow DeepDoc (CPU-only, modern-doc-trained,
  no peer-reviewed accuracy evaluation). MinerU's stable page/block locators are a useful
  citation key. **Defer the off-cluster RAGFlow Docker stack** until a pilot proves
  page-level grounding is insufficient.
- **Numeric extraction is its own gate**, not a RAG answer: page-bounded context only;
  every value must be a verbatim substring of the retrieved span; emit structured JSON
  `{value, unit, raw_string, page, bbox, confidence, crop_sha256}`; dual-engine agreement
  check; physics sanity post-filter (units, dimensionless ranges, monotonicity); human
  adjudication only for low-confidence/disagreeing fields. RAGFlow's chunk-level
  `positions` do **not** satisfy this.
- Digitize load-bearing vintage plots: **DePlot**-style chart→table for a first pass, then
  **WebPlotDigitizer** with human axis calibration for the few curves used as CFD
  baselines. Budget human-in-loop; do not fully automate hand-drawn/log-axis plots.
- **Build a small gold set before trusting any number:** ~200 hand-labeled table cells +
  ~30 digitized curves from our own 1950s pages; score **numeric exact-match rate** plus
  TEDS (tables) / CDM (formulas) / CER. Templates: **olmOCR-Bench** (old scans / old scans
  math) and **OmniDocBench** (whose leaderboard already includes GLM-OCR). No published
  benchmark exists for numeric fidelity in typewriter-era technical tables.

## Phase 3 — Loop 2 (multi-cluster, git-centralized)

- **Canonical bundle** = `PROCESS.md` contract: `pdf/ ocr/ sim/ sbatch/ results/ logs/
  ai-report/ evidence/ env.json`, keyed by `doc_id`.
- **Conflict-free git protocol** (no central scheduler): Scan 1 writes one immutable
  `work/<doc_id>.json` per doc; workers create `claims/<doc_id>.claim` leases with
  `cluster/jobid/lease_until`; stale leases are reclaimable; each worker writes **only** to
  `papers/<doc_id>/` then commits via `git pull --rebase && git push` with bounded retries.
  Unique paths ⇒ no merge conflicts ⇒ "different dirs" as the user proposed.
- **HTTPS git only** (SSH/raw TCP git is blocked on compute nodes; `github.com` is
  allowlisted via the site proxy). Shallow/sparse clone of `work/` + the owned dir.
- **Corpus never enters git.** ~6 GB OCR text staged once per participating cluster via
  **Globus** (Alliance-confirmed sharing) or HF dataset once a WRITE token exists; the 1 TB
  raw PDF set stays on Vulcan project space. The initial OCR pass stays single-cluster, as
  the user anticipated.
- Solver ladder: SciPy/NumPy analytic first (proven ×2) → `SU2 8.4.0`, `OpenFOAM v2406`,
  `Gmsh 4.13.1` for real CFD → Apptainer/Python FEM for structures. Always `module spider`
  at runtime; record `env.json` (cluster, module versions, job id, source sha256, Aleph
  model/prompt version) for cross-cluster reproducibility.
- **Baseline-match gate, fail-closed**: numeric target from the paper's table or digitized
  plot, tolerance expressed as an uncertainty band (paper precision + our discretization
  error), not a magic epsilon. No target → `Unverifiable` with a reason code.
- Extension run + 2-level refinement with reported GCI; auto-written `RESULTS.md`, CSVs,
  figures; **log all attempts including failures**; case-template library `templates/`
  shared through the same repo (the flywheel now spans all clusters).
- **CI as the physics gate**: repo-side validator runs automated checks on each pushed
  bundle (artifact completeness, convergence deltas, no secrets/large files) and labels it;
  reviewers grade only CI-passed bundles. Generation and verification stay separated.

## Phase 4 — Physics-gated AI Peer Review

- Automated gates, all must pass, computed from raw solver output **before** any LLM:
  1. Solver code verification (textbook known-answer case, once per template; MMS where apt)
  2. Baseline-match within the uncertainty band
  3. Residual/iteration convergence + 2-level refinement stability with reported GCI
  4. Conservation / invariant / independent sanity check
  5. Artifact completeness + provenance (inputs, logs incl. failures, `env.json`, sha256)
- Only then: **independent parallel** Aleph reviewers (no shared discussion — avoids
  herding/leniency), structured rubric, disclosure metadata, bounded revise loop (≤3).
- Every numeric claim resolves to a page/equation citation with an **entailment check**
  ("does the cited report actually state this number?"). Verdict → `ai-report/<id>.md`.
- `Unverifiable` is a first-class output with reason codes: `ocr-illegible`,
  `missing-geometry`, `missing-BC`, `solver-divergence`, `environment-failure`,
  `no-baseline-target`.

## Phase 5 — Publish / archive (human-gated)

Commit per-paper bundles to git; optional HF dataset (OCR text + reviewed subset) once a
WRITE token exists. Human approves every external push. Scale only after Phases 1–4 work
end-to-end on 5–10 papers; only then consider OSTI/NIST/DTIC harvests.

## Verification (how we know the loop works)

1. `candidates.jsonl` ≈ measured census (strict floor ~6,430 hits; ~3–4k after triage);
   manual audit of 50 accepted + 50 rejected; **both channels must yield 1950–1959 docs**.
2. For 10 candidates, every solver number resolves to a page anchor + PDF crop; zero
   uncited numbers.
3. **Regression test:** re-run the two already-solved papers (`NTRS-19930092040`,
   `NTRS-19930082992`) through the automated gates and reproduce their published results.
4. Then 3–8 new papers from `PROCESS.md`'s 13-paper queue (start with
   `NTRS-19930092073`, the recommended DDE case). **Fail-closed tests:** inject a wrong BC
   and a non-converged run; gates must reject both. A green exit code must never yield a verdict.
5. Two independent reviewer passes per paper; disagreement rate recorded; every
   Extended/Refined claim cites a numeric delta with a convergence bound.
