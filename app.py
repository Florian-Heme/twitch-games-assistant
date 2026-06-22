"""
Interface Streamlit de l'assistant.

ÉTAPE 1 : version minimale (titre + zone de chat factice) pour valider que
l'app démarre. Le branchement réel sur l'agent arrive à l'ÉTAPE 4.

Lancement :
    python -m streamlit run app.py
"""

import streamlit as st

st.set_page_config(page_title="Assistant Jeux ↔ Twitch", page_icon="🎮", layout="wide")

st.title("🎮 Assistant Jeux vidéo ↔ Twitch")
st.caption("Explorez les corrélations entre les caractéristiques des jeux et leur popularité sur Twitch — en langage naturel.")

with st.sidebar:
    st.header("À propos")
    st.write(
        "Assistant conversationnel local (Ollama + llama3.2) basé sur un agent "
        "ReAct. Posez vos questions en français sur les jeux et Twitch."
    )
    st.divider()
    st.write("**Stack :** LangGraph · Pandas · Plotly · Streamlit · Ollama")

st.info(
    "🚧 Échafaudage en place. L'agent et les outils seront branchés aux "
    "étapes suivantes du projet.",
    icon="🧱",
)

# Aperçu de la future zone de chat
question = st.chat_input("Ex. : Quels genres génèrent le plus d'heures regardées sur Twitch ?")
if question:
    with st.chat_message("user"):
        st.write(question)
    with st.chat_message("assistant"):
        st.write("L'agent n'est pas encore branché — rendez-vous à l'étape 4 ! 🙂")
