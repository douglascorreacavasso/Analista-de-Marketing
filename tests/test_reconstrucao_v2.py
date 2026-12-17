import unittest
from app.metricas_v2 import consolidar
class TestV2(unittest.TestCase):
 def test_data(self):
  a=dict(fonte="CMP",id="1",campanha="A",canal="X",periodo="2026-12",impressoes="100",cliques="4",conversoes="")
  r=consolidar([a,a]); self.assertEqual(r["eventos_unicos"],1);self.assertEqual(r["grupos"][0]["ctr"],.04);self.assertIsNone(r["grupos"][0]["totais"]["conversoes"])
  with self.assertRaises(ValueError): consolidar([a,dict(a,cliques="5")])
