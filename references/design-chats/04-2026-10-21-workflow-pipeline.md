# 04 — Autonomous research workflow pipeline

- **Date:** 2026-10-21
- **Topic:** Review of the existing repos (`example-using-agenticai`, `autonomous-researcher`, `project-atlantis`), a code review of project-atlantis's git coordination, the gated funnel (triage → prior art → deep read → problem card → build/run → verify → report), the plain-language 21-step process, anti-drift loops (locked goal file, two reviewers, solve two ways), and the tools/services list.
- **Source:** claude.ai chat, exported and sanitized (account names and personal details removed; tool calls summarized; an attached handoff file is not included).

---

### User

_[attached: a handoff file from the cluster — not included]_

ok so i wanted make an antonomous reseach workflow / pipeleine..

for now review what i have..

Ideally we need to come up with a proces, rather than details .. attached is a file, buit i also suggest you go to the repos ( the public ones )

I have Eueka and Vulcan Slurm Clusters

RagFlow , OpwenWebUI, any other tooling we need

I have an infenence cluster https://inference.vulcan.alliancecan.ca/

compute canada cvmfs

Kube pods if you need em too

the goal for now is , ai goes thru the research papers one by one, deciding if it can simulate to prove, or not , or best if they fild dtuff that is older and was never testsed, we woudl use the slurm clusers to test the idea, if its testable . i was thinking ragflow woudl be used with paper we are working with , as it chops up docs better , ocr is great but its not that great , so perhaps we use them to find the best stuff

### Assistant

I'll check the public repos and your notes, then give you a review and a proposed process.

> _[tools: memory read of project notes; web_fetch github.com/ualberta-rcg/example-using-agenticai; web_fetch github.com/ualberta-rcg/autonomous-researcher; web_fetch github.com/ualberta-rcg/project-atlantis; web_fetch example-using-agenticai/naca-papers/PROCESS.md]_

I went through the HANDOFF, both public repos, `PROCESS.md`, and project-atlantis. Here's the review, then a proposed process.

## Review: what you have

**Solid:**
- **Harvest + OCR are done properly.** Manifest as idempotency key, immutable worklists, weighted shards, atomic writes, failure ledgers, self-requeue. That's campaign-grade infrastructure. Nothing to redo.
- **`PROCESS.md` is the real asset.** The three validation bars, the "green exit code is not a result" rule, and the gotchas ledger are exactly what an autonomous loop needs written down. Your two runs turned it from an idea into a recipe.
- **project-atlantis already solved the orchestration problem.** Git-as-coordination with `claimed_*.jsonl` / `processed_*.jsonl`, TTL claims, pull-rebase-retry, multi-cluster with no central scheduler. That's the right pattern for this too, and you already trust it.

**Gaps:**
1. **There's no autonomous loop yet.** What exists is a human + coding-agent session following a recipe. The missing piece is a per-paper state machine that something can drive without you.
2. **"Never tested" is never checked.** This is the biggest risk. The pipeline asks "could they compute it?" but not "has anyone computed it since?" Lessen's shear layer is the example. As far as I know, the viscous tanh shear-layer neutral curve was worked out in the 1960s (Betchov & Szewczyk, Michalke). The lower branch is a nice result for you, but it may not be new to the world. You need a prior-art stage before anything gets called a new result. OpenAlex is already on your squid allowlist, so this is cheap to add.
3. **No pre-registration.** The agent currently decides what success looks like while it's building the solver. The claim and acceptance criteria should be fixed *before* the code is written. Otherwise the report ends up following the plan instead of the numbers, which is the exact failure Pekeris showed.
4. **No separation between generator and verifier.** The Autonomous Researcher design calls for one, but in practice the same session builds the solver and grades it.
5. **Small drift between docs:**
   - The handoff and `PROCESS.md` disagree on the Slurm `--account` name.
   - The handoff says StdEnv/2023 is sticky; `PROCESS.md` says scipy-stack/2026b needs StdEnv/2026.
   - `PROCESS.md` still points at the old `/scratch` corpus path.
   - The README says 937 GB; the handoff says 0.83 TB (probably TiB vs TB).
   - `STATUS.md` is stale.

