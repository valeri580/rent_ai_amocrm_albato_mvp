# rent_ai_amocrm_albato_mvp

ИИ-ассистент для автоматизации обработки заявок на аренду домов, интегрированный с CRM и мессенджерами.

## Цель проекта

Разработка ИИ-системы для автоматизации обработки заявок клиентов, поступающих через мессенджеры. Система анализирует сообщения с помощью OpenAI, извлекает параметры заявки и создаёт контакты и сделки в amoCRM.

## Технологический стек

| Компонент | Назначение |
|-----------|------------|
| **OpenAI API** | Анализ сообщений клиентов, извлечение данных |
| **Albato** | Автоматизация сценариев, маршрутизация (Branching) |
| **Wazzup** | Интеграция с мессенджерами (Telegram, WhatsApp) |
| **amoCRM** | Хранение контактов, сделок и каталога объектов |

## Архитектура

```
КЛИЕНТ
    │
    ▼  Telegram / WhatsApp
    │
    ▼  Wazzup (интеграция мессенджеров)
    │
    ▼  Albato (система автоматизации)
    │
    ├──────────────────┬──────────────────┐
    ▼                  ▼                  ▼
OpenAI API      Parse JSON          Branching
(анализ)        (извлечение)        (логика)
    │                  │                  │
    └──────────────────┴──────────────────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
         create_lead  consultation   unknown
              │            │            │
              ▼            ▼            ▼
           amoCRM    Telegram      Telegram
           (сделка)  (ответ)       (уточнение)
```

## Логика работы

1. **Сообщение клиента** → Анализ GPT (OpenAI) → Parse JSON
2. **Branching по intent:**
   - `create_lead` — создание сделки в amoCRM (при наличии телефона)
   - `consultation` — ответ менеджера из `comment`
   - `unknown` — запрос уточнения

## Структура проекта

```
├── ai_parser.py          # Парсер и валидация ответов LLM
├── ai_logger.py          # Логирование взаимодействий с LLM
├── openai_handler.py     # Основной обработчик вызова OpenAI
├── prompts/              # Системные промпты
│   ├── 01_system_project_guard.txt
│   ├── 02_openai_assistant_system.txt
│   └── 04_albato_flow_structure.txt
├── schemas/              # JSON-схемы
│   └── openai_response_schema.json
└── docs/                 # Документация
    ├── integration_notes.md
    └── openai_chat_config.md
```

## Установка

```bash
pip install -r requirements.txt
```

## Использование

```python
from openai_handler import process_client_message

result = process_client_message(
    client_message="Хочу забронировать дом на 15-20 июня",
    objects_json='[{"id": "123", "name": "Дом у озера", ...}]',
    api_key="sk-...",
)

# result: { intent, client_name, phone, dates, object_id, budget, comment }
```

## Контракт ответа (CRM branching)

Backend гарантирует структуру с полями: `intent`, `client_name`, `phone`, `dates`, `object_id`, `budget`, `comment`.

Допустимые `intent`: `create_lead`, `consultation`, `unknown`.

Подробнее — в [docs/integration_notes.md](docs/integration_notes.md).

## Реализованные функции

- Интеграция с мессенджерами (Telegram) через Wazzup
- Анализ сообщений с помощью OpenAI
- Извлечение данных (даты, телефон, бюджет, объект)
- Автоматическое создание контактов и сделок в amoCRM
- Маршрутизация сценариев через Albato
- Валидация и fallback при невалидном JSON
- Retry при сетевых ошибках и invalid_json
- Логирование взаимодействий с LLM

## Планы развития

- Подключение базы домов и автоматический подбор вариантов
- Расширение диалоговой логики ИИ для уточнения параметров
- Дополнительные каналы коммуникации
- Аналитика заявок и конверсии

## Лицензия

MIT
