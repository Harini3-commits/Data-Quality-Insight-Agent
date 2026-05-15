import os
from datetime import datetime
from typing import Optional

import matplotlib.pyplot as plt
import pandas as pd

# Dossier où on stockera les images générées (dans backend/plots)
PLOTS_DIR = "plots"
os.makedirs(PLOTS_DIR, exist_ok=True)


class VisualizationService:
    """
    Service pour générer des graphiques à partir des CSV métiers.
    Les fonctions retournent le chemin du fichier PNG généré.
    """

    @staticmethod
    def _get_plots_path(filename: str) -> str:
        """
        Construit un chemin de fichier unique pour le PNG.
        Exemple : plots/lidl-produits_plot_20260515-211500.png
        """
        base, _ = os.path.splitext(filename)
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        return os.path.join(PLOTS_DIR, f"{base}_plot_{timestamp}.png")

    @staticmethod
    def plot_lidl_prix_par_categorie(csv_path: str) -> Optional[str]:
        """
        Lit le CSV Lidl et génère un bar plot:
        - X: Categorie
        - Y: Prix_Euro moyen
        Retourne le chemin du PNG généré.
        """
        try:
            df = pd.read_csv(csv_path, sep=",", engine="python", on_bad_lines="skip")

            # Vérifier les colonnes nécessaires
            if not {"Categorie", "Prix_Euro"}.issubset(df.columns):
                return None

            # Conversion numérique
            df["Prix_Euro"] = pd.to_numeric(df["Prix_Euro"], errors="coerce")
            df = df.dropna(subset=["Prix_Euro"])

            if df.empty:
                return None

            # Agrégation par catégorie
            prix_par_cat = (
                df.groupby("Categorie")["Prix_Euro"]
                .mean()
                .sort_values(ascending=False)
            )

            # Création du graphique
            plt.figure(figsize=(10, 6))
            prix_par_cat.plot(kind="bar")
            plt.title("Prix moyen par catégorie - Lidl")
            plt.ylabel("Prix moyen (€)")
            plt.xticks(rotation=45, ha="right")
            plt.tight_layout()

            # Sauvegarde
            plot_path = VisualizationService._get_plots_path(os.path.basename(csv_path))
            plt.savefig(plot_path)
            plt.close()

            return plot_path

        except Exception:
            # En prod, on loggerait l'erreur
            return None

    @staticmethod
    def plot_bk_calories_par_categorie(csv_path: str) -> Optional[str]:
        """
        Lit le CSV Burger King et génère un bar plot:
        - X: Category (ou Categorie / Type)
        - Y: Calories moyennes
        """
        try:
            df = pd.read_csv(csv_path, sep=",", engine="python", on_bad_lines="skip")

            if "Calories" not in df.columns:
                return None

            # Choisir la colonne de catégorie
            cat_col = None
            for c in ["Category", "Categorie", "Type"]:
                if c in df.columns:
                    cat_col = c
                    break

            if cat_col is None:
                return None

            df["Calories"] = pd.to_numeric(df["Calories"], errors="coerce")
            df = df.dropna(subset=["Calories"])

            if df.empty:
                return None

            cal_par_cat = (
                df.groupby(cat_col)["Calories"]
                .mean()
                .sort_values(ascending=False)
            )

            plt.figure(figsize=(10, 6))
            cal_par_cat.plot(kind="bar", color="orange")
            plt.title("Calories moyennes par catégorie - Burger King")
            plt.ylabel("Calories moyennes")
            plt.xticks(rotation=45, ha="right")
            plt.tight_layout()

            plot_path = VisualizationService._get_plots_path(os.path.basename(csv_path))
            plt.savefig(plot_path)
            plt.close()

            return plot_path

        except Exception:
            return None

    @staticmethod
    def plot_autoecole_heures_par_moniteur(csv_path: str) -> Optional[str]:
        """
        Lit le CSV auto-école et génère un bar plot:
        - X: Moniteur
        - Y: Heures_conduite moyennes
        """
        try:
            df = pd.read_csv(csv_path, sep=",", engine="python", on_bad_lines="skip")

            if not {"Moniteur", "Heures_conduite"}.issubset(df.columns):
                return None

            df["Heures_conduite"] = pd.to_numeric(df["Heures_conduite"], errors="coerce")
            df = df.dropna(subset=["Heures_conduite"])

            if df.empty:
                return None

            heures_par_moniteur = (
                df.groupby("Moniteur")["Heures_conduite"]
                .mean()
                .sort_values(ascending=False)
            )

            plt.figure(figsize=(8, 5))
            heures_par_moniteur.plot(kind="bar", color="green")
            plt.title("Heures de conduite moyennes par moniteur - Auto-école")
            plt.ylabel("Heures moyennes")
            plt.xticks(rotation=0)
            plt.tight_layout()

            plot_path = VisualizationService._get_plots_path(os.path.basename(csv_path))
            plt.savefig(plot_path)
            plt.close()

            return plot_path

        except Exception:
            return None