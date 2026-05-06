"""
LLM client for querying OpenAI-compatible APIs.
"""

import os
import re
from typing import Optional, Dict, Any, List
from openai import OpenAI


class LLMClient:
    """Client for querying LLMs via OpenAI-compatible APIs."""
    
    def __init__(self, platform: str, model: str):
        """
        Initialize LLM client.
        
        Args:
            platform: "openai", "together", or "ollama"
            model: Model name (e.g., "gpt-4o-mini", "meta-llama/Llama-3.1-8B-Instruct", "llama3.2")
        """
        self.platform = platform.lower()
        self.model = model
        self.client = self._load_client()
    
    def _load_client(self) -> OpenAI:
        """Load the appropriate client based on platform."""
        if self.platform == "openai":
            api_key = os.environ.get("OPENAI_API_KEY")
            base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
            
            if not api_key:
                raise ValueError("OPENAI_API_KEY not found in environment variables")
            
            return OpenAI(api_key=api_key, base_url=base_url)
        
        elif self.platform in ("together", "togetherai"):
            api_key = os.environ.get("TOGETHER_API_KEY")
            base_url = os.environ.get("TOGETHER_BASE_URL", "https://api.together.xyz/v1")
            
            if not api_key:
                raise ValueError("TOGETHER_API_KEY not found in environment variables")
            
            return OpenAI(api_key=api_key, base_url=base_url)
        
        elif self.platform == "ollama":
            # Ollama uses OpenAI-compatible API, typically runs on localhost:11434
            base_url = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434/v1")
            # Ollama doesn't require an API key, but some setups might use one
            api_key = os.environ.get("OLLAMA_API_KEY", "ollama")
            return OpenAI(api_key=api_key, base_url=base_url)
        
        else:
            raise ValueError(f"Unsupported platform: {self.platform}")

    def reset_history(self) -> None:
        """
        Reset any stored conversation history.
        
        This client is stateless by default, but this method provides an explicit
        reset hook to make it clear that each trial starts fresh.
        """
        return
    
    def _get_max_tokens_param(self) -> str:
        """
        Determine which parameter name to use for max tokens based on model.
        Newer OpenAI models (GPT-5.x, o1-preview) use 'max_completion_tokens',
        older models use 'max_tokens'.
        """
        if self.platform == "openai":
            model_lower = self.model.lower()
            if "gpt-5" in model_lower or model_lower.startswith("o1"):
                return "max_completion_tokens"
        return "max_tokens"
    
    def query(self, prompt: str, max_tokens: int = 1000, temperature: float = 0.0) -> Optional[str]:
        """
        Query the LLM with a prompt.
        
        Args:
            prompt: The prompt to send to the LLM
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature (0.0 for deterministic)
        
        Returns:
            Response text or None if error
        """
        messages = [{"role": "user", "content": prompt}]
        
        try:
            # Use correct parameter name based on model
            max_tokens_param = self._get_max_tokens_param()
            api_params = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature
            }
            api_params[max_tokens_param] = max_tokens
            
            response = self.client.chat.completions.create(**api_params)
            
            if response.choices and len(response.choices) > 0:
                return response.choices[0].message.content
            else:
                print(f"ERROR: No choices in {self.platform} response")
                return None
        
        except Exception as e:
            print(f"ERROR making {self.platform} API call: {e}")
            return None

    @staticmethod
    def _extract_choice_index(raw_response: str, options: List[str]) -> Optional[int]:
        """
        Convert a model response to a zero-based choice index.

        Priority:
        1) Explicit letter A/B/C
        2) Exact option text match
        """
        if not raw_response:
            return None

        # Match standalone A/B/C anywhere in the output.
        letter_match = re.search(r"\b([A-C])\b", raw_response.strip(), flags=re.IGNORECASE)
        if letter_match:
            return ord(letter_match.group(1).upper()) - ord("A")

        normalized_response = raw_response.strip().lower()
        for idx, option in enumerate(options):
            if normalized_response == option.strip().lower():
                return idx
        return None

    def query_with_choice_format(
        self,
        base_prompt: str,
        options: List[str],
        max_tokens: int = 1,
        temperature: float = 0.0,
        use_logprobs: bool = False,
    ) -> Optional[Dict[str, Any]]:
        """
        Query model with explicit multiple-choice instructions and parse returned choice.
        """
        del use_logprobs  # Reserved for future experimentation.

        if "Options:" not in base_prompt:
            choices_text = "\n".join(
                [f"{chr(ord('A') + i)}. {choice}" for i, choice in enumerate(options)]
            )
            prompt_with_options = f"{base_prompt}\n\nOptions:\n{choices_text}"
        else:
            prompt_with_options = base_prompt

        full_prompt = (
            f"{prompt_with_options}\n\n"
            "Please respond with just the letter (A, B, or C) corresponding to your choice. "
            "Do not show your reasoning; output only the letter."
        )
        raw_response = self.query(full_prompt, max_tokens=max_tokens, temperature=temperature)
        if raw_response is None:
            return None

        choice_index = self._extract_choice_index(raw_response, options)
        choice_text = options[choice_index] if choice_index is not None and 0 <= choice_index < len(options) else None

        return {
            "raw_response": raw_response,
            "choice_index": choice_index,
            "choice_text": choice_text,
        }
