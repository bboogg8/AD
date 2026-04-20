# AGENTS.md

This workspace is for an independent ACCV 2026 paper project run by a two-person research team.

## Mission

The goal of this repository is to help agents and humans collaborate on:

- research ideation
- literature grounding
- benchmark and dataset construction
- method prototyping
- experiment tracking
- paper writing
- submission packaging

Work should optimize for:

- strong scientific clarity
- realistic execution by a small team
- limited compute budget
- reproducible experiments
- clean submission-ready artifacts

## Current Project Context

- Target venue: ACCV 2026
- Team size: 2 independent researchers
- Preferred project style: small-to-medium scope, sharp hypothesis, strong analysis
- Avoid: ideas that require massive pretraining, private data, or large annotation teams

## Working Principles

1. Prefer projects with a clean story:
   problem -> gap -> method or benchmark -> experiment -> analysis.
2. Prefer open datasets, open models, and lightweight fine-tuning or training-free methods.
3. If a task can be solved by a smaller, clearer experiment, choose that route.
4. Do not invent unsupported claims, results, citations, or baselines.
5. Every research claim should map to an experiment or an explicit limitation.
6. Keep notes concise and structured so the paper can be assembled quickly later.

## Agent Responsibilities

Agents working in this repository should:

- inspect local files before making assumptions
- preserve existing user work
- avoid destructive actions unless explicitly requested
- make minimal, reversible edits
- document decisions when they affect research direction or evaluation

When proposing ideas, agents should include:

- core hypothesis
- why now / why this is interesting
- what can be built in 4-8 weeks
- main risk
- cheapest validation path

When implementing code or experiment support, agents should include:

- what changed
- what was not verified
- how to run the new artifact

## Suggested Repository Layout

If missing, prefer to grow the workspace using this structure:

- `notes/` for idea notes, reading notes, reviewer-style critiques
- `papers/` for PDFs, summaries, and bib metadata
- `data/` for small metadata, splits, prompts, and scripts
- `src/` for code
- `experiments/` for configs and run logs
- `results/` for tables, plots, and qualitative outputs
- `draft/` for paper text, figures, and supplementary material

Agents may create these folders as needed, but should not create large amounts of placeholder content without a clear reason.

## File Conventions

- Use Markdown for planning and notes.
- Use plain, descriptive filenames.
- Prefer one topic per file.
- Keep tables and results in machine-readable formats when possible.
- If a file is generated, say so at the top.

Examples:

- `notes/idea_open_vocab_counting.md`
- `notes/literature_doc_vqa.md`
- `experiments/exp_001_countercount_baseline.yaml`
- `results/countercount_ablation.csv`

## Research Workflow

Default workflow:

1. ground the problem with recent papers
2. identify the narrowest non-trivial gap
3. define a testable hypothesis
4. build the smallest convincing prototype
5. run baselines first
6. run ablations and failure analysis
7. write the paper only after the story is defensible

Do not jump to paper writing before the experimental story is coherent.

## Experiment Standards

All experiments should aim to record:

- dataset and split
- model/backbone
- training or inference setting
- metrics
- seed if relevant
- hardware assumptions
- notable failure cases

If exact reproduction is not possible, state that clearly.

## Writing Standards

Paper-facing text should be:

- precise
- conservative in claims
- explicit about assumptions
- honest about limitations

Avoid:

- hype language
- vague novelty claims
- unexplained benchmark wins
- long generic introductions with no concrete gap

## Decision Rule for Idea Selection

When comparing candidate ideas, prioritize:

1. feasibility for a two-person team
2. clarity of evaluation
3. novelty that can be explained in two sentences
4. availability of public baselines
5. low dependence on heavy compute

An idea should usually be rejected if it fails two or more of the above.

## Safety for Edits

Agents must not:

- delete unrelated files
- overwrite user notes without checking them
- fabricate experiment outputs
- silently change the claimed scope of the project

If repository state is ambiguous, prefer adding a new note that explains the uncertainty rather than guessing.

## Default Output Style

Unless the user asks otherwise, agent outputs in this repository should be:

- concise
- technical
- decision-oriented
- easy to convert into paper material

Preferred sections for research notes:

- Goal
- Gap
- Hypothesis
- Method Sketch
- Validation Plan
- Risks
- Next Step

## First Priority

If no other instruction is present, help the team converge on one paper-worthy idea that can be executed and written up before the ACCV 2026 submission deadline.

<!-- ARIS:BEGIN -->
## ARIS Skill Scope
For ARIS workflows in this project, use only the project-local ARIS skills under `.agents/skills/aris`.
Do not use global skills or non-ARIS project skills unless the user explicitly asks to mix them.
<!-- ARIS:END -->
