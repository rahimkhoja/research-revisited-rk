<!--
AEROSPACE PAPER TEMPLATE
For computing a result that an earlier aerospace paper set up but could not
calculate.

SOURCES
[AIAA-T] AIAA journal manuscript template and Journal Author guidelines,
         aiaa.org/publications/journals/journal-author
[AIAA-N] AIAA Editorial Policy Statement on Numerical and Experimental
         Accuracy, numerical criteria 1 to 6
[AIAA-E] AIAA Ethical Standards for Publication, sections 3.1 and 3.2
[SC]     SC26 (ACM/IEEE Supercomputing conference) AD/AE Appendices,
         sc26.supercomputing.org/program/papers/ad-ae-appendices
         LaTeX template: github.com/jennfshr/sc26-repro

HOW TO USE
- Delete this comment and every "> INSTRUCTIONS:" block when the paper is done,
  then run: python3 templates/check_paper.py <paper.md> templates/AEROSPACE_PAPER_TEMPLATE.md
- Instructions with no source tag are this project's own choices.
- Transfer the finished text to the venue's official template before submission.
  The venue's current author guidelines take precedence over this file.
-->

# <Title>

<Authors and affiliations>

> INSTRUCTIONS: Use a concise title of 12 words or fewer, without acronyms or
> abbreviations. List only people who made substantial contributions [AIAA-T].

## Abstract

> INSTRUCTIONS: Write one paragraph of 100 to 200 words that states the subject,
> the objectives, and the main findings and conclusions. Do not use reference
> numbers, acronyms, or abbreviations [AIAA-T].

## Nomenclature

> INSTRUCTIONS: Include this section if the paper has many symbols; otherwise
> delete it. List every symbol with its units. Define acronyms in the text
> instead [AIAA-T].

## Introduction

> INSTRUCTIONS: State the purpose of the work and its significance relative to
> prior literature [AIAA-T]. Identify the original paper, what its authors
> computed, and the point where they stopped, with page numbers. Cite later work
> on the same problem.

## Problem Formulation

> INSTRUCTIONS: Give the governing equations, boundary conditions, constants, and
> inputs, with the original paper's equation numbers. State every input or
> assumption that differs from the original, or that the original does not give,
> and why the value used was chosen. Number equations consecutively through the
> whole paper and define all symbols [AIAA-T].

## Numerical Method

> INSTRUCTIONS: Describe every important numerical method. For partial
> differential equations, state the formal order of accuracy at interior points
> and at the boundaries. Give or cite the values of adjustable parameters
> [AIAA-N 1]. Methods for partial differential equations should be at least
> second-order accurate in space where the solution is smooth. First-order
> methods are appropriate for solutions with shocks or singularities, and at
> least second-order accuracy in time is recommended [AIAA-N 2].
>
> If AI was used in the research itself, such as designing the calculation,
> writing the solver, or analyzing results, describe it fully here so that
> reviewers and readers can evaluate it [AIAA-E 3.1].

## Numerical Accuracy

### Code Verification

> INSTRUCTIONS: Show verification testing of the code, such as comparison with
> analytical or highly accurate numerical solutions, or cite documentation of it
> [AIAA-N 3].

### Convergence

> INSTRUCTIONS: Address each type that applies:
> - Spatial: quantify discretization error, typically with multiple refined grids
>   [AIAA-N 4].
> - Temporal: control the local time-step error, or compare solutions with
>   significantly different time steps [AIAA-N 5].
> - Iterative: state the convergence criteria, using relative rather than
>   absolute error [AIAA-N 6].

## Results

### Comparison with the Original Paper

> INSTRUCTIONS: Compare each value the original reports with the value computed
> here. Explain every difference. Before attributing one to the original, rule
> out a transcription error and an error in this work.

| Quantity | Original (location) | This work | Difference |
|----------|---------------------|-----------|------------|
| | | | |

### New Results

> INSTRUCTIONS: Report the results the original authors could not compute. State
> the range of conditions and any approximation used.

## Conclusions

> INSTRUCTIONS: Discuss the findings. Do not introduce new concepts, cite
> references, or repeat the abstract [AIAA-T].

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

## Funding Sources

> INSTRUCTIONS: List all funding sources and grant numbers. They must match the
> funding data entered in the submission system [AIAA-T].

## Acknowledgments

> INSTRUCTIONS: If AI was used for the text or figures, include a brief
> description of that use [AIAA-E 3.2]. Name the tools, and refer to Numerical
> Method for any AI used in the research. AI may not be listed as an author or
> cited as an original source, and every author is responsible for the whole
> paper [AIAA-E 3.2]. Acknowledge computing resources and reviewers.
>
> Before submitting to AIAA: also disclose AI use in the submission system.
> AIAA says AI used in the writing process should primarily improve readability,
> grammar, and language [AIAA-E 3.2]. If AI drafted substantial text, confirm
> with the editor that the paper is eligible.

## References

> INSTRUCTIONS: Number references in order of first appearance. Name every
> author of each reference, without "et al." Do not list personal websites or
> private communications [AIAA-T].
