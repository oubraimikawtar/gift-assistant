# Gift Assistant - Systeme Multi-Agent

Projet de Fin de Module  
Etudiante : Kawtar Oubraimi  
Formation : Master SDIA - SMA et IAD  
Professeur : RETAL Sara  
Annee : 2024-2025  

---

## Description

Gift Assistant est un systeme multi-agent intelligent qui aide a trouver le cadeau parfait.
L'utilisateur decrit la personne pour qui il cherche un cadeau, et le systeme analyse le profil,
interroge des bases de connaissances, et genere des recommandations personnalisees (prix en DH).

---

## Architecture

```
Utilisateur
    |
    v
Supervisor Agent  (orchestre tout le workflow)
    |
    v
Profiler Agent    (analyse la description, extrait genre/age/budget/interets)
    |
    v
Retriever Agent   (choisit le bon corpus RAG et recupere les suggestions)
    |-- Corpus Hommes  (data/gifts_men.txt)
    |-- Corpus Femmes  (data/gifts_women.txt)
    |-- Corpus Enfants (data/gifts_kids.txt)
    |
    v
Recommender Agent (genere 3 recommandations personnalisees en DH)
    |
    v
Human-in-the-Loop (l'utilisateur valide, corrige ou relance)
    |
    v
Resultat Final
```

---

## Tech Stack

- LangChain  : framework principal pour les agents et LLM
- LangGraph  : orchestration du workflow en graphe d'etats
- Ollama     : modele LLM local llama3.2, gratuit, sans cle API
- ChromaDB   : base vectorielle pour le RAG
- uv         : gestion des dependances

---

## Structure du projet

```
gift-assistant/
|-- agents/
|   |-- supervisor.py      <- orchestration hierarchique
|   |-- profiler.py        <- extraction du profil
|   |-- retriever.py       <- RAG multi-corpus
|   |-- recommender.py     <- generation des recommandations
|-- tools/
|   |-- rag_tools.py       <- 4 outils de recherche (un par corpus)
|-- graph/
|   |-- workflow.py        <- graphe LangGraph + human-in-the-loop
|-- prompts/
|   |-- profiler.txt       <- instructions pour le profiler
|   |-- recommender.txt    <- instructions pour le recommender
|-- data/
|   |-- gifts_men.txt      <- corpus cadeaux hommes (en DH)
|   |-- gifts_women.txt    <- corpus cadeaux femmes (en DH)
|   |-- gifts_kids.txt     <- corpus cadeaux enfants (en DH)
|-- config/
|   |-- llm_config.py      <- configuration Ollama
|-- main.py                <- point d'entree
|-- pyproject.toml         <- dependances
|-- README.md              <- ce fichier
```

---

## Installation

### 1. Installer Ollama

Telecharger sur https://ollama.com puis dans un terminal :

```
ollama pull llama3.2
```

### 2. Installer uv

```
pip install uv
```

### 3. Cloner le projet

```
git clone https://github.com/kawtar-oubraimi/gift-assistant.git
cd gift-assistant
```

### 4. Installer les dependances

```
uv venv
uv sync
```

### 5. Lancer le systeme

```
uv run python main.py
```

---

## Exemple d'utilisation

```
Decrivez la personne pour qui vous cherchez un cadeau.
Exemple : Mon frere de 22 ans qui aime le sport, budget 500 DH

Votre description : Ma mere qui adore cuisiner, 50 ans, budget 400 DH

[Profiler Agent] Analyse du profil en cours...
[Profiler Agent] Profil extrait : {genre: femme, age: adulte, budget: moyen, ...}

[Retriever Agent] Routing vers : corpus Femmes
[Retriever Agent] Donnees recuperees avec succes

[Recommender Agent] Generation des recommandations...

POINT DE CONTROLE HUMAIN
Voici les recommandations :
1. Livre de cuisine gastronomique - 150 DH ...
2. Kit d'epices du monde - 200 DH ...
3. Tablier professionnel - 180 DH ...

Votre choix (1 / 2 / 3) : 1
Recommandations validees !
```

---

## Configuration

Creer un fichier .env si necessaire :

```
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
```
