import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import vocabulary_gate as gate
from build_vocabulary import build

LEX={'source':'Explicit test list, not AVL','entries':[{'lemma':'examine','forms':['examines','examined']},{'lemma':'analyze','forms':[]},{'lemma':'assess','forms':[]},{'lemma':'system','forms':['systems']}]}
POLICY={'declaration':'적용 조건: 명시 목록의 형태만 허용, 유의어 첫 하나로 고정, 예외 없음.','conditions_declared_to_user':True,'conditions':[{'id':'words','original':'Use this list','interpreted':'Explicit forms only','validator':'vocabulary'},{'id':'variants','original':'One synonym','interpreted':'First lemma per meaning','validator':'synonyms'},{'id':'exceptions','original':'No exceptions','interpreted':'No exemptions','validator':'exceptions'}],'exception_mode':'none','exceptions':[],'synonym_cap':1,'concepts':{'action':{'meaning':'Examine the same question','lemmas':['examine','analyze','assess']},'system':{'meaning':'The research system','lemmas':['system']},'injury':{'meaning':'Player injury','lemmas':['injury']}}}

def ledger(text,policy=POLICY):
    anns=[]
    for token in gate.inventory(text,policy):
        word=token['text'].lower();lemma={'examines':'examine','examined':'examine','systems':'system'}.get(word,word)
        concept=next((c for c,g in policy['concepts'].items() if lemma in g['lemmas']),'unknown')
        anns.append({'start':token['start'],'end':token['end'],'lemma':lemma,'concept':concept})
    return {'text_sha256':gate.digest(text.encode()),'semantic_review_complete':True,'occurrences':anns}

def locks(policy=POLICY,lexicon=LEX):
    cap=policy.get('synonym_cap')
    return {'policy_sha256':gate.canonical(policy),'lexicon_sha256':gate.canonical(lexicon),'cap':cap,'choices':{'action':['examine','analyze','assess'][:cap],'system':['system'],'injury':['injury']} if cap else {}}

def run(text,policy=POLICY,lexicon=LEX,annot=None):
    return gate.check(text.encode(),policy,ledger(text,policy) if annot is None else annot,locks(policy,lexicon),lexicon)

