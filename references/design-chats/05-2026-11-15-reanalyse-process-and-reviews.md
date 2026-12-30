# 05 — The reanalyse process: scout/worker loops, review points, outputs

- **Date:** 2026-11-15 to 2026-11-17
- **Topic:** Status check (the `autonomous-researcher-v1` work on Vulcan is prep, not the loop), the two-loop design (scout + worker), one ledger repo, model-per-stage routing, agentic stages inside a hard-coded shell, publication venues, the project case, "simulate every good paper — novelty is not the filter", the per-paper directory, related systems elsewhere, the staged process with hard-coded vs agentic split, and review points R1–R7.
- **Source:** claude.ai chat, exported and sanitized (personal details and named individuals removed; tool calls summarized; attached files from the cluster are not included).

---

### User

i think we had a chat about [the autonomous researcher] .. the thing where it runs slurm jobs .. autonomous researcer ( sorrye )

### Assistant

> _[tools: memory read of project notes; conversation_search "autonomous researcher slurm jobs process"]_

Yes, that was the **"Autonomous research workflow pipeline"** chat from around Oct 21 (chat 04 in this folder).

**The idea:** a pipeline reads through the OCR'd corpus of old aeronautics and engineering reports, oldest to newest. It looks for places where an author put off a calculation that we could now actually run. Then it tries the simulation as Slurm jobs on Eureka and Vulcan. Cron (scrontab) on each cluster drives it, and git is the shared state between the two clusters.

**The stages I proposed:**
1. **Triage:** sort out which reports are worth a closer look.
2. **Prior-art check:** use OpenAlex to see whether someone already did the calculation.
3. **Deep read** of the report.
4. **Problem card:** write the problem down before any work starts, then stop for a human to approve it.
5. **Build and run** the simulation.
6. **Independent check** of the result.
7. **Write-up**, with the outcome sorted into a category.

**Changes we made after you pushed back about AI code drifting from the real goal:**
* A locked goal file that the agent can't edit.
* Two independent reviews at each stage.
* Each problem solved two ways, with different methods and different models.
* A commit for every step, so the whole history can be checked.

**From project-atlantis:** I reviewed its coordination scripts and found:
* Race conditions when both clusters push to the shared `.jsonl` files at the same time.
* No check that a claim on a task actually succeeded.
* Failed tasks retried forever, with no limit.
* Unsafe git stash/rebase error handling.

The fix was one state file per paper instead of shared append-only logs.

**Where it stopped:** I gave you a list of things to build:
* The ledger repo and a worker script
* Prompts for each step
* Templates for the goal file, plan and write-up
* scrontab setup on both clusters
* Squid allowlist changes
* A way to manage API credentials
* A second builder model that isn't GLM
* An OpenAlex client
* PDF-to-image rendering, so equations can be checked against the scans
* A PR-based approval step

I'd offered to turn all this into a repo doc with the state schema and a problem-card template, but you hadn't said yes yet.

Do you want to pick it up from there, maybe with that doc or the worker script? Or were you after something else from that chat?

---

### User

_[attached: 5 files from the Vulcan login node — not included]_

This is from the login node, where im working  m on vulcan

This is probanly not the actual autonomous researcher ,m its most ly prreo work

### Assistant

Agreed, it's mostly prep work. The handoff calls the whole thing "autonomous researcher," but nearly everything built so far is the corpus and a hand-run proof that the method works. The autonomous part, the loop itself, doesn't exist yet.

**What exists vs. the Autonomous Researcher design**

| Autonomous Researcher piece | What exists on Vulcan | Status |
|---|---|---|
| Input corpus | NTRS harvest (96k docs) and OCR for 1950–60, with 1961–70 running now | **Prep, done or in progress** |
| Triage and prior-art check | "Relevance filter" in the handoff | **Not built** |
| Deep read → problem card → human approval | Steps 1–2 of PROCESS.md, done by hand | **Manual recipe only** |
| Build/run on Slurm | Lessen and Pekeris solvers plus their sbatch scripts | **Proven, but an interactive AI session did it, not a loop** |
| Independent check, solving two ways, dual review | Nothing yet (just a two-grid convergence check inside each solver) | **Not built** |
| Git ledger, state file per paper, scrontab on Eureka and Vulcan | Nothing yet (atlantis was the earlier attempt) | **Not built** |
| Aleph as the action space, generator/verifier split | Aleph is live but not wired in | **Not built** |

Two things are worth carrying into the main chat.

**1. The relevance filter is the bridge.** The handoff treats it as the next prep step. It's also the triage stage of the Autonomous Researcher. If you build it as the loop's first stage, it becomes the start of the real thing instead of another standalone script. That means it runs as a Slurm job calling Aleph, writes one state file per doc into the git ledger, and gets a second model to review its picks. After that, each later stage gets added to the same skeleton.

