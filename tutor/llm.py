"""A thin wrapper around any OpenAI-compatible chat API.

Every LLM call in this project goes through `chat()`. Keeping it in one place means
that later we can log cost/latency, cache answers or swap providers in one line.
"""
from __future__ import annotations

import time

from tutor import config

_client = None

# One dict per successful call: model, seconds, prompt_tokens, completion_tokens (Level 3)
LOG: list[dict] = []


def get_client():
    """Create the API client once and reuse it."""
    global _client
    if _client is None:
        from openai import OpenAI

        if not config.LLM_API_KEY and "localhost" not in config.LLM_BASE_URL:
            raise RuntimeError(
                "LLM_API_KEY is not set. Copy .env.example to .env and fill it in "
                "(see setup/setup_guide.md)."
            )
        _client = OpenAI(base_url=config.LLM_BASE_URL, api_key=config.LLM_API_KEY or "ollama")
    return _client


def chat(messages: list[dict], model: str | None = None, temperature: float = 0.0,
         max_tokens: int = 800, retries: int = 3) -> str:
    """Send a list of chat messages and return the assistant's reply as a string.

    messages: e.g. [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}]

    Level 1: one API call, return the text of the reply.
    Level 3: retry on errors with exponential backoff (5s, 10s, 20s, ...), re-raising the
             error after the last attempt, and log every successful call in LOG.
    """
    model = model or config.LLM_MODEL
    if not model:
        raise RuntimeError("LLM_MODEL is not set in your .env")
    client = get_client()

    for attempt in range(retries):
        try:
            start = time.perf_counter()
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            elapsed = time.perf_counter() - start
            break
        except Exception as e:
            if attempt == retries - 1:
                raise                      # last attempt: let the error through
            wait = 5 * 2 ** attempt        # 5s, 10s, 20s, ...
            print(f"API error ({e}); retrying in {wait}s...")
            time.sleep(wait)

    usage = getattr(response, "usage", None)
    LOG.append({
        "model": model,
        "seconds": elapsed,
        "prompt_tokens": usage.prompt_tokens if usage else 0,
        "completion_tokens": usage.completion_tokens if usage else 0,
    })
    return response.choices[0].message.content or ""


def summary() -> None:
    """Print the number of calls, the average latency and the total tokens (Level 3)."""
    n = len(LOG)
    if n == 0:
        print("No calls logged yet.")
        return
    avg = sum(c["seconds"] for c in LOG) / n
    total = sum(c["prompt_tokens"] + c["completion_tokens"] for c in LOG)
    print(f"Calls: {n}   Average latency: {avg:.2f}s   Total tokens: {total}")


def ask(question: str, system: str = "You are a helpful tutor for data structures and algorithms.") -> str:
    """Convenience: one question in, one answer out."""
    return chat([{"role": "system", "content": system}, {"role": "user", "content": question}])