"""Gera 120 séries sintéticas independentes; observa treino via grafo real e congela antes da reserva."""
import json, random,tempfile
from datetime import date,timedelta
from pathlib import Path
from statistics import mean
from app.roteador_series import Roteador,candidates
from app.previsao import prever
def scenarios(start):
    for i in range(start,start+60):
        r=random.Random(i); regime=i%3; base=r.uniform(50,100)
        if regime==0:
            pattern=[r.uniform(-24,24) for _ in range(7)]
            gen=lambda t:base+pattern[(t+i)%7]+r.gauss(0,2)
        elif regime==1:
            slope=r.uniform(1.15,2.5)*(1 if i%2 else -1)
            gen=lambda t:base+slope*(t-17)+r.gauss(0,1.3)
        else:
            gen=lambda t:base+r.gauss(0,4)
        a=[max(0,round(gen(t))) for t in range(35)]
        yield f'fixture-{i}',a[:28],a[28:]
def run():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'grafo.sqlite'
        r=Roteador(path)
        sums={}
        for key,h,y in scenarios(100):
            for name,v in r.observe(key,h,y).items():sums.setdefault(name,[]).append(v)
        best=min(sums,key=lambda m:mean(sums[m]))
        stats=r.graph.estatisticas()
        r.close();r=Roteador(path)
        rows=[]
        for key,h,y in scenarios(200):
            pred=r.recommend(h)
            errors={k:mean(abs(a-b) for a,b in zip(v,y)) for k,v in candidates(h).items()}
            current=prever({'natureza':'demonstrativo','escopo':'fixture agregado','horizonte':len(y),
               'observacoes':[{'dia':(date(2025,1,1)+timedelta(days=i)).isoformat(),'cliques':v} for i,v in enumerate(h)]})
            mae_current=mean(abs(p['cliques_estimados']-z) for p,z in zip(current['previsao'],y))
            rows.append(dict(id=key,context=pred['context'],method=pred['method'],router=errors[pred['method']],atual=mae_current,**errors))
        assert stats==r.graph.estatisticas()
        r.close()
    result={k:mean(x[k] for x in rows) for k in ('router','atual',*sums)}
    assert result['router']<min(result[best],result['atual'])
    return dict(train='100–159',reserve='200–259',dataset='synthetic only',metric='MAE in generated aggregate counts',best_single_training=best,averages=result,stats=stats,rows=rows)
if __name__=='__main__':print(json.dumps(run(),indent=2,ensure_ascii=False))
