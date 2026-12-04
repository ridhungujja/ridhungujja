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

Two questions, one dataset: every Delaware mortgage application from 2018 to 2024,
464,579 HMDA records reduced to 76,921 by an eleven-step filter ladder.

The first question was whether investor activity in a neighborhood shows up as higher
denial rates for the owner-occupants living there. It does not. The coefficient is
+0.032 points against a standard error of 0.061, and it stays null across twelve
specifications. That is worth stating only because the design was powered to find
something: the minimum detectable effect at 80% power is 0.171, roughly five times the
estimate. A large effect can be ruled out. A very small one cannot.

The second question was not the one I set out to ask. It appeared when the same records
were rebuilt at the application level.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/ladder-dark.svg">
  <img alt="Black and White mortgage denial gap across eight nested models. The raw gap of 8.19 percentage points falls to 4.26 once borrower financials, loan and applicant characteristics, neighborhood traits, and lender and census tract fixed effects are added, and the interval never approaches zero." src="assets/ladder-light.svg" width="700">
</picture>

Black applicants were denied at 16.92% against 8.72% for White applicants, a raw gap of
8.19 points. Observable characteristics explain 48% of it. The 4.26 points left over is
the difference between a Black and a White applicant at the same lender, in the same
census tract, in the same year, with comparable income, loan size, loan-to-value and
debt-to-income. Standard errors cluster on 297 tracts.

That residual is an upper bound on differential treatment, not a measurement of it.
Public HMDA carries no credit score, the single most important variable in an
underwriting decision, and some unknown share of the 4.26 is that absence. The paper
repeats this in every section rather than parking it in a limitations paragraph, because
a residual gap reported without it is a claim the data cannot support.

The two-way fixed effect absorption and the cluster-robust standard errors are written
by hand rather than called out of a library, and agree with `statsmodels` to six decimal
places. That was not a stylistic choice. It makes every step of the estimation
inspectable in the appendix, which a library call is not.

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

I played the lead in *Appu in Search of Truth*, a Malayalam feature that screened at
festivals in the US, France, China, Russia and India and collected around ten
international awards. The Chief Minister of Kerala handed over the cheque.
[IMDb](https://www.imdb.com/name/nm10382705/)

<details>
<summary>The award in question</summary>

```
                       -=*##@@#=:.
                    :+@@@@@@@@@@@@@#*-
                   :@@@@@@@@@@@@@@@@@@#.
                  :%@@@@@@@@@@@@@@@@@@@*
                  %@@@@@@@@@@@@@@@@@@@@@
                 .%%@@@@@%%%%%@@@@@@@@@@-
                 :%%@@%#*++++*#%%%@@@@@@=
                 .%@@*=========++*#%@@@@.
                  #%*-=**+=====+++*+#@@=
                  -%+:=+*+++==+##*+=*%*-
                 .+**:-=*++=========++==:
                 .+++::-============+==-
                  .++=--===+=======++=+
                   .=--==+*+==++===+..                         .
                    :--===========+=                     .::-===:
                   :+==++++=====++*.              .::-====+++***+
                   -====+****+++*+**      .:::-===+++**###%%%%%%#:
                  :++==+===+====++*+=-=+=++++*###%%%%%%%%%%%%%%%%+
                  +*+==+++==-=+#*==++**###%%%%%%#++*#%%%%%%%%%%%%#.
              :-=++*+*===+==-:=++=*%%%%%%%%%%%%%*+++*#%%%%%%%%%%%%-
           :-==++++=-==---++---=+*+%%%%%%%%%%%%***+++*%%%%%%%%%@@@*
          -====+++++=========:-==#=#%%%%%%%%%%%#******%%%%%%%%@@%%%:
         -====-====++++++=++==:-=+++%%%%%%%%%%%%*#*#**#%%%%%%%%%%%%+
        -=====-:=-===*+=+*+++++=--*=#%%%%%%%%%%%#####%%#%%%%#*+=--:::
       -=====:-:=----+++--+=*=++--=+*%%%%%%%%%%%%#%#%**+=-::::::::::-
      -====---:-+:---+++++=**==-=::++%%%%%%%%#*++=-::::::::::::::::::.
     -=====-:::=+-:==+++++==+:-::::-=*++==-::::.:::::::::::::::::::::-
    -=======:--==--=*+=*+==:=:--::::-=:..:.::::::::::::::::::::::::::::.
   .=======--===+--+++=*:-=-=:--::::-=:.:..::::::::::::::::::::::::-====+:
   =====-=-:-==*+--*+==*::===:=-::::-=-..::::::::::::::::::::::::::==++==+
  -==--::---==+#+-=*+--*::==-:=-::::-==:..:::::::::::::::::::::::::-=+++=+:
 .===-:::::-==+.===*=:-+::==-:==::::-==::::::::::::::::::::::::::::::-===+.
 ======----==-. ===+=:-+:.===:==-:::-===:::::::::::::::::::::::::::::::-==
:==========-=.  ===+=::+-:-==:-=-::::-==:...::::::::::::::::::::::::::::-
===--==-==++.  .+==+=::+:.:==--=-:::::===::.:::::::::::::::::::::::::::::.
=+--==-----=   :+==++-:+-::==--=-:::::-==:..:::::::::::::::::::::::::::::-
:========----. =*==++-:==::===-==-:::::-=-::::::::::::::::::::::::::::::::.
 =+=======-----+#++#*-:=+::===--==-::::-=::::::::::::::::::::::::::::::::::
  -+=-======--::=+*%#=:-+::===-=+===-:::--:::::::::::::::::::::::::::::::::.
    -+=-=====-::::=#%+==+++++++++*+==-::-=-:::::::::::::::::::::::::--=+**#:
      =+======--=+==+**==----:::-+*=-::::=-::::::::::::::::::-=++*#%%##*+-:
       .=+==--=*++++======--::..:++=-::::-=::::::::::--=+**#%##++--:.
         :++=*%#++++===========-:=*+-::-:-+---=++**###++=-:.
           :==+=+#++========*===--*+=-::-=+=#****++.
             . .+*-++++=====+*--=-++=-::-==========.
                ++--++==+====%#===+*+=-::==========-
                ++=-+++======*@####%#+=::-==========.
                *####+=+=====+#########-:-==========-
               .##%%%#+*+=+=+++*+++===-::--==========-
                ++++=++==============-::::-==========+-
                +++=================--::::-============-
               .+++================---:::::============+.
               :++++===========-:-===-:::::-==========++-
               =+++++=======-==----:-::::::-===========++=
               +++++========-::-----::::::::-==========++++.
               #+++++=======-::::::::--------==========+**+=
              -#+++++=======-::::::::::::-==#%##***+====:...
              **+++++======---::::::::::-=--*%%%%%%%%%#*
              **+++++=======--:::::::::-=-:-=%%%%%%%%%%%:
```

</details>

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
  രിധുൻ ഗുജ്ജ &nbsp;·&nbsp; రిదున్ గుజ్జ
  <br>
  <sub>Malayalam, Telugu. Same name.</sub>
</p>
