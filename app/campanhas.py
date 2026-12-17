"""Análise descritiva de campanhas com contagens e janelas explicitamente comparáveis."""
import hashlib
import json
from datetime import date
from collections import defaultdict

def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def texto(d,k):
    v=d.get(k)
    if not isinstance(v,str) or not v.strip() or len(v)>128:raise ValueError("Campo inválido: "+k)
    return v.strip()

def analisar(d):
    if not isinstance(d,dict):raise ValueError("Pedido inválido.")
    campanha=texto(d,"campanha");produto=texto(d,"produto_id");canal=texto(d,"canal")
    inicio=date.fromisoformat(texto(d,"inicio"));fim=date.fromisoformat(texto(d,"fim"))
    if inicio>fim or (fim-inicio).days>365:raise ValueError("Janela inválida; máximo 366 dias.")
    lote=d.get("observacoes")
    if not isinstance(lote,list) or not 1<=len(lote)<=10000:raise ValueError("Informe de 1 a 10000 observações.")
    vistos={};grupos=defaultdict(list)
    for r in lote:
        if not isinstance(r,dict):raise ValueError("Observação inválida.")
        if texto(r,"campanha")!=campanha or texto(r,"produto_id")!=produto or texto(r,"canal")!=canal:
            raise ValueError("Observação fora do escopo solicitado.")
        id=texto(r,"origem_id");var=texto(r,"variante_id");dia=date.fromisoformat(texto(r,"dia"))
        if not inicio<=dia<=fim:raise ValueError("Observação fora da janela.")
        if r.get("unidade")!="eventos_unicos_por_dia":raise ValueError("Unidade de métrica incompatível.")
        vals={}
        for k in ("impressoes","cliques","conversoes"):
            v=r.get(k)
            if v is not None and (type(v) is not int or not 0<=v<=10**12):raise ValueError("Contagem inválida: "+k)
            vals[k]=v
        i,c,v=(vals[k] for k in ("impressoes","cliques","conversoes"))
        if i is not None and c is not None and c>i or c is not None and v is not None and v>c:
            raise ValueError("Contagens incompatíveis.")
        row={"origem_id":id,"variante_id":var,"dia":dia.isoformat(),**vals}
        if id in vistos:
            if vistos[id]!=row:raise ValueError("Conflito de origem.")
            continue
        vistos[id]=row;grupos[var].append(row)
    total_dias=(fim-inicio).days+1
    resultados=[]
    for var,rs in sorted(grupos.items()):
        if len({r["dia"] for r in rs})!=len(rs):raise ValueError("Mais de uma observação diária para a mesma variante.")
        # Não somar lacunas como zero: taxas só com cobertura conjunta completa.
        contagens={k:sum(r[k] for r in rs) if len(rs)==total_dias and all(r[k] is not None for r in rs) else None
                   for k in ("impressoes","cliques","conversoes")}
        i,c,v=(contagens[k] for k in ("impressoes","cliques","conversoes"))
        resultados.append({"variante_id":var,"dias_observados":len(rs),"dias_esperados":total_dias,"contagens":contagens,
            "ctr_pct":round(c/i*100,4) if i and c is not None else None,
            "conversao_por_clique_pct":round(v/c*100,4) if c and v is not None else None})
    out={"tipo":"AnalysisReport","schema_version":"1.0","campanha":campanha,"produto_id":produto,"canal":canal,
         "inicio":inicio.isoformat(),"fim":fim.isoformat(),"variantes":resultados,"observacoes_distintas":len(vistos),
         "metodo":"taxas de somas de contagens diárias; somente cobertura integral; eventos podem repetir entre dias",
         "limite":"Análise descritiva de dados declarados; não comprova causalidade, vencedor A/B ou atribuição."}
    out["report_id"]=digest(out)
    return out