**2. The 13-paper queue is a ready test set.** Lessen and Pekeris already have results, so they're known answers. Run the loop on them first: if it doesn't recover the lower neutral branch for Lessen and the eq. (9) error for Pekeris, the checking stage isn't working. Then let it try papers #3–#13. Paper #7, the time-lag DDE, is already marked as the recommended next one. That gives you a direct way to test your worry about AI code drifting from the goal: you can compare its output against results you already trust.

**Paste-ready line for the main chat:**

> The Vulcan handoff (`autonomous-researcher-v1`) is prep work: corpus harvest and OCR, plus a hand-run per-paper recipe (PROCESS.md) proven on 2 papers. None of the autonomous loop exists yet: no worker, no git ledger, no scrontab coordination, no verifier, no review loops. The next build is the relevance filter, written as the loop's first stage (Slurm job → Aleph → state file per paper in a git ledger → second-model review). Lessen 1950 and Pekeris 1951 serve as known-answer tests, and papers #3–13 are the first real queue.

I can also write this up as the Autonomous Researcher design doc: the staged loop from the October chat, mapped onto the actual paths, the manifest schema and the PROCESS.md steps from this handoff. Then the main chat has a single document to work from.

---

### User

So I had sort of thought the way that it would work is I would have like multiple clusters available to run jobs, and like we would have like the RAG flow available, and we would have like the OCR, the pre-OCR documents available, and of course the slurm rule and CVMFS. CVM, yeah, that's perfect. And so the idea was like it would go through the papers one by one. I suppose there might have to be several loops. So maybe there can be multiple processes going on, but effectively, like it would go through the papers, it would find ones that it could simulate, or it could sort of do or prove or whatnot, and then it would like simulate it. And the idea is that during that process, say that the file that it had to read was really big, maybe it would upload it to the RAG flow so it becomes easier for the AI to sort of look through it. And the idea is if it's going to do a simulation, it sort of takes the paper, the PDF, and it saves it, but it also saves up the markup one. RAG flow on the side would be better for processing the document because it can do images and stuff, and a lot of these research papers are very complex. Some are several hundred pages, so it would be hard to shove that in a context window. But back to the process, it would be like it would do the simulations, it would make a directory, it would sort of write the results, also write the jobs that it ran, just keep track of itself in a Git repo. And then when it's all said and done, write sort of a response to the paper with a template, header and footer, and maybe a format that we like, and then, you know, push it to the repo. Well, it's supposed to be pushing to the repo the whole time, and then move on to the next one. And if we have like 6 repos doing this, and they're all talking to GitHub, and it's somehow managing it, this means that odd papers can just be reviewed and analyzed and simulated, and there might be some data there, or there might be some stuff that people missed way back when. We could even get the AI to be a bit more creative with the ideas, because there are so many old papers. So what I've been doing is getting the old NASA papers to scan. I believe it's the NASA or some stuff from the States, 1950s to like 2000. I think I have. Right now it's being OCR'd from PDFs. It's going to take a few weeks to do that. So yeah, anyway, so this is the idea. The autonomous researcher just keeps on running in a loop, like wakes itself up every once in a while. And I guess we have GitHub Actions if we make it all public, so it can wake itself up like that. But it would just like wake itself up once a day or twice a day on each cluster and try and do a little bit of work and then write the results. Maybe some clusters it could use more often. Like, because I have Eureka as well, and that can be totally utilized by it. But it's a little slower and a little older. Yeah, so there you go. What do you think?

### Assistant

I think it's a sound idea, and it's buildable mostly from parts you already have: Slurm, CVMFS, RAGFlow, Aleph, the OCR corpus, and the per-paper recipe you've already proven twice. A few things would make it much more likely to work.

**Split it into two loops.** You were right that there might need to be several.
- **Scout loop:** cheap and fast. It reads OCR'd papers oldest to newest, scores them and writes a ranked queue. It only needs Aleph and the markdown, no simulation. This is a good fit for Eureka on a frequent schedule, since Eureka being older and slower doesn't matter much here.
- **Worker loop:** slow and careful. It claims the top paper from the queue and takes it all the way through: problem card, solver, Slurm jobs, verification, write-up. This can run on any cluster.

Each loop can then run at its own pace, and you can add more workers without them stepping on each other.

**Use one ledger repo, not six.** Six agents writing to six repos is where project-atlantis fell apart. Instead, use one repo with one directory per paper. A worker claims a paper by committing a claim file and pushing. If the push is rejected because another cluster got there first, it lost the claim and moves on. Git gives you that atomic check for free.

Every step gets committed: the problem card, the code, the sbatch script, job IDs, logs and results. Keep large raw outputs on the cluster or Hugging Face, and put only CSVs, figures and the report in git.

