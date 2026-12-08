---
title: "Could Club Injury Insurance Work in K League 1?"
excerpt: "An actuarial study of when a K League 1 club could afford injury cover at a price an insurer could accept, using the EPL as a benchmark."
preview_image: /images/projects/k-league-player-cover.webp
preview_image_alt: "Suwon Samsung Bluewings player Lee Ki-je on the pitch in a blue kit during a K League 1 match."
---

When several players are injured at once, a club can keep paying their wages while facing losses on the pitch and in its finances. An insurance contract could take on some of that risk. But the club has a limit to what it can pay, and the insurer needs enough premium to cover claims, expenses and the capital it sets aside for bad seasons.

I use the English Premier League (EPL) as a benchmark to ask **whether those two prices can overlap in K League 1, and what would have to be true for that to happen**. I estimate losses for each club and test how the answer changes with the deductible, the insurer’s expenses and the cost of capital. This page summarizes the current version of the paper.

<figure class="research-figure">
  <img src="{{ '/images/projects/k-league-match-cover.webp' | relative_url }}" alt="Players on the pitch during the 2012 Suwon Samsung Bluewings and Seongnam Ilhwa Chunma match." width="1440" height="768" decoding="async">
  <figcaption>Suwon Samsung Bluewings vs Seongnam Ilhwa Chunma at Suwon World Cup Stadium, April 2012. <a href="https://commons.wikimedia.org/wiki/File:20120428_Suwon_vs_Seongnam.jpg">Photograph by Fetx2002</a> · <a href="https://creativecommons.org/licenses/by-sa/3.0/">CC BY-SA 3.0</a> · cropped.</figcaption>
</figure>

## What an injury costs a club

I estimate three components at match level: wages tied to injured absences, an estimated loss in player value, and an estimated loss of income associated with league position. The last two can affect a club’s finances without immediately appearing as a cash payment. I compare two ways of handling match and league income, one using a broader measure of match income and one isolating income that changes with the result.

The estimates use six Football Manager 2024 runs of one season per league, covering **12 K League 1 clubs in 2023 and 20 EPL clubs in 2023/24**. I used the simulation because comparable public records of club injuries, player costs and finances are limited. In these runs, the EPL averaged more injuries per club (52.2 versus 46.8), while K League 1 averaged more days missed (615.1 versus 570.7). Which league looks riskier depends on which measure you start with. In the broader loss estimate, wages were the largest component for K League 1, and player value was the largest for the EPL.

<figure class="research-figure">
  <a href="{{ '/images/projects/football-injury-loss-components.png' | relative_url }}"><img src="{{ '/images/projects/football-injury-loss-components.png' | relative_url }}" alt="Stacked bars show the shares of wages, player value and league-position income in estimated injury losses. In the level version, wages account for 43.4% in K League 1 and player value accounts for 38.5% in the EPL." width="2200" height="1300" loading="lazy" decoding="async"></a>
  <figcaption>What makes up estimated injury losses in each league under the two income measures. The bars show shares of the total, so similar shares can represent very different amounts of money. From Figure 1a of the paper.</figcaption>
</figure>

## When the club and insurer can agree on a price

I fit a loss distribution to each club and simulate 100,000 half-season totals per club, accounting for the fact that losses in nearby matches can be related. On the insurer side, the minimum premium pays for expected claims, operating expenses and the cost of capital. On the club side, the maximum premium depends on its resources and how much it values protection against a large loss. The pricing test is met when the club’s maximum is at least the insurer’s minimum. The season result adds the prices across two separately modelled half-season policies.

| Contract and capital assumptions | EPL | K League 1 |
| --- | ---: | ---: |
| No deductible, 15% expense ratio | 0 of 20 | 0 of 12 |
| Deductible equal to expected half-season loss, 5% expense ratio, 3% half-year cost of capital | 10 of 20 | 3 of 12 |
| Same terms, with capital based on expected shortfall | 8 of 20 | 2 of 12 |

The middle row is the paper’s reference scenario, with assumed club risk aversion set to 3. The deductible leaves a club responsible for losses up to what it would normally expect in a half-season. Insurance pays above that threshold. The stricter capital test uses the average loss in the tail of the distribution, which makes fewer clubs clear the pricing test at those terms.

<figure class="research-figure">
  <a href="{{ '/images/projects/fm24-expense-ratio.png' | relative_url }}"><img src="{{ '/images/projects/fm24-expense-ratio.png' | relative_url }}" alt="Line chart showing the proportion of clubs meeting the pricing test at different expense ratios. At 5%, the EPL share is 50% and the K League 1 share is 25%." width="1344" height="733" loading="lazy" decoding="async"></a>
  <figcaption>How many clubs meet the full-season pricing test as the insurer’s expense ratio changes. This comparison holds the reference deductible, cost of capital and club risk aversion fixed. From Figure 5a of the paper.</figcaption>
</figure>

## What carries over to K League 1

The two leagues show a similar pattern in the model. The pricing gap narrows when clubs cover their usual losses and buy protection for an unusually costly half-season. The same terms reach fewer K League 1 clubs. At the reference terms, **six** K League 1 clubs meet the test in the first half and **one** does in the second. When the half-year cost of capital falls from 3% to 1%, the full-season result rises from **three to eight**. In this simulation, financing an insurance pool cheaply is therefore a material part of whether the contract works.

The K League 1 pool needs less capital in absolute terms. At the reference deductible, the broader loss estimate implies about **₩1.42 billion** in first-half capital, compared with **₩102.87 billion** for the EPL pool. This is a modelled capital requirement for the league pool. It illustrates the scale a league-backed pool or specialist insurer would have to consider under these assumptions.

## What would test the result outside the simulation

The six runs repeat one season in each league. The paper compares its contract with the broad type of cover described for EPL clubs, whose actual premiums and deductibles are unavailable in the study. The next test is to compare the model’s estimated losses with real injury and financial records across seasons and see whether the pricing range survives. The assumptions about player-value losses, club resources and actual policy terms matter for that comparison.

[Data extraction code used to prepare the simulation inputs](https://github.com/kilarc/fmsave-fm24)


Cover photograph: <a href="https://commons.wikimedia.org/wiki/File:220410_K%EB%A6%AC%EA%B7%B81_FC_%EC%84%9C%EC%9A%B8_vs_%EC%88%98%EC%9B%90_%EC%82%BC%EC%84%B1_%EB%B8%94%EB%A3%A8%EC%9C%99%EC%A6%88_(%EC%9D%B4%EA%B8%B0%EC%A0%9C).jpg">Explicit</a> · <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> · cropped.
