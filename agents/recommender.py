# ============================================================
# FICHIER : agents/recommender.py
#
# POURQUOI ce fichier existe ?
#   C'est l'agent final qui genere les vraies recommandations.
#   Il recoit deux choses :
#     1. Le profil de la personne (extrait par le Profiler)
#     2. Les donnees trouvees dans la base (extraites par le Retriever)
#   Et il les combine pour generer 3 recommandations personnalisees.
#
# C'est ici que le modele LLM fait vraiment le travail intelligent :
#   il lit le profil, lit les suggestions RAG, et ecrit des
#   recommandations adaptees a la personne.
# ============================================================

from config.llm_config import get_llm


def charger_prompt():
    with open("prompts/recommender.txt", "r", encoding="utf-8") as f:
        return f.read()


def generer_recommandations(profil, suggestions_rag):
    print("\n[Recommender Agent] Generation des recommandations...")

    llm = get_llm()
    prompt_systeme = charger_prompt()

    # On prepare le contexte complet pour le modele
    # Il a besoin du profil ET des suggestions de la base de donnees
    contexte = f"""
PROFIL DE LA PERSONNE :
- Genre   : {profil.get('genre', 'inconnu')}
- Age     : {profil.get('age', 'adulte')}
- Budget  : {profil.get('budget', 'moyen')}
- Interets: {', '.join(profil.get('interets', [])) or 'non precise'}
- Occasion: {profil.get('occasion', 'cadeau')}

SUGGESTIONS TROUVEES DANS LA BASE DE DONNEES :
{suggestions_rag}

Genere 3 recommandations de cadeaux en dirhams marocains (DH).
"""

    messages = [
        ("system", prompt_systeme),
        ("human", contexte)
    ]

    reponse = llm.invoke(messages)
    print("[Recommender Agent] Recommandations generees")
    return reponse.content
