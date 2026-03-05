"""
Логирование взаимодействий с LLM для отладки и аудита.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

LOG_DIR = Path(__file__).parent / "logs"
LOG_FILE = LOG_DIR / "llm_interactions.jsonl"

_logger = logging.getLogger("ai_logger")


def log_llm_interaction(payload: dict[str, Any]) -> None:
    """
    Записывает данные взаимодействия с LLM в JSONL-файл.

    Ожидаемые ключи payload:
    - client_message
    - llm_raw_response
    - parsed_result
    - prompt_tokens
    - completion_tokens
    - total_tokens
    """
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        **payload,
    }
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    _logger.debug("LLM interaction logged: %s", record.get("timestamp"))