**Wake it with scrontab, not GitHub Actions.** For Actions to start jobs, a GitHub runner would need SSH keys into a national cluster's login node, which is a security conversation you don't want. Scrontab already runs as you, under your fairshare, on each cluster, with whatever frequency suits that cluster. Actions is still useful on the public repo side: building an index page of findings, linting reports, rendering the templates.

**RAGFlow for big docs: yes, but not as the source of truth.** It's great for finding things in a 400-page report, including figures. But both OCR and RAG chunking mangle equations and tables. Any number or equation that goes into a simulation should be checked against an image of the actual PDF page. Two more points:
- Check that the compute nodes can reach RAGFlow through squid.
- Have the loop delete each paper's dataset from RAGFlow when it's finished.

Also, your best targets so far are short, analytic papers of 20 pages or fewer. I'd let the scout rank the huge reports lower at first rather than designing around them.

**Creativity: yes, but labelled.** Have two modes:
- **Faithful:** run what the authors said they couldn't compute.
- **Creative:** extend or reinterpret what they did.

Every report should say which mode it is, and creative runs must state a hypothesis on the problem card before any code is written. Creative mode is where AI drift and confident nonsense will show up first.

**The report template.** Header and footer with provenance: the paper ID, models used, the commit, and Slurm job IDs. Then an outcome class:
- extended
- found an error
- matches the paper
- couldn't simulate
- inconclusive

Publish negative results too, because "couldn't do it" is useful data.

**The one real risk: public claims.** "Found an error in Pekeris eq. 9" is a public statement about a real scientist's work. Until the checking has a track record, I'd add one human gate: anything claiming an error or a new result waits for your approval before it goes public. Everything else can flow automatically.

One small thing: the handoff caps the corpus at 1980 on purpose (later papers mostly had the computers to run their own simulations), but you mentioned going to 2000. That's fine either way, but worth deciding on purpose.

**First milestone I'd aim for:** one worker on one cluster, run against the 13 staged papers. Lessen and Pekeris come first as known-answer tests: if the loop can't get back to your existing results, the checking stage isn't working yet. Then add the scout, then the second cluster.

---

### User

Oh, I also have probably Google Argon or Carbon available for this, and my GLM 5.1 or 5.3 subscription. It's not private. All this data is public. I think that we have [donated] tokens as well, but still we're going to end up with Qwen 3.8 or something. It's not going to be as good. And we can probably score some tokens from other places too. If I get a server up and running with a model on it, then we can also do that, like a big model. But yeah, there you go.

### Assistant

That works, and having several model providers is actually useful for this design. It means you can assign models by stage, not run everything on one.

**Which model for which stage**
- **Scout/triage:** Qwen on Aleph. This stage is high volume and low stakes: reading tens of thousands of abstracts and ranking them. A mid-tier local model is fine here, and it costs you no tokens.
- **Deep read and problem card:** your strongest available model. This is where judgment matters most: is this really something they couldn't compute, and is it worth doing?
- **Writing the solver:** GLM, since that's what the coding subscription is for.
- **Second solve and review:** a different model family from whichever one wrote the solver. Use the Google models or the donated tokens. "Solve it two ways" means much more if the two attempts don't share the same blind spots.
- **Write-up:** a strong model again, because this is what people actually read.

**Put the stage-to-model mapping in a config file in the repo, with fallbacks.** If the GLM quota runs out at 3 a.m., the worker should either drop to the next model or stop and wait. It should never just keep going on whatever it can reach. Record the model and version in every commit, so you can later see which models produced which results. If a big open model on your own server comes online later, it's one new line in that config.

**On the worry that Qwen won't be as good:** it matters less than you'd think, as long as the checking is done by plain code. Convergence checks, known-answer tests like Lessen and Pekeris, and the two-way solve catch bad output whichever model wrote it. A weaker model mostly means more failed attempts, and failures are cheap on your compute. Just cap the retries per paper so it gives up and moves on instead of grinding forever.

**Two things to check:**
- Read the GLM coding plan's terms. Some coding subscriptions only allow use through supported coding tools, not unattended API calls from a cron loop. It's better to know before the loop depends on it.
- What are Argon and Carbon? I don't recognize those as Google offerings, so I don't want to guess what they're good at.

---

### User

See, I kind of want it to be agentic loops rather than hard-coded loops. Some parts can be hard-coded, and we'll just make that with argon or carbon. But like, when it's doing stuff, I find it has to be an agentic loop, because when it starts operating the cluster, things can happen. CVMFS can be weird. Software may not work perfectly. So it's good to have the agentic loop. I also find that sometimes some creativity can come out of this. It can go off in an unexpected direction. And this would be good for reviewing papers. It might point something out that the initial writer or paper team did not notice themselves, and it can sort of, do some tests and write a paper on it and then put it on our repo. Also, is there a way to submit this stuff, like to some regulatory body that looks at papers? I don't really know how that would work, but we should think about that too. Yeah.

