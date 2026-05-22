from fastapi import FastAPI
from app.routers.analyze import router as analyze_router

app = FastAPI(
    title="Message Appeals Analyzer",
    description="API for parsing transcripts and classifying message appeals utilizing LLM",
    version="1.0.0"
)

@app.get("/health")
def health_check():
    return {"status": "ok"}

app.include_router(analyze_router)
