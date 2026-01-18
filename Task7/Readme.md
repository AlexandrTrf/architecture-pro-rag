#### Настройка окружения

Настройте конфигурацию через `.env` файл:
- Создайте файл `.env` в корне проекта
- Файл должен содержать обязательные параметры:
    - `GROQ_API_KEY` - ваш API ключ для GROQ
    - `TELEGRAM_BOT_TOKEN` - Token для telegram бота

#### Исскуственные пробелы

Из базы знаний были удалены темы про Death Star, Darth Vader и Chewbacca

Выполнен скрипт по формированию векторной БД

```bash
python ../Task3/embeddings.py
```

#### Золотой набор вопросов

Исходя из этого был составлен золотой набор вопросов:

**Известные темы**

* Who is Arin Skystep?
* Who is Xarn Velgor?
* Who is High Regent Malrex?
* What is the Order of the Flux?
* What is the Coven of the Void?
* What was Purge Directive?
* What is a lightsaber?
* What was the Astral Dominion?

**Удалённые**

* Who is Xarn Velgor?
* What is the Void Core used for?
* Who or what is Gorrak?
* What powers does Xarn Velgor possess?
* How does the Void Core influence the Force?

Весь набор золотых вопросов представлен в файле `golden_questions.json`

#### Логирование запросов
В модуль RAG добавлен функционал по логированию запросов, логи сохраняются в каталог `logs`

Пример лога
```json
{"timestamp": "2026-01-17T22:59:34.075115", "query": "How does a lightsaber function from a technological perspective?", "malicious_query": false, "chunks_found": true, "chunks_used": 4, "sources": [{"source_file": "Lightsaber.txt", "chunk_index": 2}, {"source_file": "Lightsaber.txt", "chunk_index": 58}, {"source_file": "Lightsaber.txt", "chunk_index": 16}, {"source_file": "Lightsaber.txt", "chunk_index": 1}], "answer_length": 343, "success": true, "blocked": false, "error": null}
```

Разработан скрипт `evaluate.py` для автоматического тестирования RAG
Скрипт осуществляет прогон золотых вопросов и формирует отчет в каталоге `logs`

```bash
python evaluate.py
```

Пример отчета

```json
{
  "question": "What are midichlorians and how do they relate to the Force?",
  "expected_answer": "Midichlorians are microscopic life forms that exist within living cells and allow individuals to connect with the Force. A higher midichlorian count indicates greater Force sensitivity.",
  "predicted_answer": "Midi-chlorians are the foundation of what connects the Living Force and the Cosmic Force. They determine the potential a being has to manipulate the Force, with a higher concentration of midi-chlorians indicating a greater ability to use the Force. When a life-form dies, they become \"one with the Force\" by becoming a part of the Cosmic Force, which then provides power to the Living Force.",
  "found_answer": true,
  "completeness": 0.42,
  "context_sources": [
    "The_Force.txt",
    "The_Force.txt",
    "Mace_Windu.txt",
    "The_Force.txt"
  ]
}
```

Скрипт производит сравнительную оценку точности ответа на основе наличия ключевых слов из ожидаемого ответа в ответе RAG Pipeline
см. поле `completeness`.

#### Анализ логов

Бот имел проблемы с ответами на темы связанные с Sith Order, необходимо дополнить источниками базу знаний по этой теме.

Бот ничего не ответил по Order 66, так же необходимы дополнительные источники данных для формирования устойчивой базы знаний.

На 2 темы бот не должен был ответить, но нашел ответы в связанных статьях:
- Darth Vader
- Death Star

Т.е. на самом деле источники были нерелевантны из-за отстутствия(удаления) таковых из базы знаний.

#### Диаграмма последовательности

[diagramm.puml](diagramm.puml)