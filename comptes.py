"""Partie D
Comptes utilisateurs : base SQLite, mots de passe et jetons JWT.

"""
import hashlib
import hmac
import os
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt
from dotenv import load_dotenv

load_dotenv()   # en local, lit SECRET_KEY dans le fichier .env (jamais envoyé sur GitHub)
SECRET_KEY = os.environ.get("SECRET_KEY", "")

CHEMIN_BASE = Path(__file__).parent / "utilisateurs.db"
ITERATIONS = 100_000
DUREE_JETON = 30 * 60   # secondes


def executer(requete, parametres=()):
    """Exécute une requête SQL et renvoie les lignes.
    Une connexion par appel : l'API traite les requêtes dans plusieurs threads."""
    base = sqlite3.connect(CHEMIN_BASE)
    try:
        lignes = base.execute(requete, parametres).fetchall()
        base.commit()
        return lignes
    finally:
        base.close()


def creer_table():
    executer("""
        CREATE TABLE IF NOT EXISTS utilisateurs (
            identifiant TEXT PRIMARY KEY,
            sel         BLOB NOT NULL,
            empreinte   BLOB NOT NULL,
            abonnement  TEXT NOT NULL DEFAULT 'gratuit'
                        CHECK (abonnement IN ('gratuit', 'premium', 'entreprise'))
        )
    """)


# Mots de passe : jamais stockés en clair 

def hacher(mot_de_passe, sel):
    return hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode(), sel, ITERATIONS)


def creer_utilisateur(identifiant, mot_de_passe):
    """Crée un compte gratuit. Renvoie False si l'identifiant est déjà pris."""
    sel = os.urandom(16)   # un sel aléatoire propre à chaque utilisateur
    try:
        executer("INSERT INTO utilisateurs (identifiant, sel, empreinte) VALUES (?, ?, ?)",
                 (identifiant, sel, hacher(mot_de_passe, sel)))
    except sqlite3.IntegrityError:   # clé primaire : l'identifiant existe déjà
        return False
    return True


def verifier_mot_de_passe(identifiant, mot_de_passe):
    lignes = executer("SELECT sel, empreinte FROM utilisateurs WHERE identifiant = ?", (identifiant,))
    if not lignes:
        return False
    sel, empreinte = lignes[0]
    return hmac.compare_digest(hacher(mot_de_passe, sel), empreinte)


def trouver_utilisateur(identifiant):
    lignes = executer("SELECT identifiant, abonnement FROM utilisateurs WHERE identifiant = ?",
                      (identifiant,))
    if not lignes:
        return None
    return {"identifiant": lignes[0][0], "abonnement": lignes[0][1]}


def changer_abonnement(identifiant, abonnement):
    """Pas de route pour cela : utilisé par les tests et par client.py."""
    executer("UPDATE utilisateurs SET abonnement = ? WHERE identifiant = ?", (abonnement, identifiant))


# Jetons JWT 

def creer_jeton(identifiant):
    expiration = datetime.now(timezone.utc) + timedelta(seconds=DUREE_JETON)
    return jwt.encode({"sub": identifiant, "exp": expiration}, SECRET_KEY, algorithm="HS256")


def lire_jeton(jeton):
    """Renvoie l'identifiant contenu dans le jeton.
    Lève jwt.ExpiredSignatureError (expiré) ou jwt.InvalidTokenError (faux)."""
    return jwt.decode(jeton, SECRET_KEY, algorithms=["HS256"])["sub"]
