"""
Les 6 outils de l'agent (les « mains »).

Pattern séance 9 : chaque outil est une fonction décorée @tool, avec une
docstring claire (Args), lit le dataset joint via data_loader, et renvoie une
OBSERVATION textuelle courte que le LLM saura lire.

    • search_games   — filtrer/rechercher des jeux (genre, éditeur, note…)
    • top_n          — top N jeux selon un critère métier
    • twitch_stats   — métriques Twitch d'un jeu donné
    • correlate      — corrélation entre deux variables numériques
    • describe_data  — stats descriptives sur une colonne
    • plot_chart     — génère une visualisation Plotly (HTML dans assets/)

Robustesse llama3.2 (3B) : noms de colonnes « conviviaux » + fuzzy matching,
messages d'erreur qui guident le modèle vers les bons noms.
"""

from __future__ import annotations

import re

import pandas as pd

import config
from src import data_loader as dl


# ── Registre des colonnes : nom convivial -> colonne réelle ──────────────────
METRICS = {  # colonnes numériques
    "metacritic": "metacritic",
    "note metacritic": "metacritic",
    "user_rating": "user_rating",
    "note utilisateurs": "user_rating",
    "playtime": "playtime",
    "temps de jeu": "playtime",
    "popularity": "popularity",
    "popularité": "popularity",
    "hours_watched": "hours_watched_total",
    "heures regardées": "hours_watched_total",
    "heures vues": "hours_watched_total",
    "hours viewed": "hours_watched_total",
    "hours watched": "hours_watched_total",
    "watch hours": "hours_watched_total",
    "peak_viewers": "peak_viewers_max",
    "pic de viewers": "peak_viewers_max",
    "max viewers": "peak_viewers_max",
    "avg_viewers": "avg_viewers_mean",
    "viewers moyens": "avg_viewers_mean",
    "average viewers": "avg_viewers_mean",
    "streamers": "streamers_mean",
    "months_on_chart": "months_on_chart",
    "mois au classement": "months_on_chart",
    "best_rank": "best_rank",
    "meilleur rang": "best_rank",
    "release_year": "release_year",
    "année de sortie": "release_year",
    "year": "release_year",
    "release year": "release_year",
    "engagement": "engagement",
    "score d'engagement": "engagement",
    "platform_count": "platform_count",
    "nombre de plateformes": "platform_count",
    "plateformes": "platform_count",
    "ratings_count": "ratings_count",
    "nombre d'avis": "ratings_count",
    "nombre de notes": "ratings_count",
    "reviews_count": "reviews_count",
    "nombre de critiques": "reviews_count",
    "critiques": "reviews_count",
    "library_count": "library_count",
    "bibliothèques": "library_count",
    "possessions": "library_count",
    "achievements_count": "achievements_count",
    "succès": "achievements_count",
    "trophées": "achievements_count",
    "series_count": "series_count",
    "épisodes de la série": "series_count",
    "status_owned": "status_owned",
    "joueurs possèdent": "status_owned",
    "status_beaten": "status_beaten",
    "jeux terminés": "status_beaten",
    "terminé": "status_beaten",
    "status_playing": "status_playing",
    "en cours": "status_playing",
    "status_dropped": "status_dropped",
    "abandonné": "status_dropped",
    "status_toplay": "status_toplay",
    "à jouer": "status_toplay",
    "status_yet": "status_yet",
}
CATEGORIES = {  # colonnes catégorielles
    "genre": "primary_genre",
    "genre principal": "primary_genre",
    "theme": "theme",
    "thème": "theme",
    "developer": "developer",
    "développeur": "developer",
    "publisher": "publisher",
    "éditeur": "publisher",
    "editeur": "publisher",
    "esrb": "esrb",
    "mode": "mode",
    "mode de jeu": "mode",
    "multijoueur": "mode",
    "solo": "mode",
    "multiplayer": "mode",
    "singleplayer": "mode",
    "art_style": "art_style",
    "style graphique": "art_style",
    "style": "art_style",
    "view_dimension": "view_dimension",
    "dimension": "view_dimension",
    "2d/3d": "view_dimension",
    "controls": "controls",
    "contrôles": "controls",
    "decade": "decade",
    "décennie": "decade",
    "rating_tier": "rating_tier",
    "niveau de note": "rating_tier",
    "metacritic_tier": "metacritic_tier",
    "niveau metacritic": "metacritic_tier",
}
ALL_FRIENDLY = {**METRICS, **CATEGORIES}

