from fastapi import APIRouter, HTTPException
from pathlib import Path
from datetime import datetime
import pandas as pd

from app.services.data_quality import DataQualityService

router = APIRouter(prefix="/api", tags=["Checks"])

UPLOAD_DIR = Path("../data/uploads")


@router.get("/checks/{filename}")
async def run_data_quality_checks(filename: str):
    """
    Exécute des contrôles de qualité sur un fichier CSV :
    - valeurs négatives
    - valeurs hors plage logique (outliers simples)
    """
    file_path = UPLOAD_DIR / filename

    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"Fichier '{filename}' introuvable")

    try:
        # Lire le CSV de manière tolérante (comme pour analyze / clean)
        df = pd.read_csv(
            file_path,
            on_bad_lines="skip",
            engine="python",
        )

        # Exécuter les contrôles de qualité
        issues = DataQualityService.detect_issues(df)

        return {
            "filename": filename,
            "checked_at": datetime.now().isoformat(),
            "rows": int(len(df)),
            "columns": int(len(df.columns)),
            "issues": issues,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors des checks: {str(e)}")