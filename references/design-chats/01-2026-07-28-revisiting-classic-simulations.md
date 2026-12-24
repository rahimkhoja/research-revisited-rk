# 01 — Revisiting classic physics simulations with modern compute

- **Date:** 2026-07-28
- **Topic:** First conversation about the idea: mining compute-limited older papers and re-running them on HPC. Prior art, corpus choice, the scaling-exponent filter, fairshare vs. agent loops, retrieval vs. RAG, the ledger schema.
- **Source:** claude.ai chat, exported and sanitized (personal details and named individuals outside published literature removed; tool calls summarized).

---

### User

i have tokens , a hpc cluster, lots of compute , the hpc has 1080's so its older . cvmfs  compute canada

china has been sorta going thry older physics papers from the 80's and getting ai to review, and ones that were promisingm, but at the time it was not possibole to simulate them. so nothing good comes. but then now doing the simulations..

we coul do this tho ..

### Assistant

> _[tools: web_search "China AI reviewing old physics papers running simulations"; web_search "LLM mining forgotten old papers computationally infeasible now tractable rerun"; web_fetch arxiv.org/html/2604.12198v2]_

Couldn't find reporting on a specific Chinese program doing exactly that. But the adjacent thing just got done, and the numbers matter to you.

**The prior art (read this first)**

Haonan Huang, Princeton, ICML 2026 AI for Science workshop, ~1 month old: an agent given 111 open-access Quantum ESPRESSO papers ran read→plan→compute→compare autonomously, matched 75.8% of 571 quantitative claims within 5% of published values, and got 90.9% of papers to "qualitatively correct or better." Unprompted, it raised substantive methodological objections on ~42% of papers — and 96.6% of those only surfaced *after* it had actually run a calculation. Reading-only ceiling: 1.8%.

The detail that should make you sit up: that was Claude Code CLI on a single workstation with ~12 CPU cores and 64 GB RAM, shelling out to bash. No MCP, no tool layer.

Twelve cores. You operate a national cluster.

Counterweight, same season: a Peking University preprint testing agents on *experimental* physics papers got a 0% end-to-end reproduction rate — the models could discuss methodology fine but accumulated small errors in data analysis and numerics that wrecked the final numbers. The difference between 76% and 0% is whether there's a re-runnable first-principles ground truth. Your idea lives entirely on the right side of that line, which is the whole reason it works.

**Why your variant is the better one**

Huang is auditing 2010–2024 papers. You're proposing archaeology on compute-starved 1975–1995 work, which is strictly harder and strictly more valuable, because the search target is a *textual signature* that's trivially cheap to screen:

- "beyond the capability of present-day computers"
- "we retain only the lowest-order term for tractability"
- "restricted to a 32×32 grid"
- "required 40 hours on the CDC 7600"
- "a full three-dimensional treatment must await…"

That last class is the gold seam. Explicit hardware names — CDC 6600/7600, Cray-1, X-MP, CYBER 205, VAX 11/780, ILLIAC IV — let you compute the speedup factor mechanically. Cray-1 was 160 MFLOPS fp64. A 1080 Ti is ~350 GFLOPS fp64, ~11 TFLOPS fp32. Call it 2000× per card in fp64, 10⁵ in fp32. Caveat: the Cray had absurd memory bandwidth per flop and no cache hierarchy to fight, so memory-bound codes won't see anywhere near that. Still ships you 3–4 honest orders of magnitude on one card.

**Corpus — the part everyone gets wrong**

arXiv starts 1991. Your target era is mostly not there, and the journal literature (Phys Rev, J Phys, Nucl Phys) is paywalled with TDM terms your library subscription probably doesn't cover for bulk mining.

Go to grey literature instead: **DOE OSTI, NASA NTRS, NASA ADS**. US government lab technical reports, 1970–1992. They are public domain, full text, API-accessible, written by exactly the people who had the biggest machines of the era and therefore documented their compute walls explicitly in the methods section — and they're badly indexed by citation graph, so they're genuinely under-mined. Zero legal friction, highest signal density. Use OpenAlex for the citation graph (Huang used a March 2026 OpenAlex snapshot to build his corpus, filtered 30,779 → 708 by having Sonnet classify each paper).

