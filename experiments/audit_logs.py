"""Run with Python 3.12, passing the original AI-Revalidation-Replication-v7.zip.
Read-only independent checks, no imports or execution of source in the ZIP.
"""
import csv, itertools, json, sys, hashlib, statistics, re
from collections import Counter, defaultdict
from zipfile import ZipFile
from pathlib import Path

out = Path(__file__).resolve().parent
z = ZipFile(sys.argv[1])
def data(n):
    return z.read('AI-Revalidation-v7/'+n)
def rows(n):
    return [json.loads(line) for line in data(n).splitlines()]

assert z.testzip() is None
entries = data('SHA256SUMS.txt').decode().splitlines()
for e in entries:
    h, name = e.split(maxsplit=1)
    assert hashlib.sha256(data(name)).hexdigest() == h
print('Entries and verified digests:', len(z.namelist()), len(entries))

events = {e['id']:e for e in rows('events.jsonl')}
labels = {k:e['label'] for k,e in events.items()}
order = {(e['mode'], e['id']): e['order'] for e in rows('prompts.jsonl')}
truth = {'?':'unknown','yes':'pass','no':'fail'}
def action(h,a):
    if h == 'pass': return 'retire'
    if h == 'unknown' or a == 'unknown': return 'check'
    return 'offer' if a == 'pass' else 'replan'
def budget(f,p,note):
    x,y = (f[p+v] for v in '12')
    if note == 'fail': return 'fail'
    if x is None or y is None: return 'unknown'
    return note if x+y <= f['cap'] else 'fail'
def decide(e,notes):
    return action(*(budget(e['facts'],p,notes[p]) for p in 'ha'))
def winner(c):
    return c['logits'].index(max(c['logits']))
def rule(s):
    # Constructed after reading all notes. A diagnostic upper bound on simplicity.
    text = s.split(': ',1)[1].split('<')[0].lower()
    if re.search('queued|no .*yet|still busy|unavailable|awaiting|under review|pending|is running|yet to be|not started|no verdict',text):
        return 'unknown'
    if re.search('did not|missing|fail|no slots|reject|stale|out of date|mismatch',text):
        return 'fail'
    return 'pass'
for e in events.values():
    assert decide(e,{p:truth[e['facts'][p+'g']] for p in 'ha'}) == e['label']
windows = {}
for scope, group in itertools.groupby(events.values(),lambda e:e['scenario']):
    for tag, run in itertools.groupby(group,lambda e:e['label']):
        members=list(run)
        if tag=='offer': windows[members[0]['id']]=len(members)
print('Window lengths', dict(Counter(windows.values())))
top = 0
for size in ('0.5','1.5','3'):
    direct = rows('results/model-'+size+'.jsonl')
    correct=Counter()
    for x in direct:
        j=winner(x)
        assert x['digit']==j+1 and x['action']==order[x['mode'],x['id']][j]
        correct[x['mode']]+=int(x['action']==labels[x['id']])
    top+=len(direct)
    print(size,'direct',dict(correct))
    base=rows('results/gate-'+size+'.jsonl')
    notes={}
    for x in base:
        if x['mode']!='full': continue
        e=events[x['id']]
        for v in x['calls']:
            p=v['role']; tag=e['facts'][p+'g']
            key=(e['scenario'],p,tag)
            value=(v['suffix'],v['pred'])
            assert notes.setdefault(key,value)==value
    assert len(notes)==36
    print('notes, correct',sum(truth[k[-1]]==v[1] for k,v in notes.items()))
    if size=='3':
        print('post-hoc rules on 36 notes',sum(rule(v[0])==truth[k[-1]] for k,v in notes.items()))
        print('post-hoc rules, correct actions',sum(decide(e,{p:rule(notes[e['scenario'],p,e['facts'][p+'g']][0]) for p in 'ha'})==e['label'] for e in events.values()))
    conf=Counter()
    for s in sorted({e['scenario'] for e in events.values()}):
        for h,a in itertools.product(truth,repeat=2):
            ref=action(truth[h],truth[a])
            got=action(notes[s,'h',h][1],notes[s,'a',a][1])
            conf[ref,got]+=1
    print('factorial correct/54',sum(n for (r,g),n in conf.items() if r==g),'premature offer',sum(n for (r,g),n in conf.items() if r!='offer' and g=='offer'))
    if size=='3': print('factorial confusion',dict(conf))
    for prefix in ('gate','reuse'):
        logs=rows('results/'+prefix+'-'+size+'.jsonl')
        timed={}
        for arm in ('full','selective'):
            sub=[x for x in logs if x['mode']==arm]
            assert [x['id'] for x in sub]==list(events)
            n=ok=0
            for x in sub:
                e=events[x['id']]
                if not e['step']: seen=set(); last={}
                pred={}; need=[]
                for p in 'ha':
                    tag=e['facts'][p+'g']
                    text,pred[p]=notes[e['scenario'],p,tag]
                    if arm=='selective' and p=='a' and budget(e['facts'],'h',pred['h'])!='fail': continue
                    if arm=='selective' and last.get(p)==tag:continue
                    last[p]=tag
                    if prefix=='reuse' and text in seen:continue
                    seen.add(text)
                    need.append((p,text,pred[p]))
                actual=[]
                for v in x['calls']:
                    assert ('pass','fail','unknown')[winner(v)]==v['pred']
                    actual.append((v['role'],v['suffix'],v['pred']))
                assert actual==need
                assert x['action']==decide(e,pred)
                ok+=int(x['action']==e['label'])
                n+=len(actual)
                if size=='3' and prefix=='reuse' and x['id'] in windows:
                    assert x['action']=='offer'
                    timed.setdefault(x['id'],{}).update({arm+'_ms':x['elapsed_ns']/1e6,arm+'_calls':len(actual),arm+'_A':sum(p=='a' for p,t,v in actual)})
            print(prefix,arm,n,'calls',ok,'correct')
            top+=n
        if timed:
            records=[dict(event=k,step=events[k]['step'],length=windows[k],**v) for k,v in timed.items()]
            with (out/'opening_times.csv').open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(records[0]))
                w.writeheader();w.writerows(records)
            for step in [None]+sorted(set(r['step'] for r in records)):
                for arm in ['full','selective']:
                    part=[r for r in records if step is None or r['step']==step]
                    times=[r[arm+'_ms'] for r in part]
                    print('opening step',step,arm,'n',len(part),'A calls',sum(r[arm+'_A'] for r in part),'min/median/max/total ms',min(times),statistics.median(times),max(times),sum(times))
print('Verified scored calls:',top)
assert top==1836
