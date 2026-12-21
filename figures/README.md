# Complete figure gallery

**2023 • 120 countries • 22 figures**

[Return to project overview](../README.md) · [Results and tests](../results/README.md)

All charts show the fixed analytical sample or models estimated on that sample. The final coefficient chart is generated from the published aggregate HC3 table; the other 21 are the original analysis figures.

## Exploratory data analysis

### Distributions of all study variables

![Distributions of all study variables](distributions.png)

*Histograms, density curves and conflict-group frequencies.*

[Open full-size PNG](distributions.png)

### Military burden by conflict status

![Military burden by conflict status](conflict_boxplot.png)

*Group-specific distributions with individual observations and boxplots.*

[Open full-size PNG](conflict_boxplot.png)

### Bivariate relationships

![Bivariate relationships](bivariate_scatter.png)

*Scatterplots, smooth relationships and Pearson correlations with the outcome.*

[Open full-size PNG](bivariate_scatter.png)

### Correlation matrix of original variables

![Correlation matrix of original variables](correlation.png)

*Pairwise correlations before transformation.*

[Open full-size PNG](correlation.png)

## Functional form and transformations

### Baseline component-plus-residual plots

![Baseline component-plus-residual plots](baseline_ccpr.png)

*Assess the baseline functional relationships conditional on other regressors.*

[Open full-size PNG](baseline_ccpr.png)

### Baseline added-variable plots

![Baseline added-variable plots](baseline_partial_regression.png)

*Partial relationships after accounting for the other predictors.*

[Open full-size PNG](baseline_partial_regression.png)

### Predictor transformations

![Predictor transformations](predictor_transformations.png)

*Compare original and transformed distributions.*

[Open full-size PNG](predictor_transformations.png)

### Transformed component-plus-residual plots

![Transformed component-plus-residual plots](transformed_ccpr.png)

*Assess functional relationships after transforming predictors.*

[Open full-size PNG](transformed_ccpr.png)

### Transformed added-variable plots

![Transformed added-variable plots](partial_regression.png)

*Partial relationships after predictor transformation.*

[Open full-size PNG](partial_regression.png)

### Outcome transformations

![Outcome transformations](outcome_transformations.png)

*Original, log and Box–Cox outcome distributions.*

[Open full-size PNG](outcome_transformations.png)

### Box–Cox profile likelihood

![Box–Cox profile likelihood](boxcox_profile.png)

*Regression-based profile with the fixed project lambda marked.*

[Open full-size PNG](boxcox_profile.png)

## Model selection and diagnostics

### Hierarchical subset selection

![Hierarchical subset selection](model_selection.png)

*Adjusted R², Mallows’ Cp, AIC and BIC across 159 hierarchical specifications on a common outcome scale.*

[Open full-size PNG](model_selection.png)

### Selected-regressor correlations

![Selected-regressor correlations](selected_correlation.png)

*Pairwise correlations among the selected model predictors.*

[Open full-size PNG](selected_correlation.png)

### Residual normality comparisons

![Residual normality comparisons](residual_normality.png)

*Residual histograms and Q–Q plots for raw, log and selected Box–Cox specifications.*

[Open full-size PNG](residual_normality.png)

### Residual and scale-location plots

![Residual and scale-location plots](residual_diagnostics.png)

*Check residual patterns and variance across specifications.*

[Open full-size PNG](residual_diagnostics.png)

## Influence analysis

### Ranked influence diagnostics

![Ranked influence diagnostics](influence_ranked.png)

*Leverage, Cook’s distance, DFFITS and externally studentized residuals.*

[Open full-size PNG](influence_ranked.png)

### Leverage versus studentized residuals

![Leverage versus studentized residuals](leverage_residuals.png)

*Combined visual screening for unusual observations; marker size represents Cook’s distance.*

[Open full-size PNG](leverage_residuals.png)

### Coefficient-specific influence: DFBETAS

![Coefficient-specific influence: DFBETAS](dfbetas_heatmap.png)

*Heatmap of influence on individual model coefficients.*

[Open full-size PNG](dfbetas_heatmap.png)

### Maximum absolute DFBETAS

![Maximum absolute DFBETAS](max_dfbetas.png)

*Largest coefficient-specific influence by observation.*

[Open full-size PNG](max_dfbetas.png)

### COVRATIO

![COVRATIO](covratio.png)

*Assess influence on the coefficient covariance matrix.*

[Open full-size PNG](covratio.png)

## Final-model interpretation

### Arms imports and military burden by conflict status

![Arms imports and military burden by conflict status](interaction.png)

*Fitted means on the Box–Cox scale with other controls held at their medians and 95% confidence bands.*

[Open full-size PNG](interaction.png)

### Selected-model HC3 coefficients

![Selected-model HC3 coefficients](robust_coefficients.png)

*Coefficient estimates and 95% HC3 t-based confidence intervals from the aggregate robust-inference table.*

[Open full-size PNG](robust_coefficients.png)

---

Source: author’s calculations from SIPRI, World Bank, UCDP/PRIO and Natural Earth data. See the [data documentation](../data/README.md) for details.
