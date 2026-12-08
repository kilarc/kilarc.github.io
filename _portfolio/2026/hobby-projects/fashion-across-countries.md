---
title: "Fashion Across Countries"
excerpt: "A seven-country text analysis of the language used in clothing histories and contemporary brand descriptions."
preview_image: /images/home/fashion-research.jpg
preview_image_alt: "Folded clothes and shoes on display shelves."
---

Does the language used to describe clothes today still echo how people write about clothing history? I explore that question through texts associated with South Korea, Japan, China, France, Italy, Spain and the United Kingdom. These are the data and exploratory results in the current version of my notebook.

## Building the comparison

I started with Wikipedia articles about dress and fashion, grouped passages by country and period, and grouped clothing terms into 12 categories. I then collected available text about selected brands, including material about designers and signature pieces and some brand and product pages. The collection stage identified **69 distinct brands**, with usable text for **64 brands** and **9,350 paragraphs** in that part of the corpus.

The first comparison looks at which clothing categories take up more of the vocabulary in each reference corpus. I also compare term distributions and use sentence embeddings as a second way to compare language across the texts.

<figure class="cw2-figure">
  <a href="{{ '/images/projects/fashion-category-heatmap.png' | relative_url }}">
    <img src="{{ '/images/projects/fashion-category-heatmap.png' | relative_url }}" alt="Heatmap showing the shares of twelve clothing vocabulary categories for seven national collections and a shared Western reference collection." width="1056" height="746" loading="lazy" decoding="async">
  </a>
  <figcaption>Share of clothing terms in 12 categories across the seven countries and a shared Western reference corpus. The color represents the share of a category within each text collection. This is the original chart from the notebook, with Korean labels.</figcaption>
</figure>

## What the current comparison suggests

One comparison looks at luxury and mass-market brand texts alongside historical passages about upper-class and everyday dress. In six of the seven country groups, the luxury-brand texts showed a stronger relative association with vocabulary from the upper-class passages than the mass-market texts did. South Korea showed a small difference in the other direction in this run.

I treat this as a pattern in the language of the selected sources. Some brands have detailed entries and product descriptions, and others have much less material. Translation and the way I label historical passages can also affect which words count as similar. To study what people actually prefer or buy, I would need consumer data alongside the text analysis.
