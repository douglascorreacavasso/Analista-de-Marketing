import unittest
from copy import deepcopy
from app.motor import processar
from app.padroes import comparar
import json


def exemplo():
    d = dict(tipo="comparar_padroes", produto_id="P", canal="site",
             atributo="cor", valor_a="azul", valor_b="verde",
             inicio="2026-01-01", fim="2026-01-05", metrica="ctr",
             natureza="demonstrativo", observacoes=[])
    for i in range(5):
        for v,k in (("azul",10),("verde",20)):
            d["observacoes"].append(dict(origem_id=f"{i}-{v}", produto_id="P",
                canal="site", campanha_id=f"C{i%2}", contexto_id="X",
                dia=f"2026-01-0{i+1}", valor=v, expostos=100, eventos=k,
                natureza="demonstrativo", unidade="eventos_unicos_por_dia"))
    return d


class TestPadroes(unittest.TestCase):
    def test_pares_e_integracao(self):
        r = processar(json.dumps(exemplo()))
        self.assertEqual(r["pares_validos"],5)
        self.assertEqual(r["evidencia"],"E2_indicio_descritivo")
        self.assertAlmostEqual(r["taxas"]["media_diferencas_pareadas_pp"],10)
        self.assertEqual(r["natureza"],"demonstrativo")

    def test_duplicata_idempotente(self):
        d = exemplo()
        r = comparar(d)
        d["observacoes"].append(deepcopy(d["observacoes"][0]))
        self.assertEqual(comparar(d),r)

    def test_conflito(self):
        d = exemplo()
        row = deepcopy(d["observacoes"][0])
        row["eventos"] = 5
        d["observacoes"].append(row)
        with self.assertRaises(ValueError): comparar(d)

    def test_lacuna(self):
        d = exemplo()
        d["observacoes"][0]["eventos"] = None
        r = comparar(d)
        self.assertEqual((r["pares_validos"],r["pares_excluidos"]),(4,1))
        self.assertEqual(r["evidencia"],"E1_observacao")

    def test_sem_denominador(self):
        d = exemplo()
        for row in d["observacoes"]: row["expostos"] = None
        r = comparar(d)
        self.assertIsNone(r["taxas"])
        self.assertEqual(r["evidencia"],"E0_dados_insuficientes")

    def test_mistura(self):
        d = exemplo()
        d["observacoes"][0]["natureza"] = "proprio_autorizado"
        with self.assertRaises(ValueError): comparar(d)

    def test_contagem_invalida(self):
        d = exemplo()
        d["observacoes"][0]["eventos"] = 101
        with self.assertRaises(ValueError): comparar(d)

    def test_um_produto(self):
        d = exemplo()
        d["observacoes"][0]["produto_id"] = "outro"
        with self.assertRaises(ValueError): comparar(d)

    def test_sem_consenso(self):
        d = exemplo()
        d["observacoes"][0]["eventos"] = 50
        self.assertEqual(comparar(d)["evidencia"],"E1_observacao")
