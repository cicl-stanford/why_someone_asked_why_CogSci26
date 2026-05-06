"""
Main script to run experiment 1 with LLM sampling.
"""

import argparse
import json
import time
from datetime import datetime
from typing import Dict, Any, List
from pathlib import Path

from load_trials import get_trials_for_condition
from llm_client import LLMClient
from prompt_formatter_sampling import format_prompt


CONDITIONS = [
    "foil",
    "closeness",
    "hindsight_expectation",
    "prior_expectation",
]

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
RESULTS_DIR = REPO_ROOT / "data" / "experiment2_llms"
SAMPLES_PER_TRIAL = 50
TEMPERATURE = 0.7
MAX_TOKENS = 1


def save_result(condition: str, platform: str, model: str, trial_id: str, 
                result: Dict[str, Any]):
    """
    Save a single trial result to a JSON file.
    
    Results are saved in separate files per condition and model:
    data/experiment2_llms/{condition}/{platform}_{model}/{trial_id}.json
    """
    # Sanitize model name for filesystem
    model_safe = model.replace("/", "_").replace("-", "_")
    platform_safe = platform.replace("-", "_")
    
    # Create directory structure
    result_dir = RESULTS_DIR / condition / f"{platform_safe}_{model_safe}"
    result_dir.mkdir(parents=True, exist_ok=True)
    
    # Save result
    result_file = result_dir / f"{trial_id}.json"
    
    result_data = {
        "condition": condition,
        "platform": platform,
        "model": model,
        "trial_id": trial_id,
        "timestamp": datetime.now().isoformat(),
        **result
    }
    
    with open(result_file, "w") as f:
        json.dump(result_data, f, indent=2)
    
    print(f"Saved result: {result_file}")


def run_trial(
    client: LLMClient,
    condition: str,
    trial: Dict[str, Any],
    delay: float,
    samples_per_trial: int,
    temperature: float,
    max_tokens: int
) -> Dict[str, Any]:
    """
    Run a single trial with an LLM, sampling multiple times.
    
    Args:
        client: LLMClient instance
        condition: Condition name
        trial: Trial dictionary
        delay: Delay between sampling calls (seconds)
        samples_per_trial: Number of samples per trial
        temperature: Sampling temperature
        max_tokens: Maximum tokens to generate per sample
    Returns:
        Dict with trial_id, base_prompt, options, and sampling outputs
    """
    trial_id = trial["trial"]
    options = trial["options"]
    
    # Format base prompt (includes options and instructions)
    base_prompt = format_prompt(condition, trial)

    print(f"  Sampling LLM for trial {trial_id} ({samples_per_trial} samples)...")

    samples: List[Dict[str, Any]] = []
    for sample_idx in range(1, samples_per_trial + 1):
        response = client.query_with_choice_format(
            base_prompt,
            options,
            max_tokens=max_tokens,
            temperature=temperature,
            use_logprobs=False
        )

        if response is None:
            print(f"    Sample {sample_idx}/{samples_per_trial}: ERROR - No response from model")
            samples.append({
                "sample_index": sample_idx,
                "choice_letter": None,
                "choice_index": None,
                "choice_text": None,
                "raw_response": None,
                "error": "No response from model"
            })
        else:
            choice_index = response.get("choice_index")
            choice_letter = None
            if choice_index is not None and 0 <= choice_index < 3:
                choice_letter = chr(ord("A") + choice_index)

            raw_response = response.get("raw_response", "")
            print(f"    Sample {sample_idx}/{samples_per_trial}: Raw='{raw_response}' -> Choice={choice_letter}")

            samples.append({
                "sample_index": sample_idx,
                "choice_letter": choice_letter,
                "choice_index": choice_index,
                "choice_text": response.get("choice_text"),
                "raw_response": raw_response
            })

        if delay > 0 and sample_idx < samples_per_trial:
            time.sleep(delay)

    return {
        "trial_id": trial_id,
        "base_prompt": base_prompt,
        "options": options,
        "samples": samples,
        "samples_per_trial": samples_per_trial,
        "temperature": temperature,
        "max_tokens": max_tokens
    }


