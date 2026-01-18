from fastapi import FastAPI
from pydantic import BaseModel

from rag_pipeline import build_rag_chain

# ---------------------------
# FastAPI
# ---------------------------

app = FastAPI(title="RAG API")

rag_chain = build_rag_chain()


class QueryRequest(BaseModel):
    query: str


@app.post("/ask")
def ask_rag(request: QueryRequest):
    result = rag_chain.invoke({"input": request.query})

    return {
        "answer": result["answer"],
        "sources": [
            {
                "source_file": doc.metadata.get("source_file"),
                "chunk_index": doc.metadata.get("chunk_index"),
            }
            for doc in result["context"]
        ]
    }
