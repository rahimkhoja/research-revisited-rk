<!--
COMPUTE PAPER TEMPLATE
For work whose main contribution is computational: the numerical method, its
implementation, and its performance on high-performance computing systems.

SOURCES
[IEEE]   IEEE Author Center, "Structure Your Paper",
         conferences.ieeeauthorcenter.ieee.org/write-your-paper
[IEEE-A] IEEE Submission Policies, "Guidelines for Artificial Intelligence
         (AI)-Generated Text", conferences.ieeeauthorcenter.ieee.org/
         author-ethics/guidelines-and-policies/submission-policies
[SC]     SC26 (ACM/IEEE Supercomputing conference) AD/AE Appendices,
         sc26.supercomputing.org/program/papers/ad-ae-appendices
         LaTeX template: github.com/jennfshr/sc26-repro

HOW TO USE
- Delete this comment and every "> INSTRUCTIONS:" block when the paper is done,
  then run: python3 templates/check_paper.py <paper.md> templates/COMPUTE_PAPER_TEMPLATE.md
- Instructions with no source tag are this project's own choices.
- Transfer the finished text to the venue's official template before submission.
  The venue's current author guidelines take precedence over this file.
-->

# <Title>

<Authors and affiliations>

> INSTRUCTIONS: Use a specific, concise, and descriptive title. Avoid
> unnecessary words such as "new" or "novel". Put the funder's name and grant
> information in a footnote on the first page [IEEE].

## Abstract

> INSTRUCTIONS: Write one self-contained paragraph of up to 250 words that
> summarizes the research, its conclusions, and their implications. Do not use
> abbreviations, footnotes, citations, or equations [IEEE].

## Keywords

> INSTRUCTIONS: List 3 to 5 keywords or phrases that describe the research, and
> define any abbreviations [IEEE].

## Introduction

> INSTRUCTIONS: Explain why the research matters, moving from the field to the
> specific topic. End with the research question or hypothesis, and state the
> motivation and expected contribution [IEEE].

## Methods

> INSTRUCTIONS: Give enough detail for someone else to replicate the work, with
> definitions of key terms and all relevant equations [IEEE].

### Problem and Equations

> INSTRUCTIONS: State the mathematical problem, its inputs, and its source.

### Numerical Method and Implementation

> INSTRUCTIONS: Describe the algorithm, discretization, solver, precision, and
> parallelization.

### Verification

> INSTRUCTIONS: Show agreement with known solutions, and show how the results
> change with resolution and solver tolerance.

## Results and Discussion

> INSTRUCTIONS: Present and interpret the results. Acknowledge limitations and
> avoid overstating importance [IEEE].

### Computed Results

> INSTRUCTIONS: Report the results, and compare them with published values where
> they exist.

### Performance

> INSTRUCTIONS: Report the hardware used, run time, and resources consumed, and
> how they change with problem size or processor count if this was measured.

## Conclusion

> INSTRUCTIONS: Summarize the key findings and their implications, state the
> work's benefits and shortcomings, and suggest future research [IEEE].

## Acknowledgments

> INSTRUCTIONS: If the paper contains AI-generated content, including text,
> figures, images, or code, name the AI system, identify the sections that use
> the content, and briefly explain the level of use [IEEE-A]. Disclosure is
> recommended but not required for editing and grammar [IEEE-A]. Acknowledge
> computing resources and reviewers.

## References

> INSTRUCTIONS: Cite only publications that directly support the work [IEEE].

## Appendix: Artifact Description and Artifact Evaluation

> INSTRUCTIONS: This appendix lets another researcher verify the results. The
> contents follow [SC], with some of its headings combined or renamed. Describe
> the mathematics, code, inputs, and machine.

### Artifact Description

#### Main Contributions

> INSTRUCTIONS: List the contributions that have computational artifacts, as
> C1, C2, and so on [SC].

#### Computational Artifacts

> INSTRUCTIONS: List each artifact (solver, job script, input data) as A1, A2,
> and so on, with its location (a DOI if it has one), the contributions it
> supports, and the figures or tables it reproduces [SC].

| Artifact | Location | Contributions | Figures and tables |
|----------|----------|---------------|--------------------|
| A1 | | | |

#### Expected Results

> INSTRUCTIONS: For each artifact, state the expected outcome and how it
> supports the contributions [SC].

#### Expected Reproduction Time

> INSTRUCTIONS: For each artifact, estimate the minutes needed for setup,
> execution, and analysis, separately [SC].

#### Artifact Setup

> INSTRUCTIONS: For each artifact, give the hardware requirements; software
> packages with versions and URLs; datasets and inputs, with how to obtain or
> generate them; and installation steps, including compilers and versions [SC].

#### Artifact Workflow and Parameters

> INSTRUCTIONS: Describe the main tasks and their dependencies, the parameters
> used and why they were chosen, and the number of repetitions where relevant
> [SC].

### Artifact Evaluation

#### Artifact Execution

> INSTRUCTIONS: Give the commands to install, compile, deploy, and run each
> artifact, and explain the main steps and their dependencies. An instruction to run a
> single script is not sufficient by itself [SC].

```bash
```

#### Artifact Analysis

> INSTRUCTIONS: Explain how raw output becomes the reported numbers and
> figures, what results to expect, how to judge whether they match the paper,
> and how they support the contributions [SC].
