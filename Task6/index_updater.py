import os
import uuid
import json
import hashlib
import logging
from datetime import datetime

from sentence_transformers import SentenceTransformer
import chromadb


# ---------------------------
# Paths
# ---------------------------
TEXT_DIR = "../Task2/knowledge_base"
PERSIST_DIR = "./chroma_db"
STATE_FILE = "./index_state.json"
LOG_DIR = "./logs"

os.makedirs(LOG_DIR, exist_ok=True)

# ---------------------------
# Logging
# ---------------------------
log_file = os.path.join(
    LOG_DIR,
    f"indexer_{datetime.now().strftime('%Y-%m-%d')}.log"
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logging.info("=== Indexing started ===")


# ---------------------------
# Embeddings
# ---------------------------
MODEL_NAME = "sentence-transformers/multi-qa-mpnet-base-dot-v1"
model = SentenceTransformer(MODEL_NAME)

# ---------------------------
# Chroma
# ---------------------------
client = chromadb.PersistentClient(path=PERSIST_DIR)
COLLECTION_NAME = "starwars_docs"

try:
    collection = client.get_collection(COLLECTION_NAME)
except chromadb.errors.NotFoundError:
    collection = client.create_collection(COLLECTION_NAME)


# ---------------------------
# Chunking
# ---------------------------
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50


def chunk_text(text: str) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))
        chunks.append(text[start:end])
        start += CHUNK_SIZE - CHUNK_OVERLAP
    return chunks


# ---------------------------
# Utils
# ---------------------------
def file_hash(path: str) -> str:
    sha = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(8192):
            sha.update(chunk)
    return sha.hexdigest()


def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"files": {}}


def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)


# ---------------------------
# Main indexing
# ---------------------------
state = load_state()
new_chunks = 0
errors = 0

for filename in os.listdir(TEXT_DIR):
    if not filename.endswith(".txt"):
        continue

    path = os.path.join(TEXT_DIR, filename)
    current_hash = file_hash(path)
    created_at = datetime.fromtimestamp(
        os.path.getctime(path)
    ).isoformat()

    prev = state["files"].get(filename)

    if prev and prev["hash"] == current_hash:
        logging.info(f"SKIP unchanged: {filename}")
        continue

    if prev:
        logging.info(f"UPDATE changed file: {filename}")
        # Удаляем старые чанки
        collection.delete(where={"source_file": filename})
    else:
        logging.info(f"ADD new file: {filename}")

    try:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()

        chunks = chunk_text(text)
        embeddings = model.encode(chunks)

        ids = []
        metadatas = []

        for idx, chunk in enumerate(chunks):
            ids.append(str(uuid.uuid4()))
            metadatas.append({
                "source_file": filename,
                "chunk_index": idx,
                "chunk_id": str(uuid.uuid4()),
                "header": os.path.splitext(filename)[0]
            })

        collection.add(
            documents=chunks,
            embeddings=[e.tolist() for e in embeddings],
            metadatas=metadatas,
            ids=ids
        )

        state["files"][filename] = {
            "path": path,
            "created_at": created_at,
            "hash": current_hash,
            "chunks": len(chunks)
        }

        new_chunks += len(chunks)

    except Exception as e:
        logging.exception(f"ERROR processing {filename}: {e}")
        errors += 1


# ---------------------------
# Final stats
# ---------------------------
save_state(state)

total_chunks = collection.count()

logging.info("=== Indexing finished ===")
logging.info(f"New chunks added: {new_chunks}")
logging.info(f"Total chunks in index: {total_chunks}")
logging.info(f"Errors: {errors}")
