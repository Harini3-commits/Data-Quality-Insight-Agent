import pandas as pd
from typing import Dict, Any, List
from pathlib import Path

class DataQualityService:
    """Service pour analyser et nettoyer la qualité des données CSV"""
    
    @staticmethod
    def analyze_quality(df: pd.DataFrame) -> Dict[str, Any]:
        """Analyse la qualité d'un DataFrame"""
        
        # Informations de base
        total_rows, total_cols = df.shape
        
        # Valeurs manquantes
        missing_values = df.isnull().sum().to_dict()
        missing_percentage = (df.isnull().sum() / len(df) * 100).round(2).to_dict()
        
        # Doublons
        duplicates_count = df.duplicated().sum()
        
        # Types de données
        column_types = df.dtypes.astype(str).to_dict()
        
        # Statistiques numériques
        numeric_stats = {}
        numeric_cols = df.select_dtypes(include=['number']).columns
        for col in numeric_cols:
            numeric_stats[col] = {
                'min': float(df[col].min()),
                'max': float(df[col].max()),
                'mean': round(float(df[col].mean()), 2),
                'median': float(df[col].median())
            }
        
        return {
            'rows': int(total_rows),
            'columns': int(total_cols),
            'column_names': df.columns.tolist(),
            'column_types': column_types,
            'missing_values': {
                'count': {k: int(v) for k, v in missing_values.items()},
                'percentage': missing_percentage
            },
            'duplicates': int(duplicates_count),
            'numeric_statistics': numeric_stats
        }
    
    @staticmethod
    def clean_data(df: pd.DataFrame, remove_duplicates: bool = True) -> tuple[pd.DataFrame, Dict[str, Any]]:
        """Nettoie un DataFrame et retourne le DF nettoyé + rapport"""
        
        initial_rows = len(df)
        initial_duplicates = df.duplicated().sum()
        
        # Supprimer les doublons
        if remove_duplicates and initial_duplicates > 0:
            df_cleaned = df.drop_duplicates()
        else:
            df_cleaned = df.copy()
        
        final_rows = len(df_cleaned)
        rows_removed = initial_rows - final_rows
        
        report = {
            'initial_rows': int(initial_rows),
            'final_rows': int(final_rows),
            'rows_removed': int(rows_removed),
            'duplicates_removed': int(initial_duplicates) if remove_duplicates else 0,
            'actions_performed': []
        }
        
        if remove_duplicates and initial_duplicates > 0:
            report['actions_performed'].append(f"Suppression de {initial_duplicates} doublons")
        
        return df_cleaned, report