# Référence affichée à l'utilisateur (pense-bête dans Streamlit).
# Source unique de vérité pour les libellés ; un test vérifie qu'ils se résolvent.
FIELD_REFERENCE = {
    "Catégories (pour regrouper / camembert)": [
        "genre", "mode", "éditeur", "développeur", "thème", "décennie",
        "style graphique", "dimension", "contrôles", "esrb",
        "niveau de note", "niveau metacritic",
    ],
    "Qualité & popularité du jeu": [
        "note metacritic", "note utilisateurs", "popularité", "engagement",
        "temps de jeu", "année de sortie",
    ],
    "Communauté (joueurs)": [
        "nombre de plateformes", "nombre d'avis", "nombre de critiques",
        "bibliothèques", "succès", "épisodes de la série",
        "jeux terminés", "joueurs possèdent", "en cours", "abandonné", "à jouer",
    ],
    "Métriques Twitch": [
        "heures regardées", "pic de viewers", "viewers moyens", "streamers",
        "meilleur rang", "mois au classement",
    ],
}


def _apply_bounds(df, cx, cy, x_min, x_max, y_min, y_max):
    """Filtre df selon les bornes. Redirige une borne 'sans effet' vers l'autre
    axe numérique si elle y est pertinente (corrige les confusions d'axe du LLM)."""
    axes = {}
    if cx and cx in df.columns and pd.api.types.is_numeric_dtype(df[cx]):
        axes["x"] = cx
    if cy and cy in df.columns and pd.api.types.is_numeric_dtype(df[cy]):
        axes["y"] = cy
    bounds = [("x", _num(x_min), False), ("x", _num(x_max), True),
              ("y", _num(y_min), False), ("y", _num(y_max), True)]
    for axis, val, is_max in bounds:
        if val is None:
            continue
        col = axes.get(axis)
        other = axes.get("y" if axis == "x" else "x")
        # si la borne ne filtre rien sur son axe mais serait utile sur l'autre -> redirige
        if col is not None and other is not None:
            s = df[col]
            noop = (val >= s.max()) if is_max else (val <= s.min())
            if noop:
                o = df[other]
                useful = (val < o.max()) if is_max else (val > o.min())
                if useful:
                    col = other
        elif col is None:                 # axe visé non numérique -> bascule sur l'autre
            col = other
        if col is None:
            continue
        df = df[df[col] <= val] if is_max else df[df[col] >= val]
    return df


def _norm(s: str) -> str:
    # on garde les underscores : certaines clés/colonnes en contiennent
    # (ex. "peak_viewers", "hours_watched_total")
    return re.sub(r"[^a-z0-9_éèêàùâ ]", "", str(s).lower()).strip()


# llama3.2 envoie parfois littéralement "null"/"none" pour un argument optionnel.
_NULLISH = {"", "null", "none", "nan", "n/a", "na", "undefined", "aucun", "vide"}


def _clean(s) -> str:
    """Neutralise les valeurs « null »/« none » envoyées par le LLM -> chaîne vide."""
    if s is None:
        return ""
    return "" if str(s).strip().lower() in _NULLISH else str(s).strip()


# Le LLM passe parfois la chaîne "null"/"none" au lieu d'une valeur vide :
# on la neutralise pour éviter des filtres parasites.
_NULLISH = {"", "null", "none", "n/a", "na", "nan", "aucun", "aucune", "tous", "toutes"}


