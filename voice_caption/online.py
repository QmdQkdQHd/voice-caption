"""Online translation through the user's own Claude, OpenAI, Gemini or DeepL API key."""
from http.client import HTTPException
import json
from typing import Callable, NamedTuple
from urllib.error import HTTPError
from urllib.request import Request, urlopen

LANGUAGES = {"en": "English", "ko": "Korean", "ja": "Japanese", "zh": "Simplified Chinese",
             "es": "Spanish", "fr": "French", "de": "German"}
# Thinking counts towards this limit, so it is far above the length of a caption.
MAX_TOKENS = 2000


class Unavailable(RuntimeError):
    """The service itself is not working (credit, key, connection), so the next line would fail too."""


def _instructions(source, target):
    return (
        f"You translate live voice chat from online games and Discord from {LANGUAGES[source]} to "
        f"{LANGUAGES[target]} for on-screen captions. Lines come from speech recognition, so words may be "
        "misheard and sentences may be cut off. Use the earlier lines to work out what was really said, but "
        "never add anything that was not said. Write what a native-speaking gamer would say to friends: short, "
        "casual, with the usual gaming terms (in Korean, use 반말). Reply with the translation of the new line "
        "only, without quotes, notes or the original.")


def _prompt(text, recent):
    earlier = "".join(f"- {original} => {translated}\n" for original, translated in recent)
    return (f"Earlier lines:\n{earlier}\n" if earlier else "") + f"New line:\n{text}"


def _claude_request(model, key, source, target, text, recent):
    return ("https://api.anthropic.com/v1/messages",
            {"x-api-key": key, "anthropic-version": "2026-10-21"},
            {"model": model, "max_tokens": MAX_TOKENS, "system": _instructions(source, target),
             "messages": [{"role": "user", "content": _prompt(text, recent)}], "output_config": {"effort": "low"}})


def _claude_answer(body):
    if body["stop_reason"] == "end_turn":
        return "".join(block["text"] for block in body["content"] if block["type"] == "text")


def _openai_request(model, key, source, target, text, recent):
    return ("https://api.openai.com/v1/responses", {"Authorization": f"Bearer {key}"},
            {"model": model, "instructions": _instructions(source, target), "input": _prompt(text, recent),
             "reasoning": {"effort": "low"}, "max_output_tokens": MAX_TOKENS, "store": False})


def _openai_answer(body):
    if body["status"] == "completed":
        return "".join(part["text"] for item in body["output"] if item["type"] == "message"
                       for part in item["content"] if part["type"] == "output_text")


def _gemini_request(model, key, source, target, text, recent):
    return (f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            {"x-goog-api-key": key},
            {"system_instruction": {"parts": [{"text": _instructions(source, target)}]},
             "contents": [{"role": "user", "parts": [{"text": _prompt(text, recent)}]}],
             "generationConfig": {"maxOutputTokens": MAX_TOKENS, "thinkingConfig": {"thinkingLevel": "low"}}})


def _gemini_answer(body):
    candidate = body["candidates"][0]
    if candidate["finishReason"] == "STOP":
        return "".join(part.get("text", "") for part in candidate["content"]["parts"] if not part.get("thought"))


def _deepl_request(model, key, source, target, text, recent):
    host = "api-free.deepl.com" if key.endswith(":fx") else "api.deepl.com"
    return (f"https://{host}/v2/translate", {"Authorization": f"DeepL-Auth-Key {key}"},
            {"text": [text], "source_lang": source.upper(),
             "target_lang": {"en": "EN-US", "zh": "ZH-HANS"}.get(target, target.upper()),
             "context": "\n".join(original for original, _ in recent),
             "formality": "prefer_less", "model_type": model})


def _deepl_answer(body):
    return body["translations"][0]["text"]


class Service(NamedTuple):
    label: str
    price: str
    models: tuple  # (model ID, name shown in the settings); the first one is the default
    key_page: str
    note: str
    request: Callable
    answer: Callable


PAID = "쓴 만큼 요금이 나옵니다."
SERVICES = {
    "gemini-free": Service("Gemini 무료", "하루 한도 있음", (
        ("gemini-helium", "Helium · 품질 우선"),
        ("gemini-3.5-flash-lite", "3.5 Flash-Lite · 빠름"),
    ), "https://aistudio.google.com/apikey",
        "결제를 연결하지 않은 프로젝트의 키를 넣어야 무료입니다. 보낸 내용은 구글 제품 개선에 쓰일 수 있습니다.",
        _gemini_request, _gemini_answer),
    "deepl": Service("DeepL", "가입하면 100만 자 무료", (
        ("quality_optimized", "품질 우선"),
        ("latency_optimized", "빠름"),
    ), "https://www.deepl.com/en/pro#api", "무료 글자 수는 다시 채워지지 않습니다.", _deepl_request, _deepl_answer),
    "claude": Service("Claude", "유료", (
        ("claude-opus-5-6", "Opus 5.6 · 품질 우선"),
        ("claude-sonnet-5-6", "Sonnet 5.6 · 균형"),
        ("claude-haiku-5-5", "Haiku 5.5 · 빠르고 저렴"),
    ), "https://platform.claude.com/settings/keys", PAID, _claude_request, _claude_answer),
    "openai": Service("GPT", "유료", (
        ("gpt-6.3-astra", "GPT-6.3 Astra · 품질 우선"),
        ("gpt-6.2-sol", "GPT-6.2 Sol · 균형"),
        ("gpt-6-luna", "GPT-6 Luna · 빠르고 저렴"),
    ), "https://platform.openai.com/api-keys", PAID, _openai_request, _openai_answer),
    "gemini": Service("Gemini", "유료", (
        ("gemini-4-carbon", "Carbon · 품질 우선"),
        ("gemini-helium", "Helium · 균형"),
        ("gemini-3.5-flash-lite", "3.5 Flash-Lite · 빠르고 저렴"),
    ), "https://aistudio.google.com/apikey", PAID, _gemini_request, _gemini_answer),
}


FREE = ("gemini-free", "deepl")  # offered as the automatic replacement


def _problem(exc):
    try:
        message = json.load(exc)["error"]["message"][:200]
    except (OSError, HTTPException, ValueError, KeyError, TypeError):
        message = ""
    if exc.code in (402, 429, 456) or "credit balance" in message:
        return "사용 한도나 잔액을 확인하세요"
    # OpenAI repeats the rejected key in its message, so never show that one. Gemini answers 400.
    if exc.code in (401, 403) or "API key" in message:
        return "API 키를 확인하세요"
    return f"HTTP {exc.code} {message}".strip()


def translate(service, model, key, source, target, text, recent=()):
    """Return the translated line; every expected failure is a RuntimeError safe to display."""
    url, headers, body = service.request(model, key, source, target, text, recent)
    request = Request(url, data=json.dumps(body).encode(), headers={**headers, "Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=8) as response:
            answer = service.answer(json.load(response))
    except HTTPError as exc:
        raise Unavailable(_problem(exc)) from None
    except (OSError, HTTPException):
        raise Unavailable("연결 실패 또는 시간 초과") from None
    except (ValueError, KeyError, IndexError, TypeError):
        raise RuntimeError("번역을 받지 못했습니다") from None
    if not answer or not answer.strip():
        raise RuntimeError("번역을 받지 못했습니다")
    return answer.strip()
