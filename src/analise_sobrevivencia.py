"""Análise de sobrevivência (Kaplan-Meier, log-rank e regressão de Cox) sobre a coorte sintética.

Uso:
    python src/analise_sobrevivencia.py

Saídas:
    results/cox_resultados.csv     hazard ratios, IC 95% e p-valores
    results/resumo.json            estatísticas descritivas e de ajuste
    docs/images/*.png              curvas de Kaplan-Meier e forest plot (PT e EN)
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from lifelines import CoxPHFitter, KaplanMeierFitter
from lifelines.statistics import logrank_test, proportional_hazard_test

RAIZ = Path(__file__).resolve().parents[1]
COR_A, COR_B, COR_TXT, COR_GRADE = "#0f766e", "#dc2626", "#0f172a", "#e2e8f0"

TXT = {
    "pt": dict(
        risco="Em risco", rodape="Dados sintéticos para demonstração, não são os dados do estudo original",
        t_km="Sobrevivência global (Kaplan-Meier)", x="Tempo (meses)", y="Probabilidade de sobrevivência",
        ic="IC 95%", t_sarc="Sobrevivência por sarcopenia (Kaplan-Meier)",
        g0="Sem sarcopenia", g1="Com sarcopenia", lr="Log-rank: p {p}",
        t_forest="Regressão de Cox: hazard ratios (IC 95%)", hr="Hazard ratio (escala log)",
        ref="HR = 1 (sem efeito)",
        rot={"idade_10anos": "Idade (por 10 anos)", "sexo_masculino": "Sexo masculino",
             "imc_5": "IMC (por 5 kg/m²)", "sarcopenia": "Sarcopenia",
             "gordura_alta_forca_baixa": "Gordura alta + força baixa"},
        dec=","),
    "en": dict(
        risco="At risk", rodape="Synthetic data for demonstration, not the original study data",
        t_km="Overall survival (Kaplan-Meier)", x="Time (months)", y="Survival probability",
        ic="95% CI", t_sarc="Survival by sarcopenia (Kaplan-Meier)",
        g0="No sarcopenia", g1="Sarcopenia", lr="Log-rank: p {p}",
        t_forest="Cox regression: hazard ratios (95% CI)", hr="Hazard ratio (log scale)",
        ref="HR = 1 (no effect)",
        rot={"idade_10anos": "Age (per 10 years)", "sexo_masculino": "Male sex",
             "imc_5": "BMI (per 5 kg/m²)", "sarcopenia": "Sarcopenia",
             "gordura_alta_forca_baixa": "High body fat + low strength"},
        dec="."),
}


def carregar() -> pd.DataFrame:
    df = pd.read_csv(RAIZ / "data" / "coorte_sintetica.csv")
    df["sexo_masculino"] = (df["sexo"] == "M").astype(int)
    df["idade_10anos"] = df["idade"] / 10
    df["imc_5"] = df["imc"] / 5
    return df


def ajustar_cox(df: pd.DataFrame):
    cols = ["idade_10anos", "sexo_masculino", "imc_5", "sarcopenia", "gordura_alta_forca_baixa"]
    cph = CoxPHFitter()
    cph.fit(df[cols + ["tempo_meses", "obito"]], duration_col="tempo_meses", event_col="obito")
    ph = proportional_hazard_test(cph, df[cols + ["tempo_meses", "obito"]], time_transform="rank")
    return cph, ph, cols


def _estilo(ax):
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    ax.spines["left"].set_color("#94a3b8")
    ax.spines["bottom"].set_color("#94a3b8")
    ax.grid(axis="y", color=COR_GRADE, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=COR_TXT)


def _rodape(fig, t):
    fig.text(0.01, 0.005, t["rodape"], fontsize=8.5, color="#64748b", ha="left", va="bottom")


def fig_km_geral(df, lg, destino):
    t = TXT[lg]
    km = KaplanMeierFitter().fit(df["tempo_meses"], df["obito"])
    fig, ax = plt.subplots(figsize=(8, 4.6), dpi=200)
    km.plot_survival_function(ax=ax, color=COR_A, lw=2.2, ci_alpha=0.15, label=f"Kaplan-Meier ({t['ic']})")
    ax.set_title(t["t_km"], loc="left", fontsize=13, fontweight="bold", color=COR_TXT)
    ax.set_xlabel(t["x"]); ax.set_ylabel(t["y"]); ax.set_ylim(0.5, 1.02); ax.set_xlim(0, 50)
    ax.axvline(36, color="#94a3b8", ls="--", lw=1)
    s36 = float(km.predict(36.0))
    ax.annotate(f"36 m: {s36*100:.1f}%".replace(".", t["dec"]), (36, s36), xytext=(37, s36 - 0.07), fontsize=10, color=COR_TXT)
    ax.legend(frameon=False, loc="lower left"); _estilo(ax)
    fig.tight_layout(rect=(0, 0.04, 1, 1)); _rodape(fig, t)
    fig.savefig(destino); plt.close(fig)


def fig_km_sarcopenia(df, lg, destino):
    t = TXT[lg]
    g0, g1 = df[df["sarcopenia"] == 0], df[df["sarcopenia"] == 1]
    lr = logrank_test(g0["tempo_meses"], g1["tempo_meses"], g0["obito"], g1["obito"])
    p = ("= " + f"{lr.p_value:.3f}".replace(".", t["dec"])) if lr.p_value >= 0.001 else "< 0" + t["dec"] + "001"
    fig, ax = plt.subplots(figsize=(8, 5.8), dpi=200)
    k0 = KaplanMeierFitter().fit(g0["tempo_meses"], g0["obito"], label=f"{t['g0']} (n={len(g0)})")
    k1 = KaplanMeierFitter().fit(g1["tempo_meses"], g1["obito"], label=f"{t['g1']} (n={len(g1)})")
    k0.plot_survival_function(ax=ax, color=COR_A, lw=2.2, ci_alpha=0.12)
    k1.plot_survival_function(ax=ax, color=COR_B, lw=2.2, ci_alpha=0.12)
    ax.set_title(t["t_sarc"], loc="left", fontsize=13, fontweight="bold", color=COR_TXT)
    ax.set_xlabel(t["x"]); ax.set_ylabel(t["y"]); ax.set_ylim(0.5, 1.02); ax.set_xlim(0, 50)
    ax.text(0.98, 0.06, t["lr"].format(p=p), transform=ax.transAxes, ha="right", fontsize=10.5, color=COR_TXT)
    ax.legend(frameon=False, loc="lower left"); _estilo(ax)
    marcas = [0, 12, 24, 36, 48]
    ax.set_xticks(marcas)
    ax.text(-0.07, -0.20, t["risco"], transform=ax.transAxes, ha="right", fontsize=9, color="#64748b", fontweight="bold")
    for linha, (grupo, cor) in enumerate(((g0, COR_A), (g1, COR_B))):
        y = -0.27 - 0.07 * linha
        ax.text(-0.07, y, t["g0"] if linha == 0 else t["g1"], transform=ax.transAxes, ha="right", fontsize=9, color=cor)
        for m in marcas:
            n_risco = int((grupo["tempo_meses"] >= m).sum())
            ax.text(m / 50, y, str(n_risco), transform=ax.transAxes, ha="center", fontsize=9, color=cor)
    fig.subplots_adjust(left=0.20, right=0.97, top=0.92, bottom=0.30); _rodape(fig, t)
    fig.savefig(destino); plt.close(fig)
    return lr.p_value


def fig_forest(cph, lg, destino):
    t = TXT[lg]
    s = cph.summary.copy()
    ordem = ["gordura_alta_forca_baixa", "sarcopenia", "imc_5", "sexo_masculino", "idade_10anos"]
    s = s.loc[ordem]
    fig, ax = plt.subplots(figsize=(9, 4.2), dpi=200)
    y = np.arange(len(s))
    hr, lo, hi = s["exp(coef)"], s["exp(coef) lower 95%"], s["exp(coef) upper 95%"]
    cores = [COR_B if p < 0.05 else "#64748b" for p in s["p"]]
    for yi, h, l, u, c in zip(y, hr, lo, hi, cores):
        ax.plot([l, u], [yi, yi], color=c, lw=2.2)
        ax.plot(h, yi, "o", color=c, ms=8)
    ax.axvline(1, color="#94a3b8", ls="--", lw=1)
    ax.set_xscale("log"); ax.set_xticks([0.5, 1, 2, 4, 8, 16]); ax.set_xticklabels(["0,5", "1", "2", "4", "8", "16"] if lg == "pt" else ["0.5", "1", "2", "4", "8", "16"])
    ax.set_yticks(y); ax.set_yticklabels([t["rot"][i] for i in s.index], color=COR_TXT)
    for yi, h, l, u in zip(y, hr, lo, hi):
        txt = f"{h:.2f} ({l:.2f} a {u:.2f})" if lg == "pt" else f"{h:.2f} ({l:.2f} to {u:.2f})"
        ax.text(1.02, yi, txt.replace(".", t["dec"]), transform=ax.get_yaxis_transform(), va="center", fontsize=9.5, color=COR_TXT)
    ax.set_xlabel(t["hr"]); ax.set_title(t["t_forest"], loc="left", fontsize=13, fontweight="bold", color=COR_TXT)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    ax.grid(axis="x", color=COR_GRADE, lw=0.8); ax.set_axisbelow(True)
    fig.subplots_adjust(left=0.27, right=0.70, top=0.88, bottom=0.20); _rodape(fig, t)
    fig.savefig(destino, bbox_inches=None); plt.close(fig)


def main():
    df = carregar()
    img = RAIZ / "docs" / "images"; img.mkdir(parents=True, exist_ok=True)
    res = RAIZ / "results"; res.mkdir(exist_ok=True)

    cph, ph, _ = ajustar_cox(df)
    tabela = cph.summary[["exp(coef)", "exp(coef) lower 95%", "exp(coef) upper 95%", "p"]].rename(
        columns={"exp(coef)": "hr", "exp(coef) lower 95%": "ic95_inf", "exp(coef) upper 95%": "ic95_sup", "p": "p_valor"})
    tabela.round(4).to_csv(res / "cox_resultados.csv", index_label="variavel")

    ph.summary[["test_statistic", "p"]].rename(columns={"test_statistic": "estatistica", "p": "p_valor"}).round(4).to_csv(
        res / "teste_riscos_proporcionais.csv", index_label="variavel")
    km = KaplanMeierFitter().fit(df["tempo_meses"], df["obito"])
    for lg in ("pt", "en"):
        fig_km_geral(df, lg, img / f"km_geral_{lg}.png")
        p_lr = fig_km_sarcopenia(df, lg, img / f"km_sarcopenia_{lg}.png")
        fig_forest(cph, lg, img / f"forest_cox_{lg}.png")

    resumo = {
        "n": int(len(df)), "obitos": int(df["obito"].sum()),
        "mortalidade_km_36m": round(1 - float(km.predict(36.0)), 4),
        "tempo_medio_observacao_meses": round(float(df["tempo_meses"].mean()), 2),
        "tempo_mediano_seguimento_meses": round(float(df["tempo_meses"].median()), 2),
        "sarcopenia_n": int(df["sarcopenia"].sum()), "sarcopenia_prev": round(float(df["sarcopenia"].mean()), 3),
        "logrank_sarcopenia_p": round(float(p_lr), 4),
        "concordancia_cox": round(float(cph.concordance_index_), 3),
        "teste_riscos_proporcionais_p_min": round(float(ph.summary["p"].min()), 3),
    }
    (res / "resumo.json").write_text(json.dumps(resumo, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(resumo, indent=2, ensure_ascii=False)); print(tabela.round(3))


if __name__ == "__main__":
    main()
