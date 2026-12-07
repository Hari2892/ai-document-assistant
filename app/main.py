
from fastapi import FastAPI

app = FastAPI(
    title="AI Document Assistant",
    description="AI-powered PDF document question-answering system using RAG.",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to AI Document Assistant",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
