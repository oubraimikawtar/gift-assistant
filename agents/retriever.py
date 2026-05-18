# ============================================================
# FICHIER : agents/retriever.py
#
# POURQUOI ce fichier existe ?
#   Cet agent regarde le profil extrait par le Profiler Agent
#   et decide QUELLE base de donnees interroger.
#   C'est le coeur du RAG Multi-Corpus du projet.
#
# CE QUE CET AGENT FAIT :
#   - Si genre = homme   : il cherche dans gifts_men.txt
#   - Si genre = femme   : il cherche dans gifts_women.txt
#   - Si genre = enfant  : il cherche dans gifts_kids.txt
#   - Si genre = inconnu : il cherche dans LES 3 bases (multi-retrieval)
#
# CE CHOIX s'appelle le "routing" (aiguillage).
# L'agent decide tout seul vers quelle base aller selon le profil.
# ============================================================

from tools.rag_tools import (
    chercher_cadeaux_hommes,
    chercher_cadeaux_femmes,
    chercher_cadeaux_enfants,
    chercher_tous_cadeaux
)


def recuperer_suggestions(profil):
    print("\n[Retriever Agent] Selection de la base de donnees...")

    genre = profil.get("genre", "inconnu").lower()
    age   = profil.get("age", "adulte").lower()
    interets = profil.get("interets", [])
    budget   = profil.get("budget", "moyen")

    # On construit la requete de recherche a partir du profil
    # Exemple : "sport running budget moyen"
    parties = []
    if interets:
        parties.append(" ".join(interets))
    if budget:
        parties.append(f"budget {budget}")
    requete = " ".join(parties) if parties else "cadeau general"

    # Routing : on choisit la bonne base selon le genre et l'age
    if age in ["bebe", "enfant", "ado", "adolescent"]:
        print("   Routing vers : corpus Enfants")
        suggestions = chercher_cadeaux_enfants(requete)

    elif genre in ["homme", "garcon"]:
        print("   Routing vers : corpus Hommes")
        suggestions = chercher_cadeaux_hommes(requete)

    elif genre in ["femme", "fille"]:
        print("   Routing vers : corpus Femmes")
        suggestions = chercher_cadeaux_femmes(requete)

    else:
        # Genre inconnu : on cherche dans toutes les bases
        print("   Genre inconnu, routing vers : tous les corpus")
        suggestions = chercher_tous_cadeaux(requete)

    print("[Retriever Agent] Donnees recuperees avec succes")
    return suggestions
