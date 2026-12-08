# Policy and annotation schema

Use UTF-8 text and JSON. Character offsets are Python Unicode character indices in the exact UTF-8 text, read without newline conversion. Do not normalize line endings after annotation.

## Policy

```json
{
  "technical": [
    {"text": "injury", "lemma": "injury", "reason": "Player injury outcome studied in the source"},
    {"text": "injuries", "lemma": "injury", "reason": "Explicit plural of the same necessary research term"}
  ],
  "protected": [
    {"text": "EPL", "kind": "name", "source": "Exact league identifier from the source"}
  ],
  "concepts": {
    "research-action": {"meaning": "Examine a research question in this context", "lemmas": ["examine", "investigate"]},
    "player-injury": {"meaning": "A player injury", "lemmas": ["injury"]}
  }
}
```

List each allowed technical inflection; do not infer derivatives. A multiword exception must be a genuine fixed technical term, never a drafted clause or a way to smuggle connecting words into the list. Prefer an accepted technical abbreviation where possible. The validator rejects ordinary function words added as technical terms.

Protected kinds: `name`, `citation`, `reference`, `identifier`, `unit`, `notation`. Require exact source literals and provenance. Exclude these literal source strings from synonym counts; they are not stylistic alternatives. Do not auto-exempt quoted prose, capitalized words, bibliography-like lines or entire reference sections. Preserve actual source numerals and mathematical relationships independently.

Define a contextual concept for every ordinary/technical lexical choice. Group actual synonyms together; do not invent different concepts to evade a cap. Distinct senses may use separate concepts. Count lemmas, not appearances or inflections. Review phrase-level paraphrases manually as well; the script verifies the declared sense map rather than discovering all synonyms.

## Ledger

Run `inventory` for exact offsets and SHA256 first. Every token not protected or purely numeric requires one annotation:

```json
{
  "text_sha256": "SHA256_OF_EXACT_DRAFT_BYTES",
  "semantic_review_complete": true,
  "occurrences": [
    {"start": 0, "end": 7, "lemma": "examine", "concept": "research-action"},
    {"start": 8, "end": 15, "lemma": "injury", "concept": "player-injury"}
  ]
}
```

Only mark the review complete after inspecting actual contextual meanings, including near-synonyms and multiword paraphrases. This flag records the agent's review; it does not turn code into a semantic classifier. Recheck after every edit. Missing, duplicate, stale, wrong-offset or unreviewed annotations fail validation.

## Locks

`lock` retains the first distinct permitted lemma(s) per concept from the initial full draft. It can freeze the first choices even when the initial draft contains later synonym violations: the next check requires removing those later choices. Out-of-list words must be fixed before freezing. Do not overwrite locks.

An initial draft must cover every source point before freezing, because a concept absent at that stage has no chosen word. Freeze policy and lexicon hashes with the locks. For genuinely new user-authorized source content, start a new expanded task rather than silently resetting the previous locks.

## Artifact scope

Include every editable prose field from the exported artifact in reading order. Protect literal source references only at exact span level. Compare all final source points, quantities, negation, comparisons, conditions, uncertainty and technical distinctions against the original. Approximate wording is allowed; missing content is not. A passing earlier draft cannot certify a changed final file.
