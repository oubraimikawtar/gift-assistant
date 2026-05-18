# ============================================================
# FICHIER : config/llm_config.py
#
# POURQUOI ce fichier existe ?
#   On a besoin d'un "cerveau" (un modele d'intelligence artificielle)
#   pour que les agents puissent reflechir et generer du texte.
#   Ce fichier prepare ce cerveau.
#
# QUEL modele on utilise ?
#   Ollama avec llama3.2. C'est un modele qui tourne sur ton PC,
#   donc c'est GRATUIT et tu n'as pas besoin d'internet.
#
# COMMENT ca marche ?
#   Tu appelles la fonction get_llm() dans les autres fichiers
#   et elle te retourne le modele pret a utiliser.
# ============================================================

from langchain_ollama import ChatOllama

def get_llm():
    llm = ChatOllama(
        model="llama3.2",         # le nom du modele installe dans Ollama
        temperature=0.3,          # 0 = reponses precises, 1 = reponses creatives
        base_url="http://localhost:11434"  # adresse d'Ollama sur ton PC
    )
    return llm
