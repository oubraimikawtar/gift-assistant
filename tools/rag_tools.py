# ============================================================
# FICHIER : tools/rag_tools.py
#
# POURQUOI ce fichier existe ?
#   C'est ici qu'on fait le RAG (Retrieval-Augmented Generation).
#   RAG = on cherche dans une base de donnees des informations
#   pertinentes, et on les donne au modele pour qu'il reponde mieux.
#
# COMMENT ca marche ?
#   1. On charge un fichier texte (ex: gifts_men.txt)
#   2. On le decoupe en petits morceaux
#   3. On les stocke dans ChromaDB (une base de donnees vectorielle)
#   4. Quand on cherche quelque chose, ChromaDB trouve les morceaux
#      les plus proches de la question
#
# MULTI-CORPUS = on a 3 bases separees : hommes, femmes, enfants
#   L'agent choisit quelle base interroger selon le profil detecte.
# ============================================================

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_ollama import OllamaEmbeddings


def creer_base_vectorielle(chemin_fichier, nom_collection):
    # Etape 1 : charger le fichier texte
    loader = TextLoader(chemin_fichier, encoding="utf-8")
    documents = loader.load()

    # Etape 2 : decouper le texte en petits morceaux de 300 caracteres
    splitter = CharacterTextSplitter(chunk_size=300, chunk_overlap=50)
    morceaux = splitter.split_documents(documents)

    # Etape 3 : creer les embeddings (transformer le texte en nombres)
    # pour que ChromaDB puisse faire des recherches intelligentes
    embeddings = OllamaEmbeddings(
        model="llama3.2",
        base_url="http://localhost:11434"
    )

    # Etape 4 : stocker dans ChromaDB
    base = Chroma.from_documents(
        documents=morceaux,
        embedding=embeddings,
        collection_name=nom_collection
    )
    return base


def chercher_cadeaux_hommes(requete):
    # Cet outil cherche dans la base de donnees des cadeaux pour hommes
    # On l'appelle quand le profil detecte est un homme adulte
    print("   Recherche dans le corpus Hommes...")
    base = creer_base_vectorielle("data/gifts_men.txt", "hommes")
    resultats = base.similarity_search(requete, k=3)
    texte = "\n".join([doc.page_content for doc in resultats])
    return texte


def chercher_cadeaux_femmes(requete):
    # Cet outil cherche dans la base de donnees des cadeaux pour femmes
    # On l'appelle quand le profil detecte est une femme adulte
    print("   Recherche dans le corpus Femmes...")
    base = creer_base_vectorielle("data/gifts_women.txt", "femmes")
    resultats = base.similarity_search(requete, k=3)
    texte = "\n".join([doc.page_content for doc in resultats])
    return texte


def chercher_cadeaux_enfants(requete):
    # Cet outil cherche dans la base de donnees des cadeaux pour enfants
    # On l'appelle quand la personne est un enfant ou un ado
    print("   Recherche dans le corpus Enfants...")
    base = creer_base_vectorielle("data/gifts_kids.txt", "enfants")
    resultats = base.similarity_search(requete, k=3)
    texte = "\n".join([doc.page_content for doc in resultats])
    return texte


def chercher_tous_cadeaux(requete):
    # Cet outil cherche dans LES 3 bases en meme temps
    # On l'appelle quand le genre est inconnu
    # C'est le "multi-retrieval parallele" du cours
    print("   Recherche dans tous les corpus (multi-retrieval)...")
    hommes = chercher_cadeaux_hommes(requete)
    femmes = chercher_cadeaux_femmes(requete)
    enfants = chercher_cadeaux_enfants(requete)
    return f"HOMMES:\n{hommes}\n\nFEMMES:\n{femmes}\n\nENFANTS:\n{enfants}"
