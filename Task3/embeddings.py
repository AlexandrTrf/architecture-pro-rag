import os
import uuid
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.utils import embedding_functions

# --- Папка с текстами ---
TEXT_DIR = "../Task2/knowledge_base"

# --- Папка для хранения ChromaDB ---
PERSIST_DIR = "./chroma_db"

# --- Настройка модели эмбеддингов ---
model_name = "sentence-transformers/multi-qa-mpnet-base-dot-v1"
model = SentenceTransformer(model_name)

# --- Настройка Chroma с сохранением на диск ---
client = chromadb.PersistentClient(path=PERSIST_DIR)
collection_name = "starwars_docs"

# Проверяем, есть ли коллекция, если нет — создаём
try:
    collection = client.get_collection(name=collection_name)
except chromadb.errors.NotFoundError:
    collection = client.create_collection(name=collection_name)

# --- Параметры чанков ---
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

def chunk_text(text, chunk_size=500, overlap=50):
    """Разбивает текст на чанки с перекрытием"""
    chunks = []
    start = 0
    text_len = len(text)
    while start < text_len:
        end = min(start + chunk_size, text_len)
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks

# --- Обработка файлов ---
for filename in os.listdir(TEXT_DIR):
    if not filename.endswith(".txt"):
        continue
    path = os.path.join(TEXT_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    
    chunks = chunk_text(text, CHUNK_SIZE, CHUNK_OVERLAP)
    
    for idx, chunk in enumerate(chunks):
        # Генерация эмбеддинга
        embedding = model.encode(chunk)
        
        # Сохраняем в Chroma с метаданными
        collection.add(
            documents=[chunk],
            metadatas=[{
                "source_file": filename,
                "chunk_index": idx,
                "chunk_id": str(uuid.uuid4()),
                "header": os.path.splitext(filename)[0]
            }],
            ids=[str(uuid.uuid4())],
            embeddings=[embedding.tolist()]
        )

# --- Сохраняем всю базу на диск ---
print(f"Готово! Коллекция '{collection_name}' сохранена в {PERSIST_DIR}")
