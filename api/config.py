import os

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/openai"

LLM_TIMEOUT_SECONDS = 120
TOP_K = 5
MIN_SCORE = 0.65
DISCLAIMER = "Educational use only, not medical advice. Based on US FDA labels; your local brand's strength and dose may differ, so check your pack or ask a doctor or pharmacist."


def make_provider(name, base_url, api_key, model, reasoning_effort):
    return {
        "name": name,
        "base_url": base_url,
        "api_key": api_key,
        "model": model,
        "reasoning_effort": reasoning_effort,
    }


def load_providers():
    providers = []
    base_url = os.getenv("LLM_BASE_URL", GEMINI_URL)
    api_key = os.getenv("LLM_API_KEY", "")
    effort = os.getenv("LLM_REASONING_EFFORT", "")

    model = os.getenv("LLM_MODEL", "")
    if model:
        providers.append(make_provider("primary", base_url, api_key, model, effort))

    fallback_model = os.getenv("LLM_FALLBACK_MODEL", "")
    if fallback_model:
        providers.append(
            make_provider("fallback-model", base_url, api_key, fallback_model, effort)
        )

    second_url = os.getenv("LLM2_BASE_URL", "")
    second_model = os.getenv("LLM2_MODEL", "")
    if second_url and second_model:
        providers.append(
            make_provider(
                "second-provider",
                second_url,
                os.getenv("LLM2_API_KEY", ""),
                second_model,
                os.getenv("LLM2_REASONING_EFFORT", ""),
            )
        )

    return providers


PROVIDERS = load_providers()