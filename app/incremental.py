"""Predição prequential de taxas observadas, sem persistir objetos executáveis."""
from collections import defaultdict
from contextlib import closing
import os

def avaliar(memoria, projeto, produto_id, canal, atributo, metrica):
    with closing(memoria._connect()) as c:
        rows=c.execute("""SELECT dia,valor,expostos,eventos FROM padroes_observacoes
          WHERE projeto=? AND produto_id=? AND canal=? AND atributo=? AND metrica=?
          ORDER BY dia,origem_id""",(projeto,produto_id,canal,atributo,metrica)).fetchall()
    return aprender(rows)

def aprender(rows, preferir=True):
    # Uma amostra por valor/dia; não aprende com outro resultado do mesmo dia.
    grupos=defaultdict(list)
    for r in rows: grupos[(r["dia"],r["valor"])].append((r["expostos"],r["eventos"]))
    modelos={}; soma=defaultdict(float); cont=defaultdict(int)
    falha=None
    try:
        if not preferir or os.getenv("ANALISTA_MOTOR")=="sqlite":raise ImportError()
        from river import stats, metrics
        erro=metrics.MAE()
        def novo():return stats.Mean()
        def pred(m):return m.get()
        def treino(m,y):m.update(y)
        engine="River stats.Mean"
    except Exception as exc:
        falha=type(exc).__name__+": "+str(exc)[:200]
        erro=None
        def novo():return [0.,0]
        def pred(m):return m[0]/m[1] if m[1] else 0.
        def treino(m,y):m[0]+=y;m[1]+=1
        engine="Média incremental Python (fallback)"
    abs_erros=[]; baseline=[]; ausentes=0; ultimo={}
    for (dia,valor),rs in sorted(grupos.items()):
        if any(n is None or k is None for n,k in rs) or sum(n for n,k in rs)==0:
            ausentes+=1;continue
        y=100*sum(k for n,k in rs)/sum(n for n,k in rs)
        m=modelos.setdefault(valor,novo())
        if cont[valor]:
            yp=pred(m);abs_erros.append(abs(y-yp));baseline.append(abs(y-ultimo[valor]))
            if erro is not None:erro.update(y,yp)
        treino(m,y);cont[valor]+=1;ultimo[valor]=y
    return {"motor":engine,"fallback_motivo":falha,"observacoes_validas":sum(cont.values()),"grupos_excluidos":ausentes,
            "avaliacoes_prequential":len(abs_erros),
            "mae_pp":(erro.get() if erro is not None else sum(abs_erros)/len(abs_erros)) if abs_erros else None,
            "mae_baseline_ultimo_pp":sum(baseline)/len(baseline) if baseline else None,
            "previsoes_taxa_pct":{k:pred(m) for k,m in sorted(modelos.items())},
            "limite":"Média histórica incremental por valor, ponderação igual por dia; erro antes de aprender o dia. Reconstrução determinística do histórico a cada importação; sem inferência causal."}