**The filter that actually discriminates: scaling exponent**

Moore bought you ~10⁶–10⁸. So:

- Deferral scaling as N³–N⁴ (3D PDE, DNS, spectral, MHD, stellar convection) → 100× finer grid → *transformative*, do these
- Deferral scaling as 2^N or N! (quantum many-body, exact diagonalization, combinatorial optimization) → you bought ~26 more spins → *still deferred*, skip

Make the LLM extract (deferred computation, approximation used instead, cited cost, scaling exponent) as structured fields and compute achievable-now as an explicit number. That single filter kills 90% of your shortlist correctly.

Proof the mechanism is real: Tarantola's full-waveform inversion (1984) was flatly infeasible and is now routine. Dynamical fermions in lattice QCD sat behind the quenched approximation for two decades purely on cost. 3D core-collapse supernova simulations. All the same story.

**Where it will actually hurt**

Not compute. Legacy tool resurrection. Huang's deep-dive reproduction of a *2016* paper took roughly a week of intense human–agent debugging, almost entirely because the transport solver hadn't been touched since 2016: Python 2 wrappers, hard-coded assumptions invisible from the interface, and silent failure modes that returned untrustworthy numbers without throwing. That's a ten-year-old code. Yours are forty. Most won't exist at all — you reimplement from the prose, which is worse and better: no legacy debt, but no oracle either.

Which forces the non-negotiable gate: **reproduce the paper's original crippled result before you trust the scaled-up one.** If your code can't hit the 1984 32×32 number, the 4096³ number is fiction. That's your externally verifiable pass/fail.

Second honest risk: most forgotten papers were forgotten because they were wrong, not because they were early. Base rate is low. Budget accordingly.

**Your stack maps onto this almost 1:1**

OpenSearch (you already run 80 GB/day) for the phrase-lexicon screen. 1080s for SPECTER2/bge embeddings and local 7B triage — they're the *funnel*, not the simulator; fp64 work goes to CPU nodes. Aleph for the tiered model routing, cheap local for 10⁵ abstracts, Anthropic tokens only for the ~10³ survivors. rotwang/Radiant as the orchestrator, unprivileged Slurm job, Git as ledger — that's the Autonomous Researcher, and this is the payload it's been missing. CVMFS to publish the derived index Alliance-wide, which is the sovereignty story that writes itself.

Huang's own conclusion is "harness, not model" — every limitation he hit traced to engineering axes, and agents over-subscribed cores, leaked subprocesses, and biased toward narrowing scope and finishing, which he attributes to using a short-task coding CLI as a long-horizon research orchestrator.

**Two-week falsifiable pilot**

Week 1: pull OSTI + NTRS + ADS full text 1970–1992, index in OpenSearch, hand-build the deferral lexicon, count hits. Week 2: structured extraction on hits, scaling-exponent filter, shortlist 50, read 10 yourself. If 1/10 is genuinely re-runnable and interesting, the funnel works. If 0/10, the lexicon or corpus is wrong, not the thesis.

Name it Kobol. All of this has happened before.

---

### User

im gonna do an agentic loop , perhpas some rag, my own harness, and fairshare on the clusyter

### Assistant

Good stack. Three things in that sentence will fight each other, and one of them is fairshare.

**Fairshare is the wrong scheduler for an agentic loop, and you know why better than I do**

Fairshare is a decaying usage integral. A loop that fires thousands of small jobs will drive its own priority into the floor inside a week, and then the binding constraint stops being throughput and becomes *queue latency*. That's fatal in a way it isn't for normal batch work: the agent's whole read→plan→compute→compare cycle assumes the result comes back while the reasoning that motivated it is still live. Six hours pending and the session has compacted, the context is stale, and you've burned tokens on a poll loop.

