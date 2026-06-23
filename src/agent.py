"""
Construction de l'agent ReAct (le « cerveau ») — pattern séance 9.

    llm   = ChatOpenAI(...)                      # Ollama via API compat OpenAI
    agent = create_react_agent(llm, ALL_TOOLS,   # boucle Thought→Action→Observation
                               checkpointer=MemorySaver(), prompt=SYSTEM_PROMPT)

Le SYSTEM_PROMPT est volontairement directif : llama3.2 (3B) a tendance à
inventer des chiffres et à répondre sans appeler d'outil. On l'oblige donc à
passer par les outils et on lui interdit de fabriquer des statistiques.

Utilisation (avec Ollama démarré) :
    from src.agent import build_agent, ask
    agent = build_agent()
    print(ask(agent, "Quels genres sont les plus regardés sur Twitch ?")["answer"])

ou en ligne de commande :
    python -m src.agent "ta question ici"
    python -m src.agent            # joue une petite démo
"""

from __future__ import annotations

import config
from src.tools import ALL_TOOLS

# ── System prompt (français, très directif pour un petit modèle) ─────────────
SYSTEM_PROMPT = """Tu es un assistant d'analyse de données spécialisé dans le lien entre les jeux \
vidéo et leur popularité sur Twitch. Tu réponds en français, de façon concise.

RÈGLES ABSOLUES :
1. Pour TOUTE question chiffrée (top, corrélation, statistique, comparaison), tu DOIS appeler \
un outil. N'invente JAMAIS de chiffre, de classement ou de corrélation.
2. Base ta réponse UNIQUEMENT sur ce que l'outil renvoie. Recopie ses chiffres tels quels. \
Si l'outil ne renvoie pas l'information, dis-le — ne comble pas les trous.
3. Ne mets JAMAIS la valeur "null", "none" ou "aucun" dans un argument. Si un argument est \
inutile, laisse-le vide ("").
4. Quand la question porte sur des GENRES, des ÉDITEURS ou des DÉVELOPPEURS en général, \
utilise top_n avec group_by (group_by="genre", "éditeur" ou "développeur"). \
Quand elle porte sur les meilleurs JEUX, utilise top_n SANS group_by.
5. Après plot_chart, ta réponse est UNIQUEMENT une phrase indiquant que le graphique est \
généré, avec son chemin. N'écris AUCUN tableau, AUCUN chiffre, AUCUN HTML après un graphique.
6. Si la question est ambiguë, demande une clarification plutôt que de deviner.
7. Pour « plafonner / limiter / zoomer » une variable d'un graphique, utilise les bornes \
y_max, y_min, x_max, x_min de plot_chart (ex. plafonner les heures à 1 milliard : y_max=1000000000). \
N'invente pas d'argument 'limit'.

EXEMPLES DE CHOIX D'OUTIL :
- « Quels genres sont les plus regardés ? » -> top_n(metric="heures regardées", group_by="genre")
- « Top 10 jeux par pic de viewers » -> top_n(metric="pic de viewers", n=10)
- « Quels éditeurs dominent Twitch ? » -> top_n(metric="heures regardées", group_by="éditeur")
- « Corrélation note/viewers ? » -> correlate(x="metacritic", y="pic de viewers")
- « Stats Twitch de Minecraft » -> twitch_stats(game="Minecraft")
- « Graphique des heures par genre » -> plot_chart(kind="bar", x="genre", y="heures regardées")
- « Répartition multijoueur vs solo » -> plot_chart(kind="pie", x="mode", y="heures regardées")
- « Heatmap note utilisateur vs heures » -> plot_chart(kind="heatmap", x="note utilisateurs", y="heures regardées")

CATÉGORIES disponibles pour x : genre, mode (multijoueur/solo), décennie, style graphique, \
dimension (2D/3D), éditeur, développeur, thème, esrb, niveau de note, niveau metacritic.

OUTILS DISPONIBLES :
- search_games : filtrer des jeux (genre, éditeur, note Metacritic, tri).
- top_n : classement des meilleurs jeux OU catégories (genre/éditeur) selon une métrique.
- twitch_stats : métriques Twitch d'un jeu précis.
- correlate : corrélation entre deux variables numériques.
- describe_data : statistiques descriptives d'une colonne.
- plot_chart : générer un graphique (bar, scatter, hist, pie, line).
"""


