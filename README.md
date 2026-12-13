<h1 align="center">Survival Analysis with Kaplan-Meier and Cox Regression<br>Análise de Sobrevivência com Kaplan-Meier e Regressão de Cox</h1>

<p align="center">
  <a href="https://www.python.org/"><img alt="Python" src="https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white"></a>
  <a href="https://lifelines.readthedocs.io/"><img alt="lifelines" src="https://img.shields.io/badge/lifelines-survival%20analysis-0f766e?style=flat"></a>
  <a href="https://pandas.pydata.org/"><img alt="Pandas" src="https://img.shields.io/badge/Pandas-150458?style=flat&logo=pandas&logoColor=white"></a>
  <a href="https://numpy.org/"><img alt="NumPy" src="https://img.shields.io/badge/NumPy-013243?style=flat&logo=numpy&logoColor=white"></a>
  <a href="https://matplotlib.org/"><img alt="Matplotlib" src="https://img.shields.io/badge/Matplotlib-11557C?style=flat"></a>
  <a href="https://docs.pytest.org/"><img alt="pytest" src="https://img.shields.io/badge/pytest-4%20testes-0A9EDC?style=flat&logo=pytest&logoColor=white"></a>
  <img alt="Dados" src="https://img.shields.io/badge/dados-sint%C3%A9ticos%20%2F%20synthetic-f59e0b?style=flat">
  <img alt="Git" src="https://img.shields.io/badge/Git-F05032?style=flat&logo=git&logoColor=white">
  <img alt="GitHub" src="https://img.shields.io/badge/GitHub-181717?style=flat&logo=github&logoColor=white">
</p>

<p align="center"><a href="#português-pt-br">Português</a> | <a href="#english">English</a></p>

<p align="center">
  <img src="docs/images/km_sarcopenia_pt.png" width="70%" alt="Curvas de Kaplan-Meier por sarcopenia, calculadas sobre a coorte sintética">
</p>

---

## Português (PT-BR)

Análise de sobrevivência com **Kaplan-Meier**, **teste log-rank** e **regressão de riscos proporcionais de Cox** em Python, para identificar preditores de mortalidade a partir de métricas de composição corporal em uma coorte.

> **Sobre os dados.** Os dados do estudo original (coorte de 262 indivíduos, 2015 a 2018) contêm informações clínicas, não são públicos e não estão mais disponíveis. Por isso este repositório traz uma **coorte sintética**, gerada por simulação e calibrada para reproduzir duas estatísticas descritivas do estudo (mortalidade em 3 anos de 9,2% e tempo médio de 35,7 meses). Ela serve para **demonstrar e reproduzir o pipeline analítico**. Os números e as figuras calculados sobre ela **não são resultados do estudo original**.

### Sumário

