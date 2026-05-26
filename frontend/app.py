import os

import pandas as pd
import requests
import streamlit as st
import plotly.express as px


# URL de base du backend FastAPI (en local)
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


def list_uploaded_files(base_url: str) -> list[str]:
    try:
        resp = requests.get(f"{base_url}/uploads/list", timeout=10)
        resp.raise_for_status()
        data = resp.json()
        # Adaptation à ta structure réelle de réponse
        if isinstance(data, dict) and "files" in data:
            return data["files"]
        if isinstance(data, list):
            return data
        return []
    except Exception as e:
        st.error(f"Erreur lors de la récupération de la liste des fichiers : {e}")
        return []


def upload_file_to_backend(uploaded_file, base_url: str):
    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
    try:
        resp = requests.post(f"{base_url}/upload", files=files, timeout=30)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        st.error(f"Erreur lors de l'upload du fichier : {e}")
        return None


def call_analyze(filename: str, base_url: str):
    try:
        resp = requests.get(f"{base_url}/api/analyze/{filename}", timeout=60)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        st.error(f"Erreur lors de l'analyse : {e}")
        return None


def call_clean(filename: str, base_url: str):
    try:
        resp = requests.post(f"{base_url}/api/clean/{filename}", timeout=60)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        st.error(f"Erreur lors du nettoyage : {e}")
        return None


def call_download_cleaned(cleaned_filename: str, base_url: str):
    """
    Récupère le contenu du CSV nettoyé depuis le backend.
    """
    try:
        resp = requests.get(f"{base_url}/api/clean/{cleaned_filename}/download", timeout=60)
        if resp.status_code != 200:
            st.error(f"Erreur lors du téléchargement du fichier nettoyé : {resp.text}")
            return None
        return resp.content  # bytes du CSV
    except Exception as e:
        st.error(f"Erreur lors du téléchargement du fichier nettoyé : {e}")
        return None


def call_checks(filename: str, base_url: str):
    try:
        resp = requests.get(f"{base_url}/api/checks/{filename}", timeout=60)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        st.error(f"Erreur lors des checks : {e}")
        return None


def call_analytics(filename: str, base_url: str):
    try:
        resp = requests.get(f"{base_url}/api/analytics/{filename}", timeout=60)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        st.error(f"Erreur lors des analytics : {e}")
        return None


def call_insights(filename: str, base_url: str):
    try:
        resp = requests.get(f"{base_url}/api/insights/{filename}", timeout=120)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        st.error(f"Erreur lors de la génération des insights : {e}")
        return None


def show_basic_charts(df: pd.DataFrame, selected_file: str):
    """
    Affiche un ou deux graphiques simples (histo + bar) si des colonnes pertinentes existent.
    """
    if df is None or df.empty:
        st.info("Aucune donnée à afficher pour le graphique.")
        return

    numeric_cols = df.select_dtypes(include="number").columns
    categorical_cols = df.select_dtypes(include="object").columns

    # 1er graph : histogramme d'une colonne numérique (si existe)
    if len(numeric_cols) > 0:
        col_num = numeric_cols[0]  # première colonne numérique
        fig_hist = px.histogram(
            df,
            x=col_num,
            title=f"Distribution de '{col_num}' dans {selected_file}",
            nbins=30,
        )
        st.plotly_chart(fig_hist, use_container_width=True)

    # 2e graph : bar chart d'une colonne catégorielle (si existe)
    if len(categorical_cols) > 0:
        col_cat = categorical_cols[0]  # première colonne qualitative
        counts = df[col_cat].value_counts().reset_index()
        counts.columns = [col_cat, "count"]
        fig_bar = px.bar(
            counts,
            x=col_cat,
            y="count",
            title=f"Répartition par {col_cat} dans {selected_file}",
        )
        st.plotly_chart(fig_bar, use_container_width=True)


