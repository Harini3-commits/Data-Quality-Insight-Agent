# 📊 Data Quality & Insight Agent

Agent IA pour **analyser**, **nettoyer** et **explorer** des fichiers CSV métiers (auto-école, retail, restauration, etc.).  
L’application combine un backend **FastAPI** et un frontend **Streamlit** pour offrir un vrai **outil de data quality** utilisable par des profils techniques et métiers.

---

## 🚀 Démarrage

L’application se lance entièrement via **Docker Compose** (backend + frontend).

```bash
docker-compose up --build
```

Une fois les services démarrés :

- API FastAPI (backend) :  
  - Docs interactives : `http://localhost:8000/docs`
- Interface Streamlit (frontend) :  
  - UI principale : `http://localhost:8501`

---

## 🧩 Fonctionnalités principales

- **Upload de CSV** depuis l’interface Streamlit.
- **Analyse de la qualité des données** :
  - nombre de lignes et de colonnes,
  - valeurs manquantes,
  - types de colonnes,
  - aperçu des données.
- **Nettoyage automatique** :
  - suppression de doublons,
  - génération d’un **CSV nettoyé téléchargeable**.
- **Checks avancés** :
  - règles métiers (cohérence, valeurs aberrantes, etc.).
- **Analytics & Insights IA** :
  - statistiques globales (moyenne, min, max, quantiles…),
  - agrégations métier (ex. heures par moniteur, montants par formule),
  - génération d’**insights IA** à partir des données.

---

## 🏗️ Architecture

- **Backend** : FastAPI
  - Endpoints pour :
    - l’upload et la liste des fichiers,
    - l’analyse de qualité,
    - le nettoyage et le téléchargement de CSV nettoyés,
    - les checks avancés,
    - les analytics et les insights IA.
  - Les fichiers uploadés et nettoyés sont stockés dans des dossiers dédiés (`data/uploads`, `data/cleaned`).

- **Frontend** : Streamlit
  - Interface organisée en **onglets** :
    - `Upload & fichier`,
    - `Qualité`,
    - `Nettoyage`,
    - `Checks`,
    - `Analytics & IA`.
  - Affichage de KPI (`st.metric`), tableaux et graphiques (Plotly) pour rendre les résultats lisibles pour les métiers.

---

## 👥 Équipe

- Backend : **Harini**
- Frontend : **Anaïs**
