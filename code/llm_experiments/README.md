# LLM Experiment Runner

This directory contains scripts to run the sampling pipeline for the foil-inference experiments.

## Current paths

- Trial definitions are loaded from `experiment1/`.
- Prompt instructions are loaded from `code/llm_experiments/instructions/`.
- LLM output JSON files are written to `data/experiment2_llms/`.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set API keys (as needed by platform):
```bash
export OPENAI_API_KEY="your-openai-api-key"
export TOGETHER_API_KEY="your-together-api-key"
```

3. If you want to run Ollama locally:
```bash
# install from https://ollama.com/download
ollama serve
ollama pull mistral:7b
```
By default, this code calls Ollama at `http://localhost:11434`.
You can substitute any other local Ollama model name you have pulled.

## Files

- `load_trials.py`: Loads scenarios/trials from `experiment1/scenarios.js` and condition `trials.js` files.
- `prompt_formatter_sampling.py`: Builds prompts per condition from local `instructions/` files.
- `llm_client.py`: API client wrapper for OpenAI/Together/Ollama.
- `run_experiment_sampling.py`: Main batch runner; saves per-trial JSON files.
- `run_single_model_sampling.py`: Convenience runner for one platform/model/condition.

## Usage

From `code/llm_experiments`:

### Single model + single condition

OpenAI:
```bash
python run_single_model_sampling.py openai gpt-5.2 foil --samples 5 --max_tokens 1
```

Together AI:
```bash
python run_single_model_sampling.py together meta-llama/Llama-3.1-8B-Instruct foil --samples 5 --max_tokens 1
```

Ollama (local):
```bash
python run_single_model_sampling.py ollama mistral:7b foil --samples 5 --max_tokens 1
```

### Single model across all conditions

OpenAI:
```bash
python run_experiment_sampling.py --platform openai --model gpt-5.2 --samples 50
```

Together AI:
```bash
python run_experiment_sampling.py --platform together --model meta-llama/Llama-3.1-8B-Instruct --samples 50
```

Ollama (local):
```bash
python run_experiment_sampling.py --platform ollama --model mistral:7b --samples 50
```

## Output format

Results are saved as:

```text
data/experiment2_llms/
  {condition}/
    {platform}_{model}/
      {trial_id}.json
```

Each file stores metadata plus all sampled responses for one trial.