- [Visão geral](#visão-geral)
- [Resultados do estudo original](#resultados-do-estudo-original)
- [Coorte sintética](#coorte-sintética)
- [Metodologia](#metodologia)
- [Resultados da demonstração](#resultados-da-demonstração)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Como executar](#como-executar)
- [Testes](#testes)
- [Limitações](#limitações)
- [Apresentações em congressos](#apresentações-em-congressos)
- [Autor](#autor)
- [Contato](#contato)

### Visão geral

| Item | Estudo original |
|---|---|
| Amostra | 262 indivíduos |
| Período | 2015 a 2018 |
| Desenho | Coorte observacional retrospectiva |
| Ambiente | Python |
| Objetivo | Avaliar a associação entre métricas de composição corporal e o risco de mortalidade, com modelagem multivariada de sobrevivência, e quantificar o risco por *hazard ratios* da regressão de Cox |

### Resultados do estudo original

Resultados da análise original, apresentados nos congressos listados abaixo. Não podem ser reproduzidos a partir deste repositório, porque os dados originais não estão disponíveis.

- Mortalidade em 3 anos: **9,2%**.
- Tempo médio de sobrevivência: **35,7 meses**.
- **Sarcopenia** identificada como preditor independente de mortalidade.
- **Gordura corporal alta combinada com baixa força muscular** associada a aumento significativo do risco.

### Coorte sintética

O arquivo [`data/coorte_sintetica.csv`](data/coorte_sintetica.csv) tem 262 linhas e é gerado de forma determinística (semente fixa) por [`src/gerar_dados_sinteticos.py`](src/gerar_dados_sinteticos.py).

**Como foi gerada**

1. As covariáveis (sexo, idade, IMC, gordura corporal, força de preensão e índice de massa muscular) são simuladas com correlações plausíveis entre si, e as variáveis binárias são derivadas por limiares.
2. Os tempos até o óbito seguem um modelo de Weibull com riscos proporcionais, com censura administrativa.
3. Os parâmetros do risco de base e da janela de censura são calibrados por busca em grade para que a coorte reproduza a mortalidade em 3 anos de 9,2% (Kaplan-Meier em 36 meses) e o tempo médio de observação de 35,7 meses.

**Estatísticas da coorte sintética:** 262 indivíduos, 24 óbitos, mortalidade em 36 meses de 9,3% (Kaplan-Meier), tempo médio de observação de 35,6 meses e 35 indivíduos com sarcopenia (13,4%).

**Os efeitos são parâmetros da simulação.** Os *hazard ratios* usados para gerar os óbitos (por exemplo, 3,5 para sarcopenia) são premissas escolhidas para a demonstração. **Não são estimativas do estudo original.** A estrutura de variáveis também é ilustrativa e pode diferir da base original.

| Coluna | Descrição |
|---|---|
| `id` | Identificador do indivíduo |
| `sexo` | `F` ou `M` |
| `idade` | Idade em anos |
| `imc` | Índice de massa corporal (kg/m²) |
| `gordura_corporal_pct` | Gordura corporal (%) |
| `forca_preensao_kg` | Força de preensão manual (kg) |
| `indice_massa_muscular` | Índice de massa muscular apendicular (kg/m²) |
| `forca_baixa` | 1 se a força está abaixo do limiar por sexo |
| `massa_baixa` | 1 se o índice de massa muscular está abaixo do limiar por sexo |
| `gordura_alta` | 1 se a gordura corporal está acima do limiar por sexo |
| `sarcopenia` | 1 se `forca_baixa` e `massa_baixa` |
| `gordura_alta_forca_baixa` | 1 se `gordura_alta` e `forca_baixa` |
| `tempo_meses` | Tempo de observação até o óbito ou a censura (meses) |
| `obito` | 1 se houve óbito, 0 se censurado |

Os limiares por sexo (força de preensão abaixo de 16 kg em mulheres e 27 kg em homens, índice de massa muscular abaixo de 5,5 e 7,0 kg/m², gordura corporal a partir de 35% e 25%) são ilustrativos.

### Metodologia

<p align="center">
  <img src="docs/images/pipeline_pt.png" width="100%" alt="Pipeline analítico: coorte, variáveis, Kaplan-Meier, regressão de Cox, validação e resultado">
</p>

Técnicas aplicadas em [`src/analise_sobrevivencia.py`](src/analise_sobrevivencia.py):

- Estimador de **Kaplan-Meier** com intervalos de confiança de 95%.
- **Teste log-rank** para comparar grupos (com e sem sarcopenia).
- **Regressão de riscos proporcionais de Cox** multivariada (idade, sexo, IMC, sarcopenia e gordura alta com força baixa).
- Estimação de **hazard ratios** com intervalos de confiança de 95%.
- Validação: **teste de riscos proporcionais** (resíduos de Schoenfeld) e **índice de concordância**.

### Resultados da demonstração

Todos os números e figuras desta seção vêm da **coorte sintética**.

<p align="center">
  <img src="docs/images/km_geral_pt.png" width="62%" alt="Curva de Kaplan-Meier global com intervalo de confiança de 95%">
</p>

A curva global mostra sobrevivência de cerca de 90,7% em 36 meses (mortalidade de 9,3%).

<p align="center">
  <img src="docs/images/forest_cox_pt.png" width="70%" alt="Forest plot dos hazard ratios da regressão de Cox">
</p>

| Variável | HR | IC 95% | p |
|---|---|---|---|
| Idade (por 10 anos) | 1,27 | 0,74 a 2,16 | 0,390 |
| Sexo masculino | 1,69 | 0,73 a 3,91 | 0,219 |
| IMC (por 5 kg/m²) | 0,62 | 0,38 a 1,03 | 0,063 |
| **Sarcopenia** | **3,13** | **1,24 a 7,93** | **0,016** |
| Gordura alta + força baixa | 2,43 | 0,85 a 6,97 | 0,097 |

- **Log-rank** entre os grupos com e sem sarcopenia: p < 0,001.
- **Índice de concordância** do modelo de Cox: 0,73.
- **Riscos proporcionais:** os testes por variável não indicam violação, exceto `gordura_alta_forca_baixa` (p = 0,012). Com cinco testes e apenas 24 óbitos, esse resultado pede cautela e, numa análise real, uma inspeção dos resíduos.
- Com 24 óbitos, os intervalos de confiança são largos. O efeito de sarcopenia aparece aqui porque foi **incluído na simulação**, e não por ser uma descoberta.

Tabelas completas em [`results/`](results/).

### Estrutura do repositório

```
SurvivalAnalysis/
├── data/
│   └── coorte_sintetica.csv             Coorte sintética (262 indivíduos)
├── src/
│   ├── gerar_dados_sinteticos.py        Gerador determinístico da coorte
│   └── analise_sobrevivencia.py         Kaplan-Meier, log-rank, Cox, figuras e tabelas
├── tests/
│   └── test_dados.py                    Testes (4)
├── results/
│   ├── cox_resultados.csv               HR, IC 95% e p-valores
│   ├── teste_riscos_proporcionais.csv   Teste de riscos proporcionais por variável
│   └── resumo.json                      Estatísticas descritivas e de ajuste
├── docs/images/                         Figuras (PT e EN)
├── requirements.txt
└── README.md
```

### Como executar

```bash
git clone https://github.com/MarcoCostaSilva/SurvivalAnalysis.git
cd SurvivalAnalysis

python -m venv .venv
source .venv/bin/activate      # Linux/macOS
.venv\Scripts\Activate.ps1     # Windows PowerShell

pip install -r requirements.txt

python src/gerar_dados_sinteticos.py   # regenera data/coorte_sintetica.csv (opcional)
python src/analise_sobrevivencia.py    # gera tabelas em results/ e figuras em docs/images/
```

### Testes

```bash
pytest tests/ -v
```

São 4 testes: estrutura da coorte (262 linhas, sem valores ausentes), consistência das variáveis derivadas, calibração (mortalidade em 36 meses de 9,2% e tempo médio de 35,7 meses dentro da tolerância) e ajuste do modelo de Cox.

### Limitações

- A coorte é **sintética**: serve para demonstrar o método, e as conclusões clínicas do estudo original não são reproduzíveis a partir deste repositório.
- Os efeitos da simulação são premissas, então os *hazard ratios* da demonstração não devem ser citados como evidência.
- Com 24 óbitos, o modelo multivariado tem poder limitado, com intervalos de confiança largos.
- Os limiares das variáveis binárias são ilustrativos e podem diferir dos usados no estudo original.
- No estudo original, "tempo médio de sobrevivência" é a medida reportada. Na coorte sintética, a calibração usa o tempo médio de observação (seguimento).

### Apresentações em congressos

O estudo foi apresentado em congressos científicos nacionais:

- XII Congresso de Geriatria e Gerontologia (GERP 2022): [certificado](https://drive.google.com/file/d/19cUJWW8zSUAXe4xmluFZMZauzojcNMoK/view?usp=drive_link)
- 24º Fórum Paulista de Pesquisa em Nutrição Clínica e Experimental (Ganepão 2022): [certificado](https://drive.google.com/file/d/1ASlxI_WEoTK9eBVQbji_yVSb3aPF6O0O/view?usp=sharing)

### Autor

Marco Aurélio Costa da Silva.

### Contato

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=flat&logo=linkedin&logoColor=white)](https://linkedin.com/in/marco-costadasilva)
[![Email](https://img.shields.io/badge/Email-D14836?style=flat&logo=gmail&logoColor=white)](mailto:marco.dev.data@gmail.com)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=flat&logo=github&logoColor=white)](https://github.com/MarcoCostaSilva)
[![Lattes](https://img.shields.io/badge/Lattes-CNPq-blue?style=flat)](https://lattes.cnpq.br/8887305754672433)
[![Portfólio](https://img.shields.io/badge/Portf%C3%B3lio-050D1A?style=flat&logo=githubpages&logoColor=00C8FF)](https://marcocostasilva.github.io)

<p align="right"><a href="#português-pt-br">↑ Voltar ao topo</a></p>

---

## English

Survival analysis with **Kaplan-Meier**, the **log-rank test** and **Cox proportional hazards regression** in Python, to identify predictors of mortality from body composition metrics in a cohort.

<p align="center">
  <img src="docs/images/km_sarcopenia_en.png" width="70%" alt="Kaplan-Meier curves by sarcopenia, computed on the synthetic cohort">
</p>

> **About the data.** The original study data (a cohort of 262 individuals, 2015 to 2018) contain clinical information, are not public and are no longer available. This repository therefore provides a **synthetic cohort**, generated by simulation and calibrated to reproduce two descriptive statistics of the study (3-year mortality of 9.2% and mean time of 35.7 months). It is meant to **demonstrate and reproduce the analytical pipeline**. The numbers and figures computed on it are **not results of the original study**.

### Table of contents

- [Overview](#overview)
- [Original study results](#original-study-results)
- [Synthetic cohort](#synthetic-cohort)
- [Methodology](#methodology)
- [Demonstration results](#demonstration-results)
- [Repository structure](#repository-structure)
- [Running the code](#running-the-code)
- [Tests](#tests)
- [Limitations](#limitations)
- [Conference presentations](#conference-presentations)
- [Author](#author)
- [Contact](#contact)

### Overview

| Item | Original study |
|---|---|
| Sample | 262 individuals |
| Period | 2015 to 2018 |
| Design | Retrospective observational cohort |
| Environment | Python |
| Objective | Evaluate the association between body composition metrics and mortality risk, with multivariable survival modeling, quantifying risk through Cox regression *hazard ratios* |

### Original study results

Results from the original analysis, presented at the conferences listed below. They cannot be reproduced from this repository, because the original data are not available.

- 3-year mortality: **9.2%**.
- Mean survival time: **35.7 months**.
- **Sarcopenia** identified as an independent predictor of mortality.
- **High body fat combined with low muscle strength** associated with a significant increase in risk.

### Synthetic cohort

The file [`data/coorte_sintetica.csv`](data/coorte_sintetica.csv) has 262 rows and is generated deterministically (fixed seed) by [`src/gerar_dados_sinteticos.py`](src/gerar_dados_sinteticos.py).

**How it was generated**

1. Covariates (sex, age, BMI, body fat, handgrip strength and muscle mass index) are simulated with plausible correlations between them, and the binary variables are derived by thresholds.
2. Times to death follow a Weibull proportional hazards model, with administrative censoring.
3. The baseline hazard and the censoring window are calibrated by grid search so that the cohort reproduces the 3-year mortality of 9.2% (Kaplan-Meier at 36 months) and the mean observation time of 35.7 months.

**Synthetic cohort statistics:** 262 individuals, 24 deaths, 36-month mortality of 9.3% (Kaplan-Meier), mean observation time of 35.6 months and 35 individuals with sarcopenia (13.4%).

**The effects are simulation parameters.** The *hazard ratios* used to generate deaths (for example, 3.5 for sarcopenia) are assumptions chosen for the demonstration. **They are not estimates from the original study.** The variable structure is also illustrative and may differ from the original dataset.

| Column | Description |
|---|---|
| `id` | Individual identifier |
| `sexo` | Sex: `F` or `M` |
| `idade` | Age in years |
| `imc` | Body mass index (kg/m²) |
| `gordura_corporal_pct` | Body fat (%) |
| `forca_preensao_kg` | Handgrip strength (kg) |
| `indice_massa_muscular` | Appendicular muscle mass index (kg/m²) |
| `forca_baixa` | 1 if strength is below the sex-specific threshold |
| `massa_baixa` | 1 if muscle mass index is below the sex-specific threshold |
| `gordura_alta` | 1 if body fat is above the sex-specific threshold |
| `sarcopenia` | 1 if `forca_baixa` and `massa_baixa` |
| `gordura_alta_forca_baixa` | 1 if `gordura_alta` and `forca_baixa` |
| `tempo_meses` | Observation time until death or censoring (months) |
| `obito` | 1 if death occurred, 0 if censored |

The sex-specific thresholds (handgrip strength below 16 kg in women and 27 kg in men, muscle mass index below 5.5 and 7.0 kg/m², body fat from 35% and 25%) are illustrative.

### Methodology

<p align="center">
  <img src="docs/images/pipeline_en.png" width="100%" alt="Analytical pipeline: cohort, variables, Kaplan-Meier, Cox regression, validation and result">
</p>

Techniques applied in [`src/analise_sobrevivencia.py`](src/analise_sobrevivencia.py):

- **Kaplan-Meier** estimator with 95% confidence intervals.
- **Log-rank test** to compare groups (with and without sarcopenia).
- Multivariable **Cox proportional hazards regression** (age, sex, BMI, sarcopenia and high body fat with low strength).
- Estimation of **hazard ratios** with 95% confidence intervals.
- Validation: **proportional hazards test** (Schoenfeld residuals) and **concordance index**.

### Demonstration results

All numbers and figures in this section come from the **synthetic cohort**.

<p align="center">
  <img src="docs/images/km_geral_en.png" width="62%" alt="Overall Kaplan-Meier curve with 95% confidence interval">
</p>

The overall curve shows survival of about 90.7% at 36 months (mortality of 9.3%).

<p align="center">
  <img src="docs/images/forest_cox_en.png" width="70%" alt="Forest plot of the Cox regression hazard ratios">
</p>

| Variable | HR | 95% CI | p |
|---|---|---|---|
| Age (per 10 years) | 1.27 | 0.74 to 2.16 | 0.390 |
| Male sex | 1.69 | 0.73 to 3.91 | 0.219 |
| BMI (per 5 kg/m²) | 0.62 | 0.38 to 1.03 | 0.063 |
| **Sarcopenia** | **3.13** | **1.24 to 7.93** | **0.016** |
| High body fat + low strength | 2.43 | 0.85 to 6.97 | 0.097 |

- **Log-rank** between the groups with and without sarcopenia: p < 0.001.
- **Concordance index** of the Cox model: 0.73.
- **Proportional hazards:** the per-variable tests show no violation, except `gordura_alta_forca_baixa` (p = 0.012). With five tests and only 24 deaths, this result calls for caution and, in a real analysis, an inspection of the residuals.
- With 24 deaths, confidence intervals are wide. The sarcopenia effect appears here because it was **built into the simulation**, not because it is a finding.

Full tables in [`results/`](results/).

### Repository structure

```
SurvivalAnalysis/
├── data/
│   └── coorte_sintetica.csv             Synthetic cohort (262 individuals)
├── src/
│   ├── gerar_dados_sinteticos.py        Deterministic cohort generator
│   └── analise_sobrevivencia.py         Kaplan-Meier, log-rank, Cox, figures and tables
├── tests/
│   └── test_dados.py                    Tests (4)
├── results/
│   ├── cox_resultados.csv               HR, 95% CI and p-values
│   ├── teste_riscos_proporcionais.csv   Proportional hazards test per variable
│   └── resumo.json                      Descriptive and fit statistics
├── docs/images/                         Figures (PT and EN)
├── requirements.txt
└── README.md
```

### Running the code

```bash
git clone https://github.com/MarcoCostaSilva/SurvivalAnalysis.git
cd SurvivalAnalysis

python -m venv .venv
source .venv/bin/activate      # Linux/macOS
.venv\Scripts\Activate.ps1     # Windows PowerShell

pip install -r requirements.txt

python src/gerar_dados_sinteticos.py   # regenerates data/coorte_sintetica.csv (optional)
python src/analise_sobrevivencia.py    # writes tables to results/ and figures to docs/images/
```

### Tests

```bash
pytest tests/ -v
```

There are 4 tests: cohort structure (262 rows, no missing values), consistency of derived variables, calibration (36-month mortality of 9.2% and mean time of 35.7 months within tolerance) and the Cox model fit.

### Limitations

- The cohort is **synthetic**: it demonstrates the method, and the clinical conclusions of the original study cannot be reproduced from this repository.
- The simulation effects are assumptions, so the demonstration's *hazard ratios* must not be cited as evidence.
- With 24 deaths, the multivariable model has limited power, with wide confidence intervals.
- The thresholds of the binary variables are illustrative and may differ from those used in the original study.
- In the original study, "mean survival time" is the reported measure. In the synthetic cohort, calibration uses the mean observation (follow-up) time.

### Conference presentations

The study was presented at national scientific conferences:

- XII Congress of Geriatrics and Gerontology (GERP 2022): [certificate](https://drive.google.com/file/d/19cUJWW8zSUAXe4xmluFZMZauzojcNMoK/view?usp=drive_link)
- 24th São Paulo Forum of Clinical and Experimental Nutrition Research (Ganepão 2022): [certificate](https://drive.google.com/file/d/1ASlxI_WEoTK9eBVQbji_yVSb3aPF6O0O/view?usp=sharing)

### Author

Marco Aurélio Costa da Silva.

### Contact

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=flat&logo=linkedin&logoColor=white)](https://linkedin.com/in/marco-costadasilva)
[![Email](https://img.shields.io/badge/Email-D14836?style=flat&logo=gmail&logoColor=white)](mailto:marco.dev.data@gmail.com)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=flat&logo=github&logoColor=white)](https://github.com/MarcoCostaSilva)
[![Lattes](https://img.shields.io/badge/Lattes-CNPq-blue?style=flat)](https://lattes.cnpq.br/8887305754672433)
[![Portfolio](https://img.shields.io/badge/Portfolio-050D1A?style=flat&logo=githubpages&logoColor=00C8FF)](https://marcocostasilva.github.io)

<p align="right"><a href="#english">↑ Back to top</a></p>
