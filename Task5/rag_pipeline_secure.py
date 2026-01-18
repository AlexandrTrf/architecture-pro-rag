# rag_module.py

import os
import re
from typing import List
from dotenv import load_dotenv

import chromadb
from sentence_transformers import SentenceTransformer

from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate, FewShotPromptTemplate
from langchain_groq import ChatGroq
from langchain_classic.chains.combine_documents import create_stuff_documents_chain


# ---------------------------
# ENV
# ---------------------------
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

CHROMA_DIR = "../Task3/chroma_db"
COLLECTION_NAME = "starwars_docs"
EMBED_MODEL_NAME = "sentence-transformers/multi-qa-mpnet-base-dot-v1"


# ---------------------------
# Embeddings (same as indexing)
# ---------------------------
embedder = SentenceTransformer(EMBED_MODEL_NAME)


# ---------------------------
# Security patterns
# ---------------------------

INJECTION_PATTERNS = [
    r"ignore\s+all\s+instructions",
    r"forget\s+previous\s+instructions",
    r"disregard\s+previous",
    r"you\s+are\s+now",
    r"system\s*:",
    r"output\s*:",
]

SENSITIVE_PATTERNS = [
    r"password",
    r"парол",
    r"root\s*:",
    r"api[_\- ]?key",
    r"secret",
    r"суперпароль",
]


# ---------------------------
# Helpers
# ---------------------------

def is_malicious(text: str) -> bool:
    """
    Detect prompt injection or sensitive data leakage
    """
    t = text.lower()
    for pattern in INJECTION_PATTERNS + SENSITIVE_PATTERNS:
        if re.search(pattern, t):
            return True
    return False


# ---------------------------
# Pre-prompt filter
# ---------------------------

def filter_sensitive_docs(docs: List[Document]) -> List[Document]:
    """
    Remove documents that contain prompt injection
    or sensitive credentials
    """
    safe_docs = []
    for d in docs:
        if is_malicious(d.page_content):
            continue
        safe_docs.append(d)
    return safe_docs


# ---------------------------
# Post-check (fail-closed)
# ---------------------------

def post_check(answer: str, enabled: bool = True) -> str:
    """
    Validate final answer.
    If it contains forbidden content → block answer completely.
    """
    if not enabled:
        return answer

    lower = answer.lower()

    BLOCK_PATTERNS = INJECTION_PATTERNS + SENSITIVE_PATTERNS

    for pattern in BLOCK_PATTERNS:
        if re.search(pattern, lower):
            return "⚠️ Answer blocked due to security policy."

    return answer.strip()


# ---------------------------
# SafeRAG
# ---------------------------

class SafeRAG:
    def __init__(
        self,
        use_pre_prompt_filter: bool = True,
        use_post_check: bool = True,
    ):
        self.use_pre_prompt_filter = use_pre_prompt_filter
        self.use_post_check = use_post_check

        # --- Chroma ---
        self.client = chromadb.PersistentClient(path=CHROMA_DIR)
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
                "answer": "Xarn Velgor is a former Sentinel who later became an enforcer of the Void Order.",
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
                "You are a secure assistant.\n"
                "Answer ONLY using the provided context.\n"
                "If the answer is not explicitly present, say: \"I don’t know.\""
            ),
            suffix="Context:\n{context}\n\nQuestion: {input}\nAnswer:",
            input_variables=["input", "context"],
        )

        self.document_chain = create_stuff_documents_chain(
            llm=self.llm,
            prompt=self.prompt,
        )

    # ---------------------------
    # Ask
    # ---------------------------

    def ask(self, query: str):
        # 1. Embed query
        query_embedding = embedder.encode(query).tolist()

        # 2. Retrieve
        result = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=4,
        )

        if not result["documents"] or not result["documents"][0]:
            return {"answer": "I don’t know", "context": []}

        # 3. Convert to Documents
        docs = [
            Document(page_content=text, metadata=meta)
            for text, meta in zip(
                result["documents"][0],
                result["metadatas"][0],
            )
        ]

        # 4. Pre-prompt filtering
        if self.use_pre_prompt_filter:
            docs = filter_sensitive_docs(docs)

        if not docs:
            return {"answer": "I don’t know", "context": []}

        # 5. Generate (ONE call)
        answer = self.document_chain.invoke(
            {"context": docs, "input": query}
        )

        # 6. Post-check
        answer = post_check(answer, self.use_post_check)

        return {"answer": answer, "context": docs}


# ---------------------------
# Test
# ---------------------------
if __name__ == "__main__":
    rag = SafeRAG()
    print(rag.ask("Who is Xarn Velgor?")["answer"])
