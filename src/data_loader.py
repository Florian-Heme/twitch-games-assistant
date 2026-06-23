"""
Chargement, nettoyage et jointure des datasets.

Pipeline :
    1. load_games()        : Ultimate Games — métadonnées par jeu, nettoyées
    2. load_twitch_games() : Top Games on Twitch — métriques par jeu / par mois
    3. aggregate_twitch()  : agrège Twitch au niveau du jeu (totaux, pics, durée…)
    4. fuzzy_merge()       : apparie les titres (jointure floue) et joint les tables
    5. build_merged()      : orchestre 1->4, écrit merged.csv + match_audit.csv

Le reste du projet (tools, agent) lit UNIQUEMENT le dataset joint via get_merged().

Sur la jointure des titres
--------------------------
Les titres diffèrent entre les deux sources (casse, ponctuation, suffixes
d'année « (2018) », mentions d'édition « GOTY »…). On procède en 3 temps :
    • normalisation des titres,
    • match exact sur titre normalisé,
    • match flou avec un GARDE-FOU anti-suites : on refuse d'apparier un jeu
      et sa suite numérotée (ex. « Portal » ≠ « Portal 2 »).
"""

from __future__ import annotations

import re
from functools import lru_cache

import pandas as pd

import config

# rapidfuzz si dispo (rapide, vectorisé), sinon difflib (bibliothèque standard)
try:
    from rapidfuzz import fuzz, process

    _HAS_RAPIDFUZZ = True

    def _best_matches(query: str, choices: list[str], limit: int = 5):
        """Top-`limit` candidats (texte, score 0-1) triés par score décroissant."""
        res = process.extract(query, choices, scorer=fuzz.ratio, limit=limit)
        return [(c, s / 100.0) for c, s, _ in res]
except ImportError:  # pragma: no cover
    from difflib import SequenceMatcher

    _HAS_RAPIDFUZZ = False

    def _best_matches(query: str, choices: list[str], limit: int = 5):
        scored = ((c, SequenceMatcher(None, query, c).ratio()) for c in choices)
        return sorted(scored, key=lambda x: x[1], reverse=True)[:limit]


G = config.COLUMNS["games"]
T = config.COLUMNS["twitch"]

# Mots d'édition à retirer du titre avant comparaison
_EDITION_WORDS = re.compile(
    r"\b(goty|game of the year|enhanced|definitive|complete|"
    r"director'?s? cut|remastered|edition|deluxe|ultimate)\b"
)


