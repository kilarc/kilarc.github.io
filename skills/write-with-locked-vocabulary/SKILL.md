---
{
  "name": "write-with-locked-vocabulary",
  "description": "Write or rewrite English using only AVL ranks 1–500 and essential research terms, lock the first one or two synonymous choices per meaning, and check and revise until no vocabulary violations remain. Use for strict word lists, AVL 500, no synonym rotation, or one-choice and two-choice versions. Apply the limit to articles, pronouns, prepositions, auxiliaries and all other function words too."
}
---

# Write with locked vocabulary

## Constraints

- Use `references/avl-1-500.json` as the exact list. Allow its headwords and explicitly listed inflections, plus a frozen inventory of indispensable research terms. Do not substitute AWL, basic English 500, NGSL, or all AVL entries.
- Apply the restriction to every word class. Do not add a function-word exception. Omit unavailable function words or rebuild the sentence with allowed words.
- Accept awkward, repetitive, compressed or approximate wording. Keep working within the restriction; do not declare polished grammar unavailable and stop. Preserve each source point as closely as possible. Do not widen exceptions to get a pass.
- Keep numbers, comparison direction, negation, uncertainty, named entities, citations and technical distinctions. Do not repair factual/contextual errors unless requested. Never drop a claim or negation merely to pass a word check.
- Use supplied writing samples. Keep repeated words and familiar constructions; avoid synonym rotation and deliberate spelling errors. Do not promise any AI-detector score.

## Frozen policy

Read `references/policy-schema.md`. Keep task drafts and reports outside this skill.

1. Extract all target text in source order, including headings, captions, tables and footnotes. Keep a checklist of source points so no content disappears.
2. Inspect the 500-entry inventory and source. Create `policy.json`: essential technical terms with reasons, exact protected source literals with provenance, and sense-specific synonym concepts.
3. Derive technical terms from actual research concepts. Never label ordinary connecting words or convenient synonyms as technical. Use the same frozen technical inventory for both variants.
4. Protect only exact original names, citation/reference literals, identifiers, units or notation that need literal fidelity. Do not protect new prose, clauses, paragraphs, tables or sections to skip validation. Capitals alone create no exemption.
5. Group genuinely interchangeable words and near-synonyms in the same contextual concept, including technical synonyms. Do not split concepts merely because spelling or part of speech differs. Different real senses can use different groups. Inflections count as the same lemma. Review multiword paraphrases too.
6. Keep all choices inside the vocabulary inventory; synonym permission does not create word permission. Apply the cap to synonymous function words too when allowed, without collapsing different grammatical meanings.

## Draft and verify

For each cap, use separate text, ledger and immutable lock files. If both variants are requested, produce cap 1 and cap 2. Two is a maximum, not a quota.

1. Draft all source points using the allowed inventory. In each meaning, retain the earliest permitted lemma(s) in reading order: first one or first two. Fix illegal words before freezing.
2. Run `python scripts/vocabulary_gate.py inventory draft.txt --policy policy.json`. Annotate every nonprotected token with exact offsets, lemma and contextual concept in `ledger.json`. Review concept grouping against the actual context. Set `semantic_review_complete` only after completing that review.
3. Freeze initial choices once:

   ```text
   python scripts/vocabulary_gate.py lock draft.txt --policy policy.json --ledger ledger.json --cap 1 --locks locks-1.json
   ```

   For cap 2, use `--cap 2` and a separate lock file. Never overwrite existing locks or change policy/lexicon hashes to pass a revision.
4. Check the actual text:

   ```text
   python scripts/vocabulary_gate.py check draft.txt --policy policy.json --ledger ledger.json --locks locks-1.json --report report-1.json
   ```

5. Replace every out-of-list word and unselected synonym with a locked allowed choice or allowed paraphrase. Delete unnecessary words, split or compress sentences, update annotation offsets and recheck meaning. Repeat until exit code 0 and `passed: true`. Do not deliver a failed draft after a fixed number of attempts. Do not weaken the validator, add convenience exceptions, reset locks or redefine concepts to conceal synonym violations.
6. Compare the source-point checklist. Repair missing points, reversed comparisons or lost negation within the frozen vocabulary, then rerun. If progress stalls, reconstruct one source point at a time. Do not claim the constraint is impossible. An empty result, lost sections or replacement by opaque symbols is not completion.
7. For Word/PDF, use the relevant artifact workflow. Extract text from the final exported file in the same reading order, annotate those exact bytes, and run the gate again. Include all editable text and inspect any text-bearing images. Never claim a file passes from an earlier draft report. Any final edit invalidates the earlier report.
8. Deliver only passing versions. Briefly identify cap 1/cap 2 in Korean. Keep policies, ledgers, locks and reports internal unless requested. Describe code results as lexical checks; do not claim automatic infallible semantic synonym detection.

## Resources

- `scripts/vocabulary_gate.py`: exact vocabulary validation, exhaustive token coverage, first-choice locks and reports; Python standard library only.
- `scripts/test_vocabulary_gate.py`: executable release-gate tests.
- `references/policy-schema.md`: exact schemas and scope requirements.
- `references/avl-1-500.json`: fixed ranked list with listed inflections and provenance.
