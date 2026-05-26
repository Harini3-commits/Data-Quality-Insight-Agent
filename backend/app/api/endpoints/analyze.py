from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
import pandas as pd
from datetime import datetime

from app.services.data_quality import DataQualityService


router = APIRouter(prefix="/api", tags=["Analysis"])

UPLOAD_DIR = Path("../data/uploads")  # chemin vers les fichiers uploadés
CLEANED_DIR = Path("../data/cleaned")  # chemin vers les fichiers nettoyés
CLEANED_DIR.mkdir(parents=True, exist_ok=True)


@router.get("/analyze/{filename}")
async def analyze_csv(filename: str):
    """
    Analyse la qualité d'un fichier CSV uploadé

    Args:
        filename: Nom du fichier CSV à analyser

    Returns:
        Rapport de qualité des données
    """
    file_path = UPLOAD_DIR / filename

    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"Fichier '{filename}' introuvable")

    try:
        # Lire le CSV de manière tolérante (ignore les lignes mal formées)
        df = pd.read_csv(
            file_path,
            on_bad_lines="skip",   # ignore les lignes avec trop/pas assez de colonnes
            engine="python"        # parseur plus flexible
        )

        # Analyser la qualité
        quality_report = DataQualityService.analyze_quality(df)

        return {
            "filename": filename,
            "analyzed_at": datetime.now().isoformat(),
            "quality_report": quality_report,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de l'analyse: {str(e)}")


@router.post("/clean/{filename}")
async def clean_csv(filename: str, remove_duplicates: bool = True):
    """
    Nettoie un fichier CSV et sauvegarde la version nettoyée

    Args:
        filename: Nom du fichier CSV à nettoyer
        remove_duplicates: Supprimer les doublons (défaut: True)

    Returns:
        Rapport de nettoyage + nom du fichier nettoyé
    """
    file_path = UPLOAD_DIR / filename

    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"Fichier '{filename}' introuvable")

    try:
        # Lire le CSV de manière tolérante
        df = pd.read_csv(
            file_path,
            on_bad_lines="skip",
            engine="python"
        )

        # Nettoyer les données
        df_cleaned, cleaning_report = DataQualityService.clean_data(df, remove_duplicates)

        # Générer le nom du fichier nettoyé
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        cleaned_filename = f"{timestamp}_cleaned_{filename}"
        cleaned_path = CLEANED_DIR / cleaned_filename

        # Sauvegarder le fichier nettoyé
        df_cleaned.to_csv(cleaned_path, index=False)

        return {
            "original_file": filename,
            "cleaned_file": cleaned_filename,
            "cleaned_path": str(cleaned_path),
            "cleaned_at": datetime.now().isoformat(),
            "cleaning_report": cleaning_report,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors du nettoyage: {str(e)}")


@router.get("/clean/{cleaned_filename}/download")
async def download_cleaned_csv(cleaned_filename: str):
    """
    Permet de télécharger un fichier CSV nettoyé.

    Args:
        cleaned_filename: Nom du fichier nettoyé (par ex. '20260522_102000_cleaned_auto-ecole-eleves.csv')

    Returns:
        Le fichier CSV en téléchargement
    """
    cleaned_path = CLEANED_DIR / cleaned_filename

    if not cleaned_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Fichier nettoyé '{cleaned_filename}' introuvable"
        )

    return FileResponse(
        path=cleaned_path,
        media_type="text/csv",
        filename=cleaned_filename,
    )