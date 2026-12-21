# Data documentation

The econometric workflow expects the fixed 2023 analytical sample containing 120 unique countries. An authorised copy of the CSV must be obtained separately. Place it here as `Military_Expenditure_Analytical_Sample_2023.csv`; do not commit the dataset to GitHub until the applicable redistribution rights have been confirmed.

## Required input columns

| Column | Definition | Source |
| --- | --- | --- |
| country_name | Country label | Compiled sample |
| iso3 | Unique country identifier | Compiled sample |
| ME_GDP_pct | Military expenditure as % of GDP | [SIPRI](https://doi.org/10.55163/CQGC9685) |
| GDP_per_capita | GDP per capita, current US dollars | [WDI NY.GDP.PCAP.CD](https://data.worldbank.org/indicator/NY.GDP.PCAP.CD) |
| GDP_growth_pct | Real GDP growth, annual % | [WDI NY.GDP.MKTP.KD.ZG](https://data.worldbank.org/indicator/NY.GDP.MKTP.KD.ZG) |
| Political_stability | Political stability estimate, legacy PV.EST | [WGI](https://www.worldbank.org/en/publication/worldwide-governance-indicators/documentation/previous-dataset) |
| NMEB | GDP-weighted military burden of observed land neighbours, % | Constructed from SIPRI, [WDI GDP current US$](https://data.worldbank.org/indicator/NY.GDP.MKTP.CD) and [Natural Earth](https://www.naturalearthdata.com/) |
| neighbour_coverage_pct | 100 × neighbours with complete data ÷ all land neighbours | Compiled neighbour data; at least 70% |
| Population | Total population, persons | [WDI SP.POP.TOTL](https://data.worldbank.org/indicator/SP.POP.TOTL) |
| Arms_Imports_TIV_Millions | Volume of major conventional arms imports (million TIV; not monetary value) | [SIPRI Arms Transfers Database](https://www.sipri.org/databases/armstransfers) |
| Conflict | 1: primary-party involvement in qualifying state-based armed conflict in 2023; 0 otherwise | [UCDP/PRIO ACD codebook v26.1](https://ucdp.uu.se/downloads/replication_data/2026_ucdp-prio-acd-261.pdf) |

The source file may contain additional identifiers, coverage fields and transformations. The analysis recalculates the natural logarithms, square-root arms imports, interaction and Box–Cox outcome from the supplied values.

Reference year: 2023. The exact release date of some source series and the Natural Earth boundary resolution and geometric cutoff were not captured in the available documentation. The analysis is not a reconstruction of the source compilation; current versions of the source databases may yield a different sample or revised estimates.

## Provider terms

SIPRI data uses its [terms and conditions](https://www.sipri.org/about/terms-and-conditions); redistribution permissions should be checked before sharing a compiled dataset. World Bank data is subject to [data access and licensing terms](https://datacatalog.worldbank.org/public-licenses) and indicator-specific exceptions. Natural Earth data is public domain under its [terms of use](https://www.naturalearthdata.com/about/terms-of-use/). UCDP data is distributed under CC BY 4.0, with citation requirements listed on the [download page](https://ucdp.uu.se/downloads/).
