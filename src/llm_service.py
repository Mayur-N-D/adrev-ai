import json
import os
from typing import Any

from dotenv import load_dotenv


REQUIRED_KEYS = {
    "causal_summary",
    "key_drivers",
    "anomalies",
    "operational_risks",
    "recommended_actions",
}


def _normalize_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]

    if isinstance(value, str) and value.strip():
        return [value.strip()]

    return []


def _validate_insights(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("LLM response is not a JSON object.")

    missing = REQUIRED_KEYS - set(data.keys())
    if missing:
        raise ValueError(f"LLM response missing keys: {missing}")

    causal_summary = str(data["causal_summary"]).strip()

    if not causal_summary:
        raise ValueError("LLM response has an empty causal_summary.")

    return {
        "causal_summary": causal_summary,
        "key_drivers": _normalize_list(data["key_drivers"]),
        "anomalies": _normalize_list(data["anomalies"]),
        "operational_risks": _normalize_list(data["operational_risks"]),
        "recommended_actions": _normalize_list(
            data["recommended_actions"]
        ),
    }


def _build_prompt(payload: dict[str, Any]) -> str:
    return f"""
You are interpreting a marketing forecast.

Use only the supplied forecast metrics. Describe findings as likely
drivers and forecast-based risks; do not claim proven causation.

Do not invent external facts, historical explanations, or causes that
are not visible in the supplied forecast metrics.

Return strict JSON only, with exactly this schema:

{{
  "causal_summary": "string",
  "key_drivers": ["string"],
  "anomalies": ["string"],
  "operational_risks": ["string"],
  "recommended_actions": ["string"]
}}

Every list must contain at least one useful item. Use wording such as
"forecast indicates", "likely driver", and "should be investigated".

Forecast metrics:
{json.dumps(payload, indent=2)}
"""


def generate_with_gemini(payload: dict[str, Any]) -> dict[str, Any]:
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured.")

    from google import genai

    model_name = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model=model_name,
        contents=_build_prompt(payload),
        config={
            "response_mime_type": "application/json",
            "temperature": 0.2,
        },
    )

    response_text = (response.text or "").strip()

    if not response_text:
        raise ValueError("Gemini returned an empty response.")

    return _validate_insights(json.loads(response_text))


def generate_with_openai(payload: dict[str, Any]) -> dict[str, Any]:
    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not configured.")

    from openai import OpenAI

    model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    client = OpenAI(api_key=api_key)

    response = client.chat.completions.create(
        model=model_name,
        temperature=0.2,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": (
                    "Return valid JSON only. Use only supplied forecast "
                    "metrics. Do not claim proven causation."
                ),
            },
            {
                "role": "user",
                "content": _build_prompt(payload),
            },
        ],
    )

    response_text = (response.choices[0].message.content or "").strip()

    if not response_text:
        raise ValueError("OpenAI returned an empty response.")

    return _validate_insights(json.loads(response_text))


def generate_ai_insights(payload: dict[str, Any]) -> tuple[dict[str, Any] | None, str]:
    """
    Provider order:
    1. Gemini when selected/configured
    2. OpenAI fallback
    3. Caller uses deterministic rule-based fallback
    """

    load_dotenv()

    provider = os.getenv("LLM_PROVIDER", "gemini").strip().lower()

    if provider == "gemini":
        try:
            return generate_with_gemini(payload), "gemini"
        except Exception as error:
            print(f"Gemini AI insight warning: {error}")

        try:
            return generate_with_openai(payload), "openai"
        except Exception as error:
            print(f"OpenAI fallback warning: {error}")

        return None, "rule_based_fallback"

    if provider == "openai":
        try:
            return generate_with_openai(payload), "openai"
        except Exception as error:
            print(f"OpenAI AI insight warning: {error}")

        return None, "rule_based_fallback"

    print(
        f"Unknown LLM_PROVIDER '{provider}'. "
        "Using rule-based fallback."
    )

    return None, "rule_based_fallback"