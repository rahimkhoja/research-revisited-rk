# Design Notes — AI Computational Peer Review Pipeline

*Captured 2026-12-11.*

## 1. Core Framing: AI Computational Peer Review (not "Discovery Finder")
Audit 1950–1980 NASA/NACA (and later DOE/NIST/DoD) reports with modern HPC solvers:
- **Re-verify what they computed** (baseline match), and
- **Push into what they couldn't** (full-DOF, viscous/transonic RANS, flight Reynolds number, adjoint optimization, un-truncated series).

Every reviewed paper yields a useful, honest verdict instead of throwing away 90% of compute waiting for a rare eureka:
1. **Confirmed** — modern simulation matches their analytic/wind-tunnel results.
2. **Refined / Discrepancy** — their simplification broke down at the edges; quantified delta.
3. **Extended** — simulated the regime they explicitly said they couldn't compute *(where true "diamonds" emerge naturally)*.
4. **Unverifiable** — missing geometry/BCs/assumptions; documented in the **Parking Lot** so nobody wastes time later (and re-scanned when new solvers land).

## 2. Full Pipeline Flow (Two Loops + Post-Scan-1 RAGFlow)
```
Sources (NTRS 1950–1980 done; OSTI/NIST/DTIC deferred)
  → Harvest (Slurm self-chaining → orig/ PDFs + sha256 manifest.jsonl)
  → OCR (GLM-OCR via vLLM on half-GPU l40s.2:1 → ocr/ Markdown + LaTeX)
  → Loop 1 (Scan 1): keyword prefilter + LLM triage (skip REPRINTs) + OpenAlex novelty check
        ├── Not testable yet → Parking Lot (re-scan on new solvers)
        └── Survivors → RAGFlow (off-cluster): ingest PDF (DeepDoc tables/bboxes) + GLM-OCR .md
                          → Loop 2: Agentic simulation on Vulcan (Slurm + CVMFS solvers)
                                      ├── Mandatory Baseline-Match Gate
                                      ├── Extensions & Parametric Sweeps
                                      └── Case-Template Library (compounding flywheel)
                          → Physics-Gated AI Peer Review (programmatic checks → adversarial LLM review)
                          → Human-Gated Publish / Archive (git repo + HF dataset)
```

## 3. Why RAGFlow Goes *After* Scan 1
- Don't ingest ~95k raw PDFs — Scan 1 already runs cheaply on GLM-OCR `.md`. Ingest only Scan 1 survivors (hundreds to a few thousand docs) → ~50× less compute/storage.
- **Keep GLM-OCR `.md` alongside RAGFlow:** GLM-OCR excels at faded 1950s–60s scans and LaTeX; RAGFlow's DeepDoc adds **grounded table extraction + page/bbox citations** (so Loop 2 and reviewers can check exact source crops for every number) and **cross-paper retrieval** (resolving *"airfoil coordinates from Ref. 3"* against other NTRS reports already in the corpus).
- **Hosting:** RAGFlow is a Docker Compose stack (ES/Infinity, MySQL, MinIO, Redis) — cannot run on Vulcan login/compute nodes. Host off-cluster on a VM/server and query via API from Loop 2, keeping heavy solver runs on Vulcan Slurm.

## 4. Verified CVMFS Solver Stack on Vulcan (`module spider`)
- `su2/8.4.0` — compressible RANS + **adjoint shape optimization** (core for NASA/NACA aero).
- `openfoam/v2406` (`v2312`, `v2306`) — general CFD, multiphase, conjugate heat transfer.
- `gmsh/4.13.1` (`4.12.2`) — meshing geometries extracted from papers.
- `paraview/5.13.1` (`6.0.0`, `5.11.2`) — figures and diff-plots for review reports.
- Python `scipy-stack` wheelhouse — analytic re-derivations, curve digitization, orchestration.
- **Known gap:** No native `calculix`, `fenics`, or `elmer` modules — structural FEA requires an Apptainer image or Python FEM.

## 5. Pilot Sizing (600-Doc Sample, 5 Years 1956–1979, REPRINTs Excluded)
- **Strong explicit infeasibility hits:** 12.2% (73/600) → ~10–11k across ~90k non-reprint docs.
- **Diamond candidates (strong + method-locked analysis):** 5.0% (30/600) → ~4–5k docs.
- **Richest categories:** `CONTRACTOR_REPORT` (47/73), `OTHER` / NACA RMs (14/73).
- **Noise check:** ~half of raw `"not feasible"` hits are hardware/manufacturing complaints — confirms why Scan 1 needs an LLM pass over abstract+intro.
- **Poster-child hit found in sample:** `NTRS-19930084674` (flexible airplane dynamics: *"a prohibitively large number of degrees of freedom would be needed"*).

## 6. Critical Failure Modes & Guardrails
1. **Silent transcription/setup bugs creating fake "discoveries"** → **Mandatory baseline-match gate** (must reproduce at least one computed or experimental point from the paper within tolerance before claiming any extension delta).
2. **LLM review sycophancy** → **Physics-gated before prose-gated** (hard programmatic checks on solver residual convergence, 2-level mesh refinement stability, conservation laws, and baseline-match score must pass before the adversarial LLM reviewer runs).
3. **Novelty false positives** → OpenAlex is a coarse filter only; the 4-verdict model removes pressure to overclaim world-first novelty.
4. **Premature scaling** → **Stop harvesting for now.** Prove Loop 1 → RAGFlow → Loop 2 → Physics-gated Review end-to-end on **5–10 NTRS papers** before scaling or touching OSTI/NIST/DTIC.
