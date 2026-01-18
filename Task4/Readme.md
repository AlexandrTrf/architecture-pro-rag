### RAG-бот

Реализация RAG-бота с применением техник Few-shot prompting и Chain-of-Thought для улучшения качества ответов.

#### Инференс

Используем grok SDK (https://console.groq.com/), модель `llama-3.3-70b`


### Структура проекта

```
Task4/
├── api_app.py             # REST API приложение
├── rag_pipeline.py        # Основной модуль RAG-движка
├── Readme.md              # Документация
├── requirements.txt       # Зависимости
├── telegram_bot.py        # Телеграм бот
```

### Установка

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Убедитесь, что векторный индекс создан (Task3/embeddings.py должен быть выполнен)

3. Настройте конфигурацию через `.env` файл:
    - Создайте файл `.env` в корне проекта
    - Файл должен содержать обязательные параметры:
        - `GROQ_API_KEY` - ваш API ключ для GROQ 
        - `TELEGRAM_BOT_TOKEN` - Token для telegram бота


### Запуск REST API сервера

```bash
uvicorn api_app:app --reload
```

#### Отправка запроса клиентом REST API

**Git Bash**
```bash
curl -X POST http://127.0.0.1:8000/ask   -H "Content-Type: application/json"   -d '{"query":"What is the Void Core?"}'
```

### Запуск Telegram бота

```bash
python telegram_bot.py
```

### Особенности реализации

#### 1. RAG пайплайн
- Загрузка векторного индекса из ChromaDB
- Преобразование запроса в эмбеддинг (multi-qa-mpnet-base-dot-v1)
- Поиск релевантных чанков в векторной базе
- Формирование промпта с найденными фрагментами
- Генерация ответа через Groq (llama-3.3-70b-versatile)

#### 2. Few-shot prompting
- Автоматическое извлечение примеров из базы знаний
- Добавление 1-2 примеров вопрос-ответ в промпт
- Примеры берутся из той же предметной области

#### 3. Chain-of-Thought (CoT)
- System-промпт с инструкциями для пошагового рассуждения
- Модель объясняет свои шаги перед ответом
- Структурированный формат: анализ → поиск → вывод


### Примеры диалогов

#### Успешные

- What role did Xarn Velgor play in the fall of the Galactic Order, and how did his actions influence later conflicts?
![1](./images/ok1.png)

- What was the purpose of the Void Core, and why was it considered more dangerous than previous superweapons?
![2](./images/ok2.png)

- What is Gorrak?
![3](./images/ok3.png)


#### Без ответа

- How are Orle Navo created and what materials are needed?
![1](./images/unk1.png)

- What happens when an Orle Navo attacks multiple Axso Onel simultaneously?
![2](./images/unk2.png)