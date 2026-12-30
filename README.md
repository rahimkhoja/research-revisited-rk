<img src="./assets/ua_logo_green_rgb.png" alt="University of Alberta Logo" width="50%" />

# Research Revisited

[![License: BSD 3-Clause](https://img.shields.io/badge/License-BSD%203--Clause-blue.svg)](./LICENSE)
[![Python 3](https://img.shields.io/badge/Python-3-3776AB.svg)](https://www.python.org/)
[![SLURM](https://img.shields.io/badge/SLURM-Workflow-4EAA25.svg)](https://slurm.schedmd.com/)
[![Corpus 1950–1980](https://img.shields.io/badge/Corpus-1950--1980-76B900.svg)](https://ntrs.nasa.gov/)

> **Autonomous computational archaeology — re-running 1950–1980 federal research that its authors never could.**

*Built on the [University of Alberta](https://www.ualberta.ca/en/information-services-and-technology/research-computing/index.html)/[Alberta Machine Intelligence Institute](https://www.amii.ca/) Vulcan Cluster*

**Maintained by:** Rahim Khoja ([khoja1@ualberta.ca](mailto:khoja1@ualberta.ca))

---

## 📖 Description

**Research Revisited** is an autonomous pipeline that harvests older (1950–1980) US federal research papers and re-simulates their analysis on modern HPC hardware.

This is **not a reproducibility project**. The target is work whose computation was *infeasible or un-conceived in its era*: hand-integrated equations, graphical solutions, relaxation methods, analyses that stopped at "a digital computer could evaluate this." We run what they couldn't.

The [master plan](research/MASTER_PLAN.md) starts with the existing OCR release. **Loop 1** scouts the Markdown for testable questions; **Loop 2** assigns a shortlisted paper to an agentic worker that runs a solver under Slurm using CVMFS software. Automated checks precede independent review, and publication requires human approval. See the [review findings](research/REVIEW_FINDINGS.md) for known input and validation limits.

The corpus itself lives on Vulcan project storage, not in this repo — the manifest is the source of truth: one JSON line per paper with `doc_id`, `year`, `sha256`, `bytes`, `pages`, and `category`. This repo holds the pipeline that operates on it.

The re-simulation stage follows the pattern proven in [example-using-agenticai](https://github.com/ualberta-rcg/example-using-agenticai) — one solver + one `sbatch` + one results dir per paper. The era cap at 1980 is deliberate: later years increasingly had the compute to simulate their own ideas. Older is richer.

## ✨ Features

- **Full-Era Harvest** — complete NTRS sweep 1950–1980, all research types, sha256-verified manifest as single source of truth
- **Era-Aware Relevance Filter** — scores analytic/theoretical work over empirical test reports after OCR, before solver time is allocated
- **GLM-OCR via vLLM** — scanned typewriter-era pages to clean Markdown, equations rendered as LaTeX
- **SLURM-Native** — self-chaining harvest jobs, page-sharded OCR arrays, fractional L40S slices
- **Simulation-First Layout** — every paper's solver, job script, results, and AI review live side-by-side
- **Autonomous Stages** — each stage gates the next; nothing runs before its filter passes
- **Framework Agnostic** — scipy-stack solvers today; any cluster-runnable analysis per paper
- **Publish-Ready** — new results and AI reviews land in a citable per-paper bundle

## 🚀 Quickstart

This repo holds the pipeline; the corpus lives on Vulcan project storage.

### The Pipeline

```bash
git clone git@github.com:ualberta-rcg/research-revisited.git
# pipeline stages land here as they come online — see research/MASTER_PLAN.md
```

### Re-Simulating a Paper

```bash
# One paper = one solver + one sbatch + one results dir
# (pattern proven in example-using-agenticai/naca-papers)
sbatch <doc_id>.sh   # runs ../sim/<doc_id>.py, writes results/<doc_id>/
```

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [example-using-agenticai](https://github.com/ualberta-rcg/example-using-agenticai) | Proven re-simulation pattern (`naca-papers/`) this pipeline builds on |
| [Vulcan Docs](https://ualberta-rcg.github.io/ragflow-wiki-data/) | Cluster documentation |

## 🔗 References

- [University of Alberta Research Computing](https://www.ualberta.ca/en/information-services-and-technology/research-computing/index.html)
- [Alberta Machine Intelligence Institute (AMII)](https://www.amii.ca/)
- [Digital Research Alliance of Canada](https://alliancecan.ca/)
- [NASA Technical Reports Server](https://ntrs.nasa.gov/)
- [Vulcan Docs](https://ualberta-rcg.github.io/ragflow-wiki-data/)

---

## 🤝 Support

Many Bothans died to bring us this information. This project is provided as-is, but reasonable questions may be answered based on my coffee intake or mood. ;)

Feel free to open an issue or email **[khoja1@ualberta.ca](mailto:khoja1@ualberta.ca)** or **[kali2@ualberta.ca](mailto:kali2@ualberta.ca)** for U of A related deployments.

## 📜 License

This project is released under the **BSD 3-Clause with Acknowledgment License** — free to use, with one honest ask.

**What this means:**
- ✅ Use it for anything (personal, commercial, research, whatever)
- ✅ Modify it however you want
- ✅ Distribute it freely
- ✅ Include it in proprietary software

**The one requirement:** If you use this repo — in a publication, a product, or a derivative work — acknowledge **Rahim Khoja, Karim Ali, the Alberta Machine Intelligence Institute (AMII), and the University of Alberta Research Computing Group**.

The BSD license is trusted by major projects worldwide; the acknowledgment clause makes the credit travel with the work.

**Full license text:** [LICENSE](./LICENSE)

## 🧠 About University of Alberta Research Computing

The [Research Computing Group](https://www.ualberta.ca/en/information-services-and-technology/research-computing/index.html) supports high-performance computing, data-intensive research, and advanced infrastructure for researchers at the University of Alberta and across Canada.

We help design and operate compute environments that power innovation — from AI training clusters to national research infrastructure.
