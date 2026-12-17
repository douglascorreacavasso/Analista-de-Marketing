import unittest,json
from datetime import date,timedelta
from app.motor import processar
def dados(n=42):
    return dict(tipo="prever_cliques",natureza="demonstrativo",escopo="site",
                horizonte=7,observacoes=[dict(dia=(date(2026,1,1)+timedelta(days=i)).isoformat(),cliques=(i%7)*10+50) for i in range(n)])
class TestPrevisao(unittest.TestCase):
    def avaliar(self,d): return processar(json.dumps(d))
    def test_periodico(self):
        r=self.avaliar(dados())
        self.assertEqual(r["backtest"]["metodo"],"mesmo_dia_semana")
        self.assertEqual(r["backtest"]["mae"]["mesmo_dia_semana"],0)
        self.assertEqual([v["cliques_estimados"] for v in r["previsao"]],[50,60,70,80,90,100,110])
    def test_curto(self): self.assertEqual(self.avaliar(dados(10))["estado"],"dados_insuficientes")
    def test_lacuna(self):
        d=dados();d["observacoes"].pop(5)
        self.assertEqual(self.avaliar(d)["estado"],"lacunas_ou_dados_ausentes")
    def test_nulo(self):
        d=dados();d["observacoes"][3]["cliques"]=None
        self.assertEqual(self.avaliar(d)["previsao"],[])
    def test_duplicata(self):
        d=dados();d["observacoes"].append(d["observacoes"][0])
        with self.assertRaises(ValueError):self.avaliar(d)
    def test_zero(self):
        d=dados()
        for v in d["observacoes"]:v["cliques"]=0
        self.assertTrue(all(r["cliques_estimados"]==0 for r in self.avaliar(d)["previsao"]))
    def test_invalido(self):
        d=dados();d["horizonte"]=31
        with self.assertRaises(ValueError):self.avaliar(d)
