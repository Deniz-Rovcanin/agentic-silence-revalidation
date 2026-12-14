"""Local checks for the v8 reference. Run with python -B reference/test_v8.py."""
import unittest, math, itertools, random
from controller_v8 import Queue,Controller,base_rules,PASS,FAIL
BASE=dict(h1=41,h2=17,cap=60,hg='no',a1=24,a2=33,ag='yes')
OK=dict(permission=True,floor_open=True,idle_turns=2)

def render(s,i):
    return f"{s['a1']} + {s['a2']}" if i==0 else ''

class Contract(unittest.TestCase):
    def setUp(self):
        self.q=Queue(base_rules(),'test')
        self.q.update(0,BASE)
        self.c=self.q.prepare(render,10)

    def test_permissions(self):
        for flag in ['permission','floor_open']:
            for x in (False,0,1,'false','closed',None):
                self.assertIsNone(self.q.offer_local(self.c,0,1,**{**OK,flag:x}))
        self.assertIsNone(self.q.pending)

    def test_idle(self):
        for x in (0,1,math.nan,-1,2.0,'2',True):
            self.assertIsNone(self.q.offer_local(self.c,0,1,**{**OK,'idle_turns':x}))

    def test_expiry(self):
        self.assertIsNotNone(self.q.offer_local(self.c,0,10,**OK))
        self.assertIsNone(self.q.offer_local(self.c,0,10.01,**OK))
        self.assertIsNone(self.q.offer_local(self.c,0,9,**OK))

    def test_changed_backup_and_stale(self):
        self.assertEqual(self.q.update(1,dict(BASE,ag='no')),'replan')
        for v in (0,1):self.assertIsNone(self.q.offer_local(self.c,v,1,**OK))
        self.assertIsNone(self.q.prepare(render,11))
        self.q.update(2,dict(BASE,a1=25))
        self.assertIsNone(self.q.offer_local(self.c,2,2,**OK))
        self.assertEqual(self.q.prepare(render,11).text,'25 + 33')

    def test_retry(self):
        op=self.q.offer_local(self.c,0,1,**OK)
        self.assertIs(op,self.q.offer_local(self.c,0,2,**OK))
        self.assertEqual(self.q.cursor,0)
        self.assertIsNone(self.q.offer_local(self.c,0,3,**{**OK,'permission':False}))
        self.assertFalse(self.q.acknowledge(('bogus',)))
        for _ in range(2):self.assertTrue(self.q.acknowledge(op.key))
        self.assertEqual(self.q.cursor,1)
        self.q.update(1,BASE)
        self.assertIsNone(self.q.prepare(render,10))

    def test_pending_stale(self):
        op=self.q.offer_local(self.c,0,1,**OK)
        self.q.update(1,BASE)
        c=self.q.prepare(render,20)
        self.assertIsNone(self.q.offer_local(c,1,2,**OK))
        self.assertTrue(self.q.confirm_not_delivered(op.key))
        self.assertNotEqual(op.key,self.q.offer_local(c,1,3,**OK).key)

    def test_request(self):
        self.q.update(1,dict(BASE,hg='yes'),request_alternative=True)
        self.assertIsNone(self.q.prepare(render,20))
        c=self.q.prepare(render,20,True)
        self.assertIsNone(self.q.offer_local(c,1,1,permission=False,floor_open=True))
        self.assertIsNotNone(self.q.offer_local(c,1,2,permission=True,floor_open=True))

    def test_unknown(self):
        for i in range(1,51):
            self.assertEqual(self.q.update(i,dict(BASE,hg='?')),'check')
            self.assertIsNone(self.q.prepare(render,10))

    def test_bad_inputs(self):
        for v in (False,1.2,-1,0):
            with self.assertRaises(ValueError):self.q.update(v,BASE)
        for x in (None,math.nan,math.inf,-1,True):
            with self.assertRaises(ValueError):self.q.prepare(render,x)
        with self.assertRaises(ValueError): self.q.update(1,BASE,request_alternative='false')

    def test_signed_zero(self):
        rules=base_rules()
        rules['h']['gate']=lambda get: PASS if math.copysign(1,get('x'))>0 else FAIL
        for mode in ('full','selective'):
            q=Controller(rules,mode)
            self.assertEqual(q.update(0,dict(BASE,x=0.0)),'retire')
            self.assertEqual(q.update(1,dict(BASE,x=-0.0)),'offer')

    def test_budget(self):
        self.assertEqual(self.q.update(1,dict(BASE,hg='yes')),'retire')
        self.assertEqual(self.q.update(2,dict(BASE,hg='yes',cap=57)),'offer')

    def test_history(self):
        axes=[(None,18,41,61),(17,None),(56,60),('yes','no','?'),(24,26),(31,33),('yes','no','?')]
        cases=list(itertools.product(*axes))
        random.Random(906).shuffle(cases)
        f=Controller(base_rules(),'full')
        s=Controller(base_rules())
        for j,vals in enumerate(cases):
            row=dict(zip(BASE,vals))
            self.assertEqual(f.update(j,row),s.update(j,row))

if __name__=='__main__':unittest.main(verbosity=2)

