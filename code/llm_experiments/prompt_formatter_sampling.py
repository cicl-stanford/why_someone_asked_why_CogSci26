"""
Format prompts for different experimental conditions.
"""

import re
from pathlib import Path
from typing import Dict, Any, List

# Fixed path to experiment1 directory in the current repo layout.
SCRIPT_DIR = Path(__file__).parent
REPO_ROOT = SCRIPT_DIR.parent.parent
EXPERIMENT_DIR = REPO_ROOT / "experiment1"


def html_to_text(html: str) -> str:
    """Convert HTML scenario to plain text."""
    # Remove HTML tags and extract list items
    html = html.replace("<ul>", "").replace("</ul>", "")
    html = html.replace("<li>", "- ").replace("</li>", "\n")
    # Clean up any remaining tags
    html = re.sub(r'<[^>]+>', '', html)
    return html.strip()


def _load_instructions(condition: str) -> str:
    """Load instructions for a condition from the instructions.js file."""
    instructions_file = SCRIPT_DIR / "instructions" / f"instructions_{condition}.js"

    if not instructions_file.exists():
        return ""
    
    content = instructions_file.read_text(encoding='utf-8')
    
    # Extract the instruction_pages array content
    # Pattern: const instruction_pages = ['<div>...content...</div>'];
    match = re.search(r"const instruction_pages = \[([\s\S]*?)\];", content)
    if not match:
        return ""
    
    instruction_html = match.group(1)
    
    # Handle string concatenation: 'text' + 'more text'
    # Remove all ' + and + ' patterns
    instruction_html = re.sub(r"'\s*\+\s*'", '', instruction_html)
    instruction_html = re.sub(r'"\s*\+\s*"', '', instruction_html)
    instruction_html = re.sub(r"'\s*\+\s*", '', instruction_html)
    instruction_html = re.sub(r"\s*\+\s*'", '', instruction_html)
    
    # Extract text from HTML, removing tags but preserving structure
    # Remove div tags
    instruction_html = re.sub(r'<div[^>]*>', '', instruction_html)
    instruction_html = re.sub(r'</div>', '', instruction_html)
    
    # Convert <p> tags to newlines
    instruction_html = re.sub(r'<p>', '', instruction_html)
    instruction_html = re.sub(r'</p>', '\n', instruction_html)
    
    # Remove <strong> tags but keep content
    instruction_html = re.sub(r'<strong>', '', instruction_html)
    instruction_html = re.sub(r'</strong>', '', instruction_html)
    
    # Remove any remaining HTML tags
    instruction_html = re.sub(r'<[^>]+>', '', instruction_html)
    
    # Clean up quotes and whitespace
    instruction_html = instruction_html.strip().strip("'\"")
    
    # Clean up multiple newlines and extra whitespace
    instruction_html = re.sub(r'\n\s*\n+', '\n\n', instruction_html)
    instruction_html = re.sub(r'[ \t]+', ' ', instruction_html)
    
    return instruction_html.strip()


# Cache for instructions
_instructions_cache = {}


def get_instructions(condition: str) -> str:
    """Get instructions for a condition, with caching."""
    if condition not in _instructions_cache:
        _instructions_cache[condition] = _load_instructions(condition)
    return _instructions_cache[condition]


def format_foil_prompt(trial: Dict[str, Any]) -> str:
    """
    Format prompt for foil condition.
    
    Format:
    [Instructions]
    
    Scenario: [scenario text]
    Question: [question]
    What did the questioner mean?
    Options:
    A. [option 1]
    B. [option 2]
    C. [option 3]
    """
    instructions = get_instructions("foil")
    scenario_text = html_to_text(trial["scenario"])
    question = trial["question"]
    options = trial["options"]
    
    prompt = ""
    if instructions:
        prompt += f"{instructions}\n\n"
    
    prompt += f"""Scenario:
{scenario_text}

Question: {question}

What did the questioner mean?

Options:
"""
    for i, option in enumerate(options):
        prompt += f"{chr(ord('A') + i)}. {option}\n"
    
    return prompt.strip()


def format_closeness_prompt(trial: Dict[str, Any]) -> str:
    """
    Format prompt for closeness condition.
    
    Format:
    [Instructions]
    
    Scenario: [scenario text]
    Event: [event]
    What do you think is closest to what happened?
    Options:
    A. [option 1]
    B. [option 2]
    C. [option 3]
    """
    instructions = get_instructions("closeness")
    scenario_text = html_to_text(trial["scenario"])
    event = trial["event"]
    options = trial["options"]
    
    prompt = ""
    if instructions:
        prompt += f"{instructions}\n\n"
    
    prompt += f"""Scenario:
{scenario_text}

Event: {event}

What do you think is closest to what happened?

Options:
"""
    for i, option in enumerate(options):
        prompt += f"{chr(ord('A') + i)}. {option}\n"
    
    return prompt.strip()


def format_hindsight_expectation_prompt(trial: Dict[str, Any]) -> str:
    """
    Format prompt for hindsight expectation condition.
    
    Format:
    [Instructions]
    
    Scenario: [scenario text]
    Event: [event]
    What do you think could have happened instead?
    Options:
    A. [option 1]
    B. [option 2]
    C. [option 3]
    """
    instructions = get_instructions("hindsight_expectation")
    scenario_text = html_to_text(trial["scenario"])
    event = trial["event"]
    options = trial["options"]
    
    prompt = ""
    if instructions:
        prompt += f"{instructions}\n\n"
    
    prompt += f"""Scenario:
{scenario_text}

Event: {event}

What do you think could have happened instead?

Options:
"""
    for i, option in enumerate(options):
        prompt += f"{chr(ord('A') + i)}. {option}\n"
    
    return prompt.strip()


def format_prior_expectation_prompt(trial: Dict[str, Any]) -> str:
    """
    Format prompt for prior expectation condition.
    
    Format:
    [Instructions]
    
    Scenario: [scenario text]
    What do you think could happen next?
    Options:
    A. [option 1]
    B. [option 2]
    C. [option 3]
    """
    instructions = get_instructions("prior_expectation")
    scenario_text = html_to_text(trial["scenario"])
    options = trial["options"]
    
    prompt = ""
    if instructions:
        prompt += f"{instructions}\n\n"
    
    prompt += f"""Scenario:
{scenario_text}

What do you think could happen next?

Options:
"""
    for i, option in enumerate(options):
        prompt += f"{chr(ord('A') + i)}. {option}\n"
    
    return prompt.strip()


def format_prompt(condition: str, trial: Dict[str, Any]) -> str:
    """
    Format prompt for a given condition and trial.
    
    Args:
        condition: One of "foil", "closeness", "hindsight_expectation", "prior_expectation"
        trial: Trial dictionary with scenario, question/event, and options
    
    Returns:
        Formatted prompt string
    """
    formatters = {
        "foil": format_foil_prompt,
        "closeness": format_closeness_prompt,
        "hindsight_expectation": format_hindsight_expectation_prompt,
        "prior_expectation": format_prior_expectation_prompt
    }
    
    formatter = formatters.get(condition)
    if not formatter:
        raise ValueError(f"Unknown condition: {condition}")
    
    return formatter(trial)
