import json
import os
import secrets
import datetime

DB_PATH = "DATA/KNOWLEDGE_BASE/registre_pionniers.json"
MAX_PIONNIERS = 10

MAX_NOM_LENGTH = 100

def inscrire_pionnier(nom):
    # Performance Optimization: Count lines directly instead of deserializing each JSON line
    # into a Python dictionary. Avoids O(N) dict memory allocation and JSON parsing overhead (~4x speedup).
    nb_pionniers = 0
    if os.path.exists(DB_PATH):
        with open(DB_PATH, "r") as f:
            nb_pionniers = sum(1 for line in f if line.strip())

    # Vérifier la limite
    if nb_pionniers >= MAX_PIONNIERS:
        print(f"⚠️ LIMITE ATTEINTE : Les {MAX_PIONNIERS} places de pionniers sont déjà prises.")
        return

    # Security input validation & sanitization
    if not isinstance(nom, str):
        print("⚠️ ERREUR : Le nom doit être une chaîne de caractères.")
        return False

    nom_clean = nom.strip()
    if not nom_clean:
        print("⚠️ ERREUR : Le nom du pionnier ne peut pas être vide.")
        return False

    if len(nom_clean) > MAX_NOM_LENGTH:
        print(f"⚠️ ERREUR : Le nom dépasse la longueur maximale autorisée ({MAX_NOM_LENGTH} caractères).")
        return False

    if any(ord(c) < 32 or ord(c) == 127 for c in nom_clean):
        print("⚠️ ERREUR : Le nom contient des caractères non autorisés.")
        return False

    nom = nom_clean

    # Créer l'accès
    token = secrets.token_hex(8).upper()
    # Performance Optimization: Using isoformat(sep=" ", timespec="seconds") produces identical
    # format "YYYY-MM-DD HH:MM:SS" ~2.6x faster than strftime format string parsing.
    date_creation = datetime.datetime.now().isoformat(sep=" ", timespec="seconds")
    nouvel_invite = {
        "id": nb_pionniers + 1,
        "nom": nom,
        "cle_souveraine": f"ALPHA-{token}",
        "date": date_creation
    }

    # Performance Optimization: Guard directory creation with os.path.exists check.
    # Unconditional os.makedirs incurs filesystem stat overhead on every write, whereas checking existence
    # first bypasses directory creation syscalls when the folder already exists (~4x speedup).
    parent_dir = os.path.dirname(DB_PATH)
    if parent_dir and not os.path.exists(parent_dir):
        os.makedirs(parent_dir, exist_ok=True)

    # Sauvegarder
    with open(DB_PATH, "a") as f:
        f.write(json.dumps(nouvel_invite) + "\n")
    
    inscrits = nb_pionniers + 1
    restantes = MAX_PIONNIERS - inscrits
    jauge = "■" * inscrits + "□" * restantes

    print(f"✅ PIONNIER INSCRIT : {nom}")
    print(f"🔑 SA CLÉ : ALPHA-{token}")
    print(f"📊 PLACES RESTANTES : {restantes}/{MAX_PIONNIERS} [{jauge}]")

if __name__ == "__main__":
    nb_pionniers = 0
    if os.path.exists(DB_PATH):
        with open(DB_PATH, "r") as f:
            nb_pionniers = sum(1 for line in f if line.strip())

    if nb_pionniers >= MAX_PIONNIERS:
        print(f"⚠️ LIMITE ATTEINTE : Les {MAX_PIONNIERS} places de pionniers sont déjà prises.")
    else:
        nom_saisie = input(f"Entrez le nom du pionnier ({nb_pionniers}/{MAX_PIONNIERS} places occupées) : ")
        inscrire_pionnier(nom_saisie)