def _clean(s) -> str:
    """Renvoie '' pour les valeurs nulles/parasites, sinon la chaîne nettoyée."""
    if s is None:
        return ""
    s = str(s).strip()
    return "" if s.lower() in _NULLISH else s


def _num(v):
    """Parse une borne numérique tolérante : '1e9', '1,000,000,000', '1 000', '3,5'…"""
    s = _clean(v)
    if not s:
        return None
    s = s.replace(" ", "").replace("_", "").replace("\u202f", "").replace("\xa0", "")
    try:
        if "e" in s.lower() and "," not in s:
            return float(s)
    except ValueError:
        pass
    has_c, has_d = "," in s, "." in s
    if has_c and has_d:                       # le dernier séparateur est la décimale
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif has_c:                               # virgule seule
        parts = s.split(",")
        if len(parts) == 2 and len(parts[1]) in (1, 2):
            s = s.replace(",", ".")           # décimale française (3,5)
        else:
            s = s.replace(",", "")            # séparateur de milliers (1,000,000)
    elif has_d and len(s.split(".")) > 2:     # points de milliers (1.000.000)
        s = s.replace(".", "")
    try:
        return float(s)
    except ValueError:
        return None


def _tokens(s: str) -> set:
    """Ensemble des mots d'un nom (underscores et espaces séparent)."""
    return {t for t in re.split(r"[ _]+", _norm(s)) if t}


def _resolve(name: str, registry: dict) -> str | None:
    """Résout un nom convivial/approximatif/inventé vers une colonne réelle.

    Stratégie en cascade, du plus sûr au plus tolérant :
      1. correspondance exacte (clé conviviale ou nom réel)
      2. recouvrement de mots (Jaccard) — gère 'year_of_release' -> 'release_year'
      3. similarité floue (difflib) en dernier recours
    """
    import difflib

    n = _norm(name)
    if not n:
        return None

    # table candidat (normalisé) -> colonne réelle
    cand = {}
    for friendly, real in registry.items():
        cand[_norm(friendly)] = real
        cand[_norm(real)] = real

    # 1) exact
    if n in cand:
        return cand[n]

    # 2) recouvrement de mots (Jaccard >= 0.5)
    qt = _tokens(n)
    best, best_score = None, 0.0
    for c, real in cand.items():
        ct = _tokens(c)
        if not ct:
            continue
        jac = len(qt & ct) / len(qt | ct)
        if jac > best_score:
            best_score, best = jac, real
    if best_score >= 0.5:
        return best

    # 3) similarité floue (>= 0.82)
    best2, bs2 = None, 0.0
    for c, real in cand.items():
        r = difflib.SequenceMatcher(None, n, c).ratio()
        if r > bs2:
            bs2, best2 = r, real
    return best2 if bs2 >= 0.82 else None


def _metric_help() -> str:
    keys = sorted(set(METRICS.keys()))
    return "Métriques valides : " + ", ".join(f"'{k}'" for k in keys[:10]) + "…"


def _category_help() -> str:
    return "Catégories valides : " + ", ".join(f"'{k}'" for k in CATEGORIES if " " not in k)


# métriques issues de Twitch (n'existent que pour les jeux présents sur Twitch)
_TWITCH_METRICS = {"hours_watched_total", "peak_viewers_max", "avg_viewers_mean",
                   "streamers_mean", "months_on_chart", "best_rank"}

# colonnes à afficher en entier (gros volumes) plutôt qu'avec des décimales
_BIG_METRICS = {"hours_watched_total", "peak_viewers_max", "avg_viewers_mean",
                "streamers_mean", "months_on_chart", "best_rank", "release_year",
                "platform_count", "ratings_count", "reviews_count", "library_count",
                "achievements_count", "series_count", "status_owned",
                "status_beaten", "status_playing", "status_dropped", "status_toplay",
                "status_yet"}


