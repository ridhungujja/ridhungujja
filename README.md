<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img alt="Ridhun Gujja. Econometrics, political economy, public policy. Charter School of Wilmington, class of 2029, and a research assistant in economics." src="assets/banner-light.svg" width="700">
</picture>

I work on empirical questions in political economy and public policy, mostly the kind
where the interesting part is the identification rather than the model. Two of the
projects below have a null as their headline result. Learning to report those properly,
rather than specification-searching past them, is most of what I have picked up so far.

## Research

**Research assistant** · economics, University of Wisconsin&ndash;Madison · since August 2026

I built and verified the dataset for a study of the quotations the *Journal of Political
Economy* ran on its back cover from 1973 to 2023. Three hundred quotes, traced to source
and coded into 35 labels across nine families, with a separate 45-quote set coded blind
to measure agreement against the scheme, and 55 automated checks the dataset has to pass
before it goes out. I am credited in the resulting paper.

**[The Modern Redline](https://github.com/ridhungujja/modern-redline)** · Python

Mortgage lending in Delaware, 2018 to 2024, from the HMDA loan register. 464,579 raw
records, 76,921 applications surviving an eleven-step filter ladder.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/ladder-dark.svg">
  <img alt="Black and White mortgage denial gap across eight nested models. The raw gap of 8.19 percentage points falls to 4.26 once borrower financials, loan and applicant characteristics, neighborhood traits, and lender and census tract fixed effects are added, and the interval never approaches zero." src="assets/ladder-light.svg" width="700">
</picture>

The raw Black/White denial gap is 8.19 points. Observable characteristics explain about
half of it, and then it stops moving: 4.26 points survive comparing applicants at the
same institution, in the same census tract, in the same year. Standard errors cluster on
297 tracts.

That residual is an upper bound on differential treatment and not a measurement of
discrimination. Public HMDA data carries no credit score, which is among the strongest
legitimate predictors of denial, so any difference in credit history between groups sits
inside that 4.26. The first stage of the study, asking at the tract level whether investor
purchase activity raised denial rates for owner-occupants, found nothing, across 12
specifications, with a minimum detectable effect about five times the estimate.

**[Private equity performance persistence](https://github.com/ridhungujja/pe-firm-persistence)** · Python

Pension funds commit billions on the premise that a good fund predicts a good successor.
Regressing log TVPI on the predecessor fund's log TVPI across two states' statutory
disclosures, with vintage fixed effects, errors clustered on the fund family, and a wild
cluster bootstrap beside every analytic p-value.

```
β = 0.344    SE 0.090    95% CI [0.168, 0.521]
wild cluster bootstrap p = 0.004    220 pairs, 116 families
```

The first version of this used one plan, had 65 pairs across 39 families, and could not
reject zero. It had also computed in advance that 39 families gave a minimum detectable
effect of 0.43 and about 19% power at the coefficient being estimated, so a null was the
likely outcome whatever the truth. Adding a second plan moved the point estimate by less
than one standard error and the interval off zero. The finding was a power problem, and
it was diagnosed as one before the data arrived to fix it.

**Polarization and municipal borrowing costs** · in progress

Does political polarization raise what local governments pay to borrow? The test worth
running is within state and quarter: general obligation debt is serviced through
legislative appropriation and is exposed to gridlock, while water and toll revenue bonds
have ring-fenced cash flows and are not. If spreads widen on the first and not the second,
that separates political risk from regional economic decline.

> **Placeholder.** The design is drafted. Data access is not settled and nothing has been
> estimated. This entry gets replaced with results, or withdrawn.

## Also

Two things I built because I wanted them to exist:
[Podium](https://github.com/ridhungujja/podium), extemp speech practice with judge-style
feedback, and [Forma](https://github.com/ridhungujja/forma), a browser extension that
turns documents into clean Markdown before upload.

In a previous life I played the lead in *Appu in Search of Truth*, a Malayalam feature
that screened at festivals in five countries and came with a cheque from the Chief
Minister of Kerala. [IMDb](https://www.imdb.com/name/nm10382705/)

## Elsewhere

[Email](mailto:ridhung@gmail.com) ·
[GitHub](https://github.com/ridhungujja) ·
[LinkedIn](https://www.linkedin.com/in/ridhungujja/)

<sub>Every number on this page is read from the study repositories by
<a href="assets/sync_results.py">a sync script</a> and redrawn by
<a href="assets/make_assets.py">a generator</a>, so the page cannot disagree with the
research it describes.</sub>

---

<p align="center">
  രിധുൻ ഗുജ്ജ &nbsp;·&nbsp;
  రిధున్ గుజ్జ &nbsp;·&nbsp;
  Ριντούν Γκούτζα
  <br>
  <sub>Same name, three of the five alphabets I read.</sub>
</p>
