"""
Interface Streamlit de l'assistant Jeux vidéo ↔ Twitch.

Deux onglets :
  • 💬 Assistant      — chat avec l'agent ReAct (réponses + graphiques en ligne)
  • 📊 Tableau de bord — visualisations clés des 6 questions métier

Lancement :
    python -m streamlit run app.py
(Ollama doit tourner : `ollama serve` et `ollama pull llama3.2`.)
"""

from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

import config
from src import data_loader as dl
from src import viz

st.set_page_config(page_title="Assistant Jeux ↔ Twitch", page_icon="🎮", layout="wide")


# ── Ressources mises en cache ────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def load_merged():
    return dl.get_merged()


@st.cache_resource(show_spinner="Connexion à Ollama et construction de l'agent…")
def get_agent():
    """Construit l'agent une seule fois. Lève une exception si Ollama est injoignable."""
    from src.agent import build_agent
    return build_agent()


def _chart_path_from_steps(steps) -> str | None:
    """Récupère le chemin du graphique si plot_chart a été utilisé."""
    for s in steps:
        res = s.get("result", "")
        if s.get("tool") == "plot_chart" and "sauvegardé" in res:
            return res.split("sauvegardé :", 1)[-1].strip()
    return None


def _render_chart(path: str):
    p = Path(path)
    if p.exists():
        components.html(p.read_text(encoding="utf-8"), height=480, scrolling=True)
    else:
        st.warning(f"Graphique introuvable : {path}")


# ── En-tête ──────────────────────────────────────────────────────────────────
st.title("🎮 Assistant Jeux vidéo ↔ Twitch")
st.caption("Explorez les corrélations entre les caractéristiques des jeux et leur "
           "popularité sur Twitch — en langage naturel, 100 % en local.")

# ── Barre latérale ───────────────────────────────────────────────────────────
EXAMPLES = [
    "Quels genres génèrent le plus d'heures regardées sur Twitch ?",
    "Y a-t-il une corrélation entre la note Metacritic et le pic de viewers ?",
    "Quels éditeurs dominent le plus sur Twitch ?",
    "Donne les stats Twitch du jeu Elden Ring.",
    "Quels jeux sont très bien notés mais peu streamés ?",
    "Génère un graphique en barres des heures regardées par genre.",
]

with st.sidebar:
    st.header("À propos")
    st.write("Agent ReAct local (Ollama · "
             f"`{config.OLLAMA_MODEL}`) outillé pour interroger les données.")
    try:
        _m = load_merged()
        st.metric("Jeux dans le dataset", f"{len(_m):,}".replace(",", " "))
        st.metric("Jeux présents sur Twitch", f"{int(_m['on_twitch'].sum()):,}".replace(",", " "))
    except Exception as e:
        st.error(f"Données indisponibles : {e}\nLance d'abord `python -m src.data_loader`.")

    st.divider()
    st.subheader("Questions d'exemple")
    for i, ex in enumerate(EXAMPLES):
        if st.button(ex, key=f"ex_{i}", use_container_width=True):
            st.session_state.pending_q = ex
    st.divider()
    st.caption("Stack : LangGraph · Pandas · Plotly · Streamlit · Ollama")


# ── Onglets ──────────────────────────────────────────────────────────────────
tab_chat, tab_dash = st.tabs(["💬 Assistant", "📊 Tableau de bord"])

# ════════════════════════════════════════════════════════════════════════════
#  ONGLET CHAT
# ════════════════════════════════════════════════════════════════════════════
with tab_chat:
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Pense-bête : noms exploitables dans les questions
    from src.tools import FIELD_REFERENCE
    with st.expander("📖 Sur quoi puis-je vous renseigner ? (noms à utiliser dans vos questions)"):
        st.caption("Vous pouvez employer ces termes (ou des variantes proches) dans vos questions. "
                   "Exemple : « heures regardées par décennie » ou « corrélation engagement / bibliothèques ».")
        cols = st.columns(len(FIELD_REFERENCE))
        for col, (group, labels) in zip(cols, FIELD_REFERENCE.items()):
            with col:
                st.markdown(f"**{group}**")
                st.markdown("\n".join(f"- {lab}" for lab in labels))

    # rejoue l'historique
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("steps"):
                with st.expander("🔍 Étapes du raisonnement (ReAct)"):
                    for s in msg["steps"]:
                        st.markdown(f"**▶ {s.get('tool')}** `{s.get('args', {})}`")
                        st.code(s.get("result", ""), language="text")
            if msg.get("chart"):
                _render_chart(msg["chart"])

    # nouvelle question (saisie ou bouton d'exemple)
    typed = st.chat_input("Posez votre question sur les jeux et Twitch…")
    prompt = typed or st.session_state.pop("pending_q", None)

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            try:
                agent = get_agent()
            except Exception as e:
                err = (f"⚠️ Impossible de joindre Ollama ({e}).\n\n"
                       f"Vérifie que le service tourne (`ollama serve`) et que le modèle "
                       f"`{config.OLLAMA_MODEL}` est installé (`ollama pull {config.OLLAMA_MODEL}`).")
                st.markdown(err)
                st.session_state.messages.append({"role": "assistant", "content": err})
            else:
                with st.spinner("L'agent réfléchit…"):
                    from src.agent import ask
                    result = ask(agent, prompt, thread_id="streamlit", verbose=False)
                answer = result["answer"] or "(pas de réponse)"
                chart = _chart_path_from_steps(result["steps"])
                st.markdown(answer)
                if result["steps"]:
                    with st.expander("🔍 Étapes du raisonnement (ReAct)"):
                        for s in result["steps"]:
                            st.markdown(f"**▶ {s.get('tool')}** `{s.get('args', {})}`")
                            st.code(s.get("result", ""), language="text")
                if chart:
                    _render_chart(chart)
                st.session_state.messages.append({
                    "role": "assistant", "content": answer,
                    "steps": result["steps"], "chart": chart,
                })

# ════════════════════════════════════════════════════════════════════════════
#  ONGLET TABLEAU DE BORD
# ════════════════════════════════════════════════════════════════════════════
with tab_dash:
    st.subheader("Visualisations clés")
    st.caption("Calculées directement sur les données (sans l'agent).")

    def _safe_chart(builder, label):
        """Affiche un graphique ; en cas d'erreur, n'impacte pas les autres."""
        try:
            st.plotly_chart(builder(), use_container_width=True)
        except Exception as e:
            st.warning(f"« {label} » indisponible : {e}")

    charts_left = [
        (viz.fig_hours_by_genre, "Q1 — Heures par genre"),
        (viz.fig_top_publishers, "Q3 — Éditeurs"),
        (viz.fig_metacritic_distribution, "Distribution Metacritic"),
    ]
    charts_right = [
        (viz.fig_metacritic_vs_viewers, "Q2 — Metacritic vs viewers"),
        (viz.fig_playtime_vs_longevity, "Q4 — Temps de jeu vs longévité"),
        (viz.fig_genre_evolution, "Q6 — Évolution des genres"),
    ]
    c1, c2 = st.columns(2)
    with c1:
        for builder, label in charts_left:
            _safe_chart(builder, label)
    with c2:
        for builder, label in charts_right:
            _safe_chart(builder, label)
