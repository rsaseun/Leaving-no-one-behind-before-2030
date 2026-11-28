# Methods documentation

This document records every analytical choice implemented in the repository, the location of each parameter
in the code and the literature that supports it. Reference numbers in square brackets follow the manuscript.

## 1. Units of analysis and data

- **Countries.** The 48 World Bank Sub-Saharan African economies (Djibouti, classified by the World Bank in the
  Middle East and North Africa region, is excluded). Each country is treated as one policy unit in the main analysis.
- **Outcomes.** Eleven SDG 3 indicators: 3.1.1, 3.1.2, 3.2.1, 3.2.2, 3.3.1, 3.3.2, 3.7.1, 3.7.2, 3.8.1, 3.8.2 and
  3.b.1 (`OUTC` in `config.py`). The direction of each indicator (adverse or favourable) is recorded so that every
  gradient is oriented in the same way.
- **Social determinants.** Extreme poverty (US$3.00 a day, 2021 PPP), women's mean years of schooling, child
  marriage (SDG 5.3.1), moderate or severe food insecurity (SDG 2.1.2) and the share of the population in
  politically excluded ethnic groups in the Ethnic Power Relations Core dataset [31] (`STRAT` in `config.py`).
- **Missing values.** Up to five countries lack a value for a given determinant (`data/codebook.csv` lists them).
  Each analysis uses the countries with complete data for the variables involved; no values are imputed.

## 2. Justification for the social-gradient determinants

The five determinants were selected on conceptual and empirical grounds.

| Determinant | Conceptual dimension | Documented pathway to the health targets | References |
|---|---|---|---|
| Extreme poverty | Material resources | Limits household spending on food, care and transport to facilities; income support reduces child and maternal mortality | [7, 21] |
| Female schooling | Education | Rising educational attainment among women accounted for about half of the global decline in child mortality between 1970 and 2009 | [27] |
| Child marriage | Gender relations | Curtails girls' education, leads to early and closely spaced pregnancies, and is associated with adverse maternal and child health outcomes | [10, 28] |
| Food insecurity | Material and nutritional deprivation | Predicts infant mortality and shorter life expectancy in Sub-Saharan Africa | [11] |
| Political exclusion | Political power | Children from the national leader's ethnic group have better schooling and survival outcomes; excluded groups receive weaker public health responses | [13, 29] |

The social determinants of health framework identifies income, education, gender relations and political power
as structural conditions that stratify populations and produce a graded, rather than dichotomous, relationship
between social position and health [25, 26]. Together, the five determinants capture the material, educational,
gender and political dimensions of social position. Ranking countries by each of them, rather than by national
income alone, follows the logic of the slope index of inequality, which summarises how an outcome changes across
the whole social distribution rather than only between its extremes [30].

## 3. Social gradients (`analysis.social_gradients`)

1. For each determinant, countries are ordered from most to least disadvantaged and assigned a fractional (ridit)
   rank between 0 and 1: the cumulative weight share up to the midpoint of each country (`analysis.ridit`). Ties
   are broken by a stable sort (`kind="mergesort"`).
2. Each outcome is regressed on the rank by weighted least squares (`analysis.sii`). The slope index of
   inequality (SII) is the modelled difference between rank 0 and rank 1 [30].
3. The SII is expressed as a percentage of the (weighted) mean and oriented so that positive values mean that
   the disadvantaged end fares worse, for adverse and favourable indicators alike.
4. **Main analysis:** equal country weights. **Sensitivity analysis:** population weights (`POP_M`).
5. **Uncertainty:** 2,000 bootstrap resamples of countries (`N_BOOT`), seed 2030 (`SEED_BOOTSTRAP`); 95%
   percentile intervals. A gradient is significant when its interval excludes zero.
6. A Spearman correlation is stored as a rank-based cross-check (`rho_unweighted`).

## 4. Fuzzy-set qualitative comparative analysis (`analysis.fsqca`)

**Calibration** (`analysis.calib`, anchors in `COND` and `OUTQ`): direct method with log-odds of +3 at full
membership, 0 at the crossover and −3 at full non-membership; memberships are clipped to [0.001, 0.999].

| Set | Source variable | Full membership | Crossover | Full non-membership |
|---|---|---|---|---|
| Female schooling (EDU) | FSCH, years | 7.0 | 4.5 | 2.5 |
| Low poverty (NOPOV) | POV, % | 15 | 35 | 60 |
| Low child marriage (NOCM) | CHILDMAR, % | 20 | 33 | 50 |
| Food security (FOOD) | FIES, % | 40 | 60 | 80 |
| Political inclusion (INCL) | EXCL_EPR, % | 5 | 20 | 40 |
| Low under-five mortality (LOWU5) | U5MR, per 1,000 | 35 | 50 | 80 |
| High service coverage (HIUHC) | SCI, index | 60 | 48 | 38 |

**Necessity** (`analysis.necessity`): consistency Σmin(x, y)/Σy and coverage Σmin(x, y)/Σx for each condition and
its negation; threshold 0.90.

