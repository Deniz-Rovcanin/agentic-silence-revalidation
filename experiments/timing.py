"""Exploratory time model. Python 3.10+, standard library only.
Run 'python3 timing.py'. All units synthetic. No inference or messages.
"""
from itertools import product
from random import Random
from collections import Counter
from pathlib import Path
import csv
OUT=Path(__file__).resolve().parent

def scaled_optimum(a,span,c,L,d,K):
    """Minimal worst-case w multiplied by K, with L >= c."""
    return d*K+min(c*K,max(0,(c-a-d)*K,span-(L-c)*K,(min(c,span)-(L-c))*K))

def finite_feasible(a,span,c,L,d,K,budget):
    """Independent finite search. budget=w*K, step=1/K.
    Enumerate start ticks before the last observation. For each start, test
    readiness directly at every possible trigger tick and half-tick. This
    suffices on the grid because all window boundaries are integer ticks.
    DP retains the longest gapless covered prefix per last start and job count.
    """
    A,D,C,T,delay=(x*K for x in [a,span,c,L,d])
    if budget < delay or T<C:return False
    if budget >= delay+C:return True
    starts=[]
    for s in range(0,A+D+delay):
        lo=None
        for n in range(2*D+1):
            t=2*A+n
            ready=max(t+2*delay,2*(s+C))
            covers=ready<=t+2*budget and ready<=2*(s+T)
            if covers:
                if lo is None:lo=n
                hi=n
            elif lo is not None:break
        if lo is not None:starts.append((s,lo,hi))
    best={-C:-1}
    for _ in range(K):
        nxt={}
        for s,lo,hi in starts:
            if any(p+C<=s and lo<=r+1 and hi>r for p,r in best.items()):
                if hi==2*D:return True
                nxt[s]=hi
        if not nxt:break
        best=nxt
    return False

def bound_test():
    total=lower=failures=0
    with (OUT/'bounds.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('a span c lifetime d K w_times_K feasible_at_bound feasible_one_step_below'.split())
        for a,D,c,G,d,K in product(range(5),range(9),range(1,5),range(5),range(3),range(1,5)):
            args=(a,D,c,c+G,d,K)
            wstar=scaled_optimum(*args)
            ok=finite_feasible(*args,wstar)
            better=finite_feasible(*args,wstar-1) if wstar>0 else None
            total+=1
            lower+=int(better is not None)
            failures+=int(not ok or bool(better))
            w.writerow((*args,wstar,int(ok),None if better is None else int(better)))
    print('Finite grid: cases, lower comparisons, violations',total,lower,failures)
    assert failures==0

def schedule(w):
    return dict(reactive=[],period4=[0,4,8,12,16,20],
                period5=[2,7,12,17],single=[2] if w==2 else [],
                adaptive=[2,7,12,17] if w==2 else [])
def score(t,w,invalidate,planned):
    d,c,L=1,4,8
    if t is None: return len(planned),None,None
    now=t+d
    jobs=[s for s in planned if s<now]
    assert all(y-x>=c for x,y in zip(jobs,jobs[1:]))
    possible=[max(now,s+c) for s in jobs if (not invalidate or s>=t)
              and max(now,s+c)<=s+L]
    # Keep an already valid result even while another check runs. If none
    # can meet the deadline, finish the earliest valid assessment for reporting.
    if possible:
        ready=min(possible)
        count=len(jobs)
    else:
        ready=max(now,jobs[-1]+c if jobs else now)+c
        count=len(jobs)+1
    return count,int(ready<=t+w),ready-t

def episodes():
    totals=Counter()
    def accumulate(group,p,n,hit):
        for field,value in [('trials',1),('jobs',n),('events',int(hit is not None)),('hits',hit or 0)]:
            totals[group,p,field]+=value
    with (OUT/'episodes.csv').open('w',newline='') as f:
        z=csv.writer(f)
        z.writerow('seed index t w A_changed_at_trigger policy checks met_deadline time_to_eligibility'.split())
        for seed in (17,47,101,307,991):
            r=Random(seed)
            for i in range(4000):
                occurs=r.random()<0.5
                t=r.uniform(4,24) if occurs else None
                w=2 if r.random()<0.5 else 6
                inv=occurs and r.random()<0.25
                for p,starts in schedule(w).items():
                    n,hit,delay=score(t,w,inv,starts)
                    if p=='adaptive' and occurs and not inv: assert hit
                    if w==2 and inv: assert not hit
                    z.writerow([seed,i,t,w,int(inv),p,n,hit,delay])
                    accumulate('all',p,n,hit)
                    accumulate((f'w{w}-'+('change' if inv else 'stable')) if occurs else 'absent',p,n,hit)
    with (OUT/'policies.csv').open('w',newline='') as f:
        z=csv.writer(f)
        z.writerow('group policy trials checks events timely avg_checks readiness_percent'.split())
        for group in ['all','w2-stable','w2-change','w6-stable','w6-change','absent']:
            for p in schedule(2):
                N,c,e,h=(totals[group,p,x] for x in ('trials','jobs','events','hits'))
                line=[group,p,N,c,e,h,round(c/N,5),round(100*h/e,4) if e else None]
                print(*line)
                z.writerow(line)
if __name__=='__main__':
    bound_test()
    episodes()
