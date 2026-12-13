"""Testes da coorte sintética e do ajuste de sobrevivência."""

import sys
from pathlib import Path

import pandas as pd
import pytest
from lifelines import KaplanMeierFitter

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from analise_sobrevivencia import ajustar_cox, carregar  # noqa: E402


@pytest.fixture(scope="module")
def df() -> pd.DataFrame:
    return carregar()


def test_estrutura(df):
    assert len(df) == 262
    assert df["id"].is_unique
    assert not df.isna().any().any()
    assert set(df["obito"].unique()) <= {0, 1}
    assert (df["tempo_meses"] > 0).all()


def test_flags_consistentes(df):
    assert ((df["forca_baixa"] == 1) & (df["massa_baixa"] == 1)).astype(int).equals(df["sarcopenia"])
    assert ((df["gordura_alta"] == 1) & (df["forca_baixa"] == 1)).astype(int).equals(df["gordura_alta_forca_baixa"])


def test_calibracao_com_estatisticas_do_estudo(df):
    km = KaplanMeierFitter().fit(df["tempo_meses"], df["obito"])
    mortalidade_36m = 1 - float(km.predict(36.0))
    assert mortalidade_36m == pytest.approx(0.092, abs=0.004)
    assert df["tempo_meses"].mean() == pytest.approx(35.7, abs=0.15)


def test_cox_ajusta_e_sarcopenia_aumenta_risco(df):
    cph, _, _ = ajustar_cox(df)
    assert cph.summary.loc["sarcopenia", "exp(coef)"] > 1
    assert 0.5 < cph.concordance_index_ < 1