### Assistant

> _[tools: WebSearch "arXiv policy AI-generated papers 2026"; WebSearch "ReScience C journal replication computational"; WebSearch "Agents4Science conference AI authored papers 2026"]_

Agreed: make the work itself agentic. Operating a cluster is exactly where hard-coded scripts break. A CVMFS module goes missing, a library won't build, a job gets OOM-killed, and an agent can read the stderr and fix it the way you would. You've already seen this firsthand, since the Lessen solve took eleven failed runs before it worked.

I'd still put a thin hard-coded shell around the agentic part, which fits your point that some parts can be hard-coded:
- **Hard-coded:** wake up, claim a paper, set the token and wall-clock budget, commit at every step, enforce timeouts and retry caps, and hold the human gate before anything public.
- **Agentic:** everything inside each stage: reading the paper, writing the solver, debugging the cluster, interpreting results, writing the report.

The shell exists so a confused agent can't spend a week and your whole token budget on one paper. Inside it, the agent can do whatever it needs to.

**Creativity:** let it go off in unexpected directions, but make it write a short "tangent card" when it does. A paper on gust loads might lead it to something interesting about flutter. Rather than abandon the original paper or quietly change its goal, it records the idea as a new queue item and finishes what it started. You keep the unexpected discoveries, and the locked goal file still means something. Some of the best output will probably come from those tangents.

**Getting the results looked at:** there's no regulatory body for papers. Science checks itself through venues and peer review. Here are the options that fit, roughly from easiest to most prestigious:

1. **Your public repo:** everything goes here, including failures. You're already planning this.
2. **Zenodo:** gives each finished report a DOI, so it's citable and indexed (OpenAlex picks it up). It's free and has no review, so it's good for everything that passes your own human gate.
3. **ReScience C:** a fairly close existing fit. It's a platinum open-access peer-reviewed journal for computational research that encourages explicit replication of already published work, and it lives on GitHub, where each new implementation is published together with comments, explanations and tests. Peer review happens openly on GitHub, which suits this workflow. This work goes beyond replication, since it runs what the authors couldn't. But the Lessen-style results, which recreate their figure and then extend it, could probably be framed for it.
4. **Agents4Science:** a venue built specifically for this kind of work. Its call for papers asks for submissions primarily authored by AI systems, which are expected to lead hypothesis generation, experimentation and writing, and it does not preclude parallel or subsequent submission elsewhere. The 2025 edition received 315 submissions and accepted 48 papers. Worth checking whether there's a 2026 or 2027 round, because a paper about the system itself, with a few of its findings, is a natural fit.
5. **arXiv: careful here.** As of May 2026, if a submission contains incontrovertible evidence that authors didn't properly check LLM-generated content, all listed authors face serious consequences — reportedly a one-year ban from submitting new papers. AI-assisted work is still allowed, but only with a real human check of every claim and every reference. Never let the loop post there automatically.
6. **Journals in the field:** for the strongest findings, such as a real error in a widely cited result, write a proper paper with a responsible human author.

For most of these old NACA reports the authors are long gone and there's no errata process, so a published commentary with a DOI is how a finding gets into the record.

**Practical upshot:** build the human gate early, and have the report template produce something close to a Zenodo or ReScience submission. Then going from "the loop finished a paper" to "it has a DOI" is just you reading it and pressing approve.

