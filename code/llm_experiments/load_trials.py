"""
Load trial data directly from JavaScript files in experiment1.
Parses the JS files to extract scenarios and trials.
"""

import re
import json
from pathlib import Path
from typing import List, Dict, Any


# Fixed path to experiment1 directory in the current repo layout.
SCRIPT_DIR = Path(__file__).parent
REPO_ROOT = SCRIPT_DIR.parent.parent
EXPERIMENT_DIR = REPO_ROOT / "experiment1"
SCENARIOS_FILE = EXPERIMENT_DIR / "scenarios.js"

# Condition to trials file mapping
CONDITION_TRIALS_FILES = {
    "foil": EXPERIMENT_DIR / "condition_foil" / "js" / "trials.js",
    "closeness": EXPERIMENT_DIR / "condition_closeness" / "js" / "trials.js",
    "hindsight_expectation": EXPERIMENT_DIR / "condition_hindsight_expectation" / "js" / "trials.js",
    "prior_expectation": EXPERIMENT_DIR / "condition_prior_expectation" / "js" / "trials.js"
}

# Condition to variable name mapping
CONDITION_VAR_NAMES = {
    "foil": "foil_trials",
    "closeness": "closeness_trials",
    "hindsight_expectation": "exp_hindsight_trials",
    "prior_expectation": "expectation_trials"
}


def _parse_scenarios() -> Dict[str, str]:
    """Parse scenarios.js to extract scenario definitions."""
    if not SCENARIOS_FILE.exists():
        raise FileNotFoundError(f"Scenarios file not found: {SCENARIOS_FILE}")
    
    content = SCENARIOS_FILE.read_text(encoding='utf-8')
    
    # Extract the scenarios object
    # Pattern: const scenarios = { s1: "...", s2: "...", ... };
    scenarios_match = re.search(r'const scenarios = \{([\s\S]*?)\};', content)
    if not scenarios_match:
        raise ValueError("Could not find scenarios object in scenarios.js")
    
    scenarios_body = scenarios_match.group(1)
    scenarios = {}
    
    # Parse each scenario: s1: "...", s2: "...", etc.
    # Handle multi-line strings - look for key: "value" where value can span multiple lines
    # More robust: find sN: followed by a string that may span lines
    pattern = r'(s\d+):\s*"([^"]*(?:\\.[^"]*)*)"'
    for match in re.finditer(pattern, scenarios_body, re.MULTILINE | re.DOTALL):
        key = match.group(1)
        value = match.group(2)
        # Unescape the string
        value = value.replace('\\"', '"').replace('\\n', '\n').replace('\\t', '\t').replace('\\r', '\r')
        scenarios[key] = value
    
    return scenarios


def _parse_string_array(content: str, var_name: str) -> List[str]:
    """Parse a JavaScript string array like: const var_name = ["str1", "str2", ...];"""
    # Pattern to match: const var_name = ["...", "...", ...];
    pattern = rf'const {re.escape(var_name)}\s*=\s*\[([\s\S]*?)\];'
    match = re.search(pattern, content)
    
    if not match:
        return []
    
    array_body = match.group(1)
    items = []
    
    # Extract string items, handling escaped quotes
    # Pattern: "..." or '...'
    string_pattern = r'["\']((?:[^"\'\\]|\\.)*)["\']'
    for match in re.finditer(string_pattern, array_body):
        item = match.group(1)
        # Unescape
        item = item.replace('\\"', '"').replace("\\'", "'").replace('\\n', '\n').replace('\\t', '\t')
        items.append(item)
    
    return items


