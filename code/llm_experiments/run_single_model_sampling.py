"""
Script to run experiment for a single model and condition.
Useful for testing before running the full experiment.
"""

import argparse
import os
import sys

from load_trials import get_trials_for_condition
from llm_client import LLMClient
from prompt_formatter_sampling import format_prompt
from run_experiment_sampling import run_condition_for_model, SAMPLES_PER_TRIAL, MAX_TOKENS


def print_prompt_example(condition: str, platform: str, model: str):
    """Print an example prompt for the first trial to verify formatting."""
    print("\n" + "=" * 80)
    print("EXAMPLE PROMPT (First Trial)")
    print("=" * 80)
    
    # Load trials
    trials = get_trials_for_condition(condition)
    if not trials:
        print("No trials found to show example")
        return
    
    # Get first trial
    trial = trials[0]
    
    # Format base prompt
    base_prompt = format_prompt(condition, trial)
    
    # Create client to get the full prompt (with choice formatting)
    try:
        client = LLMClient(platform, model)
        
        # Check if reasoning model
        is_reasoning_model = "deepseek" in model.lower() and "r1" in model.lower()
        
        # Check if options are already in the prompt (format_prompt already includes them)
        if "Options:" not in base_prompt or "\nOptions:\n" not in base_prompt:
            choices_text = "\n".join([f"{chr(ord('A') + i)}. {choice}" for i, choice in enumerate(trial["options"])])
            prompt_with_options = f"{base_prompt}\n\nOptions:\n{choices_text}"
        else:
            prompt_with_options = base_prompt
        
        # Get the full prompt that will be sent
        full_prompt = (
            f"{prompt_with_options}\n\n"
            "Please respond with just the letter (A, B, or C) corresponding to your choice. "
            "Do not use thinking tags or show your reasoning - output only the letter."
        )
        
        print(f"\nTrial ID: {trial['trial']}")
        print(f"\n{'─'*80}")
        print("FULL PROMPT SENT TO LLM:")
        print(f"{'─'*80}\n")
        print(full_prompt)
        print(f"\n{'─'*80}\n")
        
    except Exception as e:
        print(f"Could not create client to show full prompt: {e}")
        print("\nBase prompt (without choice formatting):")
        print(f"\n{'─'*80}\n")
        print(base_prompt)
        print(f"\n{'─'*80}\n")

# Default configuration - modify these as needed
DEFAULT_PLATFORM = "together"
DEFAULT_MODEL = "deepseek-ai/DeepSeek-R1"
DEFAULT_CONDITION = "foil"
DEFAULT_DELAY = 1.0  # seconds between API calls
DEFAULT_SAMPLES = SAMPLES_PER_TRIAL
DEFAULT_MAX_TOKENS = MAX_TOKENS


def main():
    """Run experiment for a single model and condition."""
    
    # Get configuration from command line arguments or use defaults
    parser = argparse.ArgumentParser(description="Run sampling for a single model and condition.")
    parser.add_argument("platform", nargs="?", default=DEFAULT_PLATFORM)
    parser.add_argument("model", nargs="?", default=DEFAULT_MODEL)
    parser.add_argument("condition", nargs="?", default=DEFAULT_CONDITION)
    parser.add_argument("delay", nargs="?", type=float, default=DEFAULT_DELAY)
    parser.add_argument("--samples", type=int, default=DEFAULT_SAMPLES, help="Samples per trial")
    parser.add_argument("--max_tokens", type=int, default=DEFAULT_MAX_TOKENS, help="Max tokens per sample")
    args = parser.parse_args()

    platform = args.platform
    model = args.model
    condition = args.condition
    delay = args.delay
    samples = args.samples
    max_tokens = args.max_tokens

    if len(sys.argv) < 4:
        print("=" * 80)
        print("Running with default configuration:")
        print(f"  Platform: {platform}")
        print(f"  Model: {model}")
        print(f"  Condition: {condition}")
        print(f"  Delay: {delay}s")
        print(f"  Samples per trial: {samples}")
        print(f"  Max tokens per sample: {max_tokens}")
        print()
        print("To specify different values, run:")
        print("  python3 run_single_model_sampling.py <platform> <model> <condition> [delay] --samples 5 --max_tokens 5")
        print()
        print("Examples:")
        print("  python3 run_single_model_sampling.py openai gpt-4o-mini foil")
        print("  python3 run_single_model_sampling.py together meta-llama/Llama-3-8b-chat-hf closeness --samples 5")
        print("  python3 run_single_model_sampling.py ollama llama3.2 foil --samples 5")
        print("=" * 80)
        print()
    
    # Check API key
    if platform == "openai":
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            print("ERROR: OPENAI_API_KEY not found in environment variables")
            print("Set it with: export OPENAI_API_KEY='your-key'")
            sys.exit(1)
    elif platform in ("together", "togetherai"):
        api_key = os.environ.get("TOGETHER_API_KEY")
        if not api_key:
            print("ERROR: TOGETHER_API_KEY not found in environment variables")
            print("Set it with: export TOGETHER_API_KEY='your-key'")
            sys.exit(1)
    elif platform == "ollama":
        # Ollama runs locally, no API key needed
        # Just check if OLLAMA_BASE_URL is set (optional, defaults to localhost:11434)
        ollama_url = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434/v1")
        print(f"Using Ollama at: {ollama_url}")
        print("Make sure Ollama is running locally!")
    else:
        print(f"ERROR: Unsupported platform: {platform}")
        print("Supported platforms: 'openai', 'together', 'ollama'")
        sys.exit(1)
    
    # Load trials for the condition
    print(f"Loading trials for condition: {condition}")
    try:
        trials = get_trials_for_condition(condition)
        print(f"Loaded {len(trials)} trials")
    except Exception as e:
        print(f"ERROR: Failed to load trials: {e}")
        sys.exit(1)
    
    
    # Run the experiment
    print(f"\nStarting experiment...")
    print(f"Platform: {platform}")
    print(f"Model: {model}")
    print(f"Condition: {condition}")
    print(f"Trials: {len(trials)}")
    print(f"Delay between calls: {delay}s")
    print(f"Samples per trial: {samples}")
    print(f"Max tokens per sample: {max_tokens}")
    print()
    
    try:
        run_condition_for_model(
            condition=condition,
            platform=platform,
            model=model,
            trials=trials,
            delay=delay,
            samples_per_trial=samples,
            max_tokens=max_tokens
        )
        print("\n" + "=" * 80)
        print("Experiment completed successfully!")
        print("=" * 80)
    except KeyboardInterrupt:
        print("\n\nExperiment interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\nERROR: Experiment failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
