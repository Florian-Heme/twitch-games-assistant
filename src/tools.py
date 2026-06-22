"""
Les 6 outils de l'agent (les « mains »).

Chaque outil est une fonction décorée @tool (cf. séance 9) : docstring claire
avec Args, lecture du dataset joint via data_loader.get_merged(), et retour
d'une OBSERVATION textuelle courte que le LLM saura lire.

À implémenter à l'ÉTAPE 3 :
    • search_games(...)   — filtrer/rechercher des jeux (genre, éditeur, note…)
    • top_n(...)          — top N jeux selon un critère métier
    • twitch_stats(...)   — métriques Twitch d'un jeu donné
    • correlate(...)      — corrélation entre deux variables numériques
    • describe_data(...)  — stats descriptives sur un sous-ensemble
    • plot_chart(...)     — génère une visualisation Plotly (HTML)
"""

from langchain_core.tools import tool  # noqa: F401  (utilisé à l'étape 3)

# Les définitions @tool arrivent à l'étape 3.
ALL_TOOLS = []  # sera rempli avec les 6 outils
