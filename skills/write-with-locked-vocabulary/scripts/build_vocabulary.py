#!/usr/bin/env python3
"""Build an explicit vocabulary from supplied samples/lists; no built-in word list."""
import argparse
import json
from pathlib import Path
from vocabulary_gate import TOKEN, digest, norm

def build(samples, word_lists, operation='union', case_sensitive=False):
    sources=[];sets=[]
    for path in samples+word_lists:
        p=Path(path);raw=p.read_bytes();text=raw.decode('utf-8-sig')
        if path in word_lists:
            words=[line.strip() for line in text.splitlines() if line.strip()]
            if any(not TOKEN.fullmatch(w) for w in words): raise ValueError('Word-list lines must each contain one complete word')
        else: words=[m.group() for m in TOKEN.finditer(text) if not m.group().isdecimal()]
        sets.append({w if case_sensitive else norm(w) for w in words})
        sources.append({'file':p.name,'sha256':digest(raw),'kind':'sample' if path in samples else 'word-list'})
    if not sets: raise ValueError('Supply at least one sample or word list')
    words=set.union(*sets) if operation=='union' else set.intersection(*sets)
    if not words: raise ValueError('The selected sources produced an empty vocabulary')
    return {'source':sources,'operation':operation,'case_sensitive':case_sensitive,'entries':[{'lemma':w,'forms':[]} for w in sorted(words)]}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--sample',action='append',default=[]);p.add_argument('--words',action='append',default=[]);p.add_argument('--operation',choices=['union','intersection'],default='union');p.add_argument('--case-sensitive',action='store_true');p.add_argument('--out',required=True);args=p.parse_args()
    result=build(args.sample,args.words,args.operation,args.case_sensitive)
    Path(args.out).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'file':str(Path(args.out).resolve()),'entries':len(result['entries']),'operation':args.operation}))

if __name__=='__main__': main()
