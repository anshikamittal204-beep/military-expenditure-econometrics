# Determinants of Military Expenditure Burden Across Countries

**Anshika Mittal · Cross-sectional econometric research · 2023**

An empirical investigation of the economic, political and security factors associated with how much of a country's GDP is devoted to military expenditure.

[Research report (PDF in repository root)](./) · [Analysis notebook](notebooks/analysis.ipynb) · [Complete figure gallery](figures/README.md) · [Results and statistical tests](results/README.md) · [Data documentation](data/README.md)

| Countries | Reference year | Specifications screened | Final adjusted R² |
| :---: | :---: | :---: | :---: |
| **120** | **2023** | **159** | **0.2786** |

## 1. Research question and key finding

How are economic conditions, political stability, regional military expenditure, population, arms imports and conflict status associated with national military expenditure burden?

The analysis finds a positive conditional association between arms imports and military burden, but a smaller estimated association in countries with recorded conflict involvement. The relationship remains statistically distinguishable across groups using HC3-robust inference.

![Fitted military expenditure burden by arms imports and conflict status](figures/interaction.png)

*Figure: adjusted fitted means on the Box–Cox outcome scale, with 95% confidence bands. Other regressors are held at their sample medians. The slopes are associations, not causal effects.*

## 2. Data and variable construction

The study uses a complete-case cross-section of 120 countries. The dependent variable is military expenditure as a percentage of GDP.

| Variable | Definition | Source |
| --- | --- | --- |
| Military expenditure burden | Military expenditure (% of GDP) | SIPRI |
| GDP per capita | GDP per capita (current US$) | World Bank WDI |
| GDP growth | Real GDP growth (annual %) | World Bank WDI |
| Political stability | Political Stability and Absence of Violence/Terrorism estimate | World Bank WGI |
| NMEB | GDP-weighted aggregate military burden of observed land neighbours (%) | SIPRI, World Bank, Natural Earth |
| Population | Total population | World Bank WDI |
| Arms imports | Arms-import volume in million trend-indicator values (TIV) | SIPRI |
| Conflict | Binary indicator of qualifying state-based conflict involvement | UCDP/PRIO |

**Neighbouring Military Expenditure Burden (NMEB).** Calculated as 100 × the sum of military expenditure in current US dollars across observed land neighbours, divided by the sum of those neighbours' GDP in current US dollars. Minimum count-based data coverage is 70%; missing neighbour values are not treated as zero.

**Conflict.** Equals 1 if a country is recorded as a primary party in a qualifying state-based armed conflict in 2023, and 0 otherwise (UCDP/PRIO ACD v26.1; 25 battle-related deaths per dyad-year). TIV measures arms-transfer volume rather than dollar expenditure.

See the [data dictionary, links and input schema](data/README.md).

## 3. Exploratory data analysis

![Distributions of the outcome and seven candidate explanatory variables](figures/distributions.png)

Military burden and several economic or security measures are right-skewed. The distributional review, scatterplots and correlations motivate transformations and a closer examination of functional form.

[Descriptive statistics](results/descriptive_statistics.csv) · [Conflict-group boxplot](figures/conflict_boxplot.png) · [Bivariate relationships](figures/bivariate_scatter.png) · [Correlation matrix](figures/correlation.png)

## 4. Econometric methodology and transformation

The workflow progresses from an additive OLS specification to transformed predictors, an arms-imports-by-conflict interaction, alternative dependent-variable transformations and a hierarchical model-selection exercise.

![Original, log and Box–Cox transformations of the dependent variable](figures/outcome_transformations.png)

The selected outcome transformation is Box–Cox with λ = 0.3478. Log GDP per capita, log NMEB, log population and square-root arms imports are evaluated alongside the original-scale variables, using functional-form tests and partial relationships.

[Predictor transformations](figures/predictor_transformations.png) · [Box–Cox likelihood profile](figures/boxcox_profile.png) · [Baseline component-plus-residual plots](figures/baseline_ccpr.png) · [Transformed added-variable plots](figures/partial_regression.png) · [Functional-form tests](results/functional_form_tests.csv)

## 5. Model selection

![Model selection across 159 hierarchical subset specifications](figures/model_selection.png)

The models on the common Box–Cox outcome scale are screened using adjusted R², Mallows' Cp, AIC and BIC, preserving the interaction hierarchy. GDP per capita and GDP growth are omitted in the selected six-predictor model. Unadjusted information criteria across different outcome scales are not directly comparable.

[Model comparison](results/model_comparison.csv) · [Best model by size](results/best_by_model_size.csv)

## 6. Final model and inference

The final specification regresses the Box–Cox-transformed military expenditure burden on political stability, log NMEB, log population, square-root arms imports, conflict and the conflict × square-root arms imports interaction.

| Observations | R² | Adjusted R² | Overall F (6, 113 df) | Overall F-test p-value |
| :---: | :---: | :---: | :---: | :---: |
| 120 | 0.3150 | 0.2786 | 8.6602 | 9.38 × 10⁻⁸ |

![Selected-model coefficients with HC3 95 percent confidence intervals](figures/robust_coefficients.png)

| Predictor | Estimate | OLS p-value | HC3 p-value |
| --- | ---: | ---: | ---: |
| Political stability | −0.2085 | 0.0533 | 0.1012 |
| ln(NMEB) | 0.1946 | 0.0309 | 0.0537 |
| ln(Population) | −0.2054 | 0.0003 | **0.000039** |
| √(Arms imports) | 0.0556 | 0.000003 | **0.00000055** |
| Conflict | 0.6704 | 0.0050 | **0.0167** |
| Conflict × √(Arms imports) | −0.0355 | 0.0159 | **0.0063** |

