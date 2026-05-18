# ============================================================
# FICHIER : main.py
#
# POURQUOI ce fichier existe ?
#   C'est le fichier de depart. Quand tu tapes "python main.py"
#   dans le terminal, Python commence par ce fichier.
#   Il fait une seule chose : lancer l'assistant.
# ============================================================

from graph.workflow import lancer_assistant

if __name__ == "__main__":
    lancer_assistant()
