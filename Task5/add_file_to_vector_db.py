import os
import uuid
import argparse
from typing import List

from sentence_transformers import SentenceTransformer
import chromadb
from langchain_core.embeddings import Embeddings
from langchain_chroma import Chroma


# ---------------------------
# Config
# ---------------------------

CHROMA_DIR = "../Task3/chroma_db"
COLLECTION_NAME = "starwars_docs"
EMBED_MODEL_NAME = "sentence-transformers/multi-qa-mpnet-base-dot-v1"

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50


# ---------------------------
# Embeddings
# ---------------------------

class SentenceTransformerEmbeddings(Embeddings):
    def __init__(self, model_name: str):
        self.model = SentenceTransformer(model_name)

    def embed_query(self, text: str) -> List[float]:
        return self.model.encode(text).tolist()

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return self.model.encode(texts).tolist()


# ---------------------------
# Chunking
# ---------------------------

def chunk_text(text: str, chunk_size=500, overlap=50) -> List[str]:
    chunks = []
    start = 0
    text_len = len(text)

    while start < text_len:
        end = min(start + chunk_size, text_len)
        chunks.append(text[start:end])
        start += chunk_size - overlap

    return chunks


# ---------------------------
# Main logic
# ---------------------------
def add_file_to_db(file_path: str):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    filename = os.path.basename(file_path)

    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()

    chunks = chunk_text(text)

    embeddings_model = SentenceTransformer(EMBED_MODEL_NAME)

    vectorstore = Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=CHROMA_DIR,
        embedding_function=None,  # не используем авто-эмбеддер
    )

    for idx, chunk in enumerate(chunks):
        embedding = embeddings_model.encode(chunk).tolist()  # создаём эмбеддинг
        vectorstore._collection.add(
            documents=[chunk],
            metadatas=[{
                "source_file": filename,
                "chunk_index": idx,
                "chunk_id": str(uuid.uuid4()),
                "header": os.path.splitext(filename)[0],
            }],
            ids=[str(uuid.uuid4())],
            embeddings=[embedding],  # обязательно передаем embedding
        )

    print(f"✅ Added {len(chunks)} chunks from '{filename}' to collection '{COLLECTION_NAME}'")

# ---------------------------
# CLI
# ---------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Add a new text file to existing Chroma vector DB"
    )
    parser.add_argument(
        "--file",
        required=True,
        help="Path to .txt file to add"
    )

    args = parser.parse_args()
    add_file_to_db(args.file)