def _fmt(value: float, col: str) -> str:
    """Formate un nombre : entier avec séparateurs si gros volume, sinon 2 décimales."""
    if pd.isna(value):
        return "N/A"
    if col in _BIG_METRICS:
        return f"{int(round(value)):,}".replace(",", " ")
    return f"{value:.2f}"


# ════════════════════════════════════════════════════════════════════════════
#  OUTIL 1 — search_games
# ════════════════════════════════════════════════════════════════════════════
from langchain_core.tools import tool


@tool
def search_games(genre: str = "", publisher: str = "", min_metacritic: float = 0,
                 on_twitch_only: bool = False, sort_by: str = "metacritic",
                 ascending: bool = False, limit: int = 10) -> str:
    """Recherche/filtre des jeux par genre, éditeur et note Metacritic minimale.

    Pour trouver des anomalies « bien notées mais peu streamées » (Q5) :
    min_metacritic élevé + sort_by='heures regardées' + ascending=True.

    Args:
        genre: Genre à filtrer (ex. 'Shooter', 'RPG', 'Action'). Vide = tous.
        publisher: Éditeur à filtrer (correspondance partielle). Vide = tous.
        min_metacritic: Note Metacritic minimale (0-100). 0 = pas de filtre.
        on_twitch_only: Si True, ne garde que les jeux présents sur Twitch.
        sort_by: Métrique de tri (ex. 'metacritic', 'heures regardées').
        ascending: True = ordre croissant (utile pour les anomalies).
        limit: Nombre maximum de jeux à retourner.
    """
    df = dl.get_merged()
    genre, publisher = _clean(genre), _clean(publisher)
    if on_twitch_only:
        df = df[df["on_twitch"]]
    if genre:
        df = df[df["genres"].fillna("").str.contains(genre, case=False)]
    if publisher:
        df = df[df["publisher"].fillna("").str.contains(publisher, case=False)]
    if min_metacritic:
        df = df[df["metacritic"] >= float(min_metacritic)]

    if df.empty:
        return "Aucun jeu ne correspond à ces critères."

    scol = _resolve(sort_by, METRICS) or "metacritic"
    df = df.sort_values(scol, ascending=ascending, na_position="last")

    n = min(int(limit), len(df))
    lines = []
    for row in df.head(n).itertuples():
        hw = getattr(row, "hours_watched_total")
        hw_str = _fmt(hw, "hours_watched_total") if not pd.isna(hw) else "jamais streamé"
        lines.append(f"  {row.title} — {row.primary_genre}, Metacritic {row.metacritic}, "
                     f"heures Twitch : {hw_str}")
    return f"{len(df)} jeu(x) trouvé(s). Affichage de {n} (tri : {sort_by}) :\n" + "\n".join(lines)


# ════════════════════════════════════════════════════════════════════════════
#  OUTIL 2 — top_n
# ════════════════════════════════════════════════════════════════════════════
@tool
def top_n(metric: str = "hours_watched", n: int = 10, genre: str = "",
          group_by: str = "") -> str:
    """Top N jeux (ou top N catégories) selon une métrique numérique.

    Args:
        metric: Critère de classement (ex. 'heures regardées', 'metacritic',
                'pic de viewers', 'temps de jeu').
        n: Nombre d'éléments à retourner.
        genre: Filtre optionnel sur un genre (ex. 'RPG').
        group_by: Si renseigné (ex. 'genre', 'éditeur'), agrège la métrique par
                  cette catégorie au lieu de lister des jeux.
    """
    metric = _clean(metric) or "hours_watched"
    genre, group_by = _clean(genre), _clean(group_by)
    col = _resolve(metric, METRICS)
    if not col:
        return f"Métrique '{metric}' inconnue. {_metric_help()}"
    df = dl.get_merged()
    # les métriques Twitch n'existent que pour les jeux présents sur Twitch
    if col in ("hours_watched_total", "peak_viewers_max", "avg_viewers_mean",
               "streamers_mean", "months_on_chart", "best_rank"):
        df = df[df["on_twitch"]]
    if genre:
        df = df[df["genres"].fillna("").str.contains(genre, case=False)]
    df = df.dropna(subset=[col])
    if df.empty:
        return "Aucune donnée pour ces critères."

    ascending = col == "best_rank"   # rang : plus petit = meilleur
    if group_by:
        gcol = _resolve(group_by, CATEGORIES)
        if not gcol:
            return f"Catégorie '{group_by}' inconnue. {_category_help()}"
        agg = df.groupby(gcol)[col].sum().sort_values(ascending=ascending).head(int(n))
        lines = [f"  {name} : {_fmt(val, col)}" for name, val in agg.items()]
        return f"Top {int(n)} {group_by} par {metric} :\n" + "\n".join(lines)
    out = df.sort_values(col, ascending=ascending).head(int(n))[["title", col]]
    lines = [f"  {row.title} : {_fmt(getattr(row, col), col)}" for row in out.itertuples()]
    return f"Top {int(n)} jeux par {metric} :\n" + "\n".join(lines)


