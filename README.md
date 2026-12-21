# Determinants of Military Expenditure Burden Across Countries

**Cross-sectional econometric analysis | Reference year: 2023 | 120 countries**

## Research question

How are economic conditions, domestic political stability, regional military burden, population, arms imports and recorded armed-conflict involvement associated with the share of GDP allocated to military expenditure?

This project combines country-level economic, governance and security indicators to study differences in military expenditure burden. A constructed Neighbouring Military Expenditure Burden (NMEB) variable captures the regional security environment, while an interaction tests whether the association with arms imports differs by conflict status.

![Military expenditure burden and arms imports by conflict status](figures/interaction.png)

*Fitted values on the Box–Cox outcome scale, with 95% confidence intervals for fitted means. Other controls are fixed at their sample medians. Source: author’s calculations using SIPRI, World Bank, UCDP/PRIO and Natural Earth data.*

## Data and variables

The analytical sample contains 120 country observations with complete analysis variables. Military expenditure is measured as a percentage of GDP. Candidate regressors include GDP per capita, real GDP growth, political stability, NMEB, population, arms imports in million trend-indicator values (TIV), and a binary conflict indicator. TIV is a measure of arms-transfer volume, not expenditure in dollars.

- **NMEB:** 100 × aggregate military expenditure of observed land neighbours in current US dollars / aggregate GDP of those neighbours in current US dollars. The minimum count-based neighbour data coverage is 70%; missing observations are not treated as zero.
- **Conflict:** 1 for a country recorded as a primary party to at least one qualifying state-based armed conflict in 2023 (UCDP/PRIO ACD v26.1); 0 otherwise. The classification uses the UCDP threshold of 25 battle-related deaths per dyad-year.

The [data documentation](data/README.md) contains the variable mapping, specific indicator links, input schema and data access restrictions.

## Econometric workflow

1. Validate the fixed analytical sample and examine descriptive statistics and distributions.
2. Estimate a baseline multiple linear regression and examine functional form, residuals and partial relationships.
3. Consider log predictors, square-root arms imports, log and Box–Cox outcomes, and the conflict–arms interaction.
4. Compare candidate specifications and use subset criteria on a common transformed outcome, preserving the interaction hierarchy.
5. Assess residual normality, heteroskedasticity, collinearity, leverage and influence; compare conventional and HC3-robust inference.
6. Interpret the selected model and examine sensitivity to influential observations.

![Distributions of the study variables](figures/distributions.png)

*Exploratory analysis of the 2023 sample, including distributions and the binary conflict measure.*

## Selected model and findings

The final specification uses a Box–Cox transformation of military expenditure burden (lambda = 0.3478), with political stability, log NMEB, log population, square-root arms imports, conflict and the conflict–arms interaction as predictors.

| Model statistic | Result |
| --- | ---: |
| Observations | 120 |
| R² (transformed outcome) | 0.3150 |
| Adjusted R² | 0.2786 |
| Overall F statistic (6, 113 df) | 8.6602 |
| Overall F-test p-value | 9.38 × 10⁻⁸ |

| Predictor | Coefficient | Conventional p-value | HC3 p-value |
| --- | ---: | ---: | ---: |
| Political stability | -0.2085 | 0.0533 | 0.1012 |
| ln(NMEB) | 0.1946 | 0.0309 | 0.0537 |
| ln(Population) | -0.2054 | 0.0003 | 0.00004 |
| √(Arms imports) | 0.0556 | 0.000003 | 0.000001 |
| Conflict | 0.6704 | 0.0050 | 0.0167 |
| Conflict × √(Arms imports) | -0.0355 | 0.0159 | 0.0063 |

- Population shows a negative conditional association with transformed military burden, while arms imports show a positive association for the no-conflict group.
- The estimated arms-import slope is smaller in the conflict group. The interaction is statistically distinguishable from zero under HC3 inference; this does not establish causality.
- NMEB is positive and significant under conventional inference but borderline at the 5% level under HC3. Political stability is not significant at 5%.
- Results are conditional on the selected sample and functional form. A single-year observational design cannot establish causal effects; spatial dependence and omitted variables remain possible.

See [model comparison](results/model_comparison.csv), [selected-model coefficients](results/selected_model_coefficients.csv), [HC3 inference](results/robust_inference.csv), and other [aggregate results](results/).

## Repository contents

| Path | Purpose |
| --- | --- |
| [notebooks/analysis.ipynb](notebooks/analysis.ipynb) | Google Colab / Jupyter notebook, organised by analysis stage |
| [scripts/analysis.py](scripts/analysis.py) | Standalone Python implementation |
| [figures/](figures/) | Selected charts illustrating the EDA, model selection and interpretation |
| [results/](results/) | Aggregate descriptive statistics, model estimates and tests |
| [data/README.md](data/README.md) | Input schema, source links and access instructions |
| [requirements.txt](requirements.txt) | Python dependencies (tested versions) |

## Reproducing the analysis

The prepared analytical CSV is not redistributed in this repository. Once you have an authorised copy named `Military_Expenditure_Analytical_Sample_2023.csv`, run the notebook in [Google Colab](https://colab.research.google.com/) and upload the CSV when prompted. Run cells in order to regenerate tables and figures.

Alternatively, use Python 3.12 from the repository root:

```bash
python -m pip install -r requirements.txt
# Put the authorised CSV in data/ or in the repository root.
python scripts/analysis.py
```

The script also accepts the absolute input path via the environment variable `MILITARY_SAMPLE_PATH`. Output is written to `military_expenditure_report_outputs/` and an output ZIP. These are excluded from version control because regenerated outputs can contain individual records.

The code reproduces the econometric analysis **conditional on the previously prepared sample**. It does not rebuild the original geographic neighbour matrix or all source merges. The exact original geographic boundary version, border-length cutoff and some source release vintages were not recorded in the available project documentation.

## Sources and data acknowledgement

- Information from the Stockholm International Peace Research Institute (SIPRI) Military Expenditure Database, https://doi.org/10.55163/CQGC9685.
- Information from the Stockholm International Peace Research Institute (SIPRI), [Arms Transfers Database](https://www.sipri.org/databases/armstransfers).
- World Bank, [World Development Indicators](https://databank.worldbank.org/source/world-development-indicators) and [Worldwide Governance Indicators](https://www.worldbank.org/en/publication/worldwide-governance-indicators).
- Uppsala Conflict Data Program and PRIO, [UCDP/PRIO Armed Conflict Dataset](https://ucdp.uu.se/downloads/), version 26.1. See Gleditsch et al. (2002), [DOI](https://doi.org/10.1177/0022343302039005007), and Davies, Pettersson & Öberg (2026), [DOI](https://doi.org/10.1093/jopres/xjag046).
- Natural Earth, [country boundary data](https://www.naturalearthdata.com/).

Third-party data remain subject to the originating providers’ terms. This repository includes analytical code, aggregate outputs and visualisations rather than the raw data. No open-source license is asserted over third-party materials.
