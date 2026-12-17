import unittest
from app.campanhas import analisar
class TestCampanhas(unittest.TestCase):
    def pedido(self):
        p={"tipo":"analisar_campanha","campanha":"c","produto_id":"p","canal":"Instagram","inicio":"2026-12-01","fim":"2026-12-02"}
        a={"campanha":"c","produto_id":"p","canal":"Instagram","variante_id":"v","unidade":"eventos_unicos_por_dia","dia":"2026-12-01","origem_id":"a","impressoes":100,"cliques":10,"conversoes":2}
        b=dict(a,dia="2026-12-02",origem_id="b",impressoes=900,cliques=9,conversoes=None)
        p["observacoes"]=[a,b,dict(a)];return p
    def test_taxa_ponderada_e_lacuna(self):
        r=analisar(self.pedido())
        self.assertEqual(r["observacoes_distintas"],2)
        self.assertEqual(r["variantes"][0]["ctr_pct"],1.9)
        self.assertIsNone(r["variantes"][0]["conversao_por_clique_pct"])
        p=self.pedido();p["observacoes"]=p["observacoes"][:1]
        self.assertIsNone(analisar(p)["variantes"][0]["ctr_pct"])
    def test_conflito(self):
        p=self.pedido();p["observacoes"][2]["cliques"]=20
        with self.assertRaises(ValueError):analisar(p)
        p=self.pedido();p["observacoes"][1]["canal"]="outro"
        with self.assertRaises(ValueError):analisar(p)
        p=self.pedido();p["observacoes"][1]["dia"]="2026-12-01"
        with self.assertRaises(ValueError):analisar(p)
