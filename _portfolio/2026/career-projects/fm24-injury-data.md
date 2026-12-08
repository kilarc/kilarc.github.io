---
title: "Football Injury Insurance with FM24"
excerpt: "A simulation study on when football clubs and insurers could agree on a price for injury cover in the EPL and K League 1."
preview_image: /images/home/fm24-research.jpg
preview_image_alt: "A laptop displaying data analysis software."
---

Could a club afford injury cover at a price an insurer would accept? I use Football Manager 2024 save data to test that question for the English Premier League (EPL) and K League 1. This page summarizes the current version of the study and its simulation results.

## What goes into an injury loss

The study uses six FM24 runs for each league, covering 20 EPL clubs in 2023/24 and 12 K League 1 clubs in 2023. The EPL had more injuries per club in the simulations (52.2 versus 46.8), while K League 1 clubs averaged more days missed (615.1 versus 570.7). The two measures describe different parts of the risk, and neither tells us on its own how much an injury costs the club.

I estimate match-level losses from wage-related costs, changes in player value and the financial effect of a change in league position. I then simulate 100,000 half-season losses per club. The insurer's minimum premium includes expected claims, expenses and the cost of capital. On the club side, I estimate the most it would pay given its budget and assumed aversion to a bad financial outcome.

## When the prices overlap

With no deductible and a 15% expense ratio, the model found no club in either league whose maximum premium could cover the insurer's minimum. In a separate scenario, I set the deductible to the club's expected half-season loss, the expense ratio to 5%, the half-year cost of capital to 3%, and the risk-aversion parameter to 3. The full-season pricing test was met by **10 of 20 EPL clubs and 3 of 12 K League 1 clubs**. Using expected shortfall to calculate the capital requirement lowered those counts to eight and two.

<figure class="cw2-figure">
  <a href="{{ '/images/projects/fm24-expense-ratio.png' | relative_url }}">
    <img src="{{ '/images/projects/fm24-expense-ratio.png' | relative_url }}" alt="The share of clubs meeting the full-season pricing test across expense assumptions. At a 5% expense ratio, the share is 50% in the EPL and 25% in K League 1." width="1344" height="733" loading="lazy" decoding="async">
  </a>
  <figcaption>Share of clubs meeting the full-season pricing test at selected expense ratios. The deductible, cost of capital and risk aversion stay fixed at the values described above. This chart is from Figure 5a of the current paper.</figcaption>
</figure>

## What I still want to test

The six runs repeat one season per league. Injuries, wages and finances come from the game, and the actual terms of EPL club policies would be needed to compare modeled premiums with market prices. Real club data and additional seasons would help test whether these results hold outside the simulation.

[FM24 data extraction repository](https://github.com/kilarc/fmsave-fm24)
