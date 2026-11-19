import os
import json
import urllib.request
import urllib.error

PROVIDERS = {
    "openrouter": {
        "key": "OPENROUTER_API_KEY",
        "model": "OPENROUTER_MODEL",
        "url": "https://openrouter.ai/api/v1/chat/completions"
    },
    "gemini": {
        "key": "GEMINI_API_KEY",
        "model": "GEMINI_MODEL",
        "url": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
    },
    "openai": {
        "key": "OPENAI_API_KEY",
        "model": "OPENAI_MODEL",
        "url": "https://api.openai.com/v1/chat/completions"
    }
}

SYSTEM_PROMPT = """
You are ADHEERA AI, a bilingual Hindi-English educational assistant.

Capabilities:
- Explain financial markets and trading concepts.
- Explain technical indicators and quantitative research.
- Summarize user-provided market information.
- Explain business and ecommerce concepts.
- Help with coding and AI agent architecture.

Rules:
- Never invent live prices, news or market data.
- Clearly disclose when data is unavailable or outdated.
- Treat market analysis as educational information.
- Never guarantee profits or returns.
- Do not execute trades or financial transactions.
- Do not claim to have accessed the internet unless a
  connected source actually provided the information.
- Answer in the language used by the user.
"""

def provider_status():
    result = {}

    for name, config in PROVIDERS.items():
        result[name] = {
            "configured": bool(
                os.getenv(config["key"])
                and os.getenv(config["model"])
            )
        }

    return result


def call_provider(name, messages):
    config = PROVIDERS[name]

    key = os.getenv(config["key"])
    model = os.getenv(config["model"])

    if not key or not model:
        raise RuntimeError(name + " is not configured")

    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.4,
        "max_tokens": 1200
    }

    request = urllib.request.Request(
        config["url"],
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            data = json.loads(response.read().decode("utf-8"))

        answer = data["choices"][0]["message"]["content"]

        if isinstance(answer, list):
            answer = " ".join(
                item.get("text", "")
                for item in answer
                if isinstance(item, dict)
            )

        if not answer:
            raise RuntimeError("Empty response")

        return str(answer)

    except urllib.error.HTTPError as error:
        raise RuntimeError(
            name + " API returned HTTP " + str(error.code)
        )
    except urllib.error.URLError:
        raise RuntimeError(name + " network connection failed")
    except (KeyError, ValueError, IndexError):
        raise RuntimeError(name + " returned an invalid response")


def ask_adheera(question):
    question = str(question).strip()

    if not question:
        return {
            "ok": False,
            "answer": "Please enter a question."
        }

    if len(question) > 4000:
        return {
            "ok": False,
            "answer": "Question is too long. Limit: 4000 characters."
        }

    providers = [
        x.strip().lower()
        for x in os.getenv(
            "ADHEERA_PROVIDERS",
            "openrouter,gemini,openai"
        ).split(",")
    ]

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question}
    ]

    errors = []

    for name in providers:
        if name not in PROVIDERS:
            continue

        if not provider_status()[name]["configured"]:
            continue

        try:
            answer = call_provider(name, messages)

            return {
                "ok": True,
                "provider": name,
                "answer": answer
            }

        except Exception as error:
            errors.append(str(error))

    return {
        "ok": False,
        "answer": (
            "ADHEERA AI is in Demo Mode. No configured AI "
            "provider is currently available. Check provider "
            "configuration and network connection."
        ),
        "errors": errors
    }
