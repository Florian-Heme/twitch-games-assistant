"""
Chargement, nettoyage et jointure des deux datasets.

Pipeline (sera finalisé à l'ÉTAPE 2, une fois les schémas réels connus) :
    1. load_games()   : lit le CSV "Ultimate Games", normalise les types
    2. load_twitch()  : lit le CSV "Top Games on Twitch", agrège par jeu
    3. fuzzy_merge()  : apparie les titres (rapidfuzz) et joint les deux tables
    4. build_merged() : orchestre 1->3 et écrit data/processed/merged.csv

Le reste du projet (tools, agent) ne lit QUE le dataset joint via get_merged().
"""

from functools import lru_cache

import pandas as pd

import config


# ── Normalisation des titres (clé de jointure) ───────────────────────────────
def normalize_title(title: str) -> str:
    """Minuscule, sans ponctuation ni espaces superflus — pour comparer 2 titres.

    Exemple : "The Witcher 3: Wild Hunt"  ->  "the witcher 3 wild hunt"
    À enrichir à l'étape 2 (chiffres romains, éditions « GOTY », etc.).
    """
    import re
    t = str(title).lower().strip()
    t = re.sub(r"[^a-z0-9 ]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


# ── Chargement (TODO étape 2 : adapter aux vrais noms/format) ─────────────────
def load_games() -> pd.DataFrame:
    raise NotImplementedError("À implémenter à l'étape 2 (schéma games connu).")


def load_twitch() -> pd.DataFrame:
    raise NotImplementedError("À implémenter à l'étape 2 (schéma twitch connu).")


def fuzzy_merge(games: pd.DataFrame, twitch: pd.DataFrame) -> pd.DataFrame:
    """Apparie les titres avec rapidfuzz (seuil config.FUZZY_THRESHOLD)."""
    raise NotImplementedError("À implémenter à l'étape 2.")


def build_merged() -> pd.DataFrame:
    """Construit et sauvegarde le dataset joint dans data/processed/merged.csv."""
    raise NotImplementedError("À implémenter à l'étape 2.")


@lru_cache(maxsize=1)
def get_merged() -> pd.DataFrame:
    """Renvoie le dataset joint (le construit au premier appel, puis le cache)."""
    if config.MERGED_CSV.exists():
        return pd.read_csv(config.MERGED_CSV)
    return build_merged()
