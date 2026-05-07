from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.endpoints.upload import router as upload_router

# Créer l'application FastAPI
app = FastAPI(
    title="Data Quality & Insight Agent API",
    description="API pour analyser et nettoyer des CSV métier",
    version="1.0.0"
)

# CORS pour permettre les requêtes depuis le frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclure le router upload
app.include_router(upload_router, prefix="/api", tags=["Upload"])

# Route de test
@app.get("/")
def root():
    return {
        "message": "Data Quality Agent API is running!",
        "status": "ok",
        "version": "1.0.0"
    }

# Health check
@app.get("/health")
def health_check():
    return {"status": "healthy"}