import pandas as pd
from typing import Dict, Any


class AnalyticsService:
    """
    Service pour calculer des statistiques métier sur les CSV.
    On s'adapte aux 3 jeux de données :
    - Burger King
    - Lidl
    - Auto-école
    """

    @staticmethod
    def get_basic_stats(df: pd.DataFrame) -> Dict[str, Any]:
        """Statistiques numériques globales (toutes colonnes numériques)"""
        numeric_df = df.select_dtypes(include=["number"])

        if numeric_df.empty:
            return {"global_numeric_stats": {}}

        desc = numeric_df.describe().to_dict()
        return {"global_numeric_stats": desc}

    @staticmethod
    def get_domain_stats(filename: str, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Statistiques spécifiques selon le type de fichier.
        On se base sur le nom du fichier pour choisir les règles.
        """
        filename_lower = filename.lower()
        result: Dict[str, Any] = {}

        # 0) Préparer des colonnes numériques propres pour les colonnes métier
        df = df.copy()

        for col in [
            "Prix_Euro",
            "Stock",
            "Heures_conduite",
            "Heures_restantes",
            "Montant_paye",
            "Montant_restant",
            "Calories",
        ]:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

        # 1) Stats pour Lidl
        if "lidl" in filename_lower:
            if {"Categorie", "Prix_Euro", "Stock"}.issubset(df.columns):
                # On filtre les lignes où Prix_Euro et Stock sont vraiment numériques
                df_lidl = df.copy()
                df_lidl["Prix_Euro"] = pd.to_numeric(df_lidl["Prix_Euro"], errors="coerce")
                df_lidl["Stock"] = pd.to_numeric(df_lidl["Stock"], errors="coerce")
                df_lidl = df_lidl.dropna(subset=["Prix_Euro", "Stock"], how="all")

                if not df_lidl.empty:
                    # Prix moyen par catégorie
                    prix_par_cat = (
                        df_lidl.groupby("Categorie")["Prix_Euro"]
                        .agg(["count", "mean", "min", "max"])
                        .dropna(how="all")
                        .round(2)
                        .reset_index()
                        .to_dict(orient="records")
                    )

                    # Stock total par catégorie
                    stock_par_cat = (
                        df_lidl.groupby("Categorie")["Stock"]
                        .sum(min_count=1)
                        .dropna()
                        .reset_index()
                        .to_dict(orient="records")
                    )

                    result["lidl_prix_par_categorie"] = prix_par_cat
                    result["lidl_stock_par_categorie"] = stock_par_cat

        # 2) Stats pour Burger King
        if "burger-king" in filename_lower or "burger" in filename_lower:
            if "Calories" in df.columns:
                # Calories moyennes par type de produit (si colonne Category / Type existe)
                for cat_col in ["Category", "Type", "Categorie"]:
                    if cat_col in df.columns:
                        cal_par_cat = (
                            df.groupby(cat_col)["Calories"]
                            .agg(["count", "mean", "min", "max"])
                            .dropna(how="all")
                            .round(2)
                            .reset_index()
                            .to_dict(orient="records")
                        )
                        result["bk_calories_par_categorie"] = {
                            "category_column": cat_col,
                            "values": cal_par_cat,
                        }
                        break

        # 3) Stats pour Auto-école
        if "auto-ecole" in filename_lower or "auto_ecole" in filename_lower:
            # Heures de conduite moyennes par moniteur
            if {"Moniteur", "Heures_conduite"}.issubset(df.columns):
                heures_par_moniteur = (
                    df.groupby("Moniteur")["Heures_conduite"]
                    .agg(["count", "mean", "min", "max"])
                    .dropna(how="all")
                    .round(2)
                    .reset_index()
                    .to_dict(orient="records")
                )
                result["autoecole_heures_par_moniteur"] = heures_par_moniteur

            # Montant payé moyen par formule
            if {"Formule", "Montant_paye"}.issubset(df.columns):
                montant_par_formule = (
                    df.groupby("Formule")["Montant_paye"]
                    .agg(["count", "mean", "min", "max"])
                    .dropna(how="all")
                    .round(2)
                    .reset_index()
                    .to_dict(orient="records")
                )
                result["autoecole_montant_par_formule"] = montant_par_formule

        return result

    @staticmethod
    def compute_analytics(filename: str, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Point d'entrée pour calculer des stats :
        - stats numériques globales
        - stats métier selon le type de fichier
        """
        result: Dict[str, Any] = {}

        # Stats globales
        result.update(AnalyticsService.get_basic_stats(df))

        # Stats spécifiques au fichier
        domain_stats = AnalyticsService.get_domain_stats(filename, df)
        result.update(domain_stats)

        return result