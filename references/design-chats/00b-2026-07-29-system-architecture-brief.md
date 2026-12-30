# 00b — The system brief: Vulcan, Aleph, the composed stack, and federation

- **Date:** 2026-07-29
- **Topic:** A comprehensive system brief of the infrastructure the Autonomous Researcher runs on, written so another AI instance could understand the whole system without further context. Covers Vulcan the cluster, Aleph the card-driven inference gateway, the composed stack (RAGFlow, Open WebUI, Open OnDemand apps, SoftMig), the Autonomous Researcher design, federation as the strategic direction, and an honest running/in-development/designed/aspirational status table.
- **Why it matters here:** this is the "what it runs on" companion to the concept brief in chat 00. The comparisons to DOE Genesis, CERN and Argonne's FIRST, and the status table, are reused in later chats.
- **Source:** claude.ai chat, exported and sanitized (personal details, colleague names, internal IPs and account names removed; tool calls summarized; the long generated brief is excerpted rather than reproduced whole).

---

### User

look thru my chats,

explain all the bits of the autonomous researchers, the idea , there is more info in my chats

explain aleph and how it gives me local models, and science models , and it allows me to do things like the americans DOE genesis, eurepeans Cern , and chiese. but on a smaller scale , cuz im just one man,..

aleph

ragflow

opebwebui

then the generalk vulcan cluster info .. OOD. dig thry my chats .. go deep so i have all the info that anouther ai can understand the system and complexity

### Assistant

> _[tools: conversation_search across prior chats; repo reads. Claude produced a long structured brief; the sections below are the parts that bear on the Autonomous Researcher and are quoted or summarized from it.]_

The brief was organized around: Vulcan the cluster; Aleph the gateway (with the CERN KServe inspiration acknowledged as a direct influence rather than a contrast case, the card-driven self-deploying architecture, and dual OpenAI/Anthropic dialect support); the composed stack (RAGFlow, Open WebUI, OOD apps, all consuming one endpoint); the Autonomous Researcher design (heartbeat loop, generator/verifier split, Git as ledger, catalog as action space); the first intended workload (mining 1975–1995 compute-deferred papers from OSTI/NTRS/ADS); federation as the strategic direction; a status table; and a repo reference table. All repositories public under `github.com/ualberta-rcg`, MIT licensed.

#### How it compares to the big programmes

- **DOE Genesis Mission** is a national policy mandate, not a comparable artifact: 17 national labs, an executive order (Nov 24, 2025), new flagship supercomputers, a secure government cloud, frontier-lab MOUs, "AI-Driven Autonomous Laboratories" as a named national challenge. Aleph is a working single-site embodiment of the same thesis.
- **CERN's KServe inference platform:** same serving primitives, single domain, no federation. It directly inspired Aleph.
- **Argonne's FIRST / ALCF Inference Service** is the closest thing anyone else has built — a named Genesis Mission building block with an OpenAI-compatible gateway and a real cross-cluster federation proof of concept — but LLM-focused, without the scientific model catalog.
- **The union is what's rare:** scientific foundation models *and* general LLMs behind one OpenAI- *and* Anthropic-compatible HPC-adjacent endpoint, running on a self-deploying stateless Warewulf/RKE2 fleet, with a card-driven catalog and a peer-federation vision, does not appear to exist elsewhere as a single assembly. Each dimension exists somewhere; the combination doesn't.

#### Canada context (as of mid-2026)

Sovereign AI Compute Strategy ~C$2.4B cumulative; SCIP build layer ~C$890M (C$925.6M in the Nov 2025 budget), applications closed June 1 2026; AI Compute Access Fund C$300M. DRAC and a joint SFU+Queen's bid are the lead SCIP contenders. Cohere received up to C$240M with CoreWeave. The Alliance received $85M for 2025–2027. No Canadian system was in the global top 50 as of late 2025. Canada's posture is infrastructure- and sovereignty-first; DOE's is mission- and challenge-first. **As of mid-2026 there is no Canadian equivalent of a national "autonomous science on HPC" mission** — precisely the gap this stack is aimed at.

#### Federation — the strategic core (vision-stage)

