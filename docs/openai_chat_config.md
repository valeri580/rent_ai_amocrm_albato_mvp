# OpenAI Chat Completions — конфигурация

## Endpoint
`chat/completions`

## Параметры запроса
| Параметр | Значение |
|----------|----------|
| model | gpt-4o-mini или gpt-4o (по выбору) |
| messages | Один объект: `[{"role": "system", "content": "<prompt>"}]` |
| temperature | 0.2 |
| max_tokens | 800 |
| stream | false |

## Формат system message
1. Базовый промпт из `02_openai_assistant_system.txt`
2. Подставить `{{objects_json}}` и `{{client_message}}`
3. В конце: `Сообщение клиента: {client_message}`

## Ожидаемая структура ответа
```json
{
  "intent": "",
  "client_name": "",
  "phone": "",
  "dates": "",
  "object_id": "",
  "budget": "",
  "comment": ""
}
```

## Ограничения
- Только role="system". Роли user/assistant не использовать.
- Не модифицировать и не постобрабатывать JSON.
- Не добавлять fallback для intent в логике.
