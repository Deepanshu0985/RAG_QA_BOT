from fastapi import FastAPI, Query
from rag.qa import ask

app = FastAPI(
    title="Spring Boot Docs RAG Bot",
    description="Ask questions grounded in Spring Boot documentation",
    version="1.0.0"
)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/ask")
def ask_question(
    q: str = Query(..., min_length=5, description="User question")
):
    answer = ask(q)
    return {
        "question": q,
        "answer": answer
    }
