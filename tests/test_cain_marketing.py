import json, os, sqlite3, subprocess, sys, tempfile, unittest
from pathlib import Path
from contextlib import closing
from unittest.mock import patch
from app.motor import processar
from app.padroes import comparar
from app.cain_marketing import persistir_resultado

def fixture(natureza='demonstrativo',same_day=False,separate_context=False,missing=False):
    d=dict(tipo='comparar_padroes',produto_id='P-demo',canal='site',atributo='cor',valor_a='azul',valor_b='verde',inicio='2026-01-01',fim='2026-01-05',metrica='ctr',natureza=natureza,observacoes=[])
    for i,valor in enumerate(('azul','verde')):
        d['observacoes'].append(dict(origem_id=f'id-{i}',produto_id='P-demo',canal='site',campanha_id='C-demo',contexto_id='Y' if separate_context and i else 'X',dia='2026-01-01' if same_day or not i else '2026-01-02',valor=valor,expostos=None if missing else 100*(i+1),eventos=10*(i+1),natureza=natureza,unidade='eventos_unicos_por_dia'))
    return d

class CainMarketingTests(unittest.TestCase):
    def test_preserves_normal(self):
        d=fixture(same_day=True)
        with patch('app.cain_marketing.propose',side_effect=AssertionError):
            self.assertEqual(processar(json.dumps(d)),comparar(d))
    def test_recover_not_causal(self):
        d=fixture()
        r=processar(json.dumps(d))
        self.assertEqual(r['evidencia'],'E0_dados_insuficientes')
        self.assertIsNone(r['taxas'])
        c=r['cain_exploracao'];self.assertEqual(c['estado'],'cobertura_descritiva_recuperada')
        self.assertGreaterEqual(len(c['alternativas']),2)
        for a in c['alternativas']:
            self.assertEqual((a['observacoes_incluidas'],a['expostos_a'],a['eventos_a'],a['expostos_b'],a['eventos_b']),(2,100,10,200,20))
            self.assertEqual(a['taxa_a_pct'],a['taxa_b_pct'])
        d['observacoes'].append(dict(d['observacoes'][0]))
        self.assertEqual(processar(json.dumps(d)),r)
    def test_abstentions(self):
        d=fixture(separate_context=True)
        self.assertEqual(processar(json.dumps(d))['cain_exploracao']['estado'],'abstencao')
        d=fixture(missing=True)
        with patch('app.cain_marketing.propose',side_effect=AssertionError):
            self.assertEqual(processar(json.dumps(d))['cain_exploracao']['estado'],'sem_contagens_completas')
        d=fixture()
        with patch('app.cain_marketing.propose',side_effect=OSError):
            self.assertEqual(processar(json.dumps(d))['cain_exploracao']['estado'],'fallback_motor_indisponivel')
        d['observacoes'][0]['eventos']=101
        with self.assertRaises(ValueError):processar(json.dumps(d))
    def test_native_entry_isolated(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);env=dict(os.environ,ESPECIALISTA_DADOS=str(p/'qa-profile'),PYTHONUTF8='1')
            cmd=[sys.executable,'-B','-m','app','--entrada',str(p/'input.json')]
            (p/'input.json').write_text(json.dumps(fixture()),'utf-8')
            r=json.loads(subprocess.check_output(cmd,env=env,encoding='utf-8'))
            self.assertEqual(r['cain_exploracao']['estado'],'cobertura_descritiva_recuperada')
            self.assertFalse((p/'qa-profile').exists())
            (p/'input.json').write_text(json.dumps(fixture('proprio_autorizado')),'utf-8')
            r=json.loads(subprocess.check_output(cmd+['--chamada-id','fixture-cain-r24'],env=env,encoding='utf-8'))
            db_path=p/'qa-profile'/'analista-marketing'/'cain24-padroes.sqlite'
            self.assertTrue(db_path.exists())
            self.assertTrue((db_path.parent/'rede-especializada.sqlite').exists())
            with closing(sqlite3.connect(db_path)) as db:
                n=db.execute('SELECT COUNT(*) FROM strategies').fetchone()[0]
                graph=json.loads(db.execute('SELECT state FROM graph').fetchone()[0])
                self.assertEqual(graph['projeto'],'analista-marketing-cain')
                self.assertEqual(sum(a['acertos'] for a in graph['arestas']),3*n)
                self.assertEqual(n,len(r['cain_exploracao']['alternativas']))
            subprocess.check_output(cmd+['--chamada-id','fixture-cain-r24'],env=env,encoding='utf-8')
            with closing(sqlite3.connect(db_path)) as db:
                self.assertEqual(db.execute('SELECT COUNT(*) FROM strategies').fetchone()[0],n)
            self.assertFalse((p/'other-profile').exists())
if __name__=='__main__':unittest.main()
