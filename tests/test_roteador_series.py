import tempfile
import unittest
from pathlib import Path
from app.roteador_series import Roteador,candidates,state
class RoteadorTest(unittest.TestCase):
    def test_feedback_idempotente_reabertura_e_exportacao(self):
        h=[72,83,111,87,69,77,95]*4
        self.assertEqual(state(h),'periodicidade7')
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'teste.sqlite'
            r=Roteador(p)
            self.assertTrue(r.recommend(h)['cold_start'])
            for i in range(9):
                r.observe(f'fixture-{i}',h,h[-7:])
                r.observe(f'fixture-{i}',h,h[-7:])
            self.assertEqual(r.graph.estatisticas()['eventos'],36)
            ev=r.graph.exportar_mnemos()[0]
            self.assertNotIn('contexto',ev['x'])
            r.close()
            r=Roteador(p)
            self.assertEqual(r.recommend(h)['method'],'sazonal7')
            self.assertFalse(r.recommend(h)['cold_start'])
            self.assertEqual(r.recommend(h)['values'],h[-7:])
            r.close()
    def test_inputs(self):
        for h in ([1]*15,[1]*30+[float('nan')],[1]*30+[-1]):
            with self.assertRaises(ValueError):candidates(h)
        with self.assertRaises(ValueError):candidates([1]*30,8)