## On RAGFlow vs OCR

I think this is a false choice, because they belong to different stages.

- **OCR markdown is good enough for triage.** To decide "is this analytic, and did they say they couldn't compute something?", you need prose, not perfect equations. It's cheap and corpus-wide.
- **RAGFlow is the workbench for a shortlisted paper.** Load it, work it, remove it when done. It pays off most on the big contractor reports (>100 pp), where chunked retrieval actually matters. It can also hold a small set of related papers (the paper plus its follow-ups).
- **The PDF page images are the ground truth for equations.** No text pipeline gets 1950s typewritten math right reliably. For load-bearing equations and tables, the verifier renders the page and checks it with a vision model. `PROCESS.md` already says this; it just needs to become a gate instead of advice.

## Proposed process: a funnel with gates

Each paper moves through states in a git ledger (atlantis-style). Every transition writes a small JSON record with a reason, and rejections are kept, not deleted.

```
corpus → TRIAGE → PRIOR-ART → DEEP READ → CARD ✋ → BUILD/RUN → VERIFY → REPORT
96k        all       ~top 5%     ~top 1%     gate      Eureka→Vulcan   independent   +outcome class
```

**1. Triage (every OCR'd doc, cheap model on Aleph, batched Slurm job)**
- Start with a regex pre-pass for deferral language ("laborious", "graphical", "a digital computer", "beyond the scope", "could not be evaluated", "relaxation").
- Then the LLM reads the title, abstract, first pages and conclusions, and emits structured JSON:
  - type of work
  - deferral quotes, *with page numbers*
  - testability class
  - rough compute size
  - domain
- No quote, no promotion. That one rule kills most hallucinated "this looks promising" scores.

Testability classes worth using:
- **A. Deferred computation:** the equations are set up but not fully solved. This is the gold.
- **B. Approximation stress-test:** solve exactly and show where their simplification breaks (Pekeris, gust loads).
- **C. Proposed but untested design or idea:** needs a CFD/FEA model of a device. Harder, but the most "never tested".
- **D. Re-analysis of their data tables.**
- **E. Not simulable:** wind tunnel, flight test, surveys. Rejected with a reason.

**2. Prior art (OpenAlex)**
- Answer three questions: who cited this paper, did anyone solve the same problem later, and is this already textbook?
- Output a novelty level: *new to the world* / *new to this paper* / *already done*.
- "Already done" isn't wasted. It becomes a free validation case, because the agent can check its solver against the later published answer.

**3. Deep read (shortlist → RAGFlow workbench + page images)**
- Pull out the equations by the paper's own numbers, the parameters, the boundary conditions, what they computed and how, and what they deferred.
- The vision check against the PDF is mandatory here.

**4. Problem card: the pre-registration, and your human gate ✋**
- A one-page card fixed *before any code exists*:
  - the claim to test
  - a known-answer validation case
  - acceptance criteria for the three bars
  - a compute budget
  - which cluster to run on
- A verifier agent checks the card against the PDF.
- You approve cards at first. Reviewing a card takes minutes; reviewing a finished run takes hours. Once card approval is boring and you're rubber-stamping it, make it autonomous.

**5. Build and run (agent harness, as an ordinary Slurm job)**
- This is `PROCESS.md` steps 4–6, essentially unchanged.
- Develop on Eureka. Promote to Vulcan only for sweeps or arrays.
- The budget from the card is a hard cap: if it's exceeded, the paper goes back to the card stage instead of looping forever.

**6. Verify (separate context, ideally a different model)**
- The verifier gets the card, the outputs and the PDF, *not* the builder's reasoning.
- It's adversarial: re-run the convergence check, try to break the claim, and compare the numbers against the card's criteria.

**7. Report, with an outcome class**
- Every finished paper gets one: *confirmed* / *extended* (new results) / *contradicted* (error found, like Pekeris eq. 9) / *untestable after all*.
- Negative and "already done" outcomes are published too. They make the pipeline credible.

**Feedback loop:** outcomes go back into triage scoring, so you learn which signals actually predict a successful paper. This also answers the 1961–70 question with data. Measure the yield per category and year on the 1950s first, then decide whether 2.45M pages of OCR is worth the GPU time.

## Where your tooling fits

| Piece | Role |
|---|---|
| Aleph | Every LLM call: small model for triage, strong and vision models for read/card/verify |
| Slurm (Eureka → Vulcan) | Triage batches, agent loops, solvers. Agents run as jobs under fairshare |
| RAGFlow | Per-paper workbench: load on shortlist, delete on report |
| Git ledger | State machine and claims (atlantis pattern), plus the experiment record |
| OpenAlex | Prior-art stage |
| Kube pods | Long-lived services only (RAGFlow, maybe a status dashboard). Keep agents off them |
| Open WebUI | Your human window into cards and reports |

## What to build first, in order

1. The ledger and state schema.
2. Triage on the 8,482 docs you already have OCR'd.
3. The prior-art check.
4. The card format, then hand-run it on papers #3–#13 from your queue to tune it.

Everything after that is the loop you've already proven twice.

Want me to turn this into a doc for the repo, with the state schema and the card template written out?

---

### User

did you look at project atlantis

### Assistant

Only the README, not the code. Let me look at the actual scripts and docs.

> _[tools: web_fetch project-atlantis/tree/main/scripts; web_fetch project-atlantis/tree/main/docs; web_fetch raw scripts/run_pipeline.py; web_fetch raw .gitattributes]_

Not the code, the first time. My earlier answer was based only on its README. GitHub blocks directory listings for me, so I've now read `scripts/run_pipeline.py` and `.gitattributes` directly. The pattern is still the right one to reuse, but the implementation has issues that matter much more at 96k papers than at a few hundred tiles.

**What's good, and worth keeping:**
- No database: the repo is the scheduler, so Eureka and Vulcan can coordinate without a central service.
- Claims expire after a time-to-live (TTL), so a dead job's work frees itself.
- `process_record.json` per unit gives you provenance.
- `--workdir` processes in temp space and copies the result back.
- Big rasters go through Git LFS.

**Problems I found:**

1. **Two jobs appending to the same `.jsonl` will conflict.** `.gitattributes` only sets LFS for the `.tif` files; there's no `merge=union` on the `.jsonl` files. When two workers both append to `claimed_tiles.jsonl` and push, the second one's `git pull --rebase` hits a conflict on the end of that file. Because it runs with `check=False`, the conflict is ignored and the clone stays stuck mid-rebase. Every later push from that clone then fails silently.
2. **A worker never checks whether its claim actually won.** It picks tiles, appends claims, and pushes. If two workers pick the same tile and both pushes get through, both process it. The random shuffle makes this rarer, but nothing prevents it.
3. **Failed tiles retry forever.** A failure is only printed. The claim expires and the tile gets picked again, with no attempt counter and no way to mark it as permanently broken. The OCR campaign already solved this with attempt counts and `--accept-partial`; atlantis doesn't have it.
4. **`git_pull_safe` can lose work.** It does `add -A`, then `stash`, `pull --rebase`, `stash pop`, ignoring failures at each step. If the `stash pop` conflicts, the stash is left behind and nobody notices.
5. **The `flock` lock only protects jobs that share one clone.** On Lustre it depends on the mount supporting `flock`. Across clusters it does nothing, which is fine, since separate clones are the cross-cluster case anyway.
6. **Every claim is a commit on one growing file.** At tile scale that's fine. At 96k docs times several stages, history churn and rebase contention become a real cost.

**How I'd adapt it for the researcher:**

- **One state file per paper, `ledger/<doc_id>.json`, instead of shared append-only `.jsonl` files.** Two workers touching different papers then never conflict. Two workers touching the *same* paper get a real git conflict, and that conflict *is* the race detection: if your rebase conflicts on that doc, you lost the claim and should skip it.
- **Claim, push, then re-read before doing any work.** Only proceed if the file still names your worker.
- **Record failures in the state file:** add `attempts`, `last_error`, and a terminal `failed` state after N strikes, the same way the OCR ledgers work.
- **Fail loudly on git errors.** Use `check=True` around rebase and stash; a job that can't sync should exit rather than keep going.
- **Claim in batches for the cheap stages.** Triage should claim a whole shard (for example a year × category chunk) in one commit, not one paper per commit. Per-paper claims only make sense from the deep-read stage onward, where each unit is hours of work.
- **Keep big artifacts out of git.** The repo holds ledger state, problem cards, small results and reports. PDFs, OCR output and RAGFlow data stay on project storage, referenced by `doc_id` and sha256.

The big question I can't answer from the code: has atlantis actually run many array tasks at once without hitting point 1? If it ran mostly at small batch sizes, you probably never saw it.

---

### User

i also have a beefy GLM coding subscription. so i can use GLM 5.3, or 5.4 when it comes out

yes this is not fully completed. but you see what I want to do ..

i need a proces, like look at doc, find papers that work for us, i guess from oldest to newest, feed into ragflow, process it , like research the papers, then decide how to simulate it. run the slurm job with cvmfs tools n such, review the job, update the job if needed, rerun the job, look at results, keep all versions of the file, like keep commiting.. when results are out and you are happy review the questions agian, we shoudl review findings, to make sure you are on target, dont want to waste compye time. then so a final write up of the results and how it relates to the paper, i guess i need a templsye..

if possible i woudl run this on many clustyers, prehaps with cron. git could be used to save the info ..

project atlantis tried to do this..

why dont you give me a process, we dont need the details, expalin all the parts

like basic steps , simple sentences, load , review for this, review for that,

### Assistant

Here's the process in plain steps.

## The parts

- **The ledger repo.** One git repo holds everything: a state file per paper, plans, job scripts, results, reviews and write-ups. Every change is a commit, so every version is kept.
- **The worker.** A small script that cron starts on each cluster. It does one step on one paper, commits, pushes and exits.
- **The builder model.** GLM 5.3 (5.4 later) on your coding subscription. It writes the solvers and job scripts.
- **The cheap model.** Something small on Aleph. It reads and sorts thousands of papers quickly.
- **The reviewer model.** A different model from the builder, so the work isn't grading itself.
- **RAGFlow.** The workbench for the paper currently being worked on. A paper is loaded when work starts and removed when it's done.
- **Slurm + CVMFS.** Where the jobs run. Eureka for tests, Vulcan for big runs.

## How the clusters share work

1. Cron starts a worker on a cluster.
2. The worker pulls the repo.
3. It finds a paper that is waiting for a step and claims it.
4. It does that one step.
5. It commits the result and pushes.
6. It exits. The next cron run picks up the next step.

Small steps mean many clusters can work at once without stepping on each other.

## The steps for one paper

**Find**
1. **Pick.** Take the next paper, oldest first.
2. **Skim.** The cheap model reads the title, abstract and conclusions.
3. **Review for fit.** Is it theory or math, not a wind-tunnel test? Did they say something couldn't be computed? Keep it or reject it, with a reason and a quote.
4. **Review for prior art.** Has anyone solved this since? Check OpenAlex. If it's already done, mark it as a validation case instead.

**Understand**

5. **Load.** Put the paper into RAGFlow.
6. **Research.** Read the whole paper. Pull out the equations, numbers, assumptions, what they did and what they couldn't do.
7. **Check the math.** Compare the key equations and tables against the PDF page images. OCR mistakes stop here.

**Plan**

8. **Decide.** Can we simulate it? How? What question are we answering?
9. **Write the plan.** One page: the question, the method, a known-answer test, what counts as success, and a compute budget.
10. **Review the plan.** Is it on target? Is it worth the compute? This is the main gate. You approve plans at first.

**Build and run**

11. **Build.** The builder writes the solver and the Slurm script, using CVMFS modules.
12. **Test small.** Run a tiny job on Eureka first.
13. **Review the job.** Did it run? Did it use the right resources? Read the logs.
14. **Fix and rerun.** Update the job and run it again. Commit every version, failures included.
15. **Run for real.** Use Vulcan when the job needs a sweep or more nodes.

**Check**

16. **Review the results.** Are the numbers sane? Did they converge? Do they match the paper where they should?
17. **Review against the plan.** Go back to the questions in the plan. Are we answering them, or did we drift? If we drifted, stop before spending more compute.
18. **Independent review.** The reviewer model checks the results without seeing the builder's reasoning, and tries to break them.

**Finish**

19. **Write up.** Fill in the template.
20. **Final review.** Does the write-up match the numbers?
21. **Close.** Remove the paper from RAGFlow, mark it done, and push.

## Rules for every step

- Commit after every change. Never delete a failed run.
- Every reject or stop gets a written reason.
- If a paper goes over its budget, it goes back to planning instead of looping.
- The reviewer is never the builder.
- A job that exits cleanly is not proof the result is right.

## The write-up template

1. **The paper:** who, when, and what they were trying to do.
2. **What they could and couldn't compute,** with quotes.
3. **What we asked:** the question from the plan.
4. **How we tested it:** their method versus ours.
5. **Validation:** the known-answer test and the convergence check.
6. **Results:** the figures, theirs next to ours.
7. **Verdict:** one of *confirmed*, *extended* (new results), *contradicted* (error found), *already known*, or *not testable*.
8. **What it means:** how the result relates to the paper today.
9. **What went wrong along the way:** the failed runs and lessons.
10. **How to reproduce it:** job IDs, commits and modules.

Atlantis already proved the cron, git and claims part works. This adds the review gates around it, so compute only gets spent on papers that pass.

---

### User

ok this is pretty good, i feel like when ai writes code, it looses context of the real goal, and makes the code work, but not do the specfic goal, we need loops in all processes, like the first step, we could have a second review of the info. we could also try better to solve this, like do it trwo ways or something like that, but make sure we follow the process, every run commit, even every stage, so you have the progression. .

### Assistant

You're describing **goal drift**: the builder optimizes for "the code runs" instead of "the code answers the question." The fix is to make the goal something every loop has to check against, not something the builder remembers.

## The goal file

- At the plan step, write a short **goal file**: the question, what success looks like, and what the answer must be compared against.
- The goal file is **locked** once you approve the plan. Only a human can change it.
- Every step starts by re-reading the goal file.
- Every review ends with the same question: *does this still answer the goal?*

## The loop inside every step

Every step, not just the coding steps, runs the same loop:

1. **Do** the step.
2. **Commit.**
3. **Review** it against the goal file.
4. **Commit** the review.
5. If the review fails, **fix**, commit, and go back to review.
6. If it passes, move to the next step.
7. After 3 failed rounds, **stop** and flag it for you. Don't loop forever.

Every do, every review and every fix is a commit. The git history then shows the whole progression of a paper, including the wrong turns.

## Two reviewers

- The first review is done by one model.
- The second review is done by a different model that hasn't seen the first review.
- If they disagree, the step doesn't pass. A third look, or you, settles it.
- Use this on the important steps: deciding if a paper fits, checking the math, approving the plan, and accepting results.

## Solve it two ways

- From the same locked plan, build **two independent solutions**.
- Use a different method for each (for example, spectral versus finite difference, or shooting versus a matrix eigenvalue solve).
- Use a different builder for each if you can: GLM for one, another model for the other.
- Neither builder sees the other's code.
- **If they agree,** you have real confidence.
- **If they disagree,** that's a finding to investigate, not something to average away.

## Anti-drift checks

- **Tests come first.** The known-answer test and the success checks are written from the plan *before* any code exists. The builder can't edit them.
- **Explain it back.** The reviewer reads the code and writes in plain words what it actually computes. Then it compares that description to the goal file. This catches "it works, but it solves a different problem."
- **Numbers before words.** Results are checked before any write-up text is written, so the write-up follows the numbers, not the plan.
- **Re-read the paper.** At the results stage, the reviewer goes back to the original paper, not just the plan, to catch drift that got into the plan itself.

## The process with loops

**Find**
1. Pick the next paper, oldest first. Commit.
2. Skim and decide if it fits. Commit.
3. **Two reviewers** check the fit decision. Loop until they agree. Commit.
4. Check prior art. Review it. Loop. Commit.

**Understand**

5. Load the paper into RAGFlow. Commit the state change.
6. Research it and extract the equations, numbers and limits. Commit.
7. Review the extraction against the PDF pages. Loop. Commit.

**Plan**

8. Write the plan and the goal file. Commit.
9. **Two reviewers** check the plan. Loop. Commit.
10. Write the tests from the plan. Commit.
11. **You approve.** Lock the goal file. Commit.

**Build and run (done twice, once for each method)**

12. Build the solver and job script. Commit.
13. Review the code with the explain-it-back check. Loop. Commit.
14. Run a small test on Eureka. Commit the logs.
15. Review the job. Fix and rerun. Commit every run.
16. Run the full job on Vulcan. Commit.

**Check**

17. Compare the two methods. Commit.
18. **Two reviewers** check the results against the goal file and the original paper. Loop. Commit.
19. If the results drifted, stop and send the paper back to planning. Commit the reason.

**Finish**

20. Write up from the template. Commit.
21. Review the write-up against the numbers. Loop. Commit.
22. Remove the paper from RAGFlow, mark it done, and push.

## Rules

- The goal file is the boss; every review answers to it.
- Every step, run, review and fix is a commit.
- The builder never reviews its own work.
- Three failed loops means stop and ask, not try harder.
- Disagreement between the two methods or the two reviewers is information. Keep it.

The cost is roughly double the compute on the build stage. That's cheap compared to finding out after a full Vulcan run that the code solved the wrong problem.

---

### User

So what tools / services do we need

### Assistant

You already have most of it. The missing pieces are mostly glue you write yourself.

## Already have

- **Vulcan and Eureka.** Slurm clusters for running jobs.
- **CVMFS + Lmod.** The solver software (scipy-stack, FEniCS, OpenFOAM and so on).
- **Aleph.** Cheap triage models, reviewer models, and a vision model for checking PDF pages.
- **GLM coding subscription.** The main builder.
- **RAGFlow.** The workbench for the paper being worked on.
- **Open WebUI.** Your window for reading plans and results.
- **Kube.** For long-running services only.
- **GitHub org.** Where the ledger repo lives.
- **The corpus.** PDFs, OCR output and the manifest.

## Need to build (your own code)

1. **The ledger repo.** One state file per paper, plus folders for plans, goal files, jobs, results, reviews and write-ups.
2. **The worker.** One script that pulls the repo, claims a paper, runs one step, commits, pushes and exits.
3. **Step prompts.** One prompt per step and one per review, all built around the goal file.
4. **Templates.** For the goal file, the plan, the reviews and the write-up.
5. **A role config.** Which model does which job: triage, builder A, builder B, reviewer 1, reviewer 2.
6. **The agent harness.** Something that runs the builder inside a Slurm job with file and shell tools. GLM's coding plan can sit behind an existing coding agent, or you can use your own harness.

## Need to add or set up

- **Scheduling with scrontab instead of plain cron.** Slurm's cron runs the workers as jobs, so nothing runs on the login nodes. It needs to be enabled on both clusters. *(Later revised: not available; see chat 06.)*
- **Squid allowlist entries for the services jobs must call:**
  - the GLM API host
  - your RAGFlow API
  - Aleph
  - GitHub
  - OpenAlex is already on the allowlist.
- **Credentials per cluster:**
  - a deploy key for the ledger repo
  - a GLM API key
  - a RAGFlow API key
  - Aleph keys already come through PAM.

  Keep them in files only you can read, never in the repo.
- **A second builder model.** For "solve it two ways", use one from a different family than GLM. Use something on Aleph, or a paid model.
- **A prior-art lookup.** A small client for OpenAlex.
- **PDF page rendering.** `pdftoppm` (poppler), so the vision model can check equations.
- **An approval method.** The simplest is GitHub pull requests: each plan opens a PR, and merging it means approved. That also locks the goal file.
- **Notifications.** Email or a chat webhook when a plan is waiting for you or a paper gets stuck.
- **Budget tracking.** Use `sacct` to record compute spent per paper against its budget.
- **Artifact storage.** Big outputs stay on project space. Git stores only small files plus pointers to the big ones.

## Nice to have later

- **A status dashboard.** How many papers are at each step, what's stuck, and compute spent.
- **Containers (Apptainer).** For solvers that aren't on CVMFS.
- **A results archive.** A Hugging Face dataset or Zenodo for finished write-ups, once you have a write token.

Most of the real work is items 1–4 of the build list. Everything else is configuration.
