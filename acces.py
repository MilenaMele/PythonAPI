"""Partie E
Règles d'accès : ce que permet chaque abonnement .
"""

ABONNEMENTS = ["gratuit", "premium", "entreprise"]   

# Abonnement minimal pour chaque indicateur et pour chaque symbole
INDICATEURS = {
    "sma": "gratuit",
    "ema": "gratuit",
    "rsi": "premium",
    "macd": "premium",
    "bollinger": "entreprise",
}
SYMBOLES = {
    "BTCUSDT": "gratuit",
    "ETHUSDT": "gratuit",
    "SOLUSDT": "premium",
    "BNBUSDT": "premium",
    "XRPUSDT": "premium",
}
MULTI_SYMBOLES = "entreprise"   # abonnement minimal pour les requêtes multi-symboles

QUOTAS = {"gratuit": 10, "premium": 60, "entreprise": 600}   # requêtes par minute
QUOTA_ANONYME = 5 # par adresse IP, sans jeton


def suffisant(abonnement, minimal):
    """Vrai si `abonnement` est au moins égal à `minimal`."""
    return ABONNEMENTS.index(abonnement) >= ABONNEMENTS.index(minimal)


def abonnement_minimal(symbole, indicateur):
    """Le plus petit abonnement qui donne accès à cet indicateur sur ce symbole."""
    return max(SYMBOLES[symbole], INDICATEURS[indicateur], key=ABONNEMENTS.index)
