import os
from typing import List
from dotenv import load_dotenv

from sentence_transformers import SentenceTransformer

from langchain_core.prompts import PromptTemplate, FewShotPromptTemplate
from langchain_core.embeddings import Embeddings
from langchain_chroma import Chroma
from langchain_groq import ChatGroq

from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.chains.retrieval import create_retrieval_chain


# ---------------------------
# Load env
# ---------------------------

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

CHROMA_DIR = "../Task3/chroma_db"
COLLECTION_NAME = "starwars_docs"
EMBED_MODEL_NAME = "sentence-transformers/multi-qa-mpnet-base-dot-v1"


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
# RAG Factory
# ---------------------------

def build_rag_chain():
    # Embeddings
    embeddings = SentenceTransformerEmbeddings(EMBED_MODEL_NAME)

    # Vector store
    vectorstore = Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=CHROMA_DIR,
        embedding_function=embeddings,
    )

    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 4},
    )

    # LLM (Groq)
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0,
        api_key=GROQ_API_KEY,
    )

    # Few-shot examples
    examples = [
        {
            "question": "Who is Xarn Velgor?",
            "answer": "Xarn Velgor is a former Sentinel who later became an enforcer of the Void Order."
        },
        {
            "question": "What is the Void Core?",
            "answer": "The Void Core is a massive orbital weapon capable of destroying entire planets."
        }
    ]

    example_prompt = PromptTemplate(
        input_variables=["question", "answer"],
        template="Q: {question}\nA: {answer}"
    )

    prompt = FewShotPromptTemplate(
        examples=examples,
        example_prompt=example_prompt,
        prefix=(
            "You are a corporate knowledge assistant.\n"
            "Answer ONLY using the provided context.\n"
            "If the answer is unknown, say so explicitly.\n\n"
            "Examples:"
        ),
        suffix=(
            "Context:\n{context}\n\n"
            "Question: {input}\n\n"
            "Think step by step, then give a concise final answer."
        ),
        input_variables=["input", "context"],
    )

    document_chain = create_stuff_documents_chain(
        llm=llm,
        prompt=prompt,
    )

    rag_chain = create_retrieval_chain(
        retriever=retriever,
        combine_docs_chain=document_chain,
    )

    return rag_chain
