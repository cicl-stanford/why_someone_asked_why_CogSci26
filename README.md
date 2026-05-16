# Why Someone Asked “Why”

## Overview

This repository contains the code, data, and analysis scripts for the paper [“Why Someone Asked ‘Why’: Foil Inference in Human and LLM Question Interpretation”](https://arxiv.org/abs/2605.05401) (Besch & Gerstenberg, 2026).

## Table of Contents

- [Citation](#citation)
- [Abstract](#abstract)
- [Repository structure](#repository-structure)
- [Experiments](#experiments)
  - [1) Human experiment](#1-human-experiment)
  - [2) LLM experiment](#2-llm-experiment)
- [Author CRediT Statement](#credit)

## Citation

If you use this work, please cite:

```bibtex
@misc{besch2026askedwhyfoilinference,
      title={Why Someone Asked "Why": Foil Inference in Human and LLM Question Interpretation},
      author={Britt Besch and Tobias Gerstenberg},
      year={2026},
      eprint={2605.05401},
      archivePrefix={arXiv},
      primaryClass={cs.HC},
      url={https://arxiv.org/abs/2605.05401},
}
```

## Abstract

Explanations are inherently contrastive: E happened rather than E' because of C rather than C'. However, these contrasts, or “foils”, are rarely mentioned explicitly — they have to be inferred in context. Here, we investigate how people select the intended foil E' of a why-question.
Participants read vignettes and judge for each foil their prior expectation (what will happen next), closeness (what is most similar to what happened), and hindsight expectation (what could have happened instead), as well as what foil they think the question asker had in mind when they asked the why-question. We found that foil selections were best predicted by the hindsight expectation judgments. This suggests that people infer the foil by considering what a question asker finds surprising after the outcome happened. Since the correct foil selection is not only relevant in human-human interaction but also increasingly within dialogues with large language models, we investigated their performance on the same task. The coupling between LLMs' explicit expectation judgments and their foil selections is inconsistent.

## Repository structure

```
├── code/
│   ├── analyses/
│   │   ├── data_analyses_experiments.Rmd
│   │   ├── helpers.R
│   │   └── plots/
│   └── llm_experiments/
│       ├── instructions/
│       ├── llm_client.py
│       ├── load_trials.py
│       ├── prompt_formatter_sampling.py
│       ├── run_experiment_sampling.py
│       └── run_single_model_sampling.py
├── data/
│   ├── experiment1_human/
│   │   └── *.csv
│   └── experiment2_llms/
│       ├── closeness/
│       ├── foil/
│       ├── hindsight_expectation/
│       └── prior_expectation/
├── experiment1/
│   ├── condition_closeness/
│   ├── condition_foil/
│   ├── condition_hindsight_expectation/
│   ├── condition_prior_expectation/
│   ├── index.html
│   ├── scenarios.js
│   └── scenarios_overview.md
└── intro_figure.png
```

## Experiments

### 1) Human experiment

This experiment investigates how humans infer the foil of a why-question. Four conditions were used: three predictor conditions (prior expectation, closeness, hindsight expectation) and the target foil-selection condition.

The study was run on Prolific and preregistered on OSF: [View the preregistration](https://osf.io/v8th4/overview).

- **Data:** `data/experiment1_human/`
- **Web task (jsPsych):** `experiment1/` (per-condition folders plus `scenarios.js`)

**Scenario overview.** For a single document listing all 15 vignettes (5 scenarios × 3 contexts) and the answer options by condition, see [`experiment1/scenarios_overview.md`](experiment1/scenarios_overview.md). The three predictor conditions share the same choice set; the foil condition uses contrastive why-questions (as in the task code).

![Experiment overview: study design with example vignettes and four question conditions (prior expectation, closeness, hindsight expectation, foil selection); Scenario 1 results by condition and context.](intro_figure.png)

### 2) LLM experiment

The same design was run with LLMs to compare foil inference to human judgments.

- **Data:** `data/experiment2_llms/`
- **Code:** `code/llm_experiments/`

To run the LLM pipeline, go to `code/llm_experiments`, install dependencies with `pip install -r requirements.txt`, set the required API keys, and run one of the runner scripts. For setup and usage, see [`code/llm_experiments/README.md`](code/llm_experiments/README.md).

## CRediT

[What is a CRediT author statement?](https://www.elsevier.com/researcher/author/policies-and-guidelines/credit-author-statement)

| Term                       | Britt Besch | Tobias Gerstenberg |
| -------------------------- | ----------- | ------------------ |
| Conceptualization          | x           | x                  |
| Methodology                | x           | x                  |
| Software                   | x           |                    |
| Validation                 | x           |                    |
| Formal analysis            | x           |                    |
| Investigation              | x           | x                  |
| Resources                  |             | x                  |
| Data Curation              | x           |                    |
| Writing - Original Draft   | x           |                    |
| Writing - Review & Editing | x           | x                  |
| Visualization              | x           |                    |
| Supervision                |             | x                  |
| Project administration     | x           | x                  |
| Funding acquisition        |             | x                  |