**Truth tables** (`analysis.truth_table`): all 2⁵ = 32 rows; a row is a positive configuration when raw
consistency ≥ 0.80 and proportional reduction in inconsistency (PRI) ≥ 0.65 (`CONS_CUT`, `PRI_CUT`); rows with
no case above 0.5 membership are logical remainders (`FREQ_CUT = 1`).

**Minimisation** (`analysis.qm`, `analysis.solve`): Quine–McCluskey prime implicants and exact minimal covers
(fewest implicants, then fewest literals). The conservative (complex) solution uses no remainders; the
parsimonious solution uses all remainders. Conditions in both are reported as core. When several minimal models
tie, the one with the highest solution coverage (then consistency, then pattern order) is kept, and the number of
tied models is stored as `n_tied_models`. The analysis is repeated for the negation of each outcome.

## 5. Acceleration needed by 2030 (`analysis.policy_gap`)

- Required annual rate of reduction (`analysis.required_arr`): ARR = 100 × ln(current / target) / 7, for 2023 to
  2030 (`YEARS = 7`); 0 where the target is met.
- Targets (`TARGET`): maternal mortality 70 per 100,000 live births; under-five mortality 25 and neonatal
  mortality 12 per 1,000 live births.
- Recent observed pace (`OBS`): 1.5% a year for global maternal mortality since 2016 [1]; 3.2% a year for
  under-five (and neonatal) mortality in Sub-Saharan Africa, 2015–2023 [2].
- Classes (`analysis.pace_class`): target met; within recent pace; needs pace doubled; needs more than double.
- Social profiles: median ARR by tercile of child marriage and female schooling, and Spearman correlations of
  each determinant with the ARR.

## 6. Determinism

All random draws use a single `numpy.random.default_rng(2030)` stream; results do not depend on hash
randomisation, wall-clock time or set iteration order. Label placement in Figure 3 uses a fixed iteration budget
(`ADJUST_ITER = 300`). `tests/test_reproduce.py` checks that two runs give identical results and that every
number quoted in the manuscript is reproduced.

## References (as numbered in the manuscript)

1. World Health Organization, UNICEF, UNFPA, World Bank Group, UNDESA Population Division. Trends in maternal mortality 2000 to 2023. Geneva: World Health Organization; 2025.
2. United Nations Inter-agency Group for Child Mortality Estimation. Levels and trends in child mortality: report 2024. New York: UNICEF; 2025.
7. Birhanie AL, Tessema ZT, Endalew B, Tamirat KS. Under-five mortality and its associated factors in sub-Saharan Africa: a multilevel analysis of recent demographic and health surveys data based on Bayesian approach. BMC Pediatr. 2025;25:103. doi:10.1186/s12887-025-05454-6
10. Mare KU, Aychiluhm SB, Mulaw GF, et al. High-risk fertility behaviors and associated factors among married reproductive-age women in sub-Saharan Africa. PLOS Glob Public Health. 2024;4:e0003446. doi:10.1371/journal.pgph.0003446
11. Beyene SD. The impact of food insecurity on health outcomes: empirical evidence from sub-Saharan African countries. BMC Public Health. 2023;23:338. doi:10.1186/s12889-023-15244-3
13. Hatungimana W, Youn LH, Liu R, Nagao H. The price of ethnic marginalization: the peril of ethnic exclusion in times of public health crisis. Eur Polit Sci Rev. 2026. doi:10.1017/S1755773926100344
21. Richterman A, Millien C, Bair EF, et al. The effects of cash transfers on adult and child mortality in low- and middle-income countries. Nature. 2023;618:575–82. doi:10.1038/s41586-023-06116-2
25. Marmot M. Social determinants of health inequalities. Lancet. 2005;365:1099–104. doi:10.1016/S0140-6736(05)71146-6
26. Marmot M, Friel S, Bell R, Houweling TA, Taylor S. Closing the gap in a generation: health equity through action on the social determinants of health. Lancet. 2008;372:1661–9. doi:10.1016/S0140-6736(08)61690-6
27. Gakidou E, Cowling K, Lozano R, Murray CJL. Increased educational attainment and its effect on child mortality in 175 countries between 1970 and 2009: a systematic analysis. Lancet. 2010;376:959–74. doi:10.1016/S0140-6736(10)61257-3
28. Fan S, Koski A. The health consequences of child marriage: a systematic review of the evidence. BMC Public Health. 2022;22:309. doi:10.1186/s12889-022-12707-x
29. Franck R, Rainer I. Does the leader's ethnicity matter? Ethnic favoritism, education, and health in Sub-Saharan Africa. Am Polit Sci Rev. 2012;106:294–325. doi:10.1017/S0003055412000172
30. Mackenbach JP, Kunst AE. Measuring the magnitude of socio-economic inequalities in health: an overview of available measures illustrated with two examples from Europe. Soc Sci Med. 1997;44:757–71. doi:10.1016/S0277-9536(96)00073-1
31. Vogt M, Bormann NC, Rüegger S, Cederman LE, Hunziker P, Girardin L. Integrating data on ethnicity, geography, and conflict: the Ethnic Power Relations data set family. J Conflict Resolut. 2015;59:1327–42. doi:10.1177/0022002715591215
