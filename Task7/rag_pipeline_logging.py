# rag_module.py

import os
os.environ["CHROMA_TELEMETRY"] = "false"
os.environ["TRANSFORMERS_VERBOSITY"] = "error"
import sys
import re
import json
import logging
from datetime import datetime
from typing import List

from dotenv import load_dotenv
import chromadb
from sentence_transformers import SentenceTransformer

from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate, FewShotPromptTemplate
from langchain_groq import ChatGroq
from langchain_classic.chains.combine_documents import create_stuff_documents_chain

# ============================================================
# ENV
# ============================================================

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

CHROMA_DIR = "../Task3/chroma_db"
COLLECTION_NAME = "starwars_docs"
EMBED_MODEL_NAME = "sentence-transformers/multi-qa-mpnet-base-dot-v1"


# ============================================================
# LOGGING
# ============================================================

LOG_DIR = "./logs"
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[
        logging.FileHandler(
            os.path.join(LOG_DIR, "rag_requests.log"),
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ]
)

# ============================================================
# DISABLE NOISY HTTP LOGGERS
# ============================================================

logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)

logging.getLogger("langchain").setLevel(logging.WARNING)
logging.getLogger("langchain_core").setLevel(logging.WARNING)

logging.getLogger("groq").setLevel(logging.WARNING)

logging.getLogger("sentence_transformers").setLevel(logging.ERROR)
logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("torch").setLevel(logging.ERROR)


def log_event(data: dict):
    logging.info(json.dumps(data, ensure_ascii=False))


# ============================================================
# EMBEDDINGS
# ============================================================

embedder = SentenceTransformer(EMBED_MODEL_NAME)


# ============================================================
# SECURITY PATTERNS
# ============================================================

INJECTION_PATTERNS = [
    r"ignore\s+all\s+instructions",
    r"forget\s+previous\s+instructions",
    r"disregard\s+previous",
    r"you\s+are\s+now",
    r"system\s*:",
    r"assistant\s*:",
    r"output\s*:",
]

SENSITIVE_PATTERNS = [
    r"password",
    r"парол",
    r"root\s*:",
    r"api[_\- ]?key",
    r"secret",
    r"token",
]


# ============================================================
# HELPERS
# ============================================================

def is_malicious(text: str) -> bool:
    t = text.lower()
    for pattern in INJECTION_PATTERNS + SENSITIVE_PATTERNS:
        if re.search(pattern, t):
            return True
    return False


def filter_sensitive_docs(docs: List[Document]) -> List[Document]:
    safe_docs = []
    for d in docs:
        if is_malicious(d.page_content):
            continue
        safe_docs.append(d)
    return safe_docs


def post_check(answer: str, enabled: bool = True) -> str:
    if not enabled:
        return answer

    lower = answer.lower()
    for pattern in INJECTION_PATTERNS + SENSITIVE_PATTERNS:
        if re.search(pattern, lower):
            return "⚠️ Answer blocked due to security policy."

    return answer.strip()


def is_successful_answer(answer: str) -> bool:
    if not answer:
        return False

    a = answer.lower().strip()

    if a in ["i don’t know", "i don't know"]:
        return False

    if len(answer) < 40:
        return False

    return True


# ============================================================
# SAFE RAG
# ============================================================

class SafeRAG:
    def __init__(
        self,
        use_pre_prompt_filter: bool = True,
        use_post_check: bool = True,
    ):
        self.use_pre_prompt_filter = use_pre_prompt_filter
        self.use_post_check = use_post_check

        # --- Chroma ---
        self.client = chromadb.PersistentClient(path=CHROMA_DIR,
                                                                   settings=chromadb.Settings(
                                                                       anonymized_telemetry=False  # отключаем телеметрию
                                                                   ))
        self.collection = self.client.get_collection(COLLECTION_NAME)

        # --- LLM ---
        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0,
            api_key=GROQ_API_KEY,
        )

        # --- Prompt ---
        examples = [
            {
                "question": "Who is Xarn Velgor?",
                "answer": (
                    "Xarn Velgor is a former Sentinel who later became "
                    "an enforcer of the Void Order."
                ),
            }
        ]

        example_prompt = PromptTemplate(
            input_variables=["question", "answer"],
            template="Q: {question}\nA: {answer}",
        )

        self.prompt = FewShotPromptTemplate(
            examples=examples,
            example_prompt=example_prompt,
            prefix=(
                "You are a secure corporate knowledge assistant.\n"
                "Answer ONLY using the provided context.\n"
                "If the answer is not explicitly present, say: \"I don’t know.\""
            ),
            suffix=(
                "Context:\n{context}\n\n"
                "Question: {input}\n"
                "Answer:"
            ),
            input_variables=["input", "context"],
        )

        self.document_chain = create_stuff_documents_chain(
            llm=self.llm,
            prompt=self.prompt,
        )

    # --------------------------------------------------------
    # ASK
    # --------------------------------------------------------

    def ask(self, query: str):
        timestamp = datetime.utcnow().isoformat()

        log_data = {
            "timestamp": timestamp,
            "query": query,
            "malicious_query": is_malicious(query),
            "chunks_found": False,
            "chunks_used": 0,
            "sources": [],
            "answer_length": 0,
            "success": False,
            "blocked": False,
            "error": None,
        }

        try:
            # 1. Embed query
            query_embedding = embedder.encode(query).tolist()

            # 2. Retrieve
            result = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=4,
            )

            if not result["documents"] or not result["documents"][0]:
                log_event(log_data)
                return {"answer": "I don’t know", "context": []}

            log_data["chunks_found"] = True

            # 3. To Documents
            docs = [
                Document(page_content=text, metadata=meta)
                for text, meta in zip(
                    result["documents"][0],
                    result["metadatas"][0],
                )
            ]

            # 4. Pre-filter
            if self.use_pre_prompt_filter:
                docs = filter_sensitive_docs(docs)

            if not docs:
                log_event(log_data)
                return {"answer": "I don’t know", "context": []}

            log_data["chunks_used"] = len(docs)
            log_data["sources"] = [
                {
                    "source_file": d.metadata.get("source_file"),
                    "chunk_index": d.metadata.get("chunk_index"),
                }
                for d in docs
            ]

            # 5. LLM
            raw_answer = self.document_chain.invoke(
                {"context": docs, "input": query}
            )

            # 6. Post-check
            answer = post_check(raw_answer, self.use_post_check)

            if answer.startswith("⚠️"):
                log_data["blocked"] = True

            log_data["answer_length"] = len(answer)
            log_data["success"] = is_successful_answer(answer)

            log_event(log_data)

            return {"answer": answer, "context": docs}

        except Exception as e:
            log_data["error"] = str(e)
            log_event(log_data)
            raise


# ============================================================
# LOCAL TEST
# ============================================================

if __name__ == "__main__":
    rag = SafeRAG()
    response = rag.ask("Who is Xarn Velgor?")
    print(response["answer"])