This is why Huang got 76% on twelve cores. Twelve cores you own beat two thousand you queue for, for this workload.

The fix is architectural, not a QoS hack: **the agent must never block on a job.** Make the unit of persistence a per-paper state machine on disk, not an agent session. Daemon wakes, reconciles: which jobs completed, which papers can advance a stage, what to submit, sleep. That's a controller reconciliation loop — you already think in RKE2, so build it as one. Job IDs go in the ledger; the agent is stateless between wakes.

Two live tensions once you do that:

- **DAG-upfront vs. adaptive pivot.** Slurm `--dependency=afterok` chains let you submit a whole multi-stage workflow and walk away, which is queue-optimal. But it destroys the exact behaviour that made Huang's result interesting — 96.6% of critiques surfaced *after* a calculation came back and disagreed with the paper. Pre-planned DAGs get you reproduction and no scrutiny. Resolution: two-tier. Small/short partition for the discovery loop (where surprises happen and jobs are minutes), async batch for the big confirmatory runs. Most discovery happens on cheap jobs anyway.
- **Expose priority to the agent as a managed resource.** Have it read `sshare`/`sprio` and throttle its own concurrency. Otherwise it burns tokens idling precisely when its priority is worst.

Ops trap: Huang's agents over-subscribed cores, leaked subprocesses on long sessions, and biased toward narrowing scope and finishing even when told they had unlimited time. That means: the agent runs *inside* an allocation or a cgroup-constrained container, never on a login node.

Related, and worth being deliberate about: get the allocation legitimately. "Cluster operator gave himself a reservation" is a bad sentence in a paper you want taken seriously on governance.

**RAG: you have three retrieval problems and only one is RAG**

*Corpus screening (10⁶ → 10³).* Search, not RAG. BM25 phrase queries over OpenSearch with your hand-built deferral lexicon. Deterministic, auditable, free, and you can put the query set in the methods section. Add embeddings only as a recall-expansion pass seeded on confirmed hits, for the 1983 author who phrased it differently. No LLM touches this stage.

*Paper comprehension.* Don't RAG this — the evidence points the other way. Huang's agents were explicitly instructed to load the full paper into context, on the grounds that information is interleaved across a paper in ways that need coherent understanding rather than discrete retrieval. Chunking a physics paper is destructive: the parameters are in a figure caption, the BCs are in an appendix, and the thing you need is a cross-reference. A 1984 paper is eight pages. Just load it.

*Solver/domain knowledge.* This is the one that could be RAG, and it isn't yet. Two static text files — roughly 600 lines of QE command idioms and 200 lines of pseudopotential heuristics, plus a rule forcing consultation before declaring a capability absent — eliminated the entire false-refusal class and expanded attempted-workflow breadth. Static required-reading beats retrieval until the knowledge base outgrows the context window. One solver ecosystem: load it. Twenty: then RAG.

**Harness detail that's non-obvious and matters**

Huang ablated ordering: reading paper and tooling knowledge together before planning produced 5 concerns; forcing a physics-first inventory written before any tool use produced 14 on the same paper. Your tool layer biases the hypothesis space toward what's cheap to compute. So the harness needs to *stage knowledge injection* — let it reason in physics-space blind to tooling, freeze the inventory to disk, then reveal the tools. That's a state-machine requirement, not a prompt trick, and it's the kind of thing you can only do cleanly in your own harness.

Two more free wins from his traces: under context compaction agents spontaneously fell back to on-disk inputs, outputs, and worklogs rather than re-reading the paper — the filesystem became external memory, unprompted. Git-as-ledger is already right; lean into it harder. And in zero of 61 inspected sessions did an agent open a figure it had just written, notice a problem, and regenerate — so never make a plot load-bearing for verification. Numeric comparison and structured verdicts only.

**Skip OCR**

