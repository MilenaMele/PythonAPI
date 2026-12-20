"""Partie B
Calcul des indicateurs techniques.

Chaque fonction prend une série pandas de prix de clôture et renvoie une série
(ou un DataFrame pour le MACD et les bandes de Bollinger).
"""
import pandas as pd


def sma(prix, n=20):
    """Moyenne mobile simple : moyenne des n derniers prix."""
    return prix.rolling(n).mean()


def ema(prix, n=20):
    """Moyenne mobile exponentielle """
    return prix.ewm(span=n, adjust=False).mean()


def rsi(prix, n=14):
    """RSI de Wilder"""
    variations = prix.diff()
    hausses = variations.clip(lower=0)
    baisses = (-variations).clip(lower=0)
    h = hausses.ewm(alpha=1 / n, adjust=False).mean()
    b = baisses.ewm(alpha=1 / n, adjust=False).mean()
    resultat = (100 * h / (h + b)).fillna(50)   # 0 / 0 : prix constant -> 50
    resultat.iloc[:n] = float("nan")            # non défini pour les n premières valeurs
    return resultat


def macd(prix):
    """MACD = EMA12 - EMA26 ; signal = EMA9 du MACD ; histogramme = MACD - signal."""
    ligne = ema(prix, 12) - ema(prix, 26)
    signal = ema(ligne, 9)
    return pd.DataFrame({"macd": ligne, "signal": signal, "histogramme": ligne - signal})


def bollinger(prix, n=20):
    """Bandes de Bollinger : SMA_n plus ou moins 2 écarts-types (ddof = 0)."""
    milieu = sma(prix, n)
    ecart_type = prix.rolling(n).std(ddof=0)
    return pd.DataFrame({
        "basse": milieu - 2 * ecart_type,
        "milieu": milieu,
        "haute": milieu + 2 * ecart_type,
    })


def calculer(nom, prix, periode):
    """Calcule l'indicateur demandé"""
    if nom == "sma":
        return sma(prix, periode)
    if nom == "ema":
        return ema(prix, periode)
    if nom == "rsi":
        return rsi(prix, periode)
    if nom == "macd":
        return macd(prix)
    return bollinger(prix, periode)
