"""v8 single-writer reference implementation for one withheld plan per session.
The caller submits complete, immutable, flat snapshots for one fixed rule set.
Recreate the session when rules, model, interpretation or scope change.
"""
from dataclasses import dataclass,asdict
from typing import Callable
from collections import Counter
import math
PASS,FAIL,UNK='pass','fail','unknown'
MISSING=object()

def join(verdicts):
    if not verdicts:return UNK
    if FAIL in verdicts:return FAIL
    return PASS if all(x==PASS for x in verdicts) else UNK

def decide(h,a):
    if h==PASS:return 'retire'
    if h==UNK:return 'check'
    if a==PASS:return 'offer'
    if a==FAIL:return 'replan'
    return 'check'

@dataclass(frozen=True)
class Proof:
    checked_at:int
    verdict:str
    reads:dict

class Controller:
    def __init__(self,rules,mode='selective',identity=('team','alternative'),omit=None):
        if mode not in ('full','lazy','memo','selective'):raise ValueError(mode)
        if set(rules)!={'h','a'} or not all(rules.values()):raise ValueError("Empty checklist")
        self.rules={p:dict(r) for p,r in rules.items()}
        self.mode=mode
        self.identity=identity
        self.omit=omit  # only for the deliberate missing-edge experiment
        self.version=-1
        self.stamps={}
        self.facts={}
        self.proofs={}
        self.counter=Counter()
        self.state=None
        self.cursor=0
        self.last_send=-1
        self.answer=False
        self.record=None
        self.pending=None
        self.last_ack=None

    def check(self,p):
        proofs={}
        for key,rule in self.rules[p].items():
            name=p+'.'+key
            old=self.proofs.get(name)
            if (self.mode in ('memo','selective') and old is not None and
                    all(self.stamps.get(k,0)==v for k,v in old.reads.items())):
                self.counter['reused']+=1
                proofs[name]=old
                continue
            reads={}
            def get(k):
                if self.omit!=(name,k):
                    reads[k]=self.stamps.get(k,0)
                return self.facts.get(k)
            result=rule(get)
            if result not in (PASS,FAIL,UNK):raise ValueError((name,result))
            self.counter['checked']+=1
            self.counter[name]+=1
            proofs[name]=self.proofs[name]=Proof(self.version,result,reads)
        return join([v.verdict for v in proofs.values()]),proofs

    def update(self,version,facts,goal='one_feasible',request_alternative=False):
        if type(version) is not int or version<0 or type(request_alternative) is not bool:
            raise ValueError('Use actual integer revisions and Boolean flags')
        if version<=self.version:raise ValueError('Non-increasing version')
        if any(type(v) not in (str,int,bool,float,type(None)) or
               (isinstance(v,float) and not math.isfinite(v)) for v in facts.values()):
            raise ValueError('Use flat finite scalar evidence')
        changed=[]
        for k in sorted(set(facts)|set(self.facts)):
            before=self.facts.get(k,MISSING); after=facts.get(k,MISSING)
            signed_change=(type(before) is float and type(after) is float
                           and before.hex()!=after.hex())
            if type(before)!=type(after) or before!=after or signed_change:
                self.stamps[k]=version+1
                changed.append(k)
        self.version=version
        self.facts=dict(facts)
        prior=self.state
        self.state='check'
        self.answer=False
        self.record=None
        used={}
        h=a=None
        if goal!='one_feasible':
            action='review_goal'
        else:
            h,used=self.check('h')
            if h==FAIL or request_alternative or self.mode in ('full','memo'):
                a,m=self.check('a')
                if h==FAIL or request_alternative:used.update(m)
            action=decide(h,a)
            self.answer=request_alternative and a==PASS
        self.state=action
        self.record=dict(version=version,team=self.identity[0],alternative=self.identity[1],
            goal=goal,previous=prior,decision=action,explicit_response=self.answer,
            cursor=self.cursor,changed=changed,reason={k:asdict(q) for k,q in used.items()},
            team_check=h,backup_check=a)
        return action


def budget(p,get):
    a,b,c=get(p+'1'),get(p+'2'),get('cap')
    if None in (a,b,c):return UNK
    return PASS if a+b<=c else FAIL

def gate(p,get):
    return {'yes':PASS,'no':FAIL}.get(get(p+'g'),UNK)

def base_rules(evidence=gate):
    return {p:{'budget':lambda get,p=p:budget(p,get),
               'gate':lambda get,p=p:evidence(p,get)} for p in ['h','a']}

@dataclass(frozen=True)
class Candidate:
    version:int
    index:int
    text:str
    expires:float
    requested:bool

@dataclass(frozen=True)
class Handoff:
    key:tuple
    cue:Candidate


def clock_value(x):
    return (type(x) is int and x>=0) or (type(x) is float and math.isfinite(x) and x>=0)


class Queue(Controller):
    """One serial caller. This is a local offer, not a network transaction.

    The caller must regenerate text and record expiry in the decision inputs
    when relevant. The handoff time must come from the same monotonic clock.
    Scope and session are caller-chosen stable strings. A send attempt remains
    pending until acknowledged or explicitly resolved as not delivered.
    """
    def __init__(self,rules,session,mode='selective',identity=('team','alternative')):
        if type(session) is not str or not session:
            raise ValueError('unique session identifier required')
        super().__init__(rules,mode,identity)
        self.session=session
        self.generation=0
        self.time=0

    def prepare(self,render,expires,requested=False):
        if not clock_value(expires) or type(requested) is not bool:
            raise ValueError('invalid expiry or request flag')
        if not self.record or (not self.answer if requested else self.state!='offer'):
            return None
        # Pure deterministic rendering from this revision. Empty means no remaining cue.
        text=render(dict(self.facts),self.cursor)
        if type(text) is not str or not text.strip():return None
        return Candidate(self.version,self.cursor,text,expires,requested)

    def offer_local(self,cue,current_version,now,*,permission=False,floor_open=False,idle_turns=0):
        if not clock_value(now) or now<self.time:return None
        self.time=now
        if (type(current_version) is not int or current_version!=self.version
            or type(cue) is not Candidate or type(cue.requested) is not bool
            or type(cue.version) is not int or cue.version!=self.version
            or type(cue.index) is not int or cue.index!=self.cursor or self.last_send==self.version
            or type(cue.text) is not str or not cue.text.strip() or not clock_value(cue.expires)
            or now>cue.expires or permission is not True or floor_open is not True
            or type(idle_turns) is not int or idle_turns<0 or not self.record):
            return None
        if cue.requested:
            if not self.answer:return None
        elif self.state!='offer' or idle_turns<2:return None
        if self.pending is not None:
            return self.pending if self.pending.cue==cue else None
        self.generation+=1
        self.pending=Handoff((self.session,self.version,self.cursor,self.generation),cue)
        return self.pending

    def acknowledge(self,key):
        # Confirmation of a past handoff can arrive during a later revision.
        if self.last_ack is not None and key==self.last_ack:return True
        if self.pending is None or key!=self.pending.key:return False
        self.last_send=self.pending.cue.version
        self.cursor+=1
        self.pending=None
        self.last_ack=key
        return True

    def confirm_not_delivered(self,key):
        # Only after definitive non-delivery, never on timeout alone.
        if self.pending is None or key!=self.pending.key:return False
        self.pending=None
        return True