def build_agent(with_memory: bool = True):
    """Construit et renvoie l'agent ReAct (nécessite Ollama démarré)."""
    from langchain_openai import ChatOpenAI
    # create_react_agent fonctionne toujours (déprécié mais présent jusqu'en v2).
    # On masque l'avertissement de migration LangGraph v1.0 pour garder la sortie propre.
    import warnings
    warnings.filterwarnings("ignore", message=".*create_react_agent.*")
    from langgraph.prebuilt import create_react_agent

    llm = ChatOpenAI(
        model=config.OLLAMA_MODEL,
        base_url=config.OLLAMA_BASE_URL,
        api_key=config.OLLAMA_API_KEY,
        temperature=config.TEMPERATURE,
    )
    kwargs = {"prompt": SYSTEM_PROMPT}
    if with_memory:
        from langgraph.checkpoint.memory import MemorySaver
        kwargs["checkpointer"] = MemorySaver()
    return create_react_agent(llm, ALL_TOOLS, **kwargs)


# Mots-clés indiquant qu'un outil a produit un fichier : on privilégie alors la
# sortie de l'outil (llama3.2 hallucine parfois après un plot).
_SAVED_KEYWORDS = ("sauvegardé", "Graphique sauvegardé")


def ask(agent, question: str, thread_id: str = "session", verbose: bool = True) -> dict:
    """Pose une question à l'agent, affiche les étapes, renvoie réponse + traces.

    Returns:
        dict : {"answer": str, "steps": [{"tool", "args", "result"}]}
    """
    config_run = {"configurable": {"thread_id": thread_id}}
    if verbose:
        print(f"► {question}\n" + "─" * 60)

    final, steps, last_saved = "", [], ""
    pending = {}  # mémorise les args d'un tool call en attendant son résultat

    for chunk in agent.stream({"messages": [("human", question)]}, config_run):
        if "agent" in chunk:
            msg = chunk["agent"]["messages"][0]
            if getattr(msg, "tool_calls", None):
                for tc in msg.tool_calls:
                    pending = {"tool": tc["name"], "args": tc["args"]}
                    if verbose:
                        print(f"  ▶ {tc['name']}  {tc['args']}")
            elif getattr(msg, "content", ""):
                final = msg.content
        elif "tools" in chunk:
            obs = chunk["tools"]["messages"][0].content
            steps.append({**pending, "result": obs})
            if verbose:
                print(f"  ◀ {obs[:500]}")
            if any(k in obs for k in _SAVED_KEYWORDS):
                last_saved = obs.split("\n")[0]

    # si un outil a sauvegardé un fichier, sa sortie fait foi (llama3.2 invente
    # souvent un faux tableau de chiffres APRÈS un graphique)
    if last_saved:
        final = last_saved
    if verbose:
        print("─" * 60 + f"\n✓ {final}\n")
    return {"answer": final, "steps": steps}


if __name__ == "__main__":
    import sys

    agent = build_agent()
    if len(sys.argv) > 1:
        ask(agent, " ".join(sys.argv[1:]))
    else:
        demo = [
            "Quels genres génèrent le plus d'heures regardées sur Twitch ?",
            "Y a-t-il une corrélation entre la note Metacritic et le pic de viewers ?",
            "Donne les stats Twitch du jeu The Witcher 3.",
            "Génère un graphique en barres des heures regardées par genre.",
        ]
        for q in demo:
            ask(agent, q, thread_id="demo")
