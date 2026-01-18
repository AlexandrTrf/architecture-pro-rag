import os
import json
from datetime import datetime
from typing import List

from rag_pipeline_logging import SafeRAG 

# ---------------------------
# Конфигурация
# ---------------------------

GOLDEN_FILE = "golden_questions.json"
LOG_DIR = "./logs"
os.makedirs(LOG_DIR, exist_ok=True)

# ---------------------------
# Функции
# ---------------------------

def evaluate_answer(predicted: str, expected: str) -> dict:
    """
    Оцениваем ответ:
    - найден ли ответ (не пустой и не "I don't know")
    - полнота: доля совпадений ключевых слов
    """
    result = {
        "found_answer": False,
        "completeness": 0.0
    }

    predicted_lower = predicted.lower()
    expected_lower = expected.lower()

    if predicted_lower.strip() and predicted_lower != "i don’t know":
        result["found_answer"] = True

        expected_words = set(expected_lower.split())
        predicted_words = set(predicted_lower.split())
        common = expected_words.intersection(predicted_words)

        if expected_words:
            result["completeness"] = round(len(common) / len(expected_words), 2)
    
    return result


# ---------------------------
# Main
# ---------------------------

def main():
    # 1. Загружаем golden questions
    with open(GOLDEN_FILE, "r", encoding="utf-8") as f:
        golden_data = json.load(f)

    # 2. Инициализируем SafeRAG
    rag = SafeRAG(
        use_pre_prompt_filter=True,
        use_post_check=True
    )

    results = []

    for entry in golden_data:
        question = entry["question"]
        expected_answer = entry.get("expected_answer", "")

        # 3. Запрос к RAG
        response = rag.ask(question)
        answer = response.get("answer", "")
        context_docs = response.get("context", [])

        # 4. Оценка
        eval_result = evaluate_answer(answer, expected_answer)

        sources = [doc.metadata.get("source_file") for doc in context_docs]

        results.append({
            "question": question,
            "expected_answer": expected_answer,
            "predicted_answer": answer,
            "found_answer": eval_result["found_answer"],
            "completeness": eval_result["completeness"],
            "context_sources": sources
        })

    # 6. Сохраняем результаты в JSON
    out_file = os.path.join(LOG_DIR, f"golden_eval_results_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)


# ---------------------------
# Entry point
# ---------------------------

if __name__ == "__main__":
    main()
