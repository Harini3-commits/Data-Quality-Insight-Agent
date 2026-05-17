import os
from datetime import datetime

import pandas as pd
from fastapi import APIRouter, HTTPException

from app.services.llm_service import LLMService

router = APIRouter(prefix="/api/insights", tags=["Insights"])

# Même dossier que pour analytics/plots
UPLOAD_DIR = "../data/uploads"


def _build_basic_summary_for_file(filename: str, csv_path: str) -> str:
    """
    Construit un petit résumé textuel des stats de base du CSV
    pour l'envoyer au LLM.
    """
    try:
        df = pd.read_csv(csv_path, sep=",", engine="python", on_bad_lines="skip")
    except Exception as e:
        return f"Impossible de lire le fichier CSV ({e})."

    rows, cols = df.shape
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    sample_cols = ", ".join(df.columns[:10])  # premières colonnes

    summary_lines = [
        f"Nom du fichier : {filename}",
        f"Dimensions : {rows} lignes x {cols} colonnes.",
        f"Colonnes numériques : {', '.join(numeric_cols) if numeric_cols else 'aucune'}",
        f"Exemple de colonnes : {sample_cols}",
    ]

    return "\n".join(summary_lines)


@router.get("/{filename}")
def get_insights_for_file(filename: str):
    """
    Génère des insights texte pour un fichier CSV métier en utilisant Ollama.
    """
    csv_path = os.path.join(UPLOAD_DIR, filename)

    if not os.path.exists(csv_path):
        raise HTTPException(status_code=404, detail="Fichier CSV introuvable")

    # Construire un résumé simple des données
    basic_summary = _build_basic_summary_for_file(filename, csv_path)

    # Construire le prompt pour le LLM
    prompt = f"""
Tu es un expert en data analytics.
On te donne des informations sur un fichier CSV métier.

{basic_summary}

À partir de ces infos, génère 3 à 5 insights clairs et concrets en français :
- remarques sur la structure des données,
- anomalies potentielles,
- pistes d'analyses intéressantes pour un data analyst.

Sois concis, fais des phrases courtes, et utilise des puces.
"""

    llm_response = LLMService.generate_insights(prompt)

    return {
        "filename": filename,
        "generated_at": datetime.utcnow().isoformat(),
        "prompt_used": prompt,
        "insights": llm_response,
    }