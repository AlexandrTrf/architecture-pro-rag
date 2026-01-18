from fastapi import FastAPI
from pydantic import BaseModel

from rag_pipeline_secure import SafeRAG

# ---------------------------
# FastAPI
# ---------------------------

app = FastAPI(title="RAG API")

rag_chain = SafeRAG(use_pre_prompt_filter=False, use_post_check=False, use_prompt_injection_filter=False)


class QueryRequest(BaseModel):
    query: str


@app.post("/ask")
def ask_rag(request: QueryRequest):
    result = rag_chain.ask(request.query)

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