def run_condition_for_model(
    condition: str,
    platform: str,
    model: str,
    trials: List[Dict[str, Any]],
    delay: float = 1.0,
    samples_per_trial: int = SAMPLES_PER_TRIAL,
    temperature: float = TEMPERATURE,
    max_tokens: int = MAX_TOKENS
):
    """
    Run all trials for a condition with a specific model.
    
    Args:
        condition: Condition name
        platform: Platform name ("openai" or "together")
        model: Model name
        trials: List of trial dictionaries
        delay: Delay between API calls in seconds
    """
    print(f"\n{'='*60}")
    print(f"Running {condition} condition with {platform}/{model}")
    print(f"Sampling with temperature: {temperature}")
    print(f"Samples per trial: {samples_per_trial}")
    print(f"Max tokens per sample: {max_tokens}")
    print(f"{'='*60}")
    
    # Initialize client
    try:
        client = LLMClient(platform, model)
    except Exception as e:
        print(f"ERROR: Failed to initialize client: {e}")
        return
    
    # Run each trial
    for i, trial in enumerate(trials, 1):
        print(f"\nTrial {i}/{len(trials)}: {trial['trial']}")
        trial_start_time = time.time()
        client.reset_history()
        result = run_trial(
            client,
            condition,
            trial,
            delay,
            samples_per_trial,
            temperature,
            max_tokens
        )
        
        # Save one file per trial (all samples inside)
        save_result(condition, platform, model, trial["trial"], result)
        trial_elapsed = time.time() - trial_start_time
        print(f"Trial {trial['trial']} completed in {trial_elapsed:.2f}s")
        
        # Delay handled between samples inside run_trial
    
    print(f"\nCompleted {condition} condition with {platform}/{model}")


def main():
    """Main function to run all experiments."""
    print("Starting Experiment 1 with LLM sampling")
    parser = argparse.ArgumentParser(description="Run sampling for experiment 1.")
    parser.add_argument(
        "platform",
        nargs="?",
        help="Platform name (openai, together, or ollama)",
    )
    parser.add_argument(
        "model",
        nargs="?",
        help="Model name (e.g., meta-llama/Llama-3.1-8B-Instruct)",
    )
    parser.add_argument("--platform", dest="platform_opt", type=str, help=argparse.SUPPRESS)
    parser.add_argument("--model", dest="model_opt", type=str, help=argparse.SUPPRESS)
    parser.add_argument("--samples", type=int, default=SAMPLES_PER_TRIAL, help="Samples per trial")
    parser.add_argument("--temperature", type=float, default=TEMPERATURE, help="Sampling temperature")
    parser.add_argument("--delay", type=float, default=1.0, help="Delay between samples (seconds)")
    parser.add_argument("--max_tokens", type=int, default=MAX_TOKENS, help="Max tokens per sample")
    args = parser.parse_args()
    print(f"Results will be saved to: {RESULTS_DIR}")
    print("\nThis script will:")
    print(f"  - Test {len(CONDITIONS)} conditions")
    print(f"  - Sample each trial {args.samples} times")
    print(f"  - Save results in separate files per condition and model")
    
    # Ensure results directory exists
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    
    # Print configuration
    print("\n" + "="*60)
    print("CONFIGURATION")
    print("="*60)
    print(f"Conditions: {', '.join(CONDITIONS)}")
    
    platform = args.platform_opt or args.platform
    model = args.model_opt or args.model

    if platform and model:
        # Run experiments for the specified model across all conditions
        for condition in CONDITIONS:
            trials = get_trials_for_condition(condition)
            print(f"\nLoaded {len(trials)} trials for condition: {condition}")
            run_condition_for_model(
                condition,
                platform,
                model,
                trials,
                delay=args.delay,
                samples_per_trial=args.samples,
                temperature=args.temperature,
                max_tokens=args.max_tokens
            )
    else:
        print("\nNOTE: This script does NOT run experiments automatically.")
        print("      Provide --platform and --model to run sampling.")
    
    print("\n" + "="*60)
    print("Setup complete.")
    print("="*60)


if __name__ == "__main__":
    main()
