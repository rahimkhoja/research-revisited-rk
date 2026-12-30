# 00c — The landscape: who else does this, and where this design has gaps

- **Date:** 2026-08-27
- **Topic:** A research report on autonomous and agentic AI scientific discovery on HPC — verified results, the shared architecture pattern, the reproducibility critiques — followed by an honest assessment of how this project's design maps onto that landscape and what it is missing.
- **Why it matters here:** this is the most useful external check on the whole design. The "no cheap verifier means no autonomous loop" finding, and the specific gaps (a ledger is not a population, evaluation cascades, reward hacking), shaped later decisions.
- **Source:** claude.ai chat, exported and sanitized (tool calls summarized; the full research report excerpted; the user asked that their own project be kept out of the initial research sweep, which Claude honored).

---

### The report (summary of findings)

Claude ran a research task with instructions to prioritize primary sources — arXiv, Nature/Science, DeepMind/Microsoft/Argonne/ORNL technical blogs, DOE announcements, GitHub repositories, conference proceedings — and to treat news outlets as acceptable only for sentiment, funding and policy context. It explicitly excluded the user's own projects from the sweep.

#### The architecture pattern (what separates results from slop)

The recurring recipe across every system that produced verified results:

1. **Generator/verifier (proposer/critic) separation.** The LLM proposes; a *separate*, trusted mechanism scores. AlphaEvolve's evaluators pool, FunSearch's scorer, AI co-scientist's reflection/ranking tournament, Sakana's AI reviewer.
2. **A cheap, automatic fitness function is non-negotiable.** Cap-set size, tensor-decomposition exactness, kernel wall-clock, packing density, Lean type-checking, FrontierMath integer answers. Where the verifier is cheap and sound, the loop works; where verification is expensive or ambiguous (materials synthesis, biology, ML-paper quality), autonomy degrades and human experts must re-enter.
3. **Population search over programs, not single-shot generation.** MAP-Elites + island models (AlphaEvolve), islands + best-shot prompting (FunSearch), agentic tree search (Sakana v2), bandit-ensemble + novelty rejection (ShinkaEvolve).
4. **Ground truth via formal verification** (Lean/Coq — AlphaProof) **or simulation/experiment-in-the-loop** (CFD surrogates trained on solver output; A-Lab's XRD; Coscientist's robotic execution).
5. **Surrogate models trained on simulation output** to make the fitness function cheap enough to query millions of times (PhysicsNeMo, PhysicsX, MatterSim).
6. **Human-in-the-loop checkpoints, experiment ledgers, provenance tracking.** Coscientist logs each step; the Erdős-problem workflow mandates disclosed AI plus human Lean verification.
7. **Scientific foundation models vs general LLMs.** A domain-tuned multi-agent system beat general LLMs in the AI co-scientist result, and ether0 (24B) beats general LLMs on molecular design. But the *evolutionary* systems mostly use general LLMs as mutation operators — the intelligence is in the loop and the verifier, not a specialized model.

**The dividing line:** systems produced real results exactly where the answer was *cheaply and automatically verifiable*, and produced slop (hallucinated numbers, non-novel or unsynthesizable materials, citation errors) where it was not.

#### Evidence for

- Verified-novel results that had resisted human effort: AlphaEvolve's 56-year Strassen improvement, the 11-D kissing number (592→593), FunSearch's 20-year cap-set advance (496→512 at n=8), AlphaProof's IMO-silver formally verified solutions.
- Deployed production value: 0.7% improvement in Google data-center energy efficiency; 1% Gemini training-time reduction (23% kernel speedup); documented CFD design-cycle compression at Northrop Grumman and Blue Origin.
- Rapidly rising benchmark capability: FrontierMath ~57% (Tiers 1–3) and the first AI solutions to genuinely open problems in Epoch's "Open Problems" set.
- Sustained funding and national commitment (Genesis Mission + $320M; Periodic Labs $300M; Microsoft Discovery; Argonne AuroraGPT), building the HPC + robotic-lab substrate.

#### Evidence against

- **The verification bottleneck is fundamental.** No cheap verifier → no reliable autonomous loop. This is why math/code/formal domains work and open-ended materials and biology claims keep failing review.
- **Materials-quality critiques:** A-Lab (Palgrave; Leeman et al.; a Nature correction) and GNoME novelty/synthesizability critiques show "AI discovered N new materials" headlines can collapse under crystallographic scrutiny.
- **Output-quality problems:** Sakana AI Scientist's 4/7 hallucinated-results rate and citation errors; workshop (not main-track) acceptance with human cherry-picking.
- **The METR RCT** (arXiv:2507.09089): 16 experienced open-source developers, 246 tasks on their own mature repos. They forecast a 24% speedup and self-reported 20% afterward, but measured results showed they took **19% longer** with early-2025 AI tools. METR's 2026 follow-up did not overturn it (~18%). A caution that perceived and actual productivity diverge sharply, and that human oversight of AI output is itself costly.
- **Peer-review flooding / prior-art rediscovery:** Tao's observation that most "AI-solved" Erdős problems were literature rediscoveries.

