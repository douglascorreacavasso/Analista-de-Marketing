import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from app.memoria import Memoria

def lote(natureza="proprio_autorizado"):
    d=dict(tipo="comparar_padroes",natureza=natureza,produto_id="P",canal="site",
           atributo="cor",metrica="ctr",valor_a="azul",valor_b="verde",
           inicio="2026-01-01",fim="2026-01-06",observacoes=[])
    for i in range(1,7):
        for v,k in (("azul",10),("verde",20)):
            d["observacoes"].append(dict(produto_id="P",canal="site",origem_id=f"{i}-{v}",
            campanha_id=f"C{i%2}",contexto_id="x",dia=f"2026-01-0{i}",valor=v,
            expostos=100,eventos=k,natureza=natureza,unidade="eventos_unicos_por_dia"))
    return d

class TestMemoria(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        self.path=Path(t.name)/"base.sqlite";self.m=Memoria(self.path)
        self.p=self.m.criar("P");self.q=self.m.criar("Q")
    def avaliar(self,projeto=None):
        return self.m.avaliar(projeto or self.p,"P","site","cor","ctr","azul","verde","2026-01-01","2026-01-06")
    def test_acumulo_sem_duplicata(self):
        d=lote();a=deepcopy(d);b=deepcopy(d)
        a["observacoes"]=d["observacoes"][:8];b["observacoes"]=d["observacoes"][4:]
        self.assertEqual(self.m.registrar(self.p,a)["novos"],8)
        self.assertEqual(self.m.registrar(self.p,b),dict(novos=4,repetidos=4))
        self.m=Memoria(self.path)
        r=self.avaliar()
        self.assertEqual(r["pares_validos"],6)
        self.assertEqual(r["evidencia"],"E2_indicio_descritivo")
    def test_isolamento(self):
        self.m.registrar(self.p,lote())
        with self.assertRaises(ValueError):self.avaliar(self.q)
        self.assertEqual(self.m.catalogo(self.q),[])
    def test_aula(self):
        with self.assertRaises(ValueError):self.m.registrar(self.p,lote("demonstrativo"))
        self.assertEqual(self.m.catalogo(self.p),[])
    def test_contraexemplo(self):
        d=lote();d["observacoes"][0]["eventos"]=50
        self.m.registrar(self.p,d)
        self.assertEqual(self.avaliar()["evidencia"],"E1_observacao")
    def test_conflito(self):
        d=lote();self.m.registrar(self.p,d)
        d["observacoes"][0]["eventos"]=1
        with self.assertRaises(ValueError):self.m.registrar(self.p,d)
        self.assertAlmostEqual(self.avaliar()["taxas"]["media_diferencas_pareadas_pp"],10)
    def test_catalogo(self):
        self.m.registrar(self.p,lote())
        self.assertEqual([r["linhas"] for r in self.m.catalogo(self.p)],[6,6])
