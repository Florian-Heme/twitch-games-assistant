"""
Construction de l'agent ReAct (le « cerveau »).

Pattern séance 9 :
    llm   = ChatOpenAI(model=..., base_url=..., api_key=..., temperature=0)
    agent = create_react_agent(llm, ALL_TOOLS, checkpointer=MemorySaver(),
                               prompt=SYSTEM_PROMPT)

Le SYSTEM_PROMPT sera très directif pour compenser la petite taille de
llama3.2 (3B) : forcer le passage par les tools, citer les noms de colonnes,
interdire l'invention de statistiques (anti-hallucination).

À implémenter à l'ÉTAPE 3.
"""

# Imports prévus :
# from langchain_openai import ChatOpenAI
# from langgraph.prebuilt import create_react_agent
# from langgraph.checkpoint.memory import MemorySaver
# import config
# from src.tools import ALL_TOOLS


def build_agent():
    """Renvoie un agent ReAct prêt à l'emploi (à implémenter étape 3)."""
    raise NotImplementedError("À implémenter à l'étape 3.")
