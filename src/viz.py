"""
Constructeurs de graphiques Plotly pour le tableau de bord Streamlit.

Ces fonctions renvoient des figures Plotly prêtes à afficher (st.plotly_chart),
calculées directement à partir du dataset joint — sans passer par l'agent.
Elles illustrent les questions métier du projet.
"""

from __future__ import annotations

import plotly.express as px

from src import data_loader as dl

# Palette sobre, lisible sur fond clair comme sombre
_SEQ = px.colors.qualitative.Set2


def fig_hours_by_genre(top: int = 10):
    """Q1 — heures regardées (total) par genre principal."""
    df = dl.get_merged()
    df = df[df["on_twitch"]].dropna(subset=["primary_genre", "hours_watched_total"])
    agg = (df.groupby("primary_genre")["hours_watched_total"].sum()
             .sort_values(ascending=False).head(top).reset_index())
    agg["Md heures"] = (agg["hours_watched_total"] / 1e9).round(2)
    fig = px.bar(agg, x="primary_genre", y="Md heures", color="primary_genre",
                 color_discrete_sequence=_SEQ,
                 title="Q1 — Heures regardées sur Twitch par genre (en milliards)")
    fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Milliards d'heures")
    return fig


def fig_metacritic_vs_viewers():
    """Q2 — nuage de points note Metacritic vs pic de viewers."""
    df = dl.get_merged()
    df = df[df["on_twitch"]].dropna(subset=["metacritic", "peak_viewers_max"])
    r = df["metacritic"].corr(df["peak_viewers_max"])
    fig = px.scatter(df, x="metacritic", y="peak_viewers_max",
                     hover_name="title", color="primary_genre",
                     color_discrete_sequence=_SEQ, opacity=0.7,
                     title=f"Q2 — Metacritic vs pic de viewers (r = {r:.3f}, n = {len(df)})")
    fig.update_layout(xaxis_title="Note Metacritic", yaxis_title="Pic de viewers")
    return fig


def fig_top_publishers(top: int = 10):
    """Q3 — éditeurs dominant Twitch (heures regardées cumulées)."""
    df = dl.get_merged()
    df = df[df["on_twitch"]].dropna(subset=["publisher", "hours_watched_total"])
    agg = (df.groupby("publisher")["hours_watched_total"].sum()
             .sort_values(ascending=False).head(top).reset_index())
    agg["Md heures"] = (agg["hours_watched_total"] / 1e9).round(2)
    fig = px.bar(agg, x="Md heures", y="publisher", orientation="h",
                 color_discrete_sequence=_SEQ,
                 title="Q3 — Éditeurs les plus regardés sur Twitch (en milliards d'heures)")
    fig.update_layout(yaxis_title="", xaxis_title="Milliards d'heures",
                      yaxis={"categoryorder": "total ascending"})
    return fig


def fig_playtime_vs_longevity():
    """Q4 — temps de jeu vs longévité au classement Twitch."""
    import numpy as np

    df = dl.get_merged()
    df = df[df["on_twitch"]].dropna(subset=["playtime", "months_on_chart"])
    r = df["playtime"].corr(df["months_on_chart"])
    fig = px.scatter(df, x="playtime", y="months_on_chart", hover_name="title",
                     color_discrete_sequence=_SEQ, opacity=0.6,
                     title=f"Q4 — Temps de jeu vs mois au classement (r = {r:.3f})")
    # droite de tendance calculée à la main (évite la dépendance statsmodels)
    if len(df) > 5:
        a, b = np.polyfit(df["playtime"], df["months_on_chart"], 1)
        xs = np.linspace(df["playtime"].min(), df["playtime"].max(), 50)
        fig.add_scatter(x=xs, y=a * xs + b, mode="lines", name="Tendance",
                        line=dict(dash="dash", color="#888"))
    fig.update_layout(xaxis_title="Temps de jeu moyen (h)", yaxis_title="Mois dans le top")
    return fig


def fig_genre_evolution(genres=("Shooter", "RPG", "Action")):
    """Q6 — évolution des heures regardées par genre dans le temps."""
    mon = dl.get_twitch_monthly()
    ts = (mon.groupby(["year", "primary_genre"])["hours_watched"].sum().reset_index())
    if genres:
        ts = ts[ts["primary_genre"].isin(genres)]
    ts["Md heures"] = (ts["hours_watched"] / 1e9).round(3)
    fig = px.line(ts, x="year", y="Md heures", color="primary_genre", markers=True,
                  color_discrete_sequence=_SEQ,
                  title="Q6 — Évolution des heures regardées par genre")
    fig.update_layout(xaxis_title="Année", yaxis_title="Milliards d'heures",
                      legend_title="Genre")
    return fig


def fig_metacritic_distribution():
    """Distribution des notes Metacritic (contexte qualité)."""
    df = dl.get_merged().dropna(subset=["metacritic"])
    fig = px.histogram(df, x="metacritic", nbins=20, color_discrete_sequence=_SEQ,
                       title="Distribution des notes Metacritic")
    fig.update_layout(xaxis_title="Note Metacritic", yaxis_title="Nombre de jeux")
    return fig
