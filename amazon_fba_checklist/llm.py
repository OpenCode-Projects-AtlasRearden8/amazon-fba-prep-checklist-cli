"""LLM client for OpenAI-compatible endpoints (default Ollama).

Uses HTTP POST to the /v1/chat/completions endpoint. No API keys required
when using Ollama locally. Configurable endpoint URL for remote deployments.
"""

from __future__ import annotations

from typing import Optional

try:
    import httpx
except ImportError:  # pragma: no cover
    httpx = None


DEFAULT_BASE_URL = "http://localhost:11434/v1"


class OllamaClient:
    """Client for Ollama or any OpenAI-compatible model endpoint."""

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        model: str = "llama3.2",
        timeout: float = 120.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self._client = httpx.Client(timeout=timeout) if httpx is not None else None

    def enhance_product_description(
        self,
        asin: str,
        title: str,
        current_description: Optional[str] = None,
        category: Optional[str] = None,
    ) -> Optional[str]:
        """Enhance or generate a product description using the LLM.

        Returns the enhanced description, or None if the LLM call fails.
        Designed to work with zero configuration when Ollama is running locally.
        """
        if httpx is None or self._client is None:
            return None

        # Build the prompt based on available info
        system_prompt = """You are an Amazon FBA seller writing product listings. 
Write a compelling, accurate product description in English. 
Focus on features a buyer would care about. Do not hallucinate specs. 
Keep it under 500 words. Output only the description text, no reasoning or tags."""
        
        user_prompt_parts = [f"ASIN: {asin}"]
        if title:
            user_prompt_parts.append(f"Title: {title}")
        if current_description:
            user_prompt_parts.append(f"Current description: {current_description}")
        if category:
            user_prompt_parts.append(f"Product category: {category}")
        user_prompt_parts.append(
            "Write an enhanced product description for an Amazon listing:"
        )
        user_prompt = "\n".join(user_prompt_parts)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        try:
            response = self._client.post(
                f"{self.base_url}/chat/completions",
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": 0.7,
                    "max_tokens": 500,
                },
            )
            response.raise_for_status()
            data = response.json()
            choices = data.get("choices", [])
            if choices and choices[0].get("message"):
                return choices[0]["message"]["content"].strip()
            return None
        except Exception:  # pragma: no cover
            return None

    def close(self) -> None:
        if self._client is not None:
            self._client.close()