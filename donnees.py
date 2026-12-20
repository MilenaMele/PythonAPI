"""Partie C
Données de marché de Binance, avec un cache de 60 secondes .

"""
import threading
import time

import pandas as pd
import requests

URL_KLINES = "https://data-api.binance.vision/api/v3/klines"
DUREE_CACHE = 60   # secondes


class SourceIndisponible(Exception):
    """Binance ne répond pas ou renvoie une erreur."""


def telecharger(symbole, intervalle, limite):
    """Prix de clôture des `limite` dernières bougies, indexés par la date d'ouverture (UTC)."""
    try:
        reponse = requests.get(
            URL_KLINES,
            params={"symbol": symbole, "interval": intervalle, "limit": limite},
            timeout=5,
        )
        reponse.raise_for_status()   # erreur HTTP de Binance (4xx, 5xx)
        bougies = reponse.json()
    except requests.RequestException as erreur:   # pas de réponse, délai dépassé, erreur HTTP...
        raise SourceIndisponible(str(erreur)) from erreur

    # Chaque bougie : [date d'ouverture en ms, ouverture, plus haut, plus bas, clôture, volume, ...]
    dates = pd.to_datetime([bougie[0] for bougie in bougies], unit="ms", utc=True)
    return pd.Series([float(bougie[4]) for bougie in bougies], index=dates)


class SourceBinance:
    """Source des prix de clôture. Deux demandes identiques à moins de 60 s d'intervalle
    ne font qu'un seul appel à Binance."""

    def __init__(self):
        self.cache = {}                  # clé -> {"verrou", "instant", "prix"}
        self.verrou = threading.Lock()   # protège le dictionnaire du cache

    def prix_cloture(self, symbole, intervalle, periode):
        limite = max(200, 5 * periode)   # au moins 200 bougies, et 5 fois la période
        cle = (symbole, intervalle, limite)

        with self.verrou:
            if cle not in self.cache:
                self.cache[cle] = {"verrou": threading.Lock(), "instant": None, "prix": None}
            entree = self.cache[cle]

        # Chaque entrée a son propre verrou : deux requêtes identiques passent l'une après
        # l'autre (la seconde trouve le cache rempli et n'appelle pas Binance), alors que
        # des requêtes différentes (un autre symbole) ne s'attendent pas.
        with entree["verrou"]:
            if entree["prix"] is None or time.monotonic() - entree["instant"] >= DUREE_CACHE:
                entree["prix"] = telecharger(symbole, intervalle, limite)
                entree["instant"] = time.monotonic()
            return entree["prix"]