Your 1980s corpus is typewritten scans with equations. Traditional OCR mangles math, and a garbled equation makes reimplementation impossible. Tier it: use whatever dirty text OSTI/NTRS already has for the phrase-matching screen (garbled is fine, you're grepping), then feed *page images* directly to a vision model for the ~10³ survivors. Ten images per paper. That deletes an entire subsystem you were about to build.

*(Later superseded: full OCR with GLM-OCR was adopted — see chat 02.)*

**Build the ledger schema first**

Everything above is plumbing; the schema is the product. Per claim: paper value, agent value, deviation, scope classification, free-text reasoning. Plus, for this project specifically: cited 1980s cost, hardware named, extracted scaling exponent, achievable-now factor. Add an explicit honesty convention — declare out-of-scope rather than silently dropping a claim, or you won't be able to distinguish failure from avoidance in an unattended run.

Design it so the null result is publishable: *screened 200k reports, 1,400 with explicit deferral statements, 340 polynomially-scaled and fully specified, reran 40, 3 contradict the original extrapolation.* That's a paper whether or not any single rerun is exciting, and it means six months of loop time can't produce nothing.

---

### User

so we have hpc clusters, but they have fairshare, and the user ( me in this case ) will need to run simulations of the found papers. or papers we think shoudl be tryied. so i suspect there will be more time anazling papers then actually simulation or trying the paper

### Assistant

Right, and it's true *by construction* — which is the useful way to see it.

Your scaling filter selects for papers whose computation is now cheap. That's its entire job. So if simulation ever dominates your wall-clock during screening, the filter has failed and is letting exponential-deferral candidates through. The analysis:simulation ratio isn't an inconvenience, it's your primary quality metric on the funnel. Log it per stage.

**Consequence one: the batch cluster is barely involved, and fairshare mostly isn't your problem yet**

Screening load is inference, not simulation. That belongs on Aleph — KServe/HAMi, separate GPU pool, separate accounting — not on the Slurm side. Your architecture already has the split; use it deliberately. Triage 1,400 papers through a local 7B on the 1080s as an embarrassingly parallel array, each task independent, each a few minutes. Short small jobs with no dependencies are ideal backfill fodder anyway.

Treat fairshare as a battery. Screening burns tokens and Aleph capacity — real money, but not cluster priority. Don't let months of triage array jobs grind your priority into the floor, because you'll need it intact on the day something actually deserves a serious run. Burst to vast.ai if a screening pass needs to finish fast; that's what it's for.

**Consequence two — the inversion that matters: run the simulation earlier than feels natural**

Standard instinct is analyze deeply, then reimplement, then simulate, then validate. But you've just established simulation is cheap, and Huang's 96.6% says execution is where the information is. Cheap *and* maximally informative means execution shouldn't be the reward at the end of the funnel. It should be the filter near the front.

So: move the reproduce-the-original-crippled-result gate way upstream. Make it the triage test, not the final validation. It's a 1984 calculation — seconds to minutes. And it answers four questions at once that no amount of LLM reasoning answers reliably:

- is the model actually fully specified in the paper
- did we understand it correctly
- does our reimplementation work
- was the paper even right

Any one of those kills a candidate, and all four are answered by one cheap job. Give the agent a hard 30-minute budget to get to a running toy version reproducing the paper's own number. Can't get there, dead, next paper. You'll lose some good candidates to bad prose. Fine — you have thousands.

Your cost ladder spans about five orders of magnitude per paper, from BM25 (free) through local extraction (fractions of a cent) and frontier-model deep reads (cents to dimes) to agent reimplementation (dollars and hours) to *your* attention (the most expensive thing in the pipeline by a wide margin). Every judgment you can push one rung down the ladder saves 10–100×. Execution is unusually cheap for how discriminating it is, which is exactly why it's mispositioned in the obvious design.

**Consequence three: the ratio flips at the exit, and that's what the battery is for**

Reproducing the 1984 run is trivial. The *interesting* work — sweeping the parameter they could only sample once, going 3D where they went 2D, running the case they explicitly flagged as unreachable — is 10³–10⁶× the original and is where genuine node-hours go. Huang saw the same shape: reproduction cheap, the follow-up calculations that produced the actual novel result expensive.

So the honest budget is: analysis-dominated during screening, simulation-dominated during exploitation, on maybe 5–20 papers ever. Plan the fairshare curve around that, not around a flat average.

**The bottleneck you haven't costed is you**

If the funnel outputs 340 shortlisted papers and you can seriously read five a week, that's 68 weeks and the project dies of boredom first. So don't optimize recall — optimize precision@20. Assume you will personally read twenty papers, total, ever, and design every ranking decision around getting the right twenty to the top.

Which is another argument for execution-first: rank by machine-checkable outcome — did it reproduce, what was the deviation, did the agent raise an unprompted objection — not by an LLM's opinion of how promising something sounds. The former is grounded and the latter is exactly the failure mode that sank the blank-slate AI-scientist attempts.

And instrument all of it. Papers eliminated per stage, cost per elimination, analysis-hours vs core-hours, precision at each gate. Nobody has published the cost structure of literature-archaeology pipelines at cluster scale. That's a contribution that lands whether or not a single rerun turns up new physics — and it's the paper an HPC audience will actually want.

---

### User

aleph willbe accessable , its all l40s and runs models

### Assistant

That changes the screening tier a lot and the simulation tier not at all. Worth separating, because the second half is the sharp edge.

**What 48 GB and Ada tensor cores buy you**

The big one is vision. I suggested skipping OCR and feeding scanned page images straight to a VLM — on 11 GB Pascal that meant paying API per page, which is why I capped it at ~10³ papers. On L40S you run a 32B-class VLM locally with room to spare, so scanned-page extraction becomes a capacity question instead of a budget question. That's the most information-dense stage of your funnel and it just got an order of magnitude wider. Screen 10⁴ papers through vision, not 10³.

Second: full-paper-in-context goes local. A 32B model at long context on 48 GB handles an eight-page report plus your required-reading files without chunking, so the "don't RAG the paper" rule no longer costs you API tokens at screening scale. Embeddings over the whole corpus stop being a scheduling concern entirely.

**FP64 is where it stops**

Ada runs FP64 at 1/64 of FP32 — L40S lands around 1.4 TFLOPS, versus ~9.7 on A100 and ~34 on H100. No NVLink either. So your entire GPU fleet, 1080s at 1/32 and L40S at 1/64, is uniformly bad at exactly the thing your target papers do: double-precision Fortran PDE work. L40S is an inference card that happens to be excellent at inference. It is not a scientific computing card, and no amount of it adds up to one.

Which means the filter needs a second axis. You have scaling exponent already; add **precision tolerance**:

- polynomial *and* FP32-safe — Monte Carlo, PIC, MD, lattice models, anything statistically averaged — runs on your GPUs at ~10⁵× a Cray-1. This is the sweet spot and it's narrower than it looks.
- polynomial but FP64-required — most spectral, most implicit solves, anything stiff or ill-conditioned — goes to CPU nodes. Still a big win over 1984, just not a spectacular one.
- exponential — skip, as before.

The trap: a 1980s numerical method was designed around assumptions about its precision. Naively porting an ill-conditioned solve to FP32 gives you plausible-looking garbage with no error signal. Your reproduce-the-original gate now does double duty — it validates the reimplementation *and* the precision choice in the same cheap job. If the FP32 port hits the 1984 number, you've earned the GPU path. If not, you learned it in minutes.

Related: the 1080s have no ECC. Fine for token generation, where a flipped bit is invisible noise. Not fine for anything whose number ends up in a paper. Triage only.

**Aleph is production, and you're a tenant**

Dumping 10⁸ screening tokens onto the gateway that real researchers depend on is the inference-side version of granting yourself a Slurm reservation. Give the pipeline a defined envelope: dedicated instance, preemptible priority, yields to production traffic. SoftMig and HAMi exist for exactly this — fractional, preemptible, self-yielding is precisely the workload shape that tooling handles. Burst to vast.ai when a pass needs to finish on a deadline.

**The experiment your architecture makes nearly free**

Dual OpenAI/Anthropic-compatible endpoints mean the tier ladder is a base-URL change. So run the funnel twice on the same corpus: once entirely on open weights on your own L40S, once with frontier models at the top two tiers. Compare precision@20 against the twenty papers you actually read.

Nobody has published where the capability cliff sits for literature archaeology specifically — and most of this pipeline is classification and structured extraction, which is exactly where open weights are strongest. My guess is the ladder holds all the way up to the reimplementation loop and falls off hard there. If that's right, it's a clean, quantified statement about what sovereign inference infrastructure can and can't do unaided.

---

### User

aeph is not a slrum , its a inference clusrer built on kserve, it scales no need to wait and we can use as many tokens as we want

the harness will manage the data sources, perhpas the cron triggers,

the harness can run jobs on the slurm clusyer for simulation th epapaters

### Assistant

Then the reproduce-gate shouldn't touch Slurm at all.

That resolves the queue-latency tension from earlier. A 1984 calculation is a 32×32 grid — seconds to minutes on any core. Sending it through fairshare means waiting hours for a job that runs in ninety seconds, inside a discovery loop that needs the answer while the reasoning is still live. Run it as an RKE2 Job on the same cluster Aleph lives on. You already schedule containers there; the gate is just another pod.

**So the split is a promotion gate, not a resource pool**

*Tier A — RKE2/Aleph, elastic, no queue:* screening, VLM page extraction, structured field extraction, reimplementation attempts, and the reproduce-the-original run. Everything up to and including "we have working code that hits the paper's own number."

*Tier B — Slurm, scarce, fairshare-decaying:* exploitation only. The 10³–10⁶× scale-up. The sweep they sampled once. The 3D case they flagged as unreachable.

Promotion criterion is binary and machine-checkable: a validated implementation that reproduces the published crippled result, plus a parameter sweep spec. Nothing crosses on a hypothesis. Five to twenty papers ever make it, and your fairshare stays intact for exactly those.

**Elastic inference buys you something specific: redundancy as a spec-ambiguity detector**

If tokens aren't the constraint, stop running the pipeline once. Fire N independent reimplementation attempts per paper — fresh context, no shared state, ideally different models through the same gateway. Then compare numerically.

Converge on the paper's number → the spec is unambiguous and your implementation is probably right. Diverge → the 1984 prose is underdetermined, and you've detected it automatically instead of discovering it six months later in a result you half-trust. Huang ran a 12-paper two-machine cross-check with no shared state and got overlapping critique sets on 7 of 12 — that's the same instrument at N=2, and it's the natural thing to push on when inference scales horizontally.

Silent misinterpretation of a forty-year-old paper is your dominant failure mode. This is the cheapest available defence and it only exists because Tier A is elastic.

**Cron: your corpus is closed, so version the screen, not the corpus**

There are no new 1984 papers. After the initial OSTI/NTRS/ADS pull, ingestion cron is nearly pointless. What cron is actually for:

- reconciliation ticks — poll `squeue`, advance state machines, submit what's ready
- **periodic full re-screen** when the lexicon changes or a better model lands

That second one is the real one. Fixed corpus plus elastic inference means re-running the entire screen is cheap and should be first-class. Stamp every verdict with screen version, model, and prompt hash. Then funnel improvements become diffs you can report: *v3 surfaced 40 candidates v2 missed, 6 survived the gate.* That's your methods section, and it's the part of this nobody else will have.

**Two constraints on the Slurm-side tool**

Don't let the agent write `sbatch` freehand — a constrained template with validated parameters. Cores, walltime, partition bounded before submission. Cheap insurance against subprocess leaks and core over-subscription, and it makes traces auditable.

And it runs as you, unprivileged, attributable, no service account. Agentic root is a top compliance risk; the pipeline shouldn't quietly become the example.
