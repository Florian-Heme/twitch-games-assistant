# 🎮 Assistant IA — Jeux vidéo ↔ Popularité Twitch

Assistant conversationnel **100 % local** qui répond, en langage naturel, à des
questions sur le lien entre les **caractéristiques des jeux vidéo** (genre, note
Metacritic, éditeur, temps de jeu…) et leur **popularité sur Twitch** (heures
regardées, viewers, rang mensuel).

Le cœur est un **agent ReAct** (LangGraph) branché sur **llama3.2** via Ollama :
il raisonne, choisit lui-même les bons outils, les exécute, observe les
résultats et formule une réponse — sans qu'aucune donnée ne quitte la machine.

> Projet du cours *Visualisation de Données*. — *Florian Heme*

---

## Données

| Dataset | Source | Volume | Période |
|---|---|---|---|
| **Ultimate Games Dataset** | Kaggle (Open Data) | ~15 000 jeux · 43 variables | 1979–2026 |
| **Top Games on Twitch** | Kaggle | ~17 000 lignes mensuelles · top 200/mois | 2016–2023 |

La jointure se fait **par nom de jeu** via du *fuzzy matching* (`rapidfuzz`), car
les titres diffèrent entre les deux sources (casse, ponctuation, éditions).

## Questions métier auxquelles l'assistant répond

1. Quels **genres** génèrent le plus d'heures regardées sur Twitch ?
2. Existe-t-il une **corrélation** entre la note Metacritic et le pic de viewers ?
3. Quels **éditeurs/développeurs** dominent à la fois les jeux et Twitch ?
4. Un jeu au **temps de jeu** long est-il streamé plus longtemps ?
5. Quels jeux **bien notés mais peu streamés** (anomalies) ?
6. Comment a évolué la popularité Twitch des **FPS vs RPG** (2016–2023) ?

## Architecture

```
Question (langage naturel)
        │
        ▼
   ┌─────────┐   Thought → Action → Observation
   │  Agent  │◄──────────────┐
   │ (llama3)│               │
   └────┬────┘               │
        │ choisit un outil   │
        ▼                    │
┌───────────────────────────┴──────────────────────────┐
│ search_games · top_n · twitch_stats · correlate ·     │
│ describe_data · plot_chart      (les 6 @tool)          │
└───────────────────────────┬──────────────────────────┘
        │ lisent le dataset joint
        ▼
   data/processed/merged.csv
        │
        ▼
   Réponse + graphiques Plotly  (interface Streamlit)
```

**Stack :** Python · LangGraph · Pandas · Plotly · Streamlit · Ollama (llama3.2)

## Installation

Prérequis : [Ollama](https://ollama.com) installé et lancé.

```bash
# 1. Modèle local
ollama pull llama3.2
ollama serve            # démarre le service sur le port 11434

# 2. Dépendances Python
python -m venv .venv && source .venv/bin/activate   # (Windows : .venv\Scripts\activate)
pip install -r requirements.txt

# 3. Données : déposer les 2 CSV Kaggle dans data/raw/
#    -> data/raw/games.csv   et   data/raw/twitch.csv
```

## Lancement

```bash
python -m streamlit run app.py
```

## Tester l'agent en ligne de commande (sans Streamlit)

Avec Ollama démarré (`ollama serve`) et le modèle présent (`ollama pull llama3.2`) :

```bash
python -m src.agent "Quels genres sont les plus regardés sur Twitch ?"
python -m src.agent            # joue une petite démo de 4 questions
```

L'agent affiche chaque étape ReAct (▶ appel d'outil, ◀ observation) puis la réponse.

## Structure du projet

```
twitch-games-assistant/
├── app.py                # interface Streamlit (chat + graphiques)
├── config.py             # modèle, chemins, mapping des colonnes
├── requirements.txt
├── data/
│   ├── raw/              # CSV Kaggle (non versionnés)
│   └── processed/        # dataset joint généré
├── src/
│   ├── data_loader.py    # chargement + nettoyage + jointure fuzzy
│   ├── tools.py          # les 6 outils de l'agent
│   └── agent.py          # LLM + agent ReAct + system prompt
└── assets/               # graphiques / dashboards générés
```

## Avancement

- [x] **Étape 1** — Échafaudage du repo (structure, config, README, git)
- [x] **Étape 2** — Chargement et jointure floue des données (77 % des jeux appariés)
- [x] **Étape 3A** — Les 6 outils de l'agent (testés sans LLM)
- [x] **Étape 3B** — L'agent ReAct (Ollama + mémoire + system prompt)
- [x] **Étape 4** — Interface Streamlit (chat + graphiques en ligne + tableau de bord)
- [x] **Étape 5** — Support de présentation (`presentation/Soutenance_Twitch_Games.pptx`)
