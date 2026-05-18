# ============================================================
# FICHIER : agents/profiler.py
#
# POURQUOI ce fichier existe ?
#   Quand l'utilisateur ecrit "mon frere de 25 ans qui aime le sport",
#   le systeme ne comprend pas directement ce texte.
#   Le Profiler Agent analyse ce texte et extrait les informations
#   importantes sous forme de JSON (un format structure).
#
# CE QUE CET AGENT FAIT :
#   Entree  : "mon frere de 25 ans qui aime le sport, budget 400 DH"
#   Sortie  : {"genre": "homme", "age": "adulte", "budget": "moyen",
#              "interets": ["sport"], "occasion": "cadeau"}
#
# COMMENT ca marche ?
#   On envoie la description au modele LLM avec un prompt special
#   qui lui dit de repondre uniquement en JSON.
# ============================================================

import json
from config.llm_config import get_llm


def charger_prompt():
    # On lit le fichier texte qui contient les instructions pour cet agent
    with open("prompts/profiler.txt", "r", encoding="utf-8") as f:
        return f.read()


def analyser_profil(description_utilisateur):
    print("\n[Profiler Agent] Analyse du profil en cours...")

    llm = get_llm()
    prompt_systeme = charger_prompt()

    # On prepare le message pour le modele
    # "system" = les instructions pour le modele
    # "human"  = ce que l'utilisateur a ecrit
    messages = [
        ("system", prompt_systeme),
        ("human", f"Voici la description : {description_utilisateur}")
    ]

    # On envoie au modele et on recupere la reponse
    reponse = llm.invoke(messages)
    texte_brut = reponse.content.strip()

    # On essaie de transformer la reponse en dictionnaire Python
    try:
        # Si le modele a mis des ``` autour du JSON, on les enleve
        if "```" in texte_brut:
            texte_brut = texte_brut.split("```")[1]
            if texte_brut.startswith("json"):
                texte_brut = texte_brut[4:]

        profil = json.loads(texte_brut)
        print(f"[Profiler Agent] Profil extrait : {profil}")
        return profil

    except json.JSONDecodeError:
        # Si le modele n'a pas suivi les instructions, on met des valeurs par defaut
        print("[Profiler Agent] Attention : impossible de lire le JSON, valeurs par defaut utilisees")
        return {
            "genre": "inconnu",
            "age": "adulte",
            "budget": "moyen",
            "interets": [],
            "occasion": "cadeau"
        }