def main():
    st.set_page_config(
        page_title="Data Quality & Insights – CSV métiers",
        layout="wide",
    )

    # --- En-tête générale ---
    st.title("🧠 Data Quality & Insights – CSV métiers")
    st.markdown(
        "Un outil pour **auditer**, **nettoyer** et **analyser** rapidement "
        "des fichiers CSV métiers (élèves, produits, clients, etc.)."
    )

    # --- Config URL backend ---
    st.sidebar.header("⚙️ Configuration")
    backend_url_input = st.sidebar.text_input("URL du backend FastAPI", BACKEND_URL)

    # On stocke l'URL dans l'état de session
    if "backend_url" not in st.session_state:
        st.session_state["backend_url"] = BACKEND_URL

    if backend_url_input:
        st.session_state["backend_url"] = backend_url_input

    current_backend_url = st.session_state["backend_url"]

    # --- Upload fichier (sidebar) ---
    st.sidebar.markdown("---")
    st.sidebar.header("📂 Upload d'un fichier CSV")

    uploaded_file = st.sidebar.file_uploader("Choisir un fichier CSV", type=["csv"])

    if uploaded_file is not None:
        if st.sidebar.button("Uploader vers le backend"):
            with st.spinner("Upload en cours..."):
                result = upload_file_to_backend(uploaded_file, current_backend_url)
            if result is not None:
                st.sidebar.success(f"Fichier {uploaded_file.name} uploadé avec succès.")
                # Rafraîchir la liste après upload
                st.session_state["file_list"] = list_uploaded_files(current_backend_url)

    # --- Liste des fichiers ---
    st.sidebar.markdown("---")
    st.sidebar.header("📁 Fichiers disponibles")

    if st.sidebar.button("🔄 Rafraîchir la liste"):
        st.session_state["file_list"] = list_uploaded_files(current_backend_url)

    file_list = st.session_state.get("file_list", [])
    if not file_list:
        file_list = list_uploaded_files(current_backend_url)
        st.session_state["file_list"] = file_list

    selected_file = st.sidebar.selectbox(
        "Choisir un fichier à utiliser :",
        file_list if file_list else ["(aucun fichier)"],
    )

    st.markdown("---")

    # --- Onglets principaux ---
    tab_upload, tab_quality, tab_clean, tab_checks, tab_insights = st.tabs(
        ["1️⃣ Upload & fichier", "2️⃣ Qualité", "3️⃣ Nettoyage", "4️⃣ Checks", "5️⃣ Analytics & IA"]
    )

    # ---------------- TAB 1 : UPLOAD & FICHIER ----------------
    with tab_upload:
        st.header("1️⃣ Upload & sélection du fichier")
        st.markdown(
            "Chargez un CSV, sélectionnez-le dans la liste à gauche, "
            "puis passez aux onglets suivants pour l'analyser et le nettoyer."
        )

        if selected_file and selected_file != "(aucun fichier)":
            st.subheader(f"📄 Fichier sélectionné : `{selected_file}`")

            # On peut tenter de récupérer quelques infos basiques via l'API d'analyse
            with st.spinner("Récupération d'un aperçu..."):
                info = call_analyze(selected_file, current_backend_url)
            if info and "quality_report" in info:
                report = info["quality_report"]
                df_preview = report.get("sample_data")

                col1, col2, col3 = st.columns(3)
                col1.metric("Nombre de lignes", report.get("row_count", "N/A"))
                col2.metric("Nombre de colonnes", report.get("column_count", "N/A"))
                missing_pct = report.get("missing_values_percent", None)
                col3.metric(
                    "% valeurs manquantes",
                    f"{missing_pct:.1f}%" if missing_pct is not None else "N/A",
                )

                if isinstance(df_preview, list) and df_preview:
                    st.markdown("### Aperçu des données")
                    st.dataframe(pd.DataFrame(df_preview))
            else:
                st.info("Sélectionnez un fichier et lancez une analyse dans l'onglet 'Qualité'.")
        else:
            st.info("Aucun fichier sélectionné pour l'instant.")

    # ---------------- TAB 2 : QUALITÉ ----------------
    with tab_quality:
        st.header("2️⃣ Analyse de la qualité des données")
        st.markdown(
            "Obtenez un **rapport de qualité** sur le fichier : lignes, colonnes, "
            "valeurs manquantes, types de colonnes, etc."
        )

        if selected_file and selected_file != "(aucun fichier)":
            if st.button("🔍 Analyser la qualité du fichier"):
                with st.spinner("Analyse en cours..."):
                    data = call_analyze(selected_file, current_backend_url)

                if data and "quality_report" in data:
                    report = data["quality_report"]

                    col1, col2, col3 = st.columns(3)
                    col1.metric("Nombre de lignes", report.get("row_count", "N/A"))
                    col2.metric("Nombre de colonnes", report.get("column_count", "N/A"))
                    missing_pct = report.get("missing_values_percent", None)
                    col3.metric(
                        "% valeurs manquantes",
                        f"{missing_pct:.1f}%" if missing_pct is not None else "N/A",
                    )

                    st.markdown("### Détails du rapport")
                    st.json(report)
                else:
                    st.warning("Impossible de récupérer le rapport de qualité.")
        else:
            st.info("Sélectionnez d'abord un fichier dans la barre latérale.")

    # ---------------- TAB 3 : NETTOYAGE ----------------
    with tab_clean:
        st.header("3️⃣ Nettoyage du fichier")
        st.markdown(
            "Supprimez automatiquement les doublons et générez un **CSV nettoyé téléchargeable**."
        )

        if selected_file and selected_file != "(aucun fichier)":
            if st.button("🧹 Lancer le nettoyage (doublons)"):
                with st.spinner("Nettoyage en cours..."):
                    data = call_clean(selected_file, current_backend_url)

                if data:
                    st.success("Nettoyage terminé ✅")
                    st.markdown("### Rapport de nettoyage")
                    st.json(data)

                    cleaned_file = data.get("cleaned_file")
                    if cleaned_file:
                        csv_bytes = call_download_cleaned(cleaned_file, current_backend_url)
                        if csv_bytes:
                            st.download_button(
                                label="📥 Télécharger le CSV nettoyé",
                                data=csv_bytes,
                                file_name=cleaned_file,
                                mime="text/csv",
                            )
        else:
            st.info("Sélectionnez d'abord un fichier dans la barre latérale.")

    # ---------------- TAB 4 : CHECKS ----------------
    with tab_checks:
        st.header("4️⃣ Vérifications avancées")
        st.markdown(
            "Applique des **règles métiers** (contrôles de cohérence, valeurs aberrantes, etc.) "
            "sur le fichier sélectionné."
        )

        if selected_file and selected_file != "(aucun fichier)":
            if st.button("✅ Lancer les checks"):
                with st.spinner("Checks en cours..."):
                    data = call_checks(selected_file, current_backend_url)
                if data:
                    st.markdown("### Résultats des checks")
                    st.json(data)
        else:
            st.info("Sélectionnez d'abord un fichier dans la barre latérale.")

    # ---------------- TAB 5 : ANALYTICS & IA ----------------
    with tab_insights:
        st.header("5️⃣ Analytics & Insights IA")
        st.markdown(
            "Explorez des **indicateurs statistiques** sur vos données et générez des "
            "**insights IA** pour les métiers."
        )

        col_a, col_b = st.columns(2)

        with col_a:
            st.subheader("📊 Analytics")
            if selected_file and selected_file != "(aucun fichier)":
                if st.button("Voir les analytics"):
                    with st.spinner("Calcul des statistiques..."):
                        data = call_analytics(selected_file, current_backend_url)
                    if data:
                        st.json(data)

                        # On essaie de récupérer des données tabulaires pour tracer des graphes
                        # 1) Si ton endpoint /analytics renvoie déjà des lignes, adapte ici
                        analytics_report = data.get("analytics_report", {})

                        # 2) Sinon, on récupère un sample via /analyze
                        if not analytics_report:
                            info = call_analyze(selected_file, current_backend_url)
                            if info and "quality_report" in info:
                                analytics_report["sample_data"] = info["quality_report"].get(
                                    "sample_data"
                                )

                        sample_rows = analytics_report.get("sample_data")
                        if sample_rows:
                            df = pd.DataFrame(sample_rows)
                            show_basic_charts(df, selected_file)
                        else:
                            st.info("Pas de données brutes disponibles pour afficher un graphique.")
            else:
                st.info("Sélectionnez d'abord un fichier.")

        with col_b:
            st.subheader("🤖 Insights IA (Ollama)")
            if selected_file and selected_file != "(aucun fichier)":
                if st.button("Générer des insights"):
                    with st.spinner("Génération des insights..."):
                        data = call_insights(selected_file, current_backend_url)
                    if data:
                        st.markdown("### Insights générés")
                        st.write(data.get("insights", "Aucun insight"))
            else:
                st.info("Sélectionnez d'abord un fichier.")


if __name__ == "__main__":
    main()