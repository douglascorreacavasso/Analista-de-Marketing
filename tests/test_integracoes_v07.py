import unittest,tempfile,os
from pathlib import Path
from unittest.mock import patch
from app.analitica import agregar
from app.armazem import resumo
from app.incremental import aprender
from app.dashboard_html import exportar,localizar

class TestIntegracoes(unittest.TestCase):
    def test_equivalencia(self):
        rows=[dict(impressoes=100,cliques=20,conversoes=2),dict(impressoes=200,cliques=None,conversoes=3)]
        r,m,e=agregar(rows)
        self.assertEqual(r,resumo(rows))
        try:import polars,duckdb,pyarrow
        except ImportError:return
        self.assertEqual(m,"DuckDB + Polars",e)
    def test_fallback(self):
        rows=[dict(impressoes=0,cliques=0,conversoes=0)]
        with patch.dict(os.environ,{"ANALISTA_MOTOR":"sqlite"}):
            self.assertEqual(agregar(rows)[1],"SQLite/Python")
            self.assertIsNone(agregar(rows)[0]["ctr_pct"])
    def test_incremental(self):
        rs=[dict(dia=str(i),valor="A",expostos=100,eventos=k) for i,k in enumerate([10,20,30])]
        r=aprender(rs);f=aprender(rs,False)
        self.assertEqual(r["avaliacoes_prequential"],2)
        self.assertAlmostEqual(r["mae_pp"],12.5)
        self.assertEqual(r["previsoes_taxa_pct"]["A"],20)
        self.assertAlmostEqual(r["mae_pp"],f["mae_pp"])
        try:import river
        except ImportError:return
        self.assertTrue(r["motor"].startswith("River"))
    def test_incremental_lacuna(self):
        r=aprender([dict(dia="1",valor="A",expostos=None,eventos=2)])
        self.assertEqual(r["grupos_excluidos"],1)
        self.assertIsNone(r["mae_pp"])
    def test_html(self):
        rows=[dict(dia="2026-01-01",impressoes=100,cliques=20,conversoes=2)]
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"report.html";m=exportar(f,rows,"<script>bad</script>")
            h=f.read_text(encoding="utf-8")
            self.assertIn("&lt;script&gt;bad",h)
            if localizar():
                self.assertEqual(m,"ECharts offline")
                self.assertIn("echarts.init",h)
            with self.assertRaises(FileExistsError):exportar(f,rows,"teste")
    def test_html_fallback(self):
        with tempfile.TemporaryDirectory() as d,patch("app.dashboard_html.localizar",return_value=None):
            p=Path(d)/"x.html"
            self.assertIn("fallback",exportar(p,[],"Vazio"))
            self.assertIn("ECharts indisponível",p.read_text(encoding="utf-8"))
