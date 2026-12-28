"""CAIN R24 as descriptive fallback for aggregated A/B pattern coverage.
Never replaces strict pairing or infers individuals, causality or winner."""
import hashlib,json,sqlite3,subprocess
from pathlib import Path
from collections import defaultdict
from contextlib import closing
from datetime import date
from .campanhas import digest,texto
from .experiencia import pasta_dados

ENGINE=Path(__file__).resolve().parent/'cain24'
DOMAIN='analista-marketing-cain'
GROUPS=('context_week','context_window')
METRICS=('pooled_observed_rate','equal_group_mean')
def db_open(path):
    path.parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(path,timeout=5)
    try:
        db.execute('CREATE TABLE IF NOT EXISTS strategies(id TEXT PRIMARY KEY, plan TEXT NOT NULL)')
        db.execute('CREATE TABLE IF NOT EXISTS graph(id INTEGER PRIMARY KEY CHECK(id=1), state TEXT NOT NULL)')
        return db
    except Exception:
        db.close()
        raise
def request(votes=None):
    votes=votes or {}
    actions=[dict(id='complete_counts',role='complete_counts',requires=[[0,0,0]],delta=[],assign=[[0,1]])]
    for i,g in enumerate(sorted(GROUPS,key=lambda x:(-votes.get(x,0),x)),1):
        actions.append(dict(id=g,role=g,requires=[[0,1,1],[1,0,0]],delta=[],assign=[[1,i]]))
    for i,m in enumerate(sorted(METRICS,key=lambda x:(-votes.get(x,0),x)),1):
        actions.append(dict(id=m,role=m,requires=[[1,1,2],[2,0,0]],delta=[],assign=[[2,i]]))
    return dict(version=3,goal='plan',id='descriptive-gap',context=dict(domain=DOMAIN,initial=[0,0,0],limits=[1,2,2],target=[[0,1,1],[1,1,2],[2,1,2]],actions=actions,horizon=3),constraints=dict(budget=150,alternatives=4))
def verify_vendor():
    manifest=json.loads((ENGINE/'MANIFEST.json').read_text('utf-8'))
    for name,sha in manifest.items():
        if hashlib.sha256((ENGINE/name).read_bytes()).hexdigest()!=sha:raise ValueError('CAIN integrity')
def propose(votes=None):
    verify_vendor()
    q=request(votes);result=subprocess.run(['node',str(ENGINE/'bridge-r24.cjs')],input=json.dumps(dict(action='request',request=q,memory={})),encoding='utf-8',capture_output=True,check=True,timeout=12)
    r=json.loads(result.stdout)
    if not r.get('ok'):raise ValueError('CAIN refused')
    r=r['result']
    if r.get('id')!=q['id'] or r.get('version')!=3 or r.get('used',151)>150:raise ValueError('Invalid response')
    paths=[]
    for alt in r.get('alternatives',[]):
        p=alt.get('path')
        if not isinstance(p,list) or len(p)!=3 or p[0]!='complete_counts' or p[1] not in GROUPS or p[2] not in METRICS:raise ValueError('Invalid CAIN plan')
        if p not in paths: paths.append(p)
    return r,paths
def evaluate(d,path):
    # Strict normal baseline validated all source rows before this helper is called.
    a,b=texto(d,'valor_a'),texto(d,'valor_b')
    groups=defaultdict(lambda:defaultdict(list));seen=set();complete=0
    for row in d['observacoes']:
        rid=texto(row,'origem_id')
        if rid in seen:continue
        seen.add(rid)
        n,k=row.get('expostos'),row.get('eventos')
        if not n or k is None:continue
        complete+=1
        t=date.fromisoformat(texto(row,'dia'))
        span=t.isocalendar()[:2] if path[1]=='context_week' else ('declared-window',)
        key=(texto(row,'campanha_id'),texto(row,'contexto_id'),*span)
        groups[key][texto(row,'valor')].append((rid,n,k))
    paired=[]
    for g in groups.values():
        if not g[a] or not g[b]:continue
        paired.append((g[a],g[b]))
    if not paired: return None
    left=[x for pa,pb in paired for x in pa];right=[x for pa,pb in paired for x in pb]
    ids=[x[0] for x in left+right]
    if len(ids)!=len(set(ids)) or not set(ids)<=seen or len(ids)>complete:raise ValueError('Conservation failed')
    def total(xs):return sum(x[1] for x in xs),sum(x[2] for x in xs)
    na,ka=total(left);nb,kb=total(right)
    assert 0<=ka<=na and 0<=kb<=nb
    if path[2]=='pooled_observed_rate': ra,rb=100*ka/na,100*kb/nb
    else:
        ra=sum(100*total(pa)[1]/total(pa)[0] for pa,pb in paired)/len(paired)
        rb=sum(100*total(pb)[1]/total(pb)[0] for pa,pb in paired)/len(paired)
    return dict(path=path,grupos_com_ambas_variantes=len(paired),observacoes_incluidas=len(ids),observacoes_completas=complete,observacoes_excluidas=len(seen)-len(ids),
        expostos_a=na,eventos_a=ka,expostos_b=nb,eventos_b=kb,taxa_a_pct=ra,taxa_b_pct=rb,
        metrica=d['metrica'],limite='Periodos/contextos agregados nao pareados por dia; cobertura descritiva, nao efeito causal ou vencedor.')
