import os
from typing import Optional

try:
    from openai import OpenAI  # type: ignore
except Exception:  # pragma: no cover
    OpenAI = None  # type: ignore

try:
    from dotenv import load_dotenv  # type: ignore
    load_dotenv()
except Exception:
    pass


def generate_summary(provider: str, model: str, prompt: str, max_chars: int = 18000) -> Optional[str]:
    """
    Generate a summary using the selected AI provider. Currently supports 'openai'.
    Falls back to None if provider is not available or fails.
    """
    if provider == "openai":
        if OpenAI is None:
            return None
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not api_key:
            return None
        try:
            client = OpenAI(api_key=api_key)
            resp = client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a world-class financial analyst and report writer.",
                    },
                    {"role": "user", "content": prompt[:max_chars]},
                ],
                temperature=0.2,
                max_tokens=1200,
            )
            return resp.choices[0].message.content
        except Exception:
            return None

    return None