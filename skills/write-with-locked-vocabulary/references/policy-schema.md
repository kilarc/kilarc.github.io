# Task contract

Use UTF-8 files. Preserve exact text bytes when calculating SHA256 and annotation offsets. Offsets are Python Unicode character positions, not byte offsets. Freeze the policy and vocabulary before revision; changing them requires a real user-authorized condition change and a new declared contract.

## Generic lexicon

```json
{
  "source": "The actual user-specified list, sample or criterion",
  "case_sensitive": false,
  "entries": [
    {"lemma": "study", "forms": ["studies"]},
    {"lemma": "examine", "forms": ["examines", "examined"]}
  ]
}
```

There is no required name, rank system or entry count. List only authorized forms. If the user permits only exact sample forms, treat each observed form as a lexical choice unless an explicitly approved lemma map groups them. Do not infer derivations or alternate spellings.

## Policy

```json
{
  "declaration": "적용 조건 1: 지정 목록의 단어만 사용. 2: 같은 의미의 첫 단어 하나만 유지. 3: 예외 없음.",
  "conditions_declared_to_user": true,
  "conditions": [
    {"id": "vocabulary", "original": "지정 목록만", "interpreted": "lexicon.json에 명시된 형태만 허용", "validator": "vocabulary"},
    {"id": "synonyms", "original": "유의어 하나", "interpreted": "문맥상 같은 의미는 첫 lemma 하나로 고정", "validator": "synonyms"},
    {"id": "exceptions", "original": "예외 없이", "interpreted": "허용 목록 밖 예외 없음", "validator": "exceptions"}
  ],
  "exception_mode": "none",
  "exceptions": [],
  "synonym_cap": 1,
  "concepts": {
    "research-action": {"meaning": "Examine this research question", "lemmas": ["examine", "analyze"]}
  },
  "forbidden": [],
  "required": [],
  "max_occurrences": {},
  "extra_checks": {}
}
```

Declare the conditions in the actual conversation before setting `conditions_declared_to_user` true. This is an audit record, not a substitute for showing them. Each condition must bind to `vocabulary`, `synonyms`, `exceptions`, `scope`, `inflections`, `case`, `forbidden`, `required`, `max_occurrences`, or `extra:<id>`. Use the corresponding built-in field or a registered custom check; never leave a condition unbound.

Omit `synonym_cap` or set it to null when no synonym cap was requested. Positive integers are supported. A cap is per contextual meaning, not a cap on repetitions. Without a cap, semantic annotation is not required just for vocabulary checking.

Ordinary numerals and punctuation are outside lexical-word matching. Declare this scope explicitly. If the user's conditions include numeric tokens, formatting, sentence structure or another rule not captured by the built-in gate, register an `extra:<id>` checker instead of pretending the vocabulary gate covers it.

### Exception decisions

Default `exception_mode` is `none`, which disallows every exception even if a list was accidentally populated with an approval. Under `approved-only`, only entries with `decision: approved` and an actual user approval record can apply:

```json
{"id":"term-1","text":"injury","lemma":"injury","kind":"term","decision":"approved","approval":"Exact user message permitting this term"}
```

Use `kind: literal` only for an explicitly approved exact name/citation/notation string that is excluded from matching. A term remains part of synonym checks. Use `decision: rejected` or `pending` to preserve a proposal for auditing without granting permission. Never invent approval, infer it from silence or recycle approval from a different task. If an otherwise rejected string is already part of the original allowed vocabulary, its normal in-list use remains permitted; the rejection denies only an exception.

## Ledger for synonym checks

```json
{
  "text_sha256": "SHA256_OF_EXACT_TEXT_BYTES",
  "semantic_review_complete": true,
  "occurrences": [
    {"start":0,"end":7,"lemma":"examine","concept":"research-action"}
  ],
  "additional_checks": {}
}
```

Every checked token requires one annotation when a synonym cap is active. Perform real contextual review before setting the review flag. Missing/duplicate annotations, wrong offsets, changed text hashes and invented concept membership fail. Contextual grouping and point-by-point meaning preservation remain the authoring agent's responsibility.

## Additional conditions

Register `extra_checks: {"rule-id": {"sha256":"SHA256_OF_ACTUALLY_EXECUTED_CHECKER", "description":"What it checks"}}` and bind a condition to `extra:rule-id`. Execute the checker, then put its actual result in `ledger.additional_checks["rule-id"]` with `passed`, `text_sha256`, and `checker_sha256`. The gate requires an exact successful match; it does not execute arbitrary paths or trust a stale success. Never fabricate a checker result.

## Final output

After final text checks, show each declared condition with its compliance result. Do not claim a hidden exception is necessary. If the user rejects an optional exception, continue under the unchanged rule with simpler or approximate wording, preserving each source point as closely as permitted.
