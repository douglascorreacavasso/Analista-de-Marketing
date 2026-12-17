import unittest
from app.laboratorio_v3 import comparar,holm
class TestLabV3(unittest.TestCase):
 def test_effect(self):
  r=comparar({"sucessos":10,"expostos":100},{"sucessos":40,"expostos":100})
  self.assertAlmostEqual(r["efeito_absoluto_b_menos_a"],.3);self.assertLess(r["p_fisher_bilateral"],.001);self.assertGreater(r["ic95_newcombe"][0],0);self.assertEqual(r["classificacao"],"observacional")
 def test_zero(self):
  r=comparar({"sucessos":0,"expostos":5},{"sucessos":0,"expostos":5});self.assertEqual(r["p_fisher_bilateral"],1);self.assertLess(r["ic95_newcombe"][0],0)
  with self.assertRaises(ValueError):comparar({"sucessos":6,"expostos":5},{"sucessos":0,"expostos":5})
 def test_holm(self):
  for actual,expected in zip(holm([.04,.01,.03]),[.06,.03,.06]):self.assertAlmostEqual(actual,expected)
