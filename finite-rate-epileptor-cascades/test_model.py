"""Fast checks for the model, supplied inputs and saved numerical evidence."""
import unittest
import json
from pathlib import Path
import numpy as np
from model import EPS, FOLD, Network, W, closure, simulate, slope
from stress import draw
from original import experiments as ref

class ModelTests(unittest.TestCase):
    def test_scalar(self):
        c = FOLD+1.7
        drive = 4*c+W(-1.7,c)
        self.assertAlmostEqual(drive,1.784851851851852)
        for eps,expected in zip([EPS,.002,.01,.05],[.37852,.38090,.39050,.43040]):
            sol = ref.scalar(drive,eps)
            self.assertEqual(sol.status,1)
            self.assertAlmostEqual(sol.t[-1],expected,places=5)
        self.assertEqual(ref.scalar(.995*drive,EPS).status,1)

    def test_synergy(self):
        refnet = ref.small()
        net = Network(refnet.r,refnet.B,refnet.P,1.6)
        c = net.guard(-1.4)
        for seeds in [[0,0],[.7,0],[0,.7]]:
            self.assertFalse(closure(net,seeds,c)[0])
            self.assertFalse(simulate(net,seeds,c)[0])
        active, rounds = closure(net,[.7,.7],c)
        self.assertEqual(rounds,[[1],[2,3],[4],[5]])
        actual,t = simulate(net,[.7,.7],c)
        self.assertEqual(active,actual)
        np.testing.assert_allclose(t[:5],[.20855,.41505,.42025,.66852,.69696],atol=5e-6)
        self.assertTrue(np.isinf(t[5]))

    def test_dual(self):
        net = ref.small()
        for x,expected in [(-1.4,5.295),(FOLD,6.150)]:
            bound,margin,_ = net.dual(np.zeros(6,bool),x-net.r,np.array([1.6,1.6]))
            self.assertGreater(margin,0)
            self.assertAlmostEqual(bound,expected,places=3)

    def test_simultaneous(self):
        net = Network(np.full(2,-1.7),np.zeros((2,2)),np.ones((2,1))*3,1.6)
        actual,t = simulate(net,[1.6],net.guard(-1.4))
        self.assertEqual(actual,{0,1})
        self.assertEqual(t[0],t[1])

    def test_network_and_cone(self):
        net = draw(20261129,True)
        other = ref.large()
        for a,b in [(net.B,other.B),(net.S,other.P),(net.r,other.r)]:
            np.testing.assert_array_equal(a,b)
        self.assertEqual(np.count_nonzero(net.B),523)
        np.testing.assert_allclose(slope(net.r,net.guard('safe')),EPS+2*np.sqrt(EPS*net.D))

    def test_saved_sets(self):
        paths = list((Path(__file__).parent/'results/runs').glob('*.json'))
        self.assertEqual(len(paths),41)
        for path in paths:
            d = json.loads(path.read_text())
            with self.subTest(case=path.name):
                for name in ['safe','fold','post']:
                    model = d[name]
                    self.assertEqual(sorted(map(int,model['times'])),model['ode'])
                    self.assertEqual(sorted(sum(model['rounds'],[])),model['static'])
                    self.assertTrue(set(model['static'])<=set(model['ode']))
                self.assertEqual(d['safe']['static'],d['safe']['ode'])
                self.assertTrue(set(d['fold']['ode'])<=set(d['safe']['static']))
                if d['multiplier']:
                    self.assertTrue(set(d['safe']['static'])<=set(d['fixed']))

if __name__=='__main__':
    unittest.main()
