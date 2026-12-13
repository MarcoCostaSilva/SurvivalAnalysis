"""Gera a coorte SINTETICA usada neste repositório.

Os dados do estudo original (262 indivíduos, 2015-2018) não são públicos e não estão
mais disponíveis. Este script cria um conjunto simulado, com a mesma ordem de grandeza
(n = 262), calibrado para reproduzir duas estatísticas descritivas reportadas no estudo:
mortalidade acumulada em 3 anos de ~9,2% (Kaplan-Meier em 36 meses) e tempo médio de
observação de ~35,7 meses. Os EFEITOS (hazard ratios) são parâmetros da simulação e NÃO
são estimativas do estudo original.

Uso:
    python src/gerar_dados_sinteticos.py            # grava data/coorte_sintetica.csv
"""

from pathlib import Path

import numpy as np
import pandas as pd
from lifelines import KaplanMeierFitter

SEED = 2026
N = 262
ALVO_MORTALIDADE_3A = 0.092      # 1 - S(36 meses)
ALVO_TEMPO_MEDIO = 35.7          # meses
SHAPE_WEIBULL = 1.3

# Efeitos simulados (log hazard ratio). São premissas da simulação.
BETA = {
    "idade_10anos": np.log(1.6),
    "sexo_masculino": np.log(1.3),
    "imc_5": np.log(0.9),
    "sarcopenia": np.log(3.5),
    "gordura_alta_forca_baixa": np.log(1.8),
}

# Limiares de classificação (inspirados em consensos de sarcopenia; valores ilustrativos,
# não necessariamente os usados no estudo original)
FORCA_BAIXA = {"F": 16.0, "M": 27.0}        # força de preensão, kg
MASSA_BAIXA = {"F": 5.5, "M": 7.0}          # índice de massa muscular apendicular, kg/m2
GORDURA_ALTA = {"F": 35.0, "M": 25.0}       # gordura corporal, %


def _covariaveis(rng: np.random.Generator) -> pd.DataFrame:
    sexo = rng.choice(["F", "M"], size=N, p=[0.62, 0.38])
    masc = (sexo == "M").astype(float)
    idade = np.clip(rng.normal(72, 7, N), 60, 92).round(0)
    imc = np.clip(rng.normal(27.5, 4.2, N), 17, 42).round(1)
    gordura = np.clip(32 - 7 * masc + 0.55 * (imc - 27.5) + rng.normal(0, 3.5, N), 12, 52).round(1)
    z = rng.normal(0, 1, N)  # componente comum entre força e massa muscular
    forca = np.clip(19 + 12 * masc - 0.28 * (idade - 72) + 3.0 * z + rng.normal(0, 4.0, N), 6, 55).round(1)
    massa = np.clip(5.95 + 1.5 * masc - 0.04 * (idade - 72) + 0.06 * (imc - 27.5) + 0.4 * z + rng.normal(0, 0.55, N), 3.5, 11).round(2)
    df = pd.DataFrame({"sexo": sexo, "idade": idade.astype(int), "imc": imc,
                       "gordura_corporal_pct": gordura, "forca_preensao_kg": forca,
                       "indice_massa_muscular": massa})
    lim_f = df["sexo"].map(FORCA_BAIXA)
    lim_m = df["sexo"].map(MASSA_BAIXA)
    lim_g = df["sexo"].map(GORDURA_ALTA)
    df["forca_baixa"] = (df["forca_preensao_kg"] < lim_f).astype(int)
    df["massa_baixa"] = (df["indice_massa_muscular"] < lim_m).astype(int)
    df["gordura_alta"] = (df["gordura_corporal_pct"] >= lim_g).astype(int)
    df["sarcopenia"] = (df["forca_baixa"] & df["massa_baixa"]).astype(int)
    df["gordura_alta_forca_baixa"] = (df["gordura_alta"] & df["forca_baixa"]).astype(int)
    return df


def _preditor_linear(df: pd.DataFrame) -> np.ndarray:
    x = {
        "idade_10anos": (df["idade"] - 72) / 10,
        "sexo_masculino": (df["sexo"] == "M").astype(float),
        "imc_5": (df["imc"] - 27.5) / 5,
        "sarcopenia": df["sarcopenia"],
        "gordura_alta_forca_baixa": df["gordura_alta_forca_baixa"],
    }
    return sum(BETA[k] * np.asarray(v, dtype=float) for k, v in x.items())


def _simular(df, eta, u, c_unit, escala, janela_min, janela_max):
    """Weibull com riscos proporcionais + censura administrativa uniforme."""
    t_evento = (-np.log(u) / (escala * np.exp(eta))) ** (1 / SHAPE_WEIBULL)
    t_cens = janela_min + (janela_max - janela_min) * c_unit
    tempo = np.minimum(t_evento, t_cens)
    obito = (t_evento <= t_cens).astype(int)
    return tempo, obito


def _estatisticas(tempo, obito):
    km = KaplanMeierFitter().fit(tempo, obito)
    mort_36 = 1 - float(km.predict(36.0))
    return mort_36, float(np.mean(tempo))


def gerar() -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    df = _covariaveis(rng)
    eta = np.asarray(_preditor_linear(df), dtype=float)
    u = rng.uniform(1e-9, 1, N)
    c_unit = rng.uniform(0, 1, N)

    # Calibração: busca em grade fina (escala do risco x início da janela de censura).
    melhor, melhor_erro = None, np.inf
    for escala in np.exp(np.linspace(np.log(1e-5), np.log(5e-3), 220)):
        for janela_min in np.arange(20.0, 40.01, 0.25):
            janela_max = janela_min + 24.0
            tempo, obito = _simular(df, eta, u, c_unit, escala, janela_min, janela_max)
            m36, tm = _estatisticas(tempo, obito)
            erro = abs(m36 - ALVO_MORTALIDADE_3A) / 0.004 + abs(tm - ALVO_TEMPO_MEDIO) / 0.05
            if erro < melhor_erro:
                melhor_erro, melhor = erro, (tempo, obito)
    tempo, obito = melhor
    out = df.copy()
    out.insert(0, "id", np.arange(1, N + 1))
    out["tempo_meses"] = np.round(tempo, 2)
    out["obito"] = obito
    return out


def main():
    destino = Path(__file__).resolve().parents[1] / "data" / "coorte_sintetica.csv"
    destino.parent.mkdir(exist_ok=True)
    df = gerar()
    df.to_csv(destino, index=False)
    m36, tm = _estatisticas(df["tempo_meses"], df["obito"])
    print(f"Gravado: {destino}")
    print(f"n={len(df)} | óbitos={int(df['obito'].sum())} | mortalidade KM 36m={m36:.3%} | tempo médio={tm:.2f} meses")


if __name__ == "__main__":
    main()
