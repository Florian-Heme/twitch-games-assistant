"""
Configuration centrale du projet.

Tout ce qui dépend de l'environnement (modèle, chemins) ou des datasets
(noms de colonnes) est regroupé ici pour ne pas l'éparpiller dans le code.

➡️  Le dictionnaire COLUMNS sera ajusté à l'étape 2, une fois les schémas
    réels des deux CSV Kaggle connus.
"""

from pathlib import Path

# ── Chemins ──────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
ASSETS = ROOT / "assets"

# Fichiers sources (à déposer dans data/raw/)
GAMES_CSV = DATA_RAW / "games.csv"          # Ultimate Games Dataset (~15k jeux)
TWITCH_CSV = DATA_RAW / "twitch.csv"        # Top Games on Twitch (2016-2023)

# Dataset joint, produit par src/data_loader.py
MERGED_CSV = DATA_PROCESSED / "merged.csv"

# ── Modèle Ollama ────────────────────────────────────────────────────────────
# On passe par l'API compatible OpenAI d'Ollama (port 11434/v1) : plus fiable
# que ChatOllama pour le tool calling avec llama3.2 (cf. séance 9).
OLLAMA_MODEL = "llama3.2"
OLLAMA_BASE_URL = "http://localhost:11434/v1"
OLLAMA_API_KEY = "ollama"          # clé fictive requise par l'API
TEMPERATURE = 0                    # déterminisme : recommandé pour un agent

# ── Mapping des colonnes ─────────────────────────────────────────────────────
# Noms LOGIQUES utilisés partout dans le code  ->  noms RÉELS dans les CSV.
# /!\ Valeurs provisoires : à corriger avec les vrais en-têtes à l'étape 2.
COLUMNS = {
    "games": {
        "title": "Title",            # nom du jeu (clé de jointure)
        "developer": "Developer",
        "publisher": "Publisher",
        "genre": "Genre",
        "platform": "Platform",
        "release_date": "Release Date",
        "metacritic": "Metacritic",
        "user_score": "User Score",
        "playtime": "Playtime",
    },
    "twitch": {
        "title": "Game",             # nom du jeu (clé de jointure)
        "month": "Month",
        "rank": "Rank",
        "hours_watched": "Hours Watched",
        "hours_streamed": "Hours Streamed",
        "peak_viewers": "Peak Viewers",
        "avg_viewers": "Average Viewers",
        "streamers": "Streamers",
    },
}

# ── Jointure floue ───────────────────────────────────────────────────────────
FUZZY_THRESHOLD = 85   # score rapidfuzz minimal (0-100) pour apparier 2 titres
