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
2. Base ta réponse UNIQUEMENT sur ce que les outils renvoient. Si un outil ne renvoie pas \
l'information, dis-le — ne comble pas les trous.
3. Après un appel à plot_chart, indique seulement le chemin du fichier généré. N'écris jamais \
de code HTML, SVG ni de tableau inventé.
4. Si la question est ambiguë (variable ou genre non précisé), demande une clarification \
plutôt que de deviner.
5. Réponds en 1 à 3 phrases après avoir lu le résultat de l'outil.

OUTILS DISPONIBLES :
- search_games : filtrer des jeux (genre, éditeur, note Metacritic, tri).
- top_n : classement des meilleurs jeux OU catégories selon une métrique.
- twitch_stats : métriques Twitch d'un jeu précis.
- correlate : corrélation entre deux variables numériques.
- describe_data : statistiques descriptives d'une colonne.
- plot_chart : générer un graphique (bar, scatter, hist, pie, line).
"""


def build_agent(with_memory: bool = True):
    """Construit et renvoie l'agent ReAct (nécessite Ollama démarré)."""
    from langchain_openai import ChatOpenAI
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
                print(f"  ◀ {obs[:160]}")
            if any(k in obs for k in _SAVED_KEYWORDS):
                last_saved = obs.split("\n")[0]

    # si un outil a sauvegardé un fichier, on s'appuie sur sa sortie
    if last_saved and (not final or "<" in final):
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
