import os
from sentence_transformers import SentenceTransformer
import chromadb

# --- Папка, где хранится ChromaDB ---
PERSIST_DIR = "./chroma_db"
COLLECTION_NAME = "starwars_docs"

# --- Загружаем клиент и коллекцию ---
client = chromadb.PersistentClient(path=PERSIST_DIR)
collection = client.get_collection(name=COLLECTION_NAME)

# --- Загружаем модель эмбеддингов ---
model_name = "sentence-transformers/multi-qa-mpnet-base-dot-v1"
model = SentenceTransformer(model_name)

# --- Функция запроса ---
def query_chroma(query_text, top_k=5):
    # Генерируем эмбеддинг запроса
    query_embedding = model.encode(query_text)

    # Выполняем поиск в Chroma
    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=top_k
    )

    # Возвращаем документы и метаданные
    docs = results['documents'][0]
    metas = results['metadatas'][0]

    for i, (doc, meta) in enumerate(zip(docs, metas), start=1):
        print(f"--- Результат {i} ---")
        print(f"Файл: {meta['source_file']}")
        print(f"Заголовок: {meta['header']}")
        print(f"Чанк ID: {meta['chunk_id']}")
        print(f"Текст (первые 300 символов): {doc[:300]}...\n")

# --- Примеры запросов ---
print("=== Пример 1 ===")
query_chroma("Who trained Zyro Lankar?", top_k=3)

print("=== Пример 2 ===")
query_chroma("Describe the Void Core", top_k=3)

print("=== Пример 3 ===")
query_chroma("What is Synth Flux?", top_k=3)