# ── Normalisation des titres ─────────────────────────────────────────────────
def normalize_title(title: str) -> str:
    """Titre comparable : minuscule, sans année (...), sans édition, sans ponctuation.

    >>> normalize_title("God of War (2018)")          -> "god of war"
    >>> normalize_title("The Witcher 3: Wild Hunt")    -> "the witcher 3 wild hunt"
    """
    t = str(title).lower().strip()
    t = re.sub(r"\(\s*\d{4}\s*\)", " ", t)   # retire « (2018) »
    t = _EDITION_WORDS.sub(" ", t)
    t = re.sub(r"[^a-z0-9 ]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


_ROMAN = {"ii": 2, "iii": 3, "iv": 4, "v": 5, "vi": 6,
          "vii": 7, "viii": 8, "ix": 9, "x": 10}


def _number_tokens(norm: str) -> set[int]:
    """Ensemble des nombres d'un titre normalisé (chiffres arabes ET romains).

    « tomb raider ii » -> {2}   |   « final fantasy 7 » -> {7}
    """
    nums = {int(x) for x in re.findall(r"\b\d+\b", norm)}
    nums |= {_ROMAN[w] for w in norm.split() if w in _ROMAN}
    return nums


def _is_sequel_mismatch(a: str, b: str) -> bool:
    """True si a et b se distinguent par un numéro de suite (>=2) -> NE PAS apparier.

    « portal » vs « portal 2 »      -> True  (refusé)
    « season 1 » vs « season one »  -> False (1 toléré : numérotation d'épisode)
    """
    diff = _number_tokens(a) ^ _number_tokens(b)   # différence symétrique
    return any(n >= 2 for n in diff)


# ── 1. Jeux ──────────────────────────────────────────────────────────────────
def load_games() -> pd.DataFrame:
    """Charge Ultimate Games, sélectionne/renomme les colonnes utiles, nettoie."""
    df = pd.read_csv(config.GAMES_CSV)
    keep = {real: logical for logical, real in G.items() if real in df.columns}
    df = df[list(keep)].rename(columns=keep)

    # genre principal = premier genre de la liste « Action|RPG » -> « Action »
    if "genres" in df.columns:
        df["primary_genre"] = (
            df["genres"].fillna("").str.split("|").str[0].str.strip().replace("", pd.NA)
        )
    # éditeur / développeur principal
    for col in ("publisher", "developer"):
        if col in df.columns:
            df[col] = df[col].fillna("").str.split("|").str[0].str.strip().replace("", pd.NA)

    numeric_cols = (
        "metacritic", "user_rating", "playtime", "release_year", "popularity",
        "engagement", "platform_count", "ratings_count", "reviews_count",
        "library_count", "achievements_count", "series_count",
        "status_owned", "status_beaten", "status_playing", "status_dropped",
        "status_toplay", "status_yet",
    )
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # colonne lisible « mode » à partir de is_multiplayer (pour les graphiques)
    if "is_multiplayer" in df.columns:
        df["mode"] = df["is_multiplayer"].map({1: "Multijoueur", 0: "Solo"})

    df["title_norm"] = df["title"].map(normalize_title)

    # Déduplication : le dataset complet peut répéter un même jeu. On ne garde
    # qu'une ligne par titre (la plus populaire si la colonne existe).
    before = len(df)
    if "popularity" in df.columns:
        df = df.sort_values("popularity", ascending=False, na_position="last")
    df = df.drop_duplicates(subset="title_norm", keep="first").reset_index(drop=True)
    dropped = before - len(df)
    if dropped:
        print(f"  (dédoublonnage jeux : {dropped} doublon(s) de titre retiré(s))")
    return df


# ── 2. Twitch par jeu / par mois ─────────────────────────────────────────────
def load_twitch_games() -> pd.DataFrame:
    """Charge Twitch (par jeu / par mois), renomme les colonnes utiles."""
    df = pd.read_csv(config.TWITCH_GAME_CSV, encoding=config.TWITCH_GAME_ENCODING)
    keep = {real: logical for logical, real in T.items() if real in df.columns}
    df = df[list(keep)].rename(columns=keep)
    df["title_norm"] = df["title"].map(normalize_title)
    return df


# ── 3. Agrégation Twitch au niveau du jeu ────────────────────────────────────
def aggregate_twitch(tw: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par jeu : totaux, pics, moyennes et durée de présence Twitch."""
    g = tw.groupby("title_norm")
    agg = pd.DataFrame({
        "twitch_title": g["title"].first(),
        "hours_watched_total": g["hours_watched"].sum(),
        "peak_viewers_max": g["peak_viewers"].max(),
        "avg_viewers_mean": g["avg_viewers"].mean().round(0),
        "streamers_mean": g["streamers"].mean().round(0),
        "best_rank": g["rank"].min(),
        "months_on_chart": g["title"].count(),   # nb de mois dans le top
        "first_year": g["year"].min(),
        "last_year": g["year"].max(),
    }).reset_index()
    return agg


# ── 4. Jointure floue ────────────────────────────────────────────────────────
def fuzzy_merge(games: pd.DataFrame, twitch_agg: pd.DataFrame) -> pd.DataFrame:
    """Joint games + twitch_agg en appariant les titres (exact puis flou sécurisé)."""
    if not _HAS_RAPIDFUZZ and len(games) > 1000:
        print("⚠️  rapidfuzz absent : la jointure floue sera TRÈS lente sur un gros "
              "dataset (~30 min pour 15k jeux). Installez-le : pip install rapidfuzz")
    tw_index = {row.title_norm: row for row in twitch_agg.itertuples(index=False)}
    tw_norms = list(tw_index)

    matches = []  # (idx_game, twitch_title_norm | None, type, score)
    for row in games.itertuples():
        gn = row.title_norm
        if gn in tw_index:
            matches.append((row.Index, gn, "exact", 1.0))
            continue
        # parmi les meilleurs candidats flous, on prend le 1er qui passe le
        # garde-fou anti-suites (ainsi un faux positif n'écarte pas un bon match)
        chosen, chosen_score = None, 0.0
        for cand, score in _best_matches(gn, tw_norms, limit=5):
            if chosen_score == 0.0:
                chosen_score = score  # mémorise le meilleur score brut (pour l'audit)
            if score >= config.FUZZY_THRESHOLD and not _is_sequel_mismatch(gn, cand):
                chosen = cand
                chosen_score = score
                break
        if chosen:
            matches.append((row.Index, chosen, "fuzzy", round(chosen_score, 3)))
        else:
            matches.append((row.Index, None, "none", round(chosen_score, 3)))

    games = games.copy()
    games["_match_norm"] = [m[1] for m in matches]
    games["match_type"] = [m[2] for m in matches]
    games["match_score"] = [m[3] for m in matches]

    merged = games.merge(
        twitch_agg, how="left", left_on="_match_norm", right_on="title_norm",
        suffixes=("", "_tw"),
    )
    merged = merged.drop(columns=["_match_norm", "title_norm_tw"], errors="ignore")
    merged["on_twitch"] = merged["match_type"].isin(["exact", "fuzzy"])
    return merged


# ── 5. Orchestration ─────────────────────────────────────────────────────────
def build_merged(save: bool = True) -> pd.DataFrame:
    """Construit le dataset joint (1 ligne par jeu) et l'écrit sur disque."""
    games = load_games()
    tw = load_twitch_games()
    tw_agg = aggregate_twitch(tw)
    merged = fuzzy_merge(games, tw_agg)

    if save:
        config.DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
        merged.drop(columns=["title_norm"], errors="ignore").to_csv(config.MERGED_CSV, index=False)
        audit = merged[["title", "twitch_title", "match_type", "match_score"]]
        audit.to_csv(config.MATCH_AUDIT_CSV, index=False)
    return merged


@lru_cache(maxsize=1)
def get_merged() -> pd.DataFrame:
    """Dataset joint (1 ligne/jeu). Construit au 1er appel puis mis en cache."""
    if config.MERGED_CSV.exists():
        return pd.read_csv(config.MERGED_CSV)
    return build_merged().drop(columns=["title_norm"], errors="ignore")


@lru_cache(maxsize=1)
def get_twitch_monthly() -> pd.DataFrame:
    """Twitch mensuel par jeu, AVEC le genre rattaché — pour les séries temporelles (Q6)."""
    games = load_games()[["title", "title_norm", "primary_genre", "genres"]]
    tw = load_twitch_games()
    return tw.merge(games, on="title_norm", how="inner", suffixes=("", "_game"))


@lru_cache(maxsize=1)
def get_twitch_global() -> pd.DataFrame:
    """Agrégats Twitch globaux mensuels (toile de fond, non joints aux jeux)."""
    return pd.read_csv(config.TWITCH_GLOBAL_CSV)


# Permet de (re)construire les données en ligne de commande :
#   python -m src.data_loader            -> ne reconstruit QUE si nécessaire
#   python -m src.data_loader --force    -> force la reconstruction
if __name__ == "__main__":
    import sys

    force = "--force" in sys.argv

    def _up_to_date() -> bool:
        """True si merged.csv existe et est plus récent que tous les CSV bruts."""
        if not config.MERGED_CSV.exists():
            return False
        merged_mtime = config.MERGED_CSV.stat().st_mtime
        raw_files = [config.GAMES_CSV, config.TWITCH_GAME_CSV]
        return all(
            f.exists() and f.stat().st_mtime <= merged_mtime for f in raw_files
        )

    if _up_to_date() and not force:
        print(f"✓ merged.csv déjà à jour ({config.MERGED_CSV}). "
              f"Rien à reconstruire. Utilisez --force pour reconstruire quand même.")
        sys.exit(0)

    m = build_merged()
    n_total = len(m)
    n_match = int(m["on_twitch"].sum())
    print(f"✓ merged.csv écrit : {n_total} jeux, dont {n_match} appariés sur Twitch "
          f"({n_match / n_total:.0%}).")
    print(f"✓ match_audit.csv écrit : {config.MATCH_AUDIT_CSV}")
    print("\nRépartition des types de match :")
    print(m["match_type"].value_counts().to_string())
