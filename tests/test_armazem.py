import tempfile
import unittest
from pathlib import Path
from app.armazem import Armazem, CAMPOS, resumo, ler_csv

def csv(*rows):
    return ",".join(CAMPOS)+"\n"+"\n".join(",".join(str(x) for x in r) for r in rows)+"\n"
def row(id="1",dia="2026-01-01",i=100,c=20,v=3,canal="site",fonte="cmp"):
    return (fonte,id,"C","P",canal,"A",dia,"eventos_unicos_por_dia",i,c,v)

class TestArmazem(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"dados.sqlite"
        self.db=Armazem(self.path)
        self.a=self.db.criar("A")
        self.b=self.db.criar("B")
    def test_projetos_e_persistencia(self):
        self.db.importar_texto(self.a,csv(row()))
        db=Armazem(self.path)
        self.assertEqual(len(db.consultar(self.a)),1)
        self.assertEqual(db.consultar(self.b),[])
        self.assertEqual(db.criar("A"),self.a)
    def test_reimportacao(self):
        self.assertEqual(self.db.importar_texto(self.a,csv(row(),row())),{"novos":1,"repetidos":1})
        self.assertEqual(self.db.importar_texto(self.a,csv(row())),{"novos":0,"repetidos":1})
    def test_transacao(self):
        self.db.importar_texto(self.a,csv(row()))
        with self.assertRaises(ValueError):
            self.db.importar_texto(self.a,csv(row("2","2026-01-02"),row(c=99)))
        self.assertEqual(len(self.db.consultar(self.a)),1)
    def test_sobreposicao(self):
        self.db.importar_texto(self.a,csv(row()))
        with self.assertRaises(ValueError):
            self.db.importar_texto(self.a,csv(row(fonte="outra")))
    def test_lacuna_e_zero(self):
        self.db.importar_texto(self.a,csv(row(c="",v=""),row("2","2026-01-02",c=0,v=0)))
        r=resumo(self.db.consultar(self.a))
        self.assertEqual(r["totais"]["impressoes"],200)
        self.assertIsNone(r["totais"]["cliques"])
        self.assertEqual(r["cobertura"]["cliques"],1)
        self.assertEqual(resumo(self.db.consultar(self.a,"2026-01-02"))["ctr_pct"],0)
    def test_filtros(self):
        self.db.importar_texto(self.a,csv(row(),row("2","2026-01-02",canal="email")))
        self.assertEqual(len(self.db.consultar(self.a,canal="site",campanha="C")),1)
        self.assertEqual(len(self.db.consultar(self.a,"2026-01-02","2026-01-02")),1)
        with self.assertRaises(ValueError): self.db.consultar(self.a,"2026-01-03","2026-01-01")
    def test_campanha(self):
        self.db.importar_texto(self.a,csv(row(),row("2","2026-01-02")))
        r=self.db.relatorio_campanha(self.a,"C","P","site","2026-01-01","2026-01-02")
        self.assertEqual(r["variantes"][0]["ctr_pct"],20)
        r=self.db.relatorio_campanha(self.a,"C","P","site","2026-01-01","2026-01-03")
        self.assertIsNone(r["variantes"][0]["ctr_pct"])
    def test_invalido(self):
        for raw in (csv(row(c=101)),csv(row(i=-1)),csv(row(dia="2026-02-30")),csv(row())+",extra", "x\n1"):
            with self.subTest(raw=raw),self.assertRaises(ValueError): ler_csv(raw)
    def test_projeto_inexistente(self):
        with self.assertRaises(ValueError): self.db.importar_texto(999,csv(row()))
    def test_vazio(self):
        self.assertIsNone(resumo([])["totais"]["impressoes"])