# ════════════════════════════════════════════════════════════════════════════
#  OUTIL 3 — twitch_stats
# ════════════════════════════════════════════════════════════════════════════
@tool
def twitch_stats(game: str) -> str:
    """Métriques Twitch d'un jeu précis (heures, viewers, rang, mois au top).

    Args:
        game: Nom du jeu (correspondance approximative tolérée).
    """
    df = dl.get_merged()
    game = _clean(game)
    gn = dl.normalize_title(game)
    df = df.copy()
    df["_n"] = df["title"].map(dl.normalize_title)
    hit = df[df["_n"] == gn]
    if hit.empty:  # correspondance partielle
        hit = df[df["title"].str.contains(re.escape(game), case=False, na=False)]
    if hit.empty:
        return f"Jeu '{game}' introuvable dans le dataset."
    r = hit.iloc[0]
    if not r["on_twitch"]:
        return f"« {r['title']} » est dans le dataset mais n'apparaît pas dans le top Twitch."
    return (
        f"« {r['title']} » sur Twitch :\n"
        f"  - Heures regardées (total) : {int(r['hours_watched_total']):,}\n"
        f"  - Pic de viewers (max)     : {int(r['peak_viewers_max']):,}\n"
        f"  - Viewers moyens           : {int(r['avg_viewers_mean']):,}\n"
        f"  - Meilleur rang mensuel    : {int(r['best_rank'])}\n"
        f"  - Mois dans le top         : {int(r['months_on_chart'])} ({int(r['first_year'])}-{int(r['last_year'])})\n"
        f"  - Metacritic               : {r['metacritic']}"
    ).replace(",", " ")


# ════════════════════════════════════════════════════════════════════════════
#  OUTIL 4 — correlate
# ════════════════════════════════════════════════════════════════════════════
@tool
def correlate(x: str = "metacritic", y: str = "peak_viewers") -> str:
    """Corrélation de Pearson entre deux variables numériques (jeux sur Twitch).

    Args:
        x: Première variable (ex. 'metacritic', 'temps de jeu').
        y: Deuxième variable (ex. 'pic de viewers', 'heures regardées').
    """
    x = _clean(x) or "metacritic"
    y = _clean(y) or "peak_viewers"
    cx, cy = _resolve(x, METRICS), _resolve(y, METRICS)
    if not cx:
        return f"Variable '{x}' inconnue. {_metric_help()}"
    if not cy:
        return f"Variable '{y}' inconnue. {_metric_help()}"
    df = dl.get_merged()
    df = df[df["on_twitch"]].dropna(subset=[cx, cy])
    if len(df) < 3:
        return "Pas assez de données communes pour calculer une corrélation."
    r = df[cx].corr(df[cy])
    strength = ("très faible" if abs(r) < 0.2 else "faible" if abs(r) < 0.4
                else "modérée" if abs(r) < 0.6 else "forte" if abs(r) < 0.8 else "très forte")
    sense = "positive" if r > 0 else "négative"
    return (f"Corrélation entre {x} et {y} : r = {r:.3f} "
            f"(relation {strength} {sense}, sur n = {len(df)} jeux).")


