"""
Groq LLM Provider
Wrapper for the Groq API to call LLMs (LLaMA, Mixtral, etc.)
"""

from groq import Groq
from auto_ops.utils import setup_logger
import config

logger = setup_logger("auto_ops.llm")


class LLMProvider:
    """Wrapper around Groq API for LLM inference."""

    def __init__(self, api_key: str = None, model: str = None):
        self.api_key = api_key or config.GROQ_API_KEY
        self.model = model or config.GROQ_MODEL

        if not self.api_key:
            raise ValueError("GROQ_API_KEY is required. Set it in .env file.")

        self.client = Groq(api_key=self.api_key)
        logger.info(f"LLM Provider initialized | Model: {self.model}")

    def generate(
        self,
        prompt: str,
        system_prompt: str = None,
        temperature: float = None,
        max_tokens: int = None,
    ) -> str:
        """
        Send a prompt to the LLM and return the response text.

        Args:
            prompt: The user prompt / question.
            system_prompt: Optional system-level instruction.
            temperature: Sampling temperature (0-1).
            max_tokens: Maximum tokens in the response.

        Returns:
            The LLM's response as a string.
        """
        temperature = temperature or config.LLM_TEMPERATURE
        max_tokens = max_tokens or config.LLM_MAX_TOKENS

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        try:
            logger.info(f"Sending request to Groq | Model: {self.model}")
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )

            result = response.choices[0].message.content
            logger.info(f"Response received | Tokens used: {response.usage.total_tokens if response.usage else 'N/A'}")
            return result

        except Exception as e:
            logger.error(f"LLM request failed: {e}")
            raise RuntimeError(f"Failed to get LLM response: {e}") from e

    def health_check(self) -> bool:
        """Quick check to verify the API connection works."""
        try:
            response = self.generate(
                prompt="Say 'OK' if you can hear me.",
                max_tokens=10,
            )
            return "OK" in response.upper()
        except Exception:
            return False
