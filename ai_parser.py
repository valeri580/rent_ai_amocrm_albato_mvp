"""
Парсер ответов LLM (OpenAI) для извлечения структурированных данных.
Валидирует JSON и возвращает fallback при любых отклонениях от схемы.
"""

import json

REQUIRED_KEYS = frozenset({
    "intent",
    "client_name",
    "phone",
    "dates",
    "object_id",
    "budget",
    "comment",
})

ALLOWED_INTENTS = frozenset({
    "create_lead",
    "consultation",
    "unknown",
})


def _make_fallback(raw_content: str, reason: str) -> dict:
    """Формирует fallback-словарь с указанной причиной."""
    return {
        "intent": "unknown",
        "client_name": "",
        "phone": "",
        "dates": "",
        "object_id": "",
        "budget": "",
        "comment": f"fallback_triggered:{reason}",
        "_raw": raw_content,
    }


def parse_llm_response(raw_content: str) -> dict:
    """
    Парсит сырой ответ LLM в валидный словарь.

    Требования:
    - JSON должен содержать строго ключи: intent, client_name, phone, dates, object_id, budget, comment
    - Все значения — строки
    - intent только: create_lead, consultation, unknown

    При любой ошибке возвращает fallback с _raw и причиной в comment.

    При передаче в CRM/Albato используйте только REQUIRED_KEYS (без _raw):
        clean = {k: parsed[k] for k in REQUIRED_KEYS}
    """
    if not raw_content or not raw_content.strip():
        return _make_fallback(raw_content, "empty_input")

    try:
        data = json.loads(raw_content)
    except json.JSONDecodeError as e:
        return _make_fallback(raw_content, f"invalid_json:{e!s}")

    if not isinstance(data, dict):
        return _make_fallback(raw_content, "not_object")

    keys = set(data.keys())
    if keys != REQUIRED_KEYS:
        missing = REQUIRED_KEYS - keys
        extra = keys - REQUIRED_KEYS
        reasons = []
        if missing:
            reasons.append(f"missing_keys:{','.join(sorted(missing))}")
        if extra:
            reasons.append(f"extra_keys:{','.join(sorted(extra))}")
        return _make_fallback(raw_content, ";".join(reasons))

    intent = data.get("intent")
    if intent not in ALLOWED_INTENTS:
        return _make_fallback(raw_content, f"invalid_intent:{intent!r}")

    for key in REQUIRED_KEYS:
        val = data[key]
        if not isinstance(val, str):
            return _make_fallback(
                raw_content,
                f"non_string_value:key={key},type={type(val).__name__}",
            )

    return dict(data)


def sanitize_for_crm(parsed: dict) -> dict:
    """
    Убирает служебные поля (_raw и др.), оставляет только REQUIRED_KEYS.
    Безопасно для передачи в CRM / Albato / API.
    """
    return {k: parsed[k] for k in REQUIRED_KEYS}


if __name__ == "__main__":
    # Инженерная проверка: все 6 тестов должны возвращать fallback
    print(parse_llm_response(""))
    print(parse_llm_response("not json"))
    print(parse_llm_response("{}"))
    print(parse_llm_response('{"intent": "wrong"}'))
    print(parse_llm_response('{"intent": "create_lead"}'))
    print(parse_llm_response('{"intent": "create_lead","client_name": 123,"phone":"","dates":"","object_id":"","budget":"","comment":""}'))
