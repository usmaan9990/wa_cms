# app.py

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from rag import (
    load_config,
    load_vectorstore,
    rag_answer,
)

# -----------------------------
# App init (RUNS ONCE)
# -----------------------------
app = FastAPI(
    title="SLMobility RAG API",
    version="1.0.0",
)

try:
    load_config()
    vectorstore = load_vectorstore() 
except Exception as e:
    raise RuntimeError(f"Startup failed: {e}")


# -----------------------------
# Request schema
# -----------------------------
class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str


# -----------------------------
# Health check
# -----------------------------
@app.get("/health")
def health():
    return {"status": "ok"}


# -----------------------------
# Chat endpoint
# -----------------------------
@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        answer = rag_answer(request.message, vectorstore)
        return {"response": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail="RAG processing failed")
