"""
Основной обработчик вызова OpenAI Chat Completions.
Цепочка: LLM → raw_response → parse_llm_response → sanitize_for_crm → бизнес-логика.
"""

from pathlib import Path
from time import sleep

from openai import OpenAI

from ai_logger import log_llm_interaction
from ai_parser import parse_llm_response, sanitize_for_crm

PROMPT_PATH = Path(__file__).parent / "prompts" / "02_openai_assistant_system.txt"


def process_client_message(
    client_message: str,
    objects_json: str,
    *,
    api_key: str | None = None,
    model: str = "gpt-4o-mini",
) -> dict:
    """
    Обрабатывает сообщение клиента через OpenAI и возвращает чистый результат для CRM.

    Возвращает dict с ключами: intent, client_name, phone, dates, object_id, budget, comment.
    """
    prompt_content = PROMPT_PATH.read_text(encoding="utf-8")
    system_content = prompt_content.replace("{{objects_json}}", objects_json).replace(
        "{{client_message}}", client_message
    )

    client = OpenAI(api_key=api_key, timeout=30.0)
    response = None
    attempts = 0

    for attempt in range(1, 4):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "system", "content": system_content}],
                temperature=0.2,
                max_tokens=800,
                stream=False,
            )
            attempts = attempt
            break
        except Exception:
            if attempt == 3:
                raise
            sleep(1)

    raw_content = response.choices[0].message.content or ""
    parsed_result = parse_llm_response(raw_content)
    llm_retry_on_invalid_json = False

    total_llm_calls = attempts

    if parsed_result.get("comment", "").startswith("fallback_triggered:invalid_json"):
        retry_prompt = (
            system_content
            + "\n\nТвой предыдущий ответ был невалидным JSON.\n"
            "Верни строго корректный JSON без пояснений."
        )
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "system", "content": retry_prompt}],
                temperature=0.2,
                max_tokens=800,
                stream=False,
            )
            raw_content = response.choices[0].message.content or ""
            parsed_result = parse_llm_response(raw_content)
            llm_retry_on_invalid_json = True
        except Exception:
            raise

    if llm_retry_on_invalid_json:
        total_llm_calls += 1

    try:
        log_llm_interaction({
            "client_message": client_message,
            "llm_raw_response": raw_content,
            "parsed_result": parsed_result,
            "prompt_tokens": getattr(response.usage, "prompt_tokens", None),
            "completion_tokens": getattr(response.usage, "completion_tokens", None),
            "total_tokens": getattr(response.usage, "total_tokens", None),
            "total_llm_calls": total_llm_calls,
            "llm_retry_on_invalid_json": llm_retry_on_invalid_json,
        })
    except Exception:
        pass

    clean_result = sanitize_for_crm(parsed_result)
    return clean_result
