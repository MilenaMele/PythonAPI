"""Partie E
Limitation de débit à fenêtre glissante.

"""
import math
import threading
import time


class LimiteurDebit:
    """Au plus N requêtes sur les 60 dernières secondes, quel que soit le moment
    où la minute commence."""

    def __init__(self, fenetre=60, horloge=time.monotonic):
        self.fenetre = fenetre
        self.horloge = horloge            # les tests passent une horloge qu'ils avancent à la main
        self.requetes = {}                # clé -> instants des requêtes acceptées
        self.verrou = threading.Lock()    # plusieurs requêtes arrivent en parallèle

    def autoriser(self, cle, limite):
        """Renvoie (True, 0) si la requête est acceptée,
        sinon (False, nombre de secondes à attendre)."""
        with self.verrou:
            maintenant = self.horloge()
            # On ne garde que les requêtes des 60 dernières secondes
            recentes = [t for t in self.requetes.get(cle, []) if t > maintenant - self.fenetre]
            self.requetes[cle] = recentes
            if len(recentes) >= limite:
                # Une place se libère quand la plus ancienne sort de la fenêtre
                return False, math.ceil(recentes[0] + self.fenetre - maintenant)
            recentes.append(maintenant)
            return True, 0
