import os
import time
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# OpenRouter model IDs
MODELS = [
    "openai/gpt-4o-mini",
    "anthropic/claude-3-haiku",
    "google/gemini-flash-1.5",
    "meta-llama/llama-3.1-8b-instruct",
]

# Prices in USD per million tokens (input, output)
# Check https://openrouter.ai/models for live rates
PRICES = {
    "openai/gpt-4o-mini":               {"in": 0.15,  "out": 0.60},
    "anthropic/claude-3-haiku":         {"in": 0.25,  "out": 1.25},
    "google/gemini-flash-1.5":          {"in": 0.075, "out": 0.30},
    "meta-llama/llama-3.1-8b-instruct": {"in": 0.055, "out": 0.055},
}


def _client() -> OpenAI:
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY not found — check your .env file")
    return OpenAI(api_key=api_key, base_url=OPENROUTER_BASE_URL)


def ask(question: str, model: str, timeout: int = 60) -> dict:
    """
    Send a question to one model via OpenRouter.

    Returns a dict with keys: model, answer, latency, in_tokens,
    out_tokens, cost, error. On failure, answer is None and error
    contains the exception message.
    """
    result = {
        "model": model,
        "answer": None,
        "latency": None,
        "in_tokens": 0,
        "out_tokens": 0,
        "cost": None,
        "error": None,
    }

    try:
        client = _client()
        start = time.perf_counter()

        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": question}],
            max_tokens=512,
            timeout=timeout,
        )

        result["latency"] = round(time.perf_counter() - start, 2)
        result["answer"] = response.choices[0].message.content

        usage = response.usage
        if usage:
            result["in_tokens"] = usage.prompt_tokens
            result["out_tokens"] = usage.completion_tokens

        # Cost calculation
        price = PRICES.get(model, {"in": 0, "out": 0})
        result["cost"] = (
            result["in_tokens"] * price["in"] / 1_000_000
            + result["out_tokens"] * price["out"] / 1_000_000
        )

    except Exception as exc:
        result["error"] = str(exc)
        result["latency"] = result["latency"] or 0.0

    return result
