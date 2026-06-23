"""
Configuration centrale du projet.

Tout ce qui dépend de l'environnement (modèle, chemins) ou des datasets
(noms de colonnes) est regroupé ici pour ne pas l'éparpiller dans le code.
"""

from pathlib import Path

# ── Chemins ──────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
ASSETS = ROOT / "assets"


def _first_existing(*names: str) -> Path:
    """Renvoie le premier fichier existant parmi `names` (sinon le 1er nom)."""
    for n in names:
        p = DATA_RAW / n
        if p.exists():
            return p
    return DATA_RAW / names[0]


# Fichiers sources (à déposer dans data/raw/)
# Le dataset jeux complet (~15k lignes) ; à défaut, la version allégée (démo).
GAMES_CSV = _first_existing(
    "Ultimate_Games_Dataset.csv",
    "Ultimate_Games_Dataset_lighter.csv",
)
# Twitch par jeu et par mois (clé de jointure : la colonne "Game").
TWITCH_GAME_CSV = _first_existing("Twitch_game_data.csv")
# Twitch global mensuel (toile de fond — non joint).
TWITCH_GLOBAL_CSV = _first_existing("Twitch_global_data.csv")

TWITCH_GAME_ENCODING = "cp1252"   # ce CSV n'est pas en UTF-8

# Sorties produites par src/data_loader.py
MERGED_CSV = DATA_PROCESSED / "merged.csv"            # 1 ligne par jeu
MATCH_AUDIT_CSV = DATA_PROCESSED / "match_audit.csv"  # transparence sur la jointure

# ── Modèle Ollama ────────────────────────────────────────────────────────────
# On passe par l'API compatible OpenAI d'Ollama (port 11434/v1) : plus fiable
# que ChatOllama pour le tool calling avec llama3.2 (cf. séance 9).
OLLAMA_MODEL = "llama3.2"
OLLAMA_BASE_URL = "http://localhost:11434/v1"
OLLAMA_API_KEY = "ollama"          # clé fictive requise par l'API
TEMPERATURE = 0                    # déterminisme : recommandé pour un agent

# ── Mapping des colonnes : nom LOGIQUE -> nom RÉEL dans le CSV ────────────────
COLUMNS = {
    "games": {
        "title": "title",                 # clé de jointure
        "release_year": "release_year",
        "genres": "all_genres",           # séparées par "|"
        "theme": "theme",
        "developer": "developers",        # séparés par "|"
        "publisher": "publishers",        # séparés par "|"
        "platforms": "all_platforms",     # séparées par "|"
        "platform_count": "platform_count",
        "esrb": "esrb_rating",
        "is_multiplayer": "is_multiplayer",  # 1 = a un mode multijoueur, 0 = solo
        "game_mode": "game_mode",
        "art_style": "art_style",          # Realistic / Stylized / Pixel Art…
        "view_dimension": "view_dimension",  # 2D / 3D / 2D-3D
        "controls": "controls",
        "decade": "decade",                # 2010s, 2020s…
        "rating_tier": "rating_tier",      # masterpiece / excellent / good…
        "metacritic_tier": "metacritic_tier",
        "user_rating": "user_rating",     # /5
        "metacritic": "metacritic",       # /100
        "playtime": "avg_playtime_hours",
        "popularity": "popularity_score",
        "engagement": "engagement_score",
        "ratings_count": "ratings_count",
        "reviews_count": "reviews_count",
        "library_count": "library_count",
        "achievements_count": "achievements_count",
        "series_count": "game_series_count",
        "status_owned": "status_owned",
        "status_beaten": "status_beaten",
        "status_playing": "status_playing",
        "status_dropped": "status_dropped",
        "status_toplay": "status_toplay",
        "status_yet": "status_yet",
    },
    "twitch": {
        "title": "Game",                  # clé de jointure
        "month": "Month",
        "year": "Year",
        "rank": "Rank",
        "hours_watched": "Hours_watched",
        "hours_streamed": "Hours_streamed",
        "peak_viewers": "Peak_viewers",
        "avg_viewers": "Avg_viewers",
        "streamers": "Streamers",
        "peak_channels": "Peak_channels",
        "avg_channels": "Avg_channels",
        "avg_viewer_ratio": "Avg_viewer_ratio",
    },
}

# ── Jointure floue ───────────────────────────────────────────────────────────
FUZZY_THRESHOLD = 0.88   # score de similarité minimal (0-1) pour apparier 2 titres