# ════════════════════════════════════════════════════════════════════════════
#  OUTIL 5 — describe_data
# ════════════════════════════════════════════════════════════════════════════
@tool
def describe_data(column: str) -> str:
    """Statistiques descriptives d'une colonne (numérique ou catégorielle).

    Args:
        column: Colonne à décrire (ex. 'metacritic', 'genre', 'éditeur').
    """
    col = _resolve(_clean(column), ALL_FRIENDLY)
    if not col:
        return (f"Colonne '{column}' inconnue.\n{_metric_help()}\n{_category_help()}")
    df = dl.get_merged()
    s = df[col].dropna()
    if s.empty:
        return f"Aucune donnée pour '{column}'."
    if pd.api.types.is_numeric_dtype(s):
        return (f"Stats — {column} (n={len(s)}) :\n"
                f"  min={s.min():.2f} | max={s.max():.2f} | "
                f"moyenne={s.mean():.2f} | médiane={s.median():.2f} | écart-type={s.std():.2f}")
    vc = s.value_counts().head(10)
    return f"Répartition — {column} (top 10) :\n" + vc.to_string()


# ════════════════════════════════════════════════════════════════════════════
#  OUTIL 6 — plot_chart
# ════════════════════════════════════════════════════════════════════════════
@tool
def plot_chart(kind: str, x: str, y: str = "", genre: str = "", title: str = "",
               x_min: str = "", x_max: str = "", y_min: str = "", y_max: str = "") -> str:
    """Génère un graphique Plotly et le sauvegarde en HTML dans assets/.

    Args:
        kind: Type de graphique — 'bar', 'scatter', 'hist', 'pie', 'line' ou
              'heatmap' (carte de densité entre 2 variables ; sans y = matrice
              de corrélation de toutes les métriques).
        x: Variable en abscisse (ex. 'genre', 'mode' (multijoueur/solo), 'éditeur',
           'metacritic', 'année de sortie').
        y: Variable en ordonnée pour 'bar'/'scatter'/'line'/'heatmap' (ex. 'heures regardées').
        genre: Filtre optionnel sur un genre, ou 'evolution' pour comparer les
               genres dans le temps (utilise les données mensuelles).
        title: Titre du graphique.
        x_min, x_max: bornes pour ne garder que les jeux dont x est dans l'intervalle.
        y_min, y_max: bornes pour y. Ex. plafonner les heures à 1 milliard -> y_max=1000000000.
    """
    kind = kind.lower().strip()
    genre, y = _clean(genre), _clean(y)
    import plotly.express as px  # import paresseux : plot_chart est le seul à en avoir besoin
    df = dl.get_merged()
    config.ASSETS.mkdir(parents=True, exist_ok=True)
    title = title or f"{kind} {x} {y}".strip()

    try:
        # Cas spécial : évolution temporelle des genres (Q6) -> données mensuelles
        if kind == "line" and (genre == "evolution" or _norm(x) in ("année de sortie", "year", "annee")):
            mon = dl.get_twitch_monthly()
            mon["period"] = mon["year"].astype(str) + "-" + mon["month"].astype(str).str.zfill(2)
            ts = mon.groupby(["year", "primary_genre"])["hours_watched"].sum().reset_index()
            top_genres = ts.groupby("primary_genre")["hours_watched"].sum().nlargest(5).index
            ts = ts[ts["primary_genre"].isin(top_genres)]
            fig = px.line(ts, x="year", y="hours_watched", color="primary_genre",
                          markers=True, title=title or "Évolution des genres sur Twitch")
        else:
            cx = _resolve(x, ALL_FRIENDLY)
            if not cx:
                return (f"Variable x = '{x}' inconnue.\n{_metric_help()}\n{_category_help()}")
            cy = _resolve(y, METRICS) if y else None
            if y and not cy:
                return f"Variable y = '{y}' inconnue. {_metric_help()}"
            if genre and genre != "evolution":
                df = df[df["genres"].fillna("").str.contains(genre, case=False)]

            # bornes de zoom (avec redirection d'axe si le LLM se trompe d'axe)
            df = _apply_bounds(df, cx, cy, x_min, x_max, y_min, y_max)

            if kind == "scatter":
                if not cy:
                    return ("Un nuage de points a besoin de x ET y. "
                            f"Précise la variable y (ex. 'heures regardées'). {_metric_help()}")
                d = df[df["on_twitch"]].dropna(subset=[cx, cy])
                fig = px.scatter(d, x=cx, y=cy, hover_name="title", title=title)
            elif kind == "hist":
                fig = px.histogram(df.dropna(subset=[cx]), x=cx, title=title)
            elif kind == "pie":
                if cy:  # part d'une métrique par catégorie (ex. heures par mode)
                    base = df
                    if cy in ("hours_watched_total", "peak_viewers_max", "avg_viewers_mean",
                              "streamers_mean", "months_on_chart"):
                        base = df[df["on_twitch"]]   # métriques Twitch -> jeux concernés
                    d = base.dropna(subset=[cx, cy])
                    agg = d.groupby(cx)[cy].sum().reset_index()
                    fig = px.pie(agg, names=cx, values=cy, title=title)
                else:   # simple décompte des jeux par catégorie
                    vc = df[cx].dropna().value_counts().head(10).reset_index()
                    vc.columns = [cx, "count"]
                    fig = px.pie(vc, names=cx, values="count", title=title)
            elif kind == "bar":
                if cy:  # agrégation d'une métrique par catégorie
                    d = df.dropna(subset=[cy])
                    agg = d.groupby(cx)[cy].sum().sort_values(ascending=False).head(15).reset_index()
                    fig = px.bar(agg, x=cx, y=cy, title=title)
                else:   # simple décompte
                    vc = df[cx].dropna().value_counts().head(15).reset_index()
                    vc.columns = [cx, "count"]
                    fig = px.bar(vc, x=cx, y="count", title=title)
            elif kind in ("heatmap", "density", "carte de chaleur"):
                if cy:  # carte de densité 2D entre deux variables numériques
                    base = df[df["on_twitch"]] if cy in _TWITCH_METRICS or cx in _TWITCH_METRICS else df
                    d = base.dropna(subset=[cx, cy])
                    if len(d) < 3:
                        return "Pas assez de données communes pour cette heatmap."
                    fig = px.density_heatmap(d, x=cx, y=cy, nbinsx=20, nbinsy=20,
                                             color_continuous_scale="Purples", title=title)
                else:  # matrice de corrélation des principales métriques
                    metrics = ["metacritic", "user_rating", "playtime", "popularity",
                               "engagement", "library_count", "hours_watched_total",
                               "peak_viewers_max", "avg_viewers_mean", "months_on_chart"]
                    d = df[df["on_twitch"]][[m for m in metrics if m in df.columns]].dropna()
                    corr = d.corr().round(2)
                    fig = px.imshow(corr, text_auto=True, aspect="auto", zmin=-1, zmax=1,
                                    color_continuous_scale="RdBu",
                                    title=title or "Matrice de corrélation des métriques")
            else:
                return ("Type '{}' non supporté. Utilise : bar, scatter, hist, pie, "
                        "line, heatmap.".format(kind))
    except KeyError as e:
        return f"Colonne {e} introuvable pour ce graphique. {_metric_help()} {_category_help()}"

    safe = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_") or kind
    path = config.ASSETS / f"chart_{safe}.html"
    fig.write_html(path)
    return f"Graphique sauvegardé : {path}"


# Liste exposée à l'agent (étape 3B)
ALL_TOOLS = [search_games, top_n, twitch_stats, correlate, describe_data, plot_chart]
