# ============================================================
# FICHIER : graph/workflow.py
#
# POURQUOI ce fichier existe ?
#   C'est le fichier le plus important du projet.
#   Il definit le GRAPHE LANGGRAPH : c'est un schema qui montre
#   comment les agents se connectent et dans quel ordre ils travaillent.
#
# C'EST QUOI LANGGRAPH ?
#   LangGraph est une bibliotheque qui permet de creer des workflows
#   sous forme de graphe (des noeuds relies par des fleches).
#   Chaque noeud = un agent ou une etape.
#   Chaque fleche = "apres cet agent, vas vers cet autre agent".
#
# LE GRAPHE DE CE PROJET :
#   [profiler] --> [retriever] --> [recommender] --> [human_review]
#                                                        |
#                                              oui : [fin]
#                                              non : retour a [profiler]
#
# C'EST QUOI LE "ETAT" (GiftState) ?
#   C'est une sorte de "cahier de notes" partage entre tous les noeuds.
#   Chaque noeud peut lire ce que les precedents ont ecrit,
#   et ecrire ses propres resultats pour les suivants.
#
# C'EST QUOI LE HUMAN-IN-THE-LOOP ?
#   C'est un point d'arret ou le systeme attend que l'humain
#   valide ou corrige avant de continuer. Ca garantit la fiabilite.
# ============================================================

from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END
from agents.profiler import analyser_profil
from agents.retriever import recuperer_suggestions
from agents.recommender import generer_recommandations


# L'etat partage entre tous les noeuds
# C'est un dictionnaire avec des types precis
class GiftState(TypedDict):
    description      : str            # Ce que l'utilisateur a tape
    profil           : Optional[dict] # Resultat du Profiler Agent
    donnees_rag      : Optional[str]  # Resultat du Retriever Agent
    recommandations  : Optional[str]  # Resultat du Recommender Agent
    valide_par_humain: Optional[bool] # Est-ce que l'humain a valide ?
    resultat_final   : Optional[str]  # Le texte final a afficher


# ---- NOEUD 1 : Profiler ----
def noeud_profiler(etat):
    # Ce noeud lit la description et extrait le profil
    profil = analyser_profil(etat["description"])
    # Il retourne l'etat mis a jour avec le profil
    return {**etat, "profil": profil}


# ---- NOEUD 2 : Retriever ----
def noeud_retriever(etat):
    # Ce noeud lit le profil et cherche dans la base RAG
    donnees = recuperer_suggestions(etat["profil"])
    return {**etat, "donnees_rag": donnees}


# ---- NOEUD 3 : Recommender ----
def noeud_recommender(etat):
    # Ce noeud genere les 3 recommandations finales
    recommandations = generer_recommandations(etat["profil"], etat["donnees_rag"])
    return {**etat, "recommandations": recommandations}


# ---- NOEUD 4 : Human-in-the-Loop ----
def noeud_validation_humaine(etat):
    # Ce noeud est special : il ARRETE le systeme et attend l'humain.
    # L'humain lit les recommandations et decide quoi faire.

    print("\n" + "=" * 50)
    print("POINT DE CONTROLE HUMAIN")
    print("=" * 50)
    print("\nVoici les recommandations generees :\n")
    print(etat["recommandations"])
    print("\nProfil detecte :", etat["profil"])
    print("-" * 50)
    print("\nQue voulez-vous faire ?")
    print("  1 - Valider ces recommandations")
    print("  2 - Recommencer avec une nouvelle description")
    print("  3 - Ajouter une precision et recommencer")

    while True:
        choix = input("\nVotre choix (1 / 2 / 3) : ").strip()

        if choix == "1":
            # L'humain valide : on prepare le resultat final
            resultat = (
                "\n" + "=" * 50 +
                "\n  VOS RECOMMANDATIONS FINALES\n" +
                "=" * 50 +
                "\n\n" + etat["recommandations"] +
                "\n\n" + "-" * 50 +
                "\nProfil : " + str(etat["profil"]) +
                "\n" + "=" * 50
            )
            return {**etat, "valide_par_humain": True, "resultat_final": resultat}

        elif choix == "2":
            # L'humain veut recommencer : on remet tout a zero
            nouvelle_desc = input("Entrez une nouvelle description : ").strip()
            return {
                **etat,
                "description"      : nouvelle_desc,
                "profil"           : None,
                "donnees_rag"      : None,
                "recommandations"  : None,
                "valide_par_humain": False,
                "resultat_final"   : None
            }

        elif choix == "3":
            # L'humain ajoute une precision : on complete la description
            precision = input("Entrez votre precision : ").strip()
            nouvelle_desc = etat["description"] + ". Precision : " + precision
            return {
                **etat,
                "description"      : nouvelle_desc,
                "profil"           : None,
                "donnees_rag"      : None,
                "recommandations"  : None,
                "valide_par_humain": False,
                "resultat_final"   : None
            }

        else:
            print("Choix invalide, tapez 1, 2 ou 3.")


# ---- NOEUD 5 : Fin ----
def noeud_fin(etat):
    # Ce noeud affiche le resultat final
    print(etat.get("resultat_final", "Termine."))
    return etat


# ---- CONDITION : apres la validation humaine, ou aller ? ----
def continuer_ou_recommencer(etat):
    if etat.get("valide_par_humain"):
        return "fin"       # L'humain a valide : on termine
    else:
        return "profiler"  # L'humain veut corriger : on recommence


# ---- CONSTRUCTION DU GRAPHE ----
def construire_graphe():
    graphe = StateGraph(GiftState)

    # On ajoute les noeuds (les etapes)
    graphe.add_node("profiler"           , noeud_profiler)
    graphe.add_node("retriever"          , noeud_retriever)
    graphe.add_node("recommender"        , noeud_recommender)
    graphe.add_node("validation_humaine" , noeud_validation_humaine)
    graphe.add_node("fin"                , noeud_fin)

    # On definit par ou ca commence
    graphe.set_entry_point("profiler")

    # On connecte les noeuds avec des fleches simples
    graphe.add_edge("profiler"   , "retriever")
    graphe.add_edge("retriever"  , "recommender")
    graphe.add_edge("recommender", "validation_humaine")

    # Fleche conditionnelle apres la validation humaine
    graphe.add_conditional_edges(
        "validation_humaine",
        continuer_ou_recommencer,
        {
            "fin"     : "fin",
            "profiler": "profiler"
        }
    )

    graphe.add_edge("fin", END)

    return graphe.compile()


# ---- FONCTION PRINCIPALE ----
def lancer_assistant():
    print("\n" + "=" * 50)
    print("  ASSISTANT CADEAUX - Kawtar Oubraimi")
    print("=" * 50)
    print("\nDecrivez la personne pour qui vous cherchez un cadeau.")
    print("Exemple : Mon frere de 22 ans qui aime le sport, budget 500 DH")

    description = input("\nVotre description : ").strip()

    if not description:
        description = "Un ami adulte qui aime la technologie, budget moyen"
        print("Description par defaut utilisee.")

    # Etat initial du graphe
    etat_initial = GiftState(
        description      = description,
        profil           = None,
        donnees_rag      = None,
        recommandations  = None,
        valide_par_humain= None,
        resultat_final   = None
    )

    # On construit et on lance le graphe
    app = construire_graphe()
    print("\nLancement du systeme multi-agent...\n")
    app.invoke(etat_initial)

    print("\nMerci d'avoir utilise l'Assistant Cadeaux !")
