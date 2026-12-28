import json
from .campanhas import analisar
from .ab import avaliar
from .padroes import comparar
from .previsao import prever

def processar(texto,cain_persist=False):
    d=json.loads(texto)
    if not isinstance(d,dict):
        raise ValueError("Informe um objeto JSON.")
    if d.get('tipo')=='analisar_campanha':return analisar(d)
    if d.get('tipo')=='avaliar_ab':return avaliar(d)
    if d.get('tipo')=='comparar_padroes':
        base=comparar(d)
        if base['evidencia']!='E0_dados_insuficientes':return base
        from .cain_marketing import fallback
        return fallback(d,base,cain_persist)
    if d.get('tipo')=='prever_cliques':return prever(d)
    vals={}
    for k in ("impressoes","cliques","conversoes"):
        v=d.get(k)
        if v is not None and (type(v) is not int or not 0<=v<=10**12):
            raise ValueError("Contagem inválida: "+k)
        vals[k]=v
    i,c,v=(vals[k] for k in ("impressoes","cliques","conversoes"))
    if (i is not None and c is not None and c>i) or (c is not None and v is not None and v>c):
        raise ValueError("Contagens incompatíveis com o modelo de eventos únicos.")
    return {"contagens":vals,"ctr_pct":round(c/i*100,4) if i and c is not None else None,
            "conversao_por_clique_pct":round(v/c*100,4) if c and v is not None else None,
            "limite":"Indicadores descritivos; não inferem causalidade ou atribuição."}
