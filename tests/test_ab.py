import unittest
from app.ab import avaliar

def pedido():
    return {"tipo":"avaliar_ab","experimento_id":"x","metrica":"ctr","efeito_minimo_pp":1,
        "randomizado":True,"grupos_independentes":True,"horizonte_encerrado":True,"metrica_predefinida":True,
        "grupos":[{"id":"A","expostos":1000,"eventos":50},{"id":"B","expostos":1000,"eventos":120}]}
class TestAB(unittest.TestCase):
    def test_efeito(self):
        p=pedido();r=avaliar(p)
        self.assertEqual(r["vencedor"],"B")
        self.assertAlmostEqual(r["efeito_b_menos_a_pp"],7)
        self.assertLess(r["p_valor"],.05)
        self.assertGreater(r["ic95_pp"][0],1)
        p["efeito_minimo_pp"]=10;self.assertIsNone(avaliar(p)["vencedor"])
    def test_sem_desenho(self):
        p=pedido();p["horizonte_encerrado"]=False
        self.assertIsNone(avaliar(p)["p_valor"])
        self.assertIsNone(avaliar(p)["vencedor"])
    def test_insuficiente(self):
        p=pedido();p["grupos"][0].update(expostos=20,eventos=0)
        self.assertEqual(avaliar(p)["estado"],"amostra_insuficiente")
        p=pedido();p["grupos"][0]["eventos"]=1001
        with self.assertRaises(ValueError):avaliar(p)
