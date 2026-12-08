import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import vocabulary_gate as gate

LEX = gate.load(gate.LEXICON)
POLICY = {'technical': [{'text': 'injury', 'lemma': 'injury', 'reason': 'Player injury outcome'}],
          'protected': [{'text': 'EPL', 'kind': 'name', 'source': 'Source league name'}],
          'concepts': {'investigate': {'meaning': 'Examine a question', 'lemmas': ['examine', 'analyze', 'assess']},
                       'injury': {'meaning': 'Player injury', 'lemmas': ['injury']},
                       'system': {'meaning': 'Research system', 'lemmas': ['system']}}}

def ledger(text, policy=POLICY):
    anns = []
    for token in gate.inventory(text, policy):
        word = token['text'].lower()
        lemma = {'examined': 'examine', 'systems': 'system'}.get(word, word)
        concept = next((c for c, group in policy['concepts'].items() if lemma in group['lemmas']), 'unclassified')
        anns.append({'start': token['start'], 'end': token['end'], 'lemma': lemma, 'concept': concept})
    return {'text_sha256': gate.digest(text.encode()), 'semantic_review_complete': True, 'occurrences': anns}

def locks(cap=1):
    return {'cap': cap, 'policy_sha256': gate.canonical(POLICY), 'lexicon_sha256': gate.canonical(LEX),
            'choices': {'investigate': ['examine', 'analyze'][:cap], 'injury': ['injury'], 'system': ['system']}}

class GateTests(unittest.TestCase):
    def test_exact_500(self):
        self.assertEqual([x['rank'] for x in LEX['entries']], list(range(1, 501)))

    def test_nonempty_strict_prose(self):
        text = 'Examine injury. EPL system: 3.'
        self.assertTrue(gate.check(text.encode(), POLICY, ledger(text), locks(), LEX)['passed'])

    def test_function_words_not_exempt(self):
        text = 'The system is in the EPL.'
        result = gate.check(text.encode(), POLICY, ledger(text), locks(), LEX)
        illegal = {e.get('text') for e in result['errors'] if e['type'] == 'out_of_list'}
        self.assertTrue({'The', 'is', 'in', 'the'} <= illegal)

    def test_one_vs_two_synonyms(self):
        text = 'Examine injury. Analyze injury.'
        self.assertFalse(gate.check(text.encode(), POLICY, ledger(text), locks(1), LEX)['passed'])
        self.assertTrue(gate.check(text.encode(), POLICY, ledger(text), locks(2), LEX)['passed'])

    def test_third_synonym_rejected(self):
        text = 'Examine injury. Analyze injury. Assess injury.'
        result = gate.check(text.encode(), POLICY, ledger(text), locks(2), LEX)
        self.assertIn('synonym_cap_exceeded', {e['type'] for e in result['errors']})

    def test_inflection_not_second_choice(self):
        text = 'Examine system. Examined systems.'
        self.assertTrue(gate.check(text.encode(), POLICY, ledger(text), locks(1), LEX)['passed'])

    def test_missing_annotation_rejected(self):
        text = 'Examine injury.'
        annot = ledger(text); annot['occurrences'].pop()
        self.assertFalse(gate.check(text.encode(), POLICY, annot, locks(), LEX)['passed'])

    def test_stale_text_rejected(self):
        self.assertFalse(gate.check(b'Examine system.', POLICY, ledger('Examine injury.'), locks(), LEX)['passed'])

    def test_policy_drift_rejected(self):
        p = copy.deepcopy(POLICY)
        p['technical'].append({'text': 'convenient', 'lemma': 'convenient', 'reason': 'Avoid word restriction'})
        result = gate.check(b'Examine injury.', p, ledger('Examine injury.', p), locks(), LEX)
        self.assertIn('frozen_policy_changed', {e['type'] for e in result['errors']})

    def test_function_word_technical_cheat(self):
        p = copy.deepcopy(POLICY)
        p['technical'].append({'text': 'the', 'lemma': 'the', 'reason': 'Grammar'})
        self.assertTrue(any(e['type'] == 'function_word_disguised_as_technical' for e in gate.policy_errors(p)))

    def test_empty_or_only_protected_rejected(self):
        for text in ('', 'EPL 123'):
            self.assertFalse(gate.check(text.encode(), POLICY, ledger(text), locks(), LEX)['passed'])

    def test_real_cli_frozen_first_choices(self):
        with tempfile.TemporaryDirectory() as temp:
            d = Path(temp)
            text = 'Analyze injury. Examine injury.'
            (d/'draft.txt').write_text(text, encoding='utf-8')
            (d/'policy.json').write_text(json.dumps(POLICY), encoding='utf-8')
            (d/'ledger.json').write_text(json.dumps(ledger(text)), encoding='utf-8')
            common = [str(d/'draft.txt'), '--policy', str(d/'policy.json'), '--ledger', str(d/'ledger.json'), '--locks', str(d/'locks.json')]
            script = str(Path(gate.__file__))
            result = subprocess.run([sys.executable, script, 'lock', *common, '--cap', '1'], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertEqual(gate.load(d/'locks.json')['choices']['investigate'], ['analyze'])
            again = subprocess.run([sys.executable, script, 'lock', *common, '--cap', '1'], capture_output=True, text=True)
            self.assertNotEqual(again.returncode, 0)
            # The initial draft contains a second synonym and must fail release.
            checked = subprocess.run([sys.executable, script, 'check', *common], capture_output=True, text=True)
            self.assertEqual(checked.returncode, 1)
            # Replacing it with the original locked choice passes without changing locks.
            fixed = 'Analyze injury. Analyze injury.'
            (d/'draft.txt').write_text(fixed, encoding='utf-8')
            (d/'ledger.json').write_text(json.dumps(ledger(fixed)), encoding='utf-8')
            checked = subprocess.run([sys.executable, script, 'check', *common], capture_output=True, text=True)
            self.assertEqual(checked.returncode, 0, checked.stdout)

if __name__ == '__main__':
    unittest.main()

