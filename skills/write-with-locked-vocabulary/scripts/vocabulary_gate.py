#!/usr/bin/env python3
"""Check a frozen, explicitly declared, task-specific vocabulary contract."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

TOKEN = re.compile(r'\w+(?:[-\u2010\u2011\u2019\u0027]\w+)*', re.UNICODE)
BUILTINS = {'vocabulary', 'synonyms', 'exceptions', 'scope', 'inflections', 'case', 'forbidden', 'required', 'max_occurrences'}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def canonical(obj):
    return digest(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())

def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def norm(text):
    return unicodedata.normalize('NFKC', text).lower()

def key(text, lexicon):
    return text if lexicon.get('case_sensitive', False) else norm(text)

def policy_errors(policy):
    errors=[]
    if not policy.get('declaration', '').strip() or policy.get('conditions_declared_to_user') is not True:
        errors.append({'type':'conditions_not_declared'})
    conditions=policy.get('conditions', [])
    if not conditions:
        errors.append({'type':'conditions_missing'})
    seen=set()
    for condition in conditions:
        cid=condition.get('id')
        validator=condition.get('validator', '')
        if not cid or cid in seen or not condition.get('original') or not condition.get('interpreted'):
            errors.append({'type':'invalid_condition', 'condition':cid})
        seen.add(cid)
        if validator not in BUILTINS and not (validator.startswith('extra:') and validator[6:] in policy.get('extra_checks', {})):
            errors.append({'type':'unbound_condition', 'condition':cid, 'validator':validator})
    mode=policy.get('exception_mode', 'none')
    if mode not in ('none', 'approved-only'):
        errors.append({'type':'invalid_exception_mode'})
    for item in policy.get('exceptions', []):
        if not item.get('id') or not item.get('text') or item.get('kind') not in ('term','literal') or item.get('decision') not in ('approved','rejected','pending'):
            errors.append({'type':'invalid_exception', 'id':item.get('id')})
        if item.get('decision')=='approved':
            if mode=='none':
                errors.append({'type':'exception_under_no_exception_policy', 'id':item.get('id')})
            if not item.get('approval','').strip():
                errors.append({'type':'exception_approval_missing', 'id':item.get('id')})
            if item.get('kind')=='term' and not item.get('lemma'):
                errors.append({'type':'exception_lemma_missing', 'id':item.get('id')})
    cap=policy.get('synonym_cap')
    if cap is not None and (type(cap) is not int or cap<1):
        errors.append({'type':'invalid_synonym_cap'})
    for cid, group in policy.get('concepts', {}).items():
        if not cid or not group.get('meaning') or not group.get('lemmas'):
            errors.append({'type':'invalid_concept', 'concept':cid})
    return errors

def inventory(text, policy):
    approved=[x for x in policy.get('exceptions', []) if policy.get('exception_mode')=='approved-only' and x.get('decision')=='approved' and x.get('approval')]
    spans=[]
    for item in sorted(approved, key=lambda x:len(x['text']), reverse=True):
        for m in re.finditer(r'(?<!\w)'+re.escape(item['text'])+r'(?!\w)',text):
            if not any(m.start()<e and m.end()>s for s,e,_ in spans):
                spans.append((m.start(),m.end(),item))
    tokens=[]
    for start,end,item in spans:
        if item['kind']=='term':
            tokens.append({'start':start,'end':end,'text':text[start:end],'exception_lemma':item['lemma']})
    for m in TOKEN.finditer(text):
        if m.group().isdecimal() or any(m.start()<e and m.end()>s for s,e,_ in spans):
            continue
        tokens.append({'start':m.start(),'end':m.end(),'text':m.group()})
    return sorted(tokens,key=lambda x:x['start'])

def inspect(raw, policy, ledger, lexicon):
    text=raw.decode('utf-8')
    tokens=inventory(text,policy)
    errors=policy_errors(policy)
    entries=lexicon.get('entries')
    if not isinstance(entries,list) or not entries:
        errors.append({'type':'empty_or_invalid_vocabulary'})
        entries=[]
    forms={}
    for entry in entries:
        if not isinstance(entry,dict) or not entry.get('lemma'):
            errors.append({'type':'invalid_vocabulary_entry'})
            continue
        for form in [entry['lemma']]+entry.get('forms',[]):
            forms.setdefault(key(form,lexicon),set()).add(norm(entry['lemma']))
    if not tokens:
        errors.append({'type':'empty_lexical_output'})
    semantic=policy.get('synonym_cap') is not None
    ledger=ledger or {}
    if (semantic or ledger) and ledger.get('text_sha256')!=digest(raw):
        errors.append({'type':'stale_text_hash'})
    if semantic and ledger.get('semantic_review_complete') is not True:
        errors.append({'type':'semantic_review_incomplete'})
    annotations={}
    for item in ledger.get('occurrences',[]):
        span=(item.get('start'),item.get('end'))
        if span in annotations:
            errors.append({'type':'duplicate_annotation','span':span})
        annotations[span]=item
    actual={(t['start'],t['end']) for t in tokens}
    for span in annotations.keys()-actual:
        errors.append({'type':'extra_annotation','span':span})
    choices={}
    for token in tokens:
        candidates={norm(token['exception_lemma'])} if 'exception_lemma' in token else forms.get(key(token['text'],lexicon),set())
        if not candidates:
            errors.append({'type':'out_of_list',**token})
        annotation=annotations.get((token['start'],token['end']))
        if not semantic:
            continue
        if annotation is None:
            errors.append({'type':'missing_annotation',**token})
            continue
        lemma=norm(annotation.get('lemma',''))
        concept=annotation.get('concept','')
        if lemma not in candidates:
            errors.append({'type':'wrong_lemma','lemma':lemma,**token})
        group=policy.get('concepts',{}).get(concept)
        if not group or lemma not in [norm(x) for x in group.get('lemmas',[])]:
            errors.append({'type':'invalid_concept_membership','concept':concept,**token})
        values=choices.setdefault(concept,[])
        if lemma not in values:
            values.append(lemma)
    def count(literal):
        return len(re.findall(r'(?<!\w)'+re.escape(literal)+r'(?!\w)',text,0 if lexicon.get('case_sensitive') else re.I))
    for word in policy.get('forbidden',[]):
        if count(word): errors.append({'type':'forbidden_word','text':word})
    for word in policy.get('required',[]):
        if not count(word): errors.append({'type':'required_word_missing','text':word})
    for word,limit in policy.get('max_occurrences',{}).items():
        if type(limit) is not int or limit<0:
            errors.append({'type':'invalid_occurrence_limit','text':word})
        elif count(word)>limit:
            errors.append({'type':'occurrence_limit_exceeded','text':word,'limit':limit,'actual':count(word)})
    for cid,spec in policy.get('extra_checks',{}).items():
        report=ledger.get('additional_checks',{}).get(cid,{})
        if not re.fullmatch(r'[0-9a-f]{64}',spec.get('sha256','')) or not spec.get('description'):
            errors.append({'type':'invalid_extra_checker','check':cid})
        if report.get('passed') is not True or report.get('text_sha256')!=digest(raw) or report.get('checker_sha256')!=spec.get('sha256'):
            errors.append({'type':'extra_check_missing_stale_or_failed','check':cid})
    return tokens,choices,errors

def check(raw, policy, ledger, locks, lexicon):
    tokens,choices,errors=inspect(raw,policy,ledger,lexicon)
    if locks.get('policy_sha256')!=canonical(policy): errors.append({'type':'frozen_policy_changed'})
    if locks.get('lexicon_sha256')!=canonical(lexicon): errors.append({'type':'frozen_lexicon_changed'})
    cap=policy.get('synonym_cap')
    if locks.get('cap')!=cap: errors.append({'type':'frozen_cap_changed'})
    if cap is not None:
        for concept,lemmas in choices.items():
            allowed=locks.get('choices',{}).get(concept,[])
            if len(allowed)>cap: errors.append({'type':'invalid_lock_choices','concept':concept})
            for lemma in lemmas:
                if lemma not in allowed: errors.append({'type':'unselected_synonym','concept':concept,'lemma':lemma,'allowed':allowed})
            if len(lemmas)>cap: errors.append({'type':'synonym_cap_exceeded','concept':concept,'cap':cap})
    return {'passed':not errors,'text_sha256':digest(raw),'policy_sha256':canonical(policy),'lexicon_sha256':canonical(lexicon),'cap':cap,'checked_tokens':len(tokens),'violations':len(errors),'errors':errors}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='action',required=True)
    for action in ('inventory','lock','check'):
        p=sub.add_parser(action);p.add_argument('text');p.add_argument('--policy',required=True);p.add_argument('--lexicon',required=True)
        if action!='inventory': p.add_argument('--ledger');p.add_argument('--locks',required=True)
        if action=='check': p.add_argument('--report')
    args=parser.parse_args()
    try:
        raw=Path(args.text).read_bytes();policy=load(args.policy);lexicon=load(args.lexicon)
        if args.action=='inventory':
            tokens,_,errors=inspect(raw,policy,{},lexicon)
            result={'text_sha256':digest(raw),'tokens':tokens,'preliminary_errors':errors}
        elif args.action=='lock':
            ledger=load(args.ledger) if args.ledger else {}
            _,choices,errors=inspect(raw,policy,ledger,lexicon)
            if errors: print(json.dumps({'passed':False,'errors':errors},ensure_ascii=False,indent=2));return 1
            cap=policy.get('synonym_cap')
            result={'version':2,'cap':cap,'initial_text_sha256':digest(raw),'policy_sha256':canonical(policy),'lexicon_sha256':canonical(lexicon),'choices':{c:values[:cap] for c,values in choices.items()} if cap else {}}
            with Path(args.locks).open('x',encoding='utf-8') as f: json.dump(result,f,ensure_ascii=False,indent=2)
        else:
            result=check(raw,policy,load(args.ledger) if args.ledger else {},load(args.locks),lexicon)
            if args.report: Path(args.report).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0 if result.get('passed',True) else 1
    except (OSError,ValueError,KeyError,TypeError) as exc:
        print(json.dumps({'passed':False,'configuration_error':str(exc)},ensure_ascii=False));return 2

if __name__=='__main__': sys.exit(main())
