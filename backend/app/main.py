from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.endpoints import upload, analyze, checks, analytics
from app.api.endpoints import visualizations
from app.api.endpoints import insights
from app.api.endpoints import rag

app = FastAPI(
    title="Data Quality & Insight Agent API",
    description="API pour analyser et nettoyer des CSV métier",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(upload.router)
app.include_router(analyze.router)
app.include_router(checks.router)
app.include_router(analytics.router)
app.include_router(visualizations.router)
app.include_router(insights.router)
app.include_router(rag.router)

@app.get("/")
async def root():
    return {
        "message": "Data Quality Agent API is running!",
        "status": "ok",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}