def _parse_trials_array(content: str, var_name: str, scenarios: Dict[str, str], 
                        options_map: Dict[str, List[str]]) -> List[Dict[str, Any]]:
    """Parse a JavaScript trials array."""
    # Pattern: var var_name = [{...}, {...}, ...];
    pattern = rf'var {re.escape(var_name)}\s*=\s*\[([\s\S]*?)\];'
    match = re.search(pattern, content)
    
    if not match:
        raise ValueError(f"Could not find {var_name} array in trials file")
    
    array_body = match.group(1)
    trials = []
    
    # Find all trial objects - need to handle nested braces properly
    # Strategy: find { that starts a trial object and match to its closing }
    brace_count = 0
    start_idx = -1
    
    i = 0
    while i < len(array_body):
        if array_body[i] == '{':
            if brace_count == 0:
                start_idx = i
            brace_count += 1
        elif array_body[i] == '}':
            brace_count -= 1
            if brace_count == 0 and start_idx >= 0:
                # Found a complete trial object
                trial_body = array_body[start_idx+1:i]
                
                # Skip comments
                if not trial_body.strip().startswith('//'):
                    trial = {}
                    
                    # Extract trial ID: trial: "s1_c1"
                    trial_id_match = re.search(r'trial:\s*["\']([^"\']+)["\']', trial_body)
                    if trial_id_match:
                        trial['trial'] = trial_id_match.group(1)
                    
                    # Extract question: question: "Why did..."
                    question_match = re.search(r'question:\s*["\']((?:[^"\'\\]|\\.)*)["\']', trial_body)
                    if question_match:
                        question = question_match.group(1)
                        question = question.replace('\\"', '"').replace("\\'", "'")
                        trial['question'] = question
                    
                    # Extract event: event: "Sally opens..."
                    event_match = re.search(r'event:\s*["\']((?:[^"\'\\]|\\.)*)["\']', trial_body)
                    if event_match:
                        event = event_match.group(1)
                        event = event.replace('\\"', '"').replace("\\'", "'")
                        trial['event'] = event
                    
                    # Extract scenario reference: scenario: scenarios.s1
                    scenario_match = re.search(r'scenario:\s*scenarios\.(s\d+)', trial_body)
                    if scenario_match:
                        scenario_key = scenario_match.group(1)
                        if scenario_key in scenarios:
                            trial['scenario'] = scenarios[scenario_key]
                    
                    # Extract options reference: options: s1_options
                    options_match = re.search(r'options:\s*(\w+)', trial_body)
                    if options_match:
                        options_var = options_match.group(1)
                        if options_var in options_map:
                            trial['options'] = options_map[options_var]
                    
                    # Only add trial if it has required fields
                    if 'trial' in trial and ('scenario' in trial or 'options' in trial):
                        trials.append(trial)
                
                start_idx = -1
        i += 1
    
    return trials


def _load_trials_for_condition(condition: str) -> List[Dict[str, Any]]:
    """Load trials for a specific condition from its JavaScript file."""
    if condition not in CONDITION_TRIALS_FILES:
        raise ValueError(f"Unknown condition: {condition}")
    
    trials_file = CONDITION_TRIALS_FILES[condition]
    if not trials_file.exists():
        raise FileNotFoundError(f"Trials file not found: {trials_file}")
    
    content = trials_file.read_text(encoding='utf-8')
    
    # Load scenarios
    scenarios = _parse_scenarios()
    
    # Parse options arrays
    # Options arrays have different names per condition:
    # - foil: s1_options, s2_options, etc.
    # - closeness: s1_closeness_options, s2_closeness_options, etc.
    # - hindsight_expectation: s1_exp_hindsight_options, etc.
    # - prior_expectation: s1_exp_options, etc.
    
    options_map = {}
    if condition == "foil":
        for i in range(1, 6):
            var_name = f"s{i}_options"
            options_map[var_name] = _parse_string_array(content, var_name)
    elif condition == "closeness":
        for i in range(1, 6):
            var_name = f"s{i}_closeness_options"
            options_map[var_name] = _parse_string_array(content, var_name)
    elif condition == "hindsight_expectation":
        for i in range(1, 6):
            var_name = f"s{i}_exp_hindsight_options"
            options_map[var_name] = _parse_string_array(content, var_name)
    elif condition == "prior_expectation":
        for i in range(1, 6):
            var_name = f"s{i}_exp_options"
            options_map[var_name] = _parse_string_array(content, var_name)
    
    # Parse trials array
    var_name = CONDITION_VAR_NAMES[condition]
    trials = _parse_trials_array(content, var_name, scenarios, options_map)
    
    return trials


# Cache for loaded data
_scenarios_cache = None
_trials_cache = {}


def get_scenarios() -> Dict[str, str]:
    """Get all scenarios."""
    global _scenarios_cache
    if _scenarios_cache is None:
        _scenarios_cache = _parse_scenarios()
    return _scenarios_cache


def get_trials_for_condition(condition: str) -> List[Dict[str, Any]]:
    """
    Get trials for a specific condition.
    
    Args:
        condition: One of "foil", "closeness", "hindsight_expectation", "prior_expectation"
    
    Returns:
        List of trial dictionaries
    """
    global _trials_cache
    
    if condition not in _trials_cache:
        _trials_cache[condition] = _load_trials_for_condition(condition)
    
    return _trials_cache[condition]


# For backward compatibility - make SCENARIOS accessible as a dict-like object
class _ScenariosDict:
    def __getitem__(self, key):
        return get_scenarios()[key]
    
    def get(self, key, default=None):
        return get_scenarios().get(key, default)
    
    def keys(self):
        return get_scenarios().keys()
    
    def values(self):
        return get_scenarios().values()
    
    def items(self):
        return get_scenarios().items()
    
    def __len__(self):
        return len(get_scenarios())


SCENARIOS = _ScenariosDict()
