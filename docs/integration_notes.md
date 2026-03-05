# Заметки по интеграции

## ai_parser → CRM / Albato

Результат `parse_llm_response()` при fallback содержит дополнительное поле `_raw` (сырой ответ LLM).

При передаче в AmoCRM или Albato используйте только стандартные ключи:

```python
from ai_parser import parse_llm_response, REQUIRED_KEYS

parsed = parse_llm_response(raw_content)
clean = {k: parsed[k] for k in REQUIRED_KEYS}
# clean — только 7 полей, без _raw
```

---

## CRM branching contract

Backend гарантирует возврат структуры:

```json
{
  "intent": "string",
  "client_name": "string",
  "phone": "string",
  "dates": "string",
  "object_id": "string",
  "budget": "string",
  "comment": "string"
}
```

### Допустимые intent

| intent | Описание |
|--------|----------|
| `create_lead` | Бронирование, заявка. Клиент оставил контакты. Создать сделку в AmoCRM. |
| `consultation` | Вопрос, уточнение. Отправить ответ из `comment` клиенту. |
| `unknown` | Намерение неясно. Уточняющий вопрос в `comment`. |

### Гарантии Backend

- Backend уже валидирует JSON через `parse_llm_response`.
- `sanitize_for_crm` гарантирует отсутствие служебных полей (`_raw` и др.).
- Albato может безопасно использовать поля напрямую.

### Примеры ответов

**create_lead:**
```json
{
  "intent": "create_lead",
  "client_name": "Иван Петров",
  "phone": "79001234567",
  "dates": "15-20 июня",
  "object_id": "123",
  "budget": "50000",
  "comment": "Хочу забронировать дом на выходные"
}
```

**consultation:**
```json
{
  "intent": "consultation",
  "client_name": "",
  "phone": "",
  "dates": "",
  "object_id": "",
  "budget": "",
  "comment": "Сколько стоит аренда на неделю? Есть ли скидки?"
}
```

**unknown:**
```json
{
  "intent": "unknown",
  "client_name": "",
  "phone": "",
  "dates": "",
  "object_id": "",
  "budget": "",
  "comment": "Уточните, пожалуйста: вы хотите забронировать объект или задать вопрос?"
}
```

---

## Архитектурное решение: comment vs reply_text

Рассматривались два подхода к тексту ответа клиенту (consultation / unknown):

| Подход | Описание |
|--------|----------|
| **comment** (текущий MVP) | LLM кладёт текст ответа в `comment`. Albato отправляет `comment` клиенту. То же поле используется для примечания к сделке (create_lead). |
| **reply_text** (альтернатива) | Отдельное поле `reply_text` — текст для отправки клиенту. `comment` — только примечание к сделке. |

### Плюсы comment (MVP)

- Проще: меньше полей, один источник
- Быстрее: не нужно менять парсер, промпт, схему
- Меньше маппинга в Albato

### Минусы comment (MVP)

- `comment` перегружен логически: и ответ клиенту, и примечание к сделке

### Решение

Для MVP выбран подход с `comment`. При усложнении логики можно ввести `reply_text` и разделить ответственность.
