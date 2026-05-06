from fastapi import FastAPI

# Créer l'application FastAPI
app = FastAPI(
    title="Data Quality & Insight Agent API",
    description="API pour analyser et nettoyer des CSV métier",
    version="1.0.0"
)

# Route de test
@app.get("/")
def root():
    return {
        "message": "Data Quality Agent API is running!",
        "status": "ok"
    }

# Health check
@app.get("/health")
def health_check():
    return {"status": "healthy"}