class GateTests(unittest.TestCase):
    def test_arbitrary_four_entry_list(self):
        self.assertEqual(len(LEX['entries']),4)
        self.assertTrue(run('Examine system.')['passed'])

    def test_condition_declaration_required(self):
        p=copy.deepcopy(POLICY);p['conditions_declared_to_user']=False
        self.assertFalse(run('Examine system.',p)['passed'])

    def test_missing_conditions_rejected(self):
        p=copy.deepcopy(POLICY);p['conditions']=[]
        self.assertFalse(run('Examine system.',p)['passed'])

    def test_unbound_condition_rejected(self):
        p=copy.deepcopy(POLICY);p['conditions'][0]['validator']='unimplemented'
        self.assertFalse(run('Examine system.',p)['passed'])

    def test_function_words_have_no_automatic_exception(self):
        result=run('The system is in the study.')
        illegal={e.get('text') for e in result['errors'] if e['type']=='out_of_list'}
        self.assertTrue({'The','is','in','the','study'}<=illegal)

    def test_function_word_explicitly_in_list_is_allowed(self):
        p=copy.deepcopy(POLICY);p['synonym_cap']=None
        lex={'entries':[{'lemma':'the','forms':[]},{'lemma':'system','forms':[]}]}
        self.assertTrue(run('The system.',p,lex,annot={})['passed'])

    def test_cap_one_and_two(self):
        text='Examine system. Analyze system.'
        self.assertFalse(run(text)['passed'])
        p=copy.deepcopy(POLICY);p['synonym_cap']=2
        self.assertTrue(run(text,p)['passed'])
        self.assertFalse(run(text+' Assess system.',p)['passed'])

    def test_cap_is_not_hardcoded_to_two(self):
        p=copy.deepcopy(POLICY);p['synonym_cap']=3
        self.assertTrue(run('Examine system. Analyze system. Assess system.',p)['passed'])

    def test_inflections_explicitly_listed(self):
        self.assertTrue(run('Examine system. Examined systems.')['passed'])

    def test_inflections_not_automatically_inferred(self):
        p=copy.deepcopy(POLICY);p['synonym_cap']=None
        lex={'entries':[{'lemma':'system','forms':[]}]}
        self.assertFalse(run('Systems.',p,lex,annot={})['passed'])

    def test_rejected_and_pending_exceptions_do_not_apply(self):
        for decision in ('rejected','pending'):
            p=copy.deepcopy(POLICY);p['exception_mode']='approved-only';p['exceptions']=[{'id':'term','text':'injury','lemma':'injury','kind':'term','decision':decision}]
            self.assertFalse(run('Examine injury.',p)['passed'])
            self.assertTrue(run('Examine system.',p)['passed'])

    def test_approved_exception_requires_user_record(self):
        p=copy.deepcopy(POLICY);p['exception_mode']='approved-only';p['exceptions']=[{'id':'term','text':'injury','lemma':'injury','kind':'term','decision':'approved'}]
        self.assertFalse(run('Examine injury.',p)['passed'])
        p['exceptions'][0]['approval']='The user explicitly allowed injury'
        self.assertTrue(run('Examine injury.',p)['passed'])

    def test_none_mode_overrides_an_accidental_approval(self):
        p=copy.deepcopy(POLICY);p['exceptions']=[{'id':'term','text':'injury','lemma':'injury','kind':'term','decision':'approved','approval':'Accidental stale approval'}]
        self.assertFalse(run('Examine injury.',p)['passed'])

    def test_ledger_missing_or_stale(self):
        text='Examine system.';a=ledger(text);a['occurrences'].pop()
        self.assertFalse(run(text,annot=a)['passed'])
        self.assertFalse(run(text,annot=ledger('Examine systems.'))['passed'])

    def test_policy_and_vocabulary_cannot_change_during_revision(self):
        text='Examine system.';old=locks();p=copy.deepcopy(POLICY);p['exception_mode']='approved-only'
        self.assertFalse(gate.check(text.encode(),p,ledger(text,p),old,LEX)['passed'])
        lex=copy.deepcopy(LEX);lex['entries'].append({'lemma':'new','forms':[]})
        self.assertFalse(gate.check(text.encode(),POLICY,ledger(text),old,lex)['passed'])

    def test_banned_required_and_occurrence_rules(self):
        p=copy.deepcopy(POLICY);p['forbidden']=['examine']
        self.assertFalse(run('Examine system.',p)['passed'])
        p['forbidden']=[];p['required']=['analyze']
        self.assertFalse(run('Examine system.',p)['passed'])
        p['required']=[];p['max_occurrences']={'system':1}
        self.assertFalse(run('Examine system. Examine system.',p)['passed'])

    def test_case_sensitive_source(self):
        p=copy.deepcopy(POLICY);p['synonym_cap']=None
        lex={'case_sensitive':True,'entries':[{'lemma':'System','forms':[]}]}
        self.assertTrue(run('System.',p,lex,annot={})['passed'])
        self.assertFalse(run('system.',p,lex,annot={})['passed'])

    def test_extra_checks_must_match_final_bytes_and_checker(self):
        p=copy.deepcopy(POLICY);p['conditions'].append({'id':'extra','original':'An additional rule','interpreted':'Run a custom checker','validator':'extra:custom'});p['extra_checks']={'custom':{'sha256':'a'*64,'description':'Test checker'}}
        text='Examine system.';a=ledger(text,p)
        self.assertFalse(run(text,p,annot=a)['passed'])
        a['additional_checks']={'custom':{'passed':True,'text_sha256':gate.digest(text.encode()),'checker_sha256':'a'*64}}
        self.assertTrue(run(text,p,annot=a)['passed'])
        a['additional_checks']['custom']['text_sha256']='b'*64
        self.assertFalse(run(text,p,annot=a)['passed'])

    def test_empty_draft_rejected(self):
        self.assertFalse(run('123 !!!')['passed'])

    def test_sample_vocabulary_union_and_intersection(self):
        with tempfile.TemporaryDirectory() as temp:
            a=Path(temp)/'a.txt';b=Path(temp)/'b.txt';a.write_text('The system studies.',encoding='utf-8');b.write_text('System changes.',encoding='utf-8')
            union=build([str(a),str(b)],[]);intersection=build([str(a),str(b)],[],'intersection')
            self.assertEqual({e['lemma'] for e in union['entries']},{'the','system','studies','changes'})
            self.assertEqual([e['lemma'] for e in intersection['entries']],['system'])
            self.assertNotIn('study',{e['lemma'] for e in union['entries']})

    def test_real_cli_lock_then_repair_without_reset(self):
        with tempfile.TemporaryDirectory() as temp:
            d=Path(temp);text='Analyze system. Examine system.'
            for name,obj in [('policy.json',POLICY),('lexicon.json',LEX),('ledger.json',ledger(text))]: (d/name).write_text(json.dumps(obj),encoding='utf-8')
            (d/'draft.txt').write_text(text,encoding='utf-8')
            common=[str(d/'draft.txt'),'--policy',str(d/'policy.json'),'--lexicon',str(d/'lexicon.json'),'--ledger',str(d/'ledger.json'),'--locks',str(d/'locks.json')]
            script=str(Path(gate.__file__))
            def call(action): return subprocess.run([sys.executable,script,action,*common],capture_output=True,text=True)
            locked=call('lock');self.assertEqual(locked.returncode,0,locked.stdout)
            self.assertEqual(gate.load(d/'locks.json')['choices']['action'],['analyze'])
            self.assertNotEqual(call('lock').returncode,0)
            self.assertEqual(call('check').returncode,1)
            fixed='Analyze system. Analyze system.';(d/'draft.txt').write_text(fixed,encoding='utf-8');(d/'ledger.json').write_text(json.dumps(ledger(fixed)),encoding='utf-8')
            result=call('check');self.assertEqual(result.returncode,0,result.stdout)

if __name__=='__main__': unittest.main()