def record(db,idpath):
    changed=0
    for id_,p in idpath:changed+=db.execute('INSERT OR IGNORE INTO strategies VALUES (?,?)',(id_,json.dumps(p))).rowcount
    if not changed and db.execute('SELECT 1 FROM graph WHERE id=1').fetchone():return
    events=[dict(id=i,path=json.loads(p)) for i,p in db.execute('SELECT id,plan FROM strategies ORDER BY id')]
    r=subprocess.run(['node',str(Path(__file__).with_name('cain_marketing_graph.cjs'))],input=json.dumps(events),encoding='utf-8',capture_output=True,check=True,timeout=12)
    graph=json.loads(r.stdout)
    if graph.get('projeto')!=DOMAIN:raise ValueError('Wrong graph')
    db.execute('INSERT INTO graph VALUES (1,?) ON CONFLICT(id) DO UPDATE SET state=excluded.state',(json.dumps(graph),))
def fallback(d,base,persist=False):
    if base['evidencia']!='E0_dados_insuficientes':return base
    out=dict(base);supp=dict(engine='CAIN R24 symbolic',baseline_preserved=True,baseline_report_id=base['report_id'],alternativas=[],estado='abstencao',scope='Cobertura de metricas agregadas, sem inferencia pessoal ou recomendacao de campanha.')
    # Do not even initialize CAIN when complete denominator/evidence is absent.
    if not any(r.get('expostos') and r.get('eventos') is not None for r in d['observacoes']):
        supp['estado']='sem_contagens_completas'
    else:
        db_path=pasta_dados('analista-marketing')/'cain24-padroes.sqlite'
        active=persist and d['natureza']=='proprio_autorizado'
        try:
            votes={}
            if active and db_path.exists():
                with closing(db_open(db_path)) as db:
                    row=db.execute('SELECT state FROM graph WHERE id=1').fetchone()
                    if row:
                        for edge in json.loads(row[0])['arestas']:votes[edge['acao']]=votes.get(edge['acao'],0)+edge['acertos']-edge['erros']
            r,paths=propose(votes)
            supp['route']=r.get('route');supp['used']=r.get('used')
            receipts=[]
            for p in paths:
                candidate=evaluate(d,p)
                if candidate is None:continue
                id_=digest(dict(baseline=base['report_id'],candidate=candidate))
                candidate['recibo']=id_;supp['alternativas'].append(candidate);receipts.append((id_,p))
            if receipts:
                supp['estado']='cobertura_descritiva_recuperada'
                if active and persist is True:
                    with closing(db_open(db_path)) as db,db:record(db,receipts)
        except (ValueError,KeyError,TypeError,OSError,sqlite3.Error,subprocess.SubprocessError):
            supp['estado']='fallback_motor_indisponivel';supp['alternativas']=[]
    out['cain_exploracao']=supp
    out['report_id']=digest({k:v for k,v in out.items() if k!='report_id'})
    return out


def persistir_resultado(result):
    """Only called after host accepts an authorized real operation."""
    c=result.get('cain_exploracao',{})
    if result.get('natureza')!='proprio_autorizado' or c.get('estado')!='cobertura_descritiva_recuperada':
        return
    entries=[]
    for a in c.get('alternativas',[]):
        computed=digest(dict(baseline=c['baseline_report_id'],candidate={k:v for k,v in a.items() if k!='recibo'}))
        if a['recibo']!=computed:raise ValueError('Invalid receipt')
        entries.append((computed,a['path']))
    try:
        with closing(db_open(pasta_dados('analista-marketing')/'cain24-padroes.sqlite')) as db,db:record(db,entries)
        return True
    except (ValueError,OSError,sqlite3.Error,subprocess.SubprocessError):return False
