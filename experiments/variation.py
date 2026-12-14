"""Variable-delay experiment for v8. No model, network or human participants."""
import csv
import math
from itertools import product
from statistics import mean, stdev
from random import Random
from pathlib import Path
HERE=Path(__file__).resolve().parent


def cover(a,b,c,d,L,w):
    """Planned start times for one interval. None = unattainable.

    Arithmetic here is exact for our half-integral examples. Use fractions
    or directed rounding before relying on this at precision boundaries.
    """
    if not (0<=a<=b and c>0 and d>=0 and L>=0 and w>=0):
        raise ValueError("invalid timing parameters")
    if L<c or w<d: return None
    if w>=d+c: return []
    s=a+w-c
    if s<0:return None
    if a==b:return [s]
    width=L-c+w-d
    if width<=0 or width<min(c,b-a):return None
    return [s+j*width for j in range(math.ceil((b-a)/width))]


def evaluate(t,d,costs,reset,plan,w=3.5,L=8):
    # World values are sampled at each start. The agent learns H failed at t+d.
    detect=t+d
    candidates=[]
    work=0
    free=0
    for scheduled in plan:
        start=max(scheduled,free)
        if start>=detect:break
        finish=start+costs[work]
        work+=1
        free=finish
        ready=max(finish,detect)
        if (not reset or start>=t) and ready<=start+L:
            candidates.append(ready)
    if candidates:
        ready=min(candidates)
    else:
        start=max(free,detect)
        assert costs[work]<=L
        ready=start+costs[work]
        work+=1
    return (work,int(ready<=t+w),ready-t)


plans={'reactive':[], 'nominal':cover(4,24,4,1,8,3.5),
       'shifted':[3.5,8.5,13.5,18.5], 'upper':cover(4,24,5,1.5,8,3.5)}

def run():
    assert plans['nominal']==[3.5,10,16.5,23]
    assert plans['upper']==[2.5,7.5,12.5,17.5]
    assert cover(4,24,5,1.5,8,2) is None
    assert cover(4,24,4,1,8,2)==[2,7,12,17]
    assert cover(4,24,4,1,8,6)==[]
    assert cover(0,0,3,0,4,2) is None
    assert cover(4,4,4,1,4,1)==[1]
    assert cover(4,4.5,4,1,4,1) is None
    for t,d,durations in product([4,9,14,19,24],[.5,1.5],product([3,5],repeat=5)):
        assert evaluate(t,d,durations,False,plans['upper'])[1]==1
    pairs={(r,p):[] for r in (0,1) for p in plans}
    print('planned starts',plans)
    with (HERE/'variation_rows.csv').open('w',newline='') as f:
        wr=csv.writer(f)
        wr.writerow('seed index t d c1 c2 c3 c4 c5 reset policy checks ontime elapsed'.split())
        for seed in [211,223,227,229,233]:
            rng=Random(seed)
            for i in range(2000):
                t=rng.uniform(4,24)
                d=rng.uniform(.5,1.5)
                costs=[rng.uniform(3,5) for _ in range(5)]
                for reset in [0,1]:
                    for p,plan in plans.items():
                        row=evaluate(t,d,costs,reset,plan)
                        if p=='upper' and not reset:assert row[1]
                        pairs[reset,p].append(row)
                        wr.writerow([seed,i,t,d,*costs,reset,p,*row])
    with (HERE/'variation.csv').open('w',newline='') as f:
        wr=csv.writer(f)
        wr.writerow('reset policy trials checks timely mean_checks percent_ready mean_elapsed'.split())
        for r in [0,1]:
            for p in plans:
                work,ready,elapsed=zip(*pairs[r,p])
                row=[r,p,len(work),sum(work),sum(ready),mean(work),round(100*mean(ready),4),mean(elapsed)]
                print(*row)
                wr.writerow(row)
            diff=[u[1]-v[1] for u,v in zip(pairs[r,'upper'],pairs[r,'nominal'],strict=True)]
            delta=mean(diff)
            half=1.96*stdev(diff)/math.sqrt(len(diff))
            print('reset',r,'paired pp difference, lower, upper',*[round(z*100,4) for z in (delta,delta-half,delta+half)])
if __name__=='__main__': run()
