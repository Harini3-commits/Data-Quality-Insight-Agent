FROM python:3.11-slim

# Eviter les prompts interactifs
ENV DEBIAN_FRONTEND=noninteractive

# Créer un dossier de travail
WORKDIR /app

# Copier les dépendances
COPY requirements.txt .

# Installer les dépendances
RUN pip install --no-cache-dir -r requirements.txt

# Copier le code de l'application
COPY app.py .

# Streamlit écoute par défaut sur le port 8501
EXPOSE 8501

# Pour éviter le message de partage de télémétrie
ENV STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

# Commande de lancement
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]