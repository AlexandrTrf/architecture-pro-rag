## Обновление индекса
```bash
python ./index_updater.py
```
### Краткое описание работы
При первом запуске скрипт формирует список документов для индексации и создает слепок состояния
в файле `index_state.json`

Формат файла:
```json
"AT-AT_walker.txt": {
      "path": "../Task2/knowledge_base\\AT-AT_walker.txt",
      "created_at": "2026-01-07T16:53:17.368458",
      "hash": "8513f6641792cdfaa10742336da6a6df608caad9c5a9825b839386cce8a857f5",
      "chunks": 57
    }
```

При повторном запуске скрипт добавляет в БД лишь новые или измененные файлы.

**Примеры лога**: [indexer](./logs/indexer_2026-01-14.log)

## Планировщик задач
Настроено на ежедневный запуск индексации в 6 утра. См.  [schedule.ps1](schedule.ps1)

## Диаграмма
[architecture.puml](architecture.puml)
