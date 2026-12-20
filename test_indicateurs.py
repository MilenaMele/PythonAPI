"""Tests des indicateurs (partie B) : pytest test_indicateurs.py"""
import math

import pandas as pd
import pytest

from indicateurs import bollinger, ema, macd, rsi, sma

PRIX_CONSTANT = pd.Series([50.0] * 60)


# a) Des cas dont le résultat se calcule de tête

def test_sma_de_1_a_10_sur_3_periodes():
    assert sma(pd.Series(range(1, 11)), 3).iloc[-1] == 9


def test_ema_d_un_prix_constant():
    assert ema(PRIX_CONSTANT, 20).tolist() == pytest.approx([50.0] * 60)


def test_rsi_d_un_prix_qui_ne_fait_que_monter():
    assert rsi(pd.Series(range(1, 31)), 14).iloc[-1] == 100


def test_rsi_d_un_prix_qui_ne_fait_que_baisser():
    assert rsi(pd.Series(range(30, 0, -1)), 14).iloc[-1] == 0


def test_rsi_d_un_prix_constant():
    assert rsi(PRIX_CONSTANT, 14).iloc[-1] == 50


def test_rsi_non_defini_pour_les_n_premieres_valeurs():
    resultat = rsi(pd.Series(range(1, 31)), 14)
    assert resultat.iloc[:14].isna().all()
    assert not resultat.iloc[14:].isna().any()


def test_macd_d_un_prix_constant():
    assert macd(PRIX_CONSTANT).abs().max().max() == pytest.approx(0, abs=1e-9)


# b) Le jeu de référence de l'énoncé, à 0,01 près

def test_jeu_de_reference():
    prix = pd.Series([100 + 10 * math.sin(i / 5) + i / 10 for i in range(100)])

    assert sma(prix, 20).iloc[-1] == pytest.approx(105.25, abs=0.01)
    assert ema(prix, 20).iloc[-1] == pytest.approx(108.69, abs=0.01)
    assert rsi(prix, 14).iloc[-1] == pytest.approx(76.49, abs=0.01)
    assert macd(prix)["macd"].iloc[-1] == pytest.approx(2.35, abs=0.01)
    assert macd(prix)["signal"].iloc[-1] == pytest.approx(0.47, abs=0.01)
    assert bollinger(prix, 20)["haute"].iloc[-1] == pytest.approx(117.68, abs=0.01)