Bold HC3 p-values indicate significance at the 5% level. Coefficients are on the transformed outcome scale and are not percentage-point effects.

- **Population:** negative conditional association, statistically significant under both conventional and robust inference.
- **Arms imports:** positive estimated slope for countries without recorded conflict (0.0556; HC3 p < 0.001). The slope for the conflict group is 0.0201 (HC3 p = 0.0447). The difference in estimated slopes has HC3 p = 0.0063.
- **Conflict:** positive estimated main effect at zero arms imports; the interaction means that the conflict-group difference depends on imports.
- **Regional burden:** NMEB has a positive coefficient, although its HC3 p-value is just above 0.05.
- **Political stability:** negative point estimate, not statistically significant at the 5% level under HC3 inference.

[Selected-model coefficients](results/selected_model_coefficients.csv) · [Classical and robust inference](results/robust_inference.csv) · [HC3 interaction contrasts](results/interaction_slopes_HC3.csv)

## 7. Model diagnostics

![Comparative residual histograms and normal Q–Q plots](figures/residual_normality.png)

![Residual-versus-fitted and scale-location diagnostics across specifications](figures/residual_diagnostics.png)

The selected Box–Cox model does not reject normality in the reported tests (Shapiro–Wilk p = 0.1914) or constant variance in the reported heteroskedasticity tests (classic Breusch–Pagan p = 0.5615). The selected-model Ramsey RESET with powers 2 and 3 also does not reject the specification (p = 0.4385). These results are diagnostic evidence, not proof that all assumptions hold. HC3 inference is retained.

[Normality tests](results/normality_tests.csv) · [Heteroskedasticity tests](results/heteroskedasticity_tests.csv) · [VIF](results/vif.csv) · [Selected-regressor correlations](figures/selected_correlation.png)

## 8. Influence analysis and sensitivity

![Leverage, Cook's distance, DFFITS and externally studentized residual diagnostics](figures/influence_ranked.png)

Influence is assessed using leverage, studentized residuals, Cook's distance, DFFITS, DFBETAS and COVRATIO. Six observations exceed the Cook's distance screening threshold of 4/120. A 114-observation sensitivity fit preserves the coefficient signs, but the conventional p-value for the conflict main effect rises above 0.05. The full 120-country model remains the primary result.

[Leverage vs. studentized residuals](figures/leverage_residuals.png) · [DFBETAS heatmap](figures/dfbetas_heatmap.png) · [Maximum DFBETAS](figures/max_dfbetas.png) · [COVRATIO](figures/covratio.png) · [Sensitivity results](results/sensitivity_coefficients.csv)

## 9. Limitations

The analysis identifies conditional associations using a single-year observational cross-section; it cannot establish causation. Simultaneity, omitted variables, spatial dependence and model-selection uncertainty remain possible. Results are conditional on the prepared sample and transformations.

## 10. Repository guide and reproduction

| Location | Contents |
| --- | --- |
| [Full figure gallery](figures/README.md) | 22 charts, grouped by analytical stage |
| [Results](results/README.md) | Aggregate statistics, model estimates, tests and sensitivity tables |
| [Analysis notebook](notebooks/analysis.ipynb) | Step-by-step Google Colab / Jupyter workflow |
| [Python script](scripts/analysis.py) | Reproducible econometric analysis |
| [Coefficient figure script](scripts/plot_robust_coefficients.py) | Regenerates the HC3 coefficient chart from aggregate results |
| [Data documentation](data/README.md) | Sources, variable definitions and authorised input schema |
| [Dependencies](requirements.txt) | Tested Python package versions |

For Colab, open the notebook and upload an authorised copy of `Military_Expenditure_Analytical_Sample_2023.csv` when prompted. Run all cells in order.

For local reproduction (Python 3.12, from the repository root):

```bash
python -m pip install -r requirements.txt
# Place the authorised CSV in data/ or the repository root.
python scripts/analysis.py
python scripts/plot_robust_coefficients.py
```

The analysis script also accepts the input path via `MILITARY_SAMPLE_PATH`. Full outputs are written to `military_expenditure_report_outputs/` and a ZIP; those regenerated outputs are excluded from version control because they may contain individual records.

The code reproduces the analysis conditional on the prepared sample; it does not reconstruct all original source merges or the geographic neighbour matrix. The exact original geographic boundary version, border-length cutoff and some source release vintages were not documented. The analytical CSV is not redistributed here.

## 11. Sources and acknowledgements

- Stockholm International Peace Research Institute (SIPRI), [Military Expenditure Database](https://doi.org/10.55163/CQGC9685) and [Arms Transfers Database](https://www.sipri.org/databases/armstransfers).
- World Bank, [World Development Indicators](https://databank.worldbank.org/source/world-development-indicators) and [Worldwide Governance Indicators](https://www.worldbank.org/en/publication/worldwide-governance-indicators).
- [UCDP/PRIO Armed Conflict Dataset](https://ucdp.uu.se/downloads/), version 26.1. Gleditsch et al. (2002), [DOI](https://doi.org/10.1177/0022343302039005007); Davies, Pettersson & Öberg (2026), [DOI](https://doi.org/10.1093/jopres/xjag046).
- Natural Earth, [country boundary data](https://www.naturalearthdata.com/).

All figures and statistical results are the author's calculations using the above sources. Third-party data remain subject to their originating providers' terms. No open-source licence is asserted over third-party materials.
