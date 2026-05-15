import os
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.services.visualizations import VisualizationService

router = APIRouter(prefix="/api/plots", tags=["Visualizations"])

# Chemin vers les CSV, vu depuis backend/
UPLOAD_DIR = "../data/uploads"


@router.get("/lidl/{filename}")
def get_lidl_prix_par_categorie_plot(filename: str):
    """
    Génère et renvoie un graphique PNG pour les prix moyens par catégorie (Lidl).
    """
    csv_path = os.path.join(UPLOAD_DIR, filename)
    print("=== CSV PATH UTILISÉ POUR LE PLOT (LIDL) ===", os.getcwd(), "->", csv_path)

    if not os.path.exists(csv_path):
        raise HTTPException(status_code=404, detail="Fichier CSV introuvable")

    plot_path = VisualizationService.plot_lidl_prix_par_categorie(csv_path)

    if plot_path is None or not os.path.exists(plot_path):
        raise HTTPException(status_code=500, detail="Impossible de générer le graphique")

    return FileResponse(plot_path, media_type="image/png")


@router.get("/burger-king/{filename}")
def get_bk_calories_par_categorie_plot(filename: str):
    """
    Génère et renvoie un graphique PNG pour les calories moyennes par catégorie (Burger King).
    """
    csv_path = os.path.join(UPLOAD_DIR, filename)
    print("=== CSV PATH UTILISÉ POUR LE PLOT (BK) ===", os.getcwd(), "->", csv_path)

    if not os.path.exists(csv_path):
        raise HTTPException(status_code=404, detail="Fichier CSV introuvable")

    plot_path = VisualizationService.plot_bk_calories_par_categorie(csv_path)

    if plot_path is None or not os.path.exists(plot_path):
        raise HTTPException(status_code=500, detail="Impossible de générer le graphique")

    return FileResponse(plot_path, media_type="image/png")


@router.get("/auto-ecole/{filename}")
def get_autoecole_heures_par_moniteur_plot(filename: str):
    """
    Génère et renvoie un graphique PNG pour les heures moyennes par moniteur (Auto-école).
    """
    csv_path = os.path.join(UPLOAD_DIR, filename)
    print("=== CSV PATH UTILISÉ POUR LE PLOT (AUTO-ECOLE) ===", os.getcwd(), "->", csv_path)

    if not os.path.exists(csv_path):
        raise HTTPException(status_code=404, detail="Fichier CSV introuvable")

    plot_path = VisualizationService.plot_autoecole_heures_par_moniteur(csv_path)

    if plot_path is None or not os.path.exists(plot_path):
        raise HTTPException(status_code=500, detail="Impossible de générer le graphique")

    return FileResponse(plot_path, media_type="image/png")