Sources:
- [About ReScience C](https://resciencec.theoj.org/about)
- [Agents4Science call for papers](https://agents4science.stanford.edu/call-for-papers.html)
- [Exploring the use of AI authors and reviewers at Agents4Science (arXiv)](https://arxiv.org/pdf/2511.15534)
- [arXiv will ban authors who submit papers with LLM mistakes](https://economistwritingeveryday.com/tag/arxiv/)

---

### User

reconsider everything we have , and the goal, which is to recview, prove, and write about papers, autonomously.. taking away work from no one.. tho sometimes we may find older papaers we can simulate they could not at the time. .. i just switched models. to you, so thats why i want you to recondider the procect.. state the project case, its requirements, its benifits, and the process . think about it for a bit, feel free to search..

### Assistant

> _[tools: memory read; WebSearch "DOE Genesis Mission autonomous science status 2026"; WebSearch "AI agents re-analyze historical scientific papers simulate old results"; WebSearch "AI reproducibility agents replicate computational papers benchmark 2026"]_

Here's my fresh read, having gone back over the handoff, the October design, and what the field has done this year.

## The case

**The claim:** a large body of mid-century public research contains analyses the authors explicitly could not finish because the compute didn't exist. Modern HPC plus agents can finish them, cheaply, in bulk, and publish what comes out. Nobody is doing this work today, so there's no one to displace. The authors are mostly gone, the reports are public domain, and the questions they left open are still real questions.

**Why now:** 2026 has produced a cluster of benchmarks on exactly the sub-skill this needs: agents reproducing computational papers from the text alone. PRBench is a benchmark of 30 expert-curated tasks spanning 11 subfields of physics, and its headline failure modes are errors in formula implementation, inability to debug numerical simulations, and fabrication of output data. In social science, frontier LLM agents are quite successful at re-implementing analysis code, and errors mostly come from papers' underspecification of methods. In materials science, agents were tested on 85 curated claims from real papers, and current agents achieve low overall success rates. The HEP community has said out loud that this paradigm opens the door to automatic reproducibility of published results.

So the capability is real but fragile, and everyone is building benchmarks. Almost nobody is building the production loop, and nobody I can find is pointing it at the pre-computer literature where the payoff is extension rather than replication. The two completed papers are consistent with the literature: it works when the paper is short, analytic, and the verifier is plain code.

**Reframe one word:** "prove" is too strong. What the loop can do is compute, compare, and extend. "Prove" happens rarely and should never be a claim the system makes on its own.

## Requirements

**Already have:**
- Corpus: 96k NTRS docs, 1950s OCR'd, 1960s in progress. This is a public dataset in its own right.
- Compute: Vulcan and Eureka, Slurm, CVMFS, SoftMig slices, squid allowlist.
- A proven per-paper recipe (PROCESS.md) and two known-answer results.
- Aleph as the model gateway, RAGFlow for big docs, multiple external model options.

**Must build:**
- The ledger repo: one directory per paper, claim-by-push, state file per paper, commit every stage.
- The worker: a thin hard-coded shell (wake, claim, budget, timeout, commit, gate) around agentic stages.
- Verification that doesn't trust the agent: known-answer tests, two-grid convergence, a second solve by a different model family, and a check of every load-bearing number against a rendered PDF page.
- A locked goal file per paper and a tangent-card mechanism so creativity gets captured instead of causing drift.
- Report template with provenance header and outcome class, and a human gate before anything public.
- A model-routing config with fallbacks and per-paper token caps.

**Must settle:**
- A clear owner: this uses a national allocation, so it needs to be plainly an institutional project or plainly personal, not ambiguous.
- Publishing path and the terms of each model subscription for unattended use.
- The relevance filter design, which doubles as the loop's first stage.

## Benefits

- **To science:** recovered results, extended figures, and occasionally errors in the record, each with code, data, and a DOI. Negative results published too.
- **To Canada:** an open, bottom-up counterpart to what the US DOE is funding top-down through the Genesis Mission. There is no Canadian equivalent, and this would be a working example built on existing Alliance infrastructure for roughly the cost of tokens.
- **To Alliance users:** the loop is a template. Any researcher could point it at their own corpus under their own fairshare. That's the platform argument.
- **To the project itself:** the first real publication is probably the system paper plus a handful of findings.

## Process

1. **Scout** (Eureka, often, cheap model): rank OCR'd papers oldest to newest; score up analytic/uncomputed, down empirical. Writes the queue.
2. **Claim** (hard-coded): worker takes the top paper by pushing a claim file. Lost push means move on.
3. **Read and card** (strong model, agentic): equations by the paper's own numbering, inputs, limits, and what they couldn't compute. Big docs go through RAGFlow; every number used gets checked against the page image. Output is a pre-registered problem card with the locked goal and a mode flag: faithful or creative.
4. **Build and run** (coding model, agentic): solver, known-answer validation, Slurm job, convergence check. Retries capped.
5. **Verify** (different model family, agentic): independent second solve and review against the card, not against the first solver's output.
6. **Write** (strong model): templated report with provenance and outcome class. Everything committed.
7. **Gate** (human): anything claiming an error or a new result waits for you. Everything else flows to the repo and Zenodo automatically.
8. **Release the paper** from RAGFlow, next.

**One change from the earlier plan:** don't run it unattended on day one. Run it supervised through the 13 staged papers first, with Lessen and Pekeris as the tests that must pass. That gives the verifier a track record before it's allowed to publish on its own.

---

### User

i feel like even if its not something new , we shoud simulate the good ones, and write about it, and sace the files i wanted to save from each one..

### Assistant

Agreed, and I think that's the better default. Novelty as the filter would throw away most of the value.

A few reasons it's the right call:

- **The replication itself is the product.** A 1952 report with a modern, open solver attached, its tables regenerated, and its figures redrawn is useful to anyone who picks that paper up later, whether or not anything new fell out. ReScience C exists precisely because that work is worth publishing on its own.
- **"Nothing new" is still a result.** "Modern solver agrees with the 1951 hand calculation to four figures" is a finding. It tells you the old method was sound and gives the next person a validated starting point.
- **Novelty-hunting is where drift lives.** If the loop is rewarded for finding something, it will find something. If it's rewarded for finishing the paper correctly, it stays honest, and the real discoveries show up on their own as they did with Pekeris.
- **Volume builds the track record.** Fifty clean replications are what let you trust the verifier when it does claim an error.

So the selection rule becomes simply: **is this paper simulatable with what we have?** Not "is there a gap." The scout scores for computability, the outcome class on the report records what happened, and "extended" or "found an error" are just two of the possible outcomes rather than the goal.

For the files, I'd fix the per-paper directory now so every report looks the same:

```
papers/NTRS-19930092040/
  source/     paper.pdf, paper.md (OCR), pages/ (rendered PNGs of load-bearing pages)
  card.md     the problem card and locked goal
  sim/        solver code, environment file, module list
  slurm/      job scripts + every log, failures included
  results/    CSV, figures, RESULTS.md (auto-written)
  review/     second-solve output and reviewer notes
  report.md   the templated write-up
  state.json  stage, models used, job IDs, commits, outcome class
```

Everything in there goes to git except anything large in `results/`, which gets a pointer to project storage or Hugging Face. That's your saved files from each one, and it's also exactly the bundle a ReScience or Zenodo submission wants.

Is that the set of files you had in mind, or were there others you wanted kept per paper?

---

### User

i guess the overall project will just spit out , sciencey papers. with results from simulations, jobs , scripts to run the simulations, and a read of the paper, and a write of a tempolated respoinse to the paper based on the data provided by the results .. not only ones that didnt have compute back in the day, but other good ideas, be kewl to let ai be creative, so perhaps it sees something we dont. we cant be too explicit, but we can give it a wide enough birth to find neet stuff. it would be kewl if they got submitted, but saved to github is kewl now . we shoudl know how to refrence, the goal is to write papers , show ai doing good work, putting u alberta on it, amii too, perhpas even putting allaince name on it , be kewl not to make em look bad..

so i guess try and restate the project, we'll get in to detaisl later

### Assistant

**The Autonomous Researcher** is a system that reads historical scientific papers and writes new ones in response.

It runs as ordinary Slurm jobs on Alliance clusters, under a normal user allocation. It works through a public corpus of mid-century US federal research reports (NASA/NACA first, 1950 onward), one paper at a time. For each paper that can be simulated with modern tools, it reads the paper, decides what's worth computing, writes and runs the simulation on the cluster, checks the result independently, and writes a templated response paper grounded in that data. Everything it produces is saved: the source paper and its OCR, the simulation code, the job scripts and logs, the results and figures, the review, and the final write-up. All of it goes to a public GitHub repo as it happens.

The response papers fall into a few kinds. Some reproduce the original work with modern methods and confirm it. Some finish calculations the authors couldn't do at the time. Some follow the AI's own line of thought about the paper into territory the authors didn't cover. The system is given room to be creative, within a scope wide enough to notice things people missed but with a process that keeps it from drifting. Every paper states plainly which kind it is and what was found, including nothing.

The goal is to show AI doing careful, useful scientific work at scale, openly, on public infrastructure, with the University of Alberta, Amii, and the Alliance named on it. Nothing it does takes work from anyone, because no one is doing this work. The output is a growing body of citable, reproducible papers; a public dataset of OCR'd historical research; and a working template any researcher could point at their own corpus. Submission to venues comes later; the repo is the publication for now.

**The one rule above all others:** nothing goes out that would embarrass the names on it. Every claim is backed by code and data in the repo, a human reads anything that claims an error or a discovery before it's public, and the system never submits anywhere on its own.

---

### User

So I think that this is an adequate description of it. Let's focus on like the process, the things that I need, the process that's going to happen, like try and dig into the details a little bit, but still high level enough that we're just talking about it and trying to flush out how it should work and what bits will do what, and stages and stuff like that. It sounds like you've got a pretty good idea. I do like the two-stage approach. I do like the first scan that sort of looks for the good ones. Maybe it copies all the correct files into the repo or something, and then the next scan comes along and finds directories of data in the repo and works on them. I'm not quite sure how it would go, and we can also use GitHub Actions. I think GitHub Actions can push documents into our RAG flow, so that might be useful. And some of that could be coded, but some should be agentic. Yeah, but yeah, give me a plan. Let's flesh this out. Maybe not a plan, but just the process. Let's flesh out the process that we're going to use. And actually maybe do some research to find out what other institutions have done. I think one of the not Stanford, but so one of the other major schools has done something like this, and I think the Chinese universities are doing something like this. Yeah.

### Assistant

> _[tools: WebSearch "Shanghai AI Lab InternAgent autonomous scientific discovery"; WebSearch "university autonomous AI scientist system HPC end-to-end papers 2026"; WebSearch "Kosmos AI scientist Edison FutureHouse"; WebSearch "DeepScientist Westlake OR AI-Researcher HKU autonomous research agent"]_

Here's what others have built, then the process.

## What others have done

- **Sakana / UBC / Oxford, The AI Scientist.** In March 2026 Nature published research describing The AI Scientist, a system that autonomously navigates the research pipeline from ideation to publication, with a Vector Institute faculty member as co-author. It also built an automated reviewer to evaluate AI-generated papers that predicts conference acceptance decisions well. Scope is ML research on ML papers.
- **Shanghai AI Lab, InternAgent-1.5.** A unified system for end-to-end scientific discovery across computational and empirical domains, running complete computational or wet-lab experiments in earth, life, biological and physical domains. Open source. The closest thing to a general-purpose version of this.
- **Westlake University, DeepScientist.** Goal-oriented, fully autonomous discovery over month-long timelines; it implemented and tested over 1,000 hypotheses in two weeks on one task. Notable for the long-horizon, keep-running design.
- **HKU, AI-Researcher.** Pipeline is collect → filter → ideate → implement → validate → write → review, open source, with a benchmark. Again ML-on-ML.
- **Edison/FutureHouse, Kosmos.** One run can read 1,500 papers and write 42,000 lines of code; at least 79% of its findings are reproducible. Commercial, biology-focused, vendor-hosted.
- **Closest to this infrastructure: HPC-AutoResearch (Japan).** A proof-of-concept for autonomous execution of compiled-code research workflows in HPC, built around split-phase execution because batch queues kill agent loops that expect to run continuously. That's the same problem the heartbeat and git design solves.

**What none of them do:** run on a national cluster under ordinary user fairshare, with git as the durable state, aimed at a public historical corpus. The ML-on-ML systems have a self-grading problem (the AI judges the AI). This domain has a better property: physics gives you plain-code ground truth.

## The process

Think of it as **the repo is the bus**. Every stage reads the repo, does its thing, writes back. No stage talks to another directly. That's what lets the stages run on different clusters, at different frequencies, with different models.

**Stage 0: Corpus (done/running, hard-coded).** Harvest, OCR to markdown, manifest. Lives in project storage, not the repo. This is the raw material.

**Stage 1: Scout (hard-coded shell, agentic scoring).** Runs often, cheap model, Eureka is fine. Walks the manifest oldest to newest, skips anything already in the repo. For each paper: reads the abstract and first few pages of OCR, scores it on computability (analytic, equations present, has a numeric table or figure to regenerate, short enough to handle), and on interest (a stated limitation, a "could be extended," an odd result). Papers over a threshold get a directory created in the repo with the PDF, the markdown, a `scout.md` with the score and the one-paragraph reason, and `state.json` set to `candidate`. Below threshold: a line in a reject log so it's never rescanned. This is the "copies the right files into the repo" step.

**Stage 2: Intake (hard-coded).** Triggered by new `candidate` directories. Renders the pages to PNG, pushes the document into RAGFlow for the big ones, pulls a prior-art check from OpenAlex (has anyone done this computation since?), writes `intake.md`, sets state to `ready`. This is where GitHub Actions fits well, with one caveat: a cloud runner can't reach RAGFlow inside the cluster unless you expose it. A self-hosted runner on a cluster-side VM, or simply a cluster-side job that does the same thing when it sees new directories, avoids that.

**Stage 3: Read and plan (agentic, strong model).** Worker claims a `ready` paper by pushing a claim file. Reads the paper properly, using RAGFlow for the long ones and the page images for anything load-bearing. Writes `card.md`: what the paper did, what we will compute, which equations by their numbers, inputs and boundary conditions, how we'll know it worked (the validation target), and the mode: reproduce, extend, or explore. In explore mode it must state the hypothesis up front. The card becomes the locked goal for everything after. State: `planned`.

**Stage 4: Build and run (agentic, coding model).** Writes the solver, environment file, module list, sbatch script. Validates the solver on a textbook known answer before touching the paper's problem. Submits to Slurm, watches, reads stderr, fixes, resubmits. This is where CVMFS weirdness gets handled and where the agentic loop earns its keep. Capped retries and tokens. Every attempt committed, failures included. State: `ran`.

**Stage 5: Verify (agentic, different model family).** Starts from `card.md` only, not from stage 4's code. Produces an independent solution or at minimum an independent check of the key numbers, plus a convergence test. Writes `review.md` with agree/disagree and why. Disagreement sends it back to stage 4 once, then to a human. State: `verified` or `disputed`.

**Stage 6: Write (agentic, strong model).** Fills the report template from the card, results, and review. Header: paper, institutions, models used, commits, job IDs. Body: what they did, what we did, what we found. Footer: outcome class (reproduced / extended / found discrepancy / inconclusive / couldn't simulate), limitations, how to rerun. State: `drafted`.

**Stage 7: Gate (hard-coded + human).** Reports classed reproduced or inconclusive publish automatically. Anything claiming a discrepancy, an extension, or an explore result opens a PR and waits for a human. Approve merges it and, later, pushes to Zenodo for a DOI. State: `published`. Paper removed from RAGFlow.

**Side channel: tangents.** Any stage can write a `tangent.md` ("while doing this I noticed X might be worth computing"). Intake picks those up as new candidates. This is how creativity gets room without derailing the current paper.

## What's hard-coded vs agentic

| Hard-coded | Agentic |
|---|---|
| wake, claim, state transitions | reading the paper and deciding what to compute |
| budgets, timeouts, retry caps | writing and debugging the solver |
| rendering pages, RAGFlow push/remove, OpenAlex lookup | operating Slurm and fixing environment problems |
| template fill, provenance header, commit/push | the independent verification |
| gate rules | the write-up and the tangents |

## What you need to build, in order

1. The ledger repo layout and `state.json` schema (half a day).
2. Scout over the 1950s OCR (first real code; gives you a queue immediately).
3. Worker for stages 3 through 6 on one cluster, run supervised against the 13 staged papers.
4. Verify stage with a second model family.
5. Gate and templates.
6. Scrontab on both clusters, then Eureka running scout continuously.

Open questions for later: whether RAGFlow or page images is the primary read path for long papers, which models fill which stage given what's actually available, and where the shared model config lives.

---

### User

i think there shoudl be more review loops, to ensure its asking and answering the best questions

### Assistant

Agreed. The version I gave only reviews the answer. The expensive mistakes happen earlier, when it picks the wrong question, and no amount of checking the solver fixes a boring or wrong question. Here's where I'd add review, and what each one is for.

## Review points, stage by stage

**R1. Scout review: did we pick the right papers?**
A second model re-scores a sample of the scout's picks and rejects. Disagreements above some rate mean the scoring prompt needs work. Cheap, periodic, catches systematic bias (e.g. the scout only likes fluid dynamics).

**R2. Question review: is this the best question to ask of this paper?**
This is the one that matters most and the one I left out. Before the card is locked, the planner proposes several candidate questions for the paper, not one. A reviewer model, with the paper in front of it, ranks them on: does the paper actually contain enough to compute this, is the answer interesting whether it agrees or not, is it the thing the authors themselves wished they could do, and is there a cheaper question that answers the same thing. The planner then writes the card for the top one and records the others as tangents. Cheap in tokens, and it's where "asking the best question" lives.

**R3. Card review: is the plan sound before we spend compute?**
A reviewer reads the card alone and tries to break it. Are the equation numbers right against the page image? Are the boundary conditions stated or assumed? Is the validation target something that can fail? Does the stated method match the stated question? Card goes back once if it fails. Nothing gets a Slurm job until the card passes. This is the pre-registration gate.

**R4. Build review: does the code do what the card says?**
Before the main run, a reviewer reads the solver against the card, not against the results. Right equations, right units, right sign conventions, known-answer test actually present and actually passing. This is the drift check: code that works but computes something other than the card said.

**R5. Results review: do we believe it?**
The independent second solve, as before. Plus a plain-code checklist: convergence, conservation or symmetry where applicable, limiting cases matching the paper's own analytic limits.

**R6. Interpretation review: is the conclusion the right size for the evidence?**
After the draft, a reviewer reads results and report together and asks only one thing: does every claim in the report follow from the numbers, and is the outcome class right? "Found discrepancy" gets downgraded to "inconclusive" unless the evidence is clean. This is the one that protects the names on the paper.

**R7. Retrospective: what should we do differently next time?**
After publication, a short note on what went wrong in the loop itself: wasted retries, a bad question that passed R2, a reviewer that rubber-stamped. Committed to the repo. Periodically a model reads the last N retrospectives and proposes prompt changes, which a human approves. This is how the loop gets better at asking questions over time rather than just answering them.

## How the reviews stay honest

- **Different model family from the thing being reviewed**, every time. Same model reviewing itself agrees with itself.
- **Reviewer sees only the inputs it should.** R3 sees the card and the paper, not the code. R4 sees the card and the code, not the results. R6 sees results and draft, not the solver. Information isolation is what makes a review a review instead of a summary.
- **Reviews produce a verdict and a reason, committed.** Pass, revise, or escalate. A paper can bounce back once per stage; twice means a human.
- **Rubber-stamp detection:** if a reviewer passes everything, that's a signal, not a success. Track pass rates per review point.

## Cost

Reviews are cheap compared to runs. R1 through R4 and R6 are text in, text out, no compute. Most papers will spend more tokens being reviewed than being solved, and that's the right ratio. The expensive thing is a bad Slurm run or a bad public claim, and all of these sit upstream of those.

The flow becomes: scout → R1 → intake → questions → R2 → card → R3 → build → R4 → run → R5 → write → R6 → gate → publish → R7.
