#!/usr/bin/env python3
"""Deterministic lexical gate; contextual synonym membership is explicitly annotated."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

LEXICON = Path(__file__).resolve().parents[1] / 'references/avl-1-500.json'
TOKEN = re.compile(r'\w+(?:[-\u2010\u2011\u2019\u0027]\w+)*', re.UNICODE)
FUNCTION = set('a an the i me my mine we us our ours you your yours he him his she her hers it its they them their theirs this that these those who whom whose which what where when why how and or but if because although though while as than then so also yet nor for of in on at to from by with without into onto upon through throughout during before after between among under over below above behind beyond is am are was were be being been have has had having do does did done doing can could may might must shall should will would not no yes all any some each every either neither both such there here'.split())

def digest(data):
    return hashlib.sha256(data).hexdigest()

def canonical(obj):
    return digest(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8'))

def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def norm(text):
    return unicodedata.normalize('NFKC', text).lower()

def policy_errors(policy):
    errors = []
    for term in policy.get('technical', []):
        text = term.get('text', '')
        if not text or not term.get('lemma') or not term.get('reason', '').strip():
            errors.append({'type': 'invalid_technical_term', 'term': text})
        if norm(text) in FUNCTION:
            errors.append({'type': 'function_word_disguised_as_technical', 'term': text})
    kinds = {'name', 'citation', 'reference', 'identifier', 'unit', 'notation'}
    for item in policy.get('protected', []):
        if not item.get('text') or item.get('kind') not in kinds or not item.get('source', '').strip():
            errors.append({'type': 'invalid_protected_literal', 'literal': item.get('text')})
    for key, value in policy.get('concepts', {}).items():
        if not key or not value.get('meaning') or not value.get('lemmas'):
            errors.append({'type': 'invalid_concept', 'concept': key})
    return errors

def inventory(text, policy):
    # Prioritize longer exact protected literals and technical phrases.
    atoms = [(x['text'], 'protected', None) for x in policy.get('protected', [])]
    atoms += [(x['text'], 'technical', norm(x['lemma'])) for x in policy.get('technical', [])]
    spans = []
    for literal, kind, lemma in sorted(atoms, key=lambda x: len(x[0]), reverse=True):
        if not literal:
            continue
        flags = 0 if kind == 'protected' else re.IGNORECASE
        pattern = r'(?<!\w)' + re.escape(literal) + r'(?!\w)'
        for m in re.finditer(pattern, text, flags):
            if not any(m.start() < e and m.end() > s for s, e, _, _ in spans):
                spans.append((m.start(), m.end(), kind, lemma))
    tokens = []
    for start, end, kind, lemma in spans:
        if kind == 'technical':
            tokens.append({'start': start, 'end': end, 'text': text[start:end], 'technical_lemma': lemma})
    for m in TOKEN.finditer(text):
        if any(m.start() < e and m.end() > s for s, e, _, _ in spans):
            continue
        if m.group().isdecimal():
            continue
        tokens.append({'start': m.start(), 'end': m.end(), 'text': m.group()})
    return sorted(tokens, key=lambda t: t['start'])

def inspect(raw, policy, ledger, lexicon):
    text = raw.decode('utf-8')
    tokens = inventory(text, policy)
    errors = policy_errors(policy)
    if not tokens:
        errors.append({'type': 'empty_lexical_output'})
    if ledger.get('text_sha256') != digest(raw):
        errors.append({'type': 'stale_text_hash'})
    if ledger.get('semantic_review_complete') is not True:
        errors.append({'type': 'semantic_review_incomplete'})
    forms = {}
    for entry in lexicon['entries']:
        for form in [entry['lemma']] + entry.get('forms', []):
            forms.setdefault(norm(form), set()).add(norm(entry['lemma']))
    annotations = {}
    for a in ledger.get('occurrences', []):
        key = (a.get('start'), a.get('end'))
        if key in annotations:
            errors.append({'type': 'duplicate_annotation', 'span': key})
        annotations[key] = a
    actual = {(t['start'], t['end']) for t in tokens}
    for key in annotations.keys() - actual:
        errors.append({'type': 'extra_annotation', 'span': key})
    chosen = {}
    for token in tokens:
        key = (token['start'], token['end'])
        annotation = annotations.get(key)
        candidates = ({token['technical_lemma']} if 'technical_lemma' in token
                      else forms.get(norm(token['text']), set()))
        if not candidates:
            errors.append({'type': 'out_of_list', **token})
        # Reject Unicode homoglyphs/compatibility disguises outside exact protected literals.
        if not token['text'].isascii():
            errors.append({'type': 'non_ascii_lexical_form', **token})
        if annotation is None:
            errors.append({'type': 'missing_annotation', **token})
            continue
        lemma = norm(annotation.get('lemma', ''))
        concept = annotation.get('concept', '')
        if lemma not in candidates:
            errors.append({'type': 'wrong_lemma', 'lemma': lemma, **token})
        group = policy.get('concepts', {}).get(concept)
        if not group or lemma not in [norm(w) for w in group.get('lemmas', [])]:
            errors.append({'type': 'invalid_concept_membership', 'concept': concept, 'lemma': lemma, **token})
        if concept and lemma:
            values = chosen.setdefault(concept, [])
            if lemma not in values:
                values.append(lemma)
    return tokens, chosen, errors

def check(raw, policy, ledger, locks, lexicon):
    tokens, choices, errors = inspect(raw, policy, ledger, lexicon)
    if locks.get('policy_sha256') != canonical(policy):
        errors.append({'type': 'frozen_policy_changed'})
    if locks.get('lexicon_sha256') != canonical(lexicon):
        errors.append({'type': 'frozen_lexicon_changed'})
    cap = locks.get('cap')
    if cap not in (1, 2):
        errors.append({'type': 'invalid_cap'})
    for concept, lemmas in choices.items():
        allowed = locks.get('choices', {}).get(concept, [])
        if cap in (1, 2) and len(allowed) > cap:
            errors.append({'type': 'invalid_lock_choices', 'concept': concept})
        for lemma in lemmas:
            if lemma not in allowed:
                errors.append({'type': 'unselected_synonym', 'concept': concept, 'lemma': lemma, 'allowed': allowed})
        if cap in (1, 2) and len(lemmas) > cap:
            errors.append({'type': 'synonym_cap_exceeded', 'concept': concept, 'lemmas': lemmas, 'cap': cap})
    return {'passed': not errors, 'text_sha256': digest(raw), 'cap': cap,
            'checked_tokens': len(tokens), 'violations': len(errors), 'errors': errors,
            'semantic_basis': 'contextual concepts explicitly reviewed and annotated by the authoring agent'}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    for action in ('inventory', 'lock', 'check'):
        p = sub.add_parser(action)
        p.add_argument('text')
        p.add_argument('--policy', required=True)
        if action != 'inventory':
            p.add_argument('--ledger', required=True)
            p.add_argument('--locks', required=True)
        if action == 'lock':
            p.add_argument('--cap', type=int, choices=(1, 2), required=True)
        if action == 'check':
            p.add_argument('--report')
    args = parser.parse_args()
    try:
        raw = Path(args.text).read_bytes()
        policy = load(args.policy)
        lexicon = load(LEXICON)
        if [x['rank'] for x in lexicon['entries']] != list(range(1, 501)):
            raise ValueError('Lexicon must contain exactly ranks 1 through 500')
        if args.action == 'inventory':
            result = {'text_sha256': digest(raw), 'tokens': inventory(raw.decode('utf-8'), policy), 'policy_errors': policy_errors(policy)}
        elif args.action == 'lock':
            tokens, choices, errors = inspect(raw, policy, load(args.ledger), lexicon)
            if errors:
                print(json.dumps({'passed': False, 'errors': errors}, ensure_ascii=False, indent=2))
                return 1
            result = {'version': 1, 'cap': args.cap, 'initial_text_sha256': digest(raw),
                      'policy_sha256': canonical(policy), 'lexicon_sha256': canonical(lexicon),
                      'choices': {c: values[:args.cap] for c, values in choices.items()}}
            # Exclusive creation prevents accidental re-locking after revisions.
            with Path(args.locks).open('x', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
        else:
            result = check(raw, policy, load(args.ledger), load(args.locks), lexicon)
            if args.report:
                Path(args.report).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result.get('passed', True) else 1
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({'passed': False, 'configuration_error': str(exc)}, ensure_ascii=False))
        return 2

if __name__ == '__main__':
    sys.exit(main())
