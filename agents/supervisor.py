# ============================================================
# FICHIER : agents/supervisor.py
#
# POURQUOI ce fichier existe ?
#   C'est le "chef d'orchestre" du systeme.
#   Il ne fait pas le travail lui-meme, mais il coordonne
#   les autres agents dans le bon ordre.
#
# L'ORDRE D'ORCHESTRATION (hierarchique) :
#   Supervisor appelle Profiler  --> extrait le profil
#   Supervisor appelle Retriever --> cherche dans la base RAG
#   Supervisor appelle Recommender --> genere les recommandations
#
# POURQUOI hierarchique et pas sequentiel ?
#   Parce que le Supervisor controle et peut decider de changer
#   l'ordre si quelque chose ne va pas. Dans un systeme sequentiel,
#   les agents s'enchainent sans supervision centrale.
# ============================================================

from agents.profiler import analyser_profil
from agents.retriever import recuperer_suggestions
from agents.recommender import generer_recommandations


def orchestrer(description_utilisateur):
    print("\n" + "=" * 50)
    print("[Supervisor] Demarrage de l'orchestration")
    print("=" * 50)

    # Etape 1 : le Supervisor demande au Profiler d'analyser la description
    print("\nEtape 1 / 3 : Analyse du profil")
    profil = analyser_profil(description_utilisateur)

    # Etape 2 : le Supervisor demande au Retriever de chercher dans le RAG
    print("\nEtape 2 / 3 : Recherche RAG")
    donnees_rag = recuperer_suggestions(profil)

    # Etape 3 : le Supervisor demande au Recommender de generer les idees
    print("\nEtape 3 / 3 : Generation des recommandations")
    recommandations = generer_recommandations(profil, donnees_rag)

    print("\n[Supervisor] Orchestration terminee")

    return {
        "profil": profil,
        "recommandations": recommandations
    }