**Status: vision. Zero federation hooks exist in the code today** — the gateway's "upstream" is the KServe pod, not a peer Aleph. But the substrate is deliberately shaped for it:

- **The catalog prune proved the constraint.** 167 → 115 models happened because two people cannot maintain a long tail. Five sites each maintaining what their researchers actually use, sharing the union, is the same catalog breadth at a fifth of the per-site cost.
- **Specialization follows hardware.** Vulcan has 1,000+ L40S and no NVLink — good for many concurrent mid-size models, bad for one enormous one. A site with H100s and NVLink should host the 400B-class model and let everyone borrow it; Vulcan should host the wide science catalog and the CPU tail.
- **The substrate is already right.** Stateless image-defined nodes mean standing up a peer is a reboot, not a project. Card-driven discovery means a remote catalog merges into a local one as more cards. The existing `/v1/{path:path}` forward already proxies to arbitrary upstreams, so pointing a card at a remote host is a small change, not an architecture.
- **Per-request accounting already exists.** The gpu-seconds ledger is the thing you'd need first for cross-site quota, and it already runs.

**The unresolved design tension — residency versus licensing.** "Models behind a safe local wall" resolves two ways:

- **(a) Requests travel to the model.** Simple, no licensing problem, small gateway change. But the data travels with the request, which breaks residency in exactly the cross-site case federation exists to serve. Fine for public data, unacceptable for restricted data.
- **(b) Weights travel to the data.** Preserves residency perfectly, but it is *redistribution*, which collides with the catalog's license spread (non-commercial, academic-only, vendor-agreement, AGPL), and the receiving site needs the GPU and storage anyway.

**The workable answer is (a) plus labels, designed in from card one:** every card gets a residency/sensitivity class, every request inherits one from the caller's identity, and the gateway refuses to route labelled traffic off-site. Federation as a catalog and routing protocol, not a weight-sharing one. Cheap to put in the card schema now, expensive to retrofit.

**Identity comes before routing.** Keys are site-local today. Argonne solved the cross-site version with Globus Auth; Canada gets an equivalent for free, because CCDB is already a national identity authority and every user is already in it. Scoping Aleph identity to CCDB is the precondition for all of the above.

#### Next-build priorities identified in review

An explicit warm tier for served LLMs (cold start is fatal to agentic traffic); allocation-scoped identity tied to DRAC/CCDB; NFS weight caching/mirroring *before* federation multiplies blast radius; a hard-reset deregistration path.

#### Burst capacity

vast.ai was evaluated for overflow. Two paths — stretch the RKE2 cluster by joining remote agents over WireGuard, or federate at the gateway layer by pointing cards at remote upstream endpoints. Gateway federation was preferred for whole-box bursts (avoids Kubernetes-over-WAN); cluster-stretch remains viable for VM instances where HAMi slicing across several small models justifies the overhead. Because the Warewulf 4 images are already OCI containers, the practical delta for cloud reuse is two things: a bootloader (grub isn't in the image) and a cloud overlay renderer.

#### Status table

| | |
|---|---|
| **Running** | Vulcan; SoftMig; the Warewulf image family and CI; Aleph and its catalog; RAGFlow with the Alliance docs KB and the weekly autonomous ingest pipeline; Open WebUI; Open OnDemand with ChainForge and Voyant; CVMFS Squid mesh; OpenSearch logging |
| **In development** | Annorax |
| **Designed, not built** | Aleph federation; the Autonomous Researcher loop; the compute-debt corpus pipeline |
| **Aspirational** | a Canadian national autonomous-science programme |

> The gap between column two and column three is smaller than it looks — the instruments, the memory, the scheduler, and the ledger all exist and run. What's missing is the harness that drives them and the verifier batteries that make the output trustworthy. Both are ordinary engineering, not research.

#### Corrections made during drafting

Over several rounds the brief was tightened: the correct Aleph endpoint URL; CERN's KServe platform named as a direct inspiration rather than a contrast; references to the Eureka test cluster removed; GitHub repo links added; and a push-back that the document was becoming an inventory of models and operational details rather than a description of the system, process and architecture. Aleph appears LLM-heavy in practice only because the science model catalog is newer and still growing — the intent and design are science-first.

**Repositories:** `github.com/ualberta-rcg` — MIT throughout.
