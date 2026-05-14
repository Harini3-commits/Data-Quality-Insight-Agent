from fastapi import APIRouter, HTTPException
from pathlib import Path
from datetime import datetime
import pandas as pd

from app.services.analytics import AnalyticsService

router = APIRouter(prefix="/api", tags=["Analytics"])

UPLOAD_DIR = Path("../data/uploads")


@router.get("/analytics/{filename}")
async def get_analytics(filename: str):
    """
    Calcule des statistiques avancées sur un fichier CSV :
    - stats numériques globales
    - stats métier selon le type de fichier (Lidl, Burger King, Auto-école)
    """
    file_path = UPLOAD_DIR / filename

    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"Fichier '{filename}' introuvable")

    try:
        # Lire le CSV de manière tolérante (comme pour analyze / checks)
        df = pd.read_csv(
            file_path,
            on_bad_lines="skip",
            engine="python",
        )

        analytics = AnalyticsService.compute_analytics(filename, df)

        return {
            "filename": filename,
            "analyzed_at": datetime.now().isoformat(),
            "rows": int(len(df)),
            "columns": int(len(df.columns)),
            "analytics": analytics,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors du calcul des analytics: {str(e)}")