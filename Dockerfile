# Image de base Python légère
FROM python:3.11-slim

# Empêcher Python de créer des fichiers .pyc et de bufferiser la sortie
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Créer le dossier de travail
WORKDIR /app

# Installer les dépendances système minimales (pour pandas, matplotlib, etc.)
# Installer les dépendances système minimales (pour pandas, matplotlib, etc.)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        libfreetype6-dev \
        libpng-dev \
    && rm -rf /var/lib/apt/lists/*

# Copier les fichiers de dépendances
COPY requirements.txt .

# Installer les dépendances Python
RUN pip install --no-cache-dir -r requirements.txt

# Copier le code du backend
COPY backend ./backend
COPY data ./data

# Exposer le port de l'API
EXPOSE 8000

# Commande de démarrage
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload", "--app-dir", "backend"]