"""Provider-independent LLM access (Chapter 7).

The rest of CIV-5 only ever calls  client.complete(system, user) -> str.
Swapping OpenAI, Ollama or another OpenAI-compatible server means changing
environment variables, not code.
"""
import os
import time


class LLMError(Exception):
    """Raised when the model cannot be reached or returns nothing usable."""


class LLMClient:
    def complete(self, system: str, user: str) -> str:
        raise NotImplementedError


class OpenAICompatibleClient(LLMClient):
    """Works with the OpenAI API and with servers that copy its chat format
    (for example Ollama at http://localhost:11434/v1)."""

    def __init__(self, base_url=None, api_key=None, model=None,
                 temperature=0.2, max_tokens=3000, retries=2, timeout=200,
                 json_mode=True, token_param="max_tokens"):
        from openai import OpenAI         
        self.model = model or os.environ["LLM_MODEL"]
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.retries = retries
        self.json_mode = json_mode
        self.token_param = token_param     # some newer models want "max_completion_tokens"
        self.client = OpenAI(
            base_url=base_url or os.environ.get("LLM_BASE_URL") or None,
            api_key=api_key or os.environ.get("LLM_API_KEY", "not-needed"),
            timeout=timeout,
        )
        self.calls = 0
        self.prompt_tokens = 0
        self.completion_tokens = 0

    def complete(self, system: str, user: str) -> str:
        kwargs = dict(
            model=self.model,
            messages=[{"role": "system", "content": system},
                      {"role": "user", "content": user}],
            temperature=self.temperature,
        )
        kwargs[self.token_param] = self.max_tokens
        if self.json_mode:
            kwargs["response_format"] = {"type": "json_object"}

        last_error = None
        for attempt in range(self.retries + 1):
            try:
                resp = self.client.chat.completions.create(**kwargs)
                self.calls += 1
                if resp.usage:
                    self.prompt_tokens += resp.usage.prompt_tokens
                    self.completion_tokens += resp.usage.completion_tokens
                return resp.choices[0].message.content or ""
            except Exception as exc:       # network, auth, rate limit, ...
                last_error = exc
                time.sleep(2 ** attempt)   # 1s, 2s, 4s ... back-off
        raise LLMError(f"LLM call failed after {self.retries + 1} tries: {last_error}")


class FakeLLMClient(LLMClient):
    """Returns scripted answers. Lets you test everything with no API and no cost."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = 0

    def complete(self, system: str, user: str) -> str:
        self.calls += 1
        if not self.replies:
            raise LLMError("FakeLLMClient has no replies left")
        return self.replies.pop(0)


def make_client_from_env() -> LLMClient:
    """LLM_PROVIDER=fake|openai_compatible   (default: fake, so nothing costs money)."""
    provider = os.environ.get("LLM_PROVIDER", "fake")
    if provider == "openai_compatible":
        return OpenAICompatibleClient()
    return FakeLLMClient([])

'''Example: Ollama setup (PowerShell)
powershell
$env:LLM_PROVIDER = "openai_compatible"
$env:LLM_BASE_URL = "http://localhost:11434/v1"
$env:LLM_MODEL = "llama3"

No key is needed for Ollama.
'''