**Verdict:** autonomous/agentic AI on HPC is *a* genuine pathway forward for the specific class of problems with cheap, sound automatic verifiers — combinatorial optimization, algorithm and kernel discovery, formalizable mathematics, simulation-scored engineering design. It is emphatically *not yet* a general "AI scientist" for open-ended empirical science; there it is a powerful hypothesis-generation and screening accelerator whose outputs still require human or experimental verification.

**Lead recommendation:** before standing up any autonomous loop, ask whether a candidate can be scored in seconds-to-minutes by a trusted, non-LLM oracle. A suggested decision threshold: if verification cost per candidate exceeds generation cost by more than ~100×, autonomy is not yet viable — keep humans in the scoring loop.

---

### User

does my system address some of this .. and will it work on more domains..

### Assistant

Yes, on the parts that matter most, and the gaps are specific.

**What lines up with the systems that produced real results**

- **The generator/verifier split is the load-bearing choice, and you already made it.** Every system in the report that produced a verified result has that separation, and every one that produced slop collapsed it — the LLM grading its own output is how Sakana got 4/7 papers with hallucinated numbers.
- **Git as the experiment ledger maps directly onto the provenance requirement.** That's precisely what A-Lab and the AI Scientist got hit for after the fact.
- **Running as an ordinary Slurm job under the invoking user's fairshare is something nobody in the report does.** DeepMind runs a bespoke async controller on private infrastructure. On a shared national facility, making the loop a normal accounted workload is the correct call, but it constrains the architecture in ways their designs don't have to handle.

**The gaps**

1. **The verifier is the whole system, and I don't know what yours checks.** AlphaEvolve's evaluator is a user-supplied function returning scalar metrics; the search is generic, the verifier is everything. If a candidate can't be scored automatically by something that isn't a language model, the loop degenerates into plausible-sounding output.
2. **A ledger isn't a population.** Git records what happened; it doesn't give you a scored, sampleable archive with diversity axes. Both FunSearch and AlphaEvolve depend on MAP-Elites plus island models to avoid collapsing into one local optimum. You need an index over commits carrying score vectors and behavior descriptors that the prompt sampler can draw parents and "inspirations" from. Git can be the storage layer; it can't be the search structure.
3. **100+ models is a bandit problem.** ShinkaEvolve (Apache-2.0) solved exactly this with a UCB1 selector over an LLM ensemble, and hit AlphaEvolve's circle-packing result in ~150 evaluations instead of thousands. Worth lifting directly rather than rebuilding. Same for AlphaEvolve's cheap-model-for-breadth, strong-model-for-depth split.
4. **Evaluation cascade, or the cluster economics eat you.** Cheap tests first, expensive ones only for survivors. Without it you're spending GPU-hours on candidates that fail a five-second check.
5. **Walltime and preemption.** A single long-lived Slurm job is fragile. The controller should be cheap and checkpointable with requeue, submitting evaluations as child jobs so the expensive work is what burns the allocation.
6. **Reward hacking is the failure mode you'll actually hit.** The loop optimizes the evaluator, not the problem. Use held-out test cases and exact re-verification of anything that claims a win.

**Will it generalize?**

It generalizes as far as your *verifiers* do, not as far as your models do. That's the single strongest finding in the report and it's the thing that decides the roadmap.

- **Works now:** anything with an exact or deterministic score — kernel and compiler optimization, combinatorial problems, Lean-checked math, architecture and hyperparameter search.
- **Works because you're on HPC:** every deterministic solver already installed on the cluster is a ready-made verifier. That's a structural advantage over well-funded startups that must build or buy physical verification infrastructure.
- **Degrades:** open-ended empirical claims where the only real check is a wet lab or the future.

The closing question Claude put back: what does the verifier check on the first real run? That is the thing that decides whether the loop works.

---

## Note

The gaps above were only partly addressed in later design. Points 1, 4, 5 and 6 fed directly into the review loops (R1–R7) and the capped-retry, lease-based worker design in chats 04–06. **Point 2 — a ledger is not a population — has never been addressed**, because the project changed shape: with "simulate every good paper" as the selection rule (chat 05) rather than optimizing a score, there is no population search to structure. Point 3 became the per-stage model routing config rather than a bandit.
