"""Teste A/B de duas proporções, horizonte fixo, uma métrica primária."""
import math
from .campanhas import digest, texto

def wilson(k,n,z=1.959963984540054):
    p=k/n;den=1+z*z/n
    centro=(p+z*z/(2*n))/den
    margem=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return max(0,centro-margem),min(1,centro+margem)

def avaliar(d):
    if not isinstance(d,dict):raise ValueError("Pedido inválido.")
    exp=texto(d,"experimento_id")
    metrica=d.get("metrica")
    if metrica not in ("ctr","conversao"):raise ValueError("Métrica primária inválida.")
    minimo=d.get("efeito_minimo_pp")
    if type(minimo) not in (int,float) or not 0<minimo<=100:
        raise ValueError("Efeito mínimo deve estar entre 0 e 100 pontos percentuais.")
    grupos=d.get("grupos")
    if not isinstance(grupos,list) or len(grupos)!=2 or any(not isinstance(g,dict) for g in grupos):
        raise ValueError("Informe exatamente dois grupos.")
    ids=[];ns=[];ks=[]
    for g in grupos:
        ids.append(texto(g,"id"));n=g.get("expostos");k=g.get("eventos")
        if type(n) is not int or type(k) is not int or not 1<=n<=10**9 or not 0<=k<=n:
            raise ValueError("Contagens inválidas.")
        ns.append(n);ks.append(k)
    if ids[0]==ids[1]:raise ValueError("Grupos devem ser distintos.")
    p,q=[k/n for k,n in zip(ks,ns)]
    a,b=wilson(ks[0],ns[0]);c,e=wilson(ks[1],ns[1])
    delta=q-p
    # Newcombe, método híbrido de Wilson para diferença de proporções.
    lo=max(-1,delta-math.hypot(q-c,b-p))
    hi=min(1,delta+math.hypot(e-q,p-a))
    pool=sum(ks)/sum(ns)
    condicoes=all(d.get(k) is True for k in ("randomizado","grupos_independentes","horizonte_encerrado","metrica_predefinida"))
    amostra=min(ns)>=100 and min(n*x for n in ns for x in (pool,1-pool))>=5
    pv=None
    if condicoes and amostra:
        z=delta/math.sqrt(pool*(1-pool)*(1/ns[0]+1/ns[1]))
        pv=math.erfc(abs(z)/math.sqrt(2))
    estado="inconclusivo"
    vencedor=None
    if not condicoes:estado="descritivo_sem_desenho_confirmado"
    elif not amostra:estado="amostra_insuficiente"
    elif pv<.05 and lo*100>=minimo:
        estado="diferenca_relevante_no_teste";vencedor=ids[1]
    elif pv<.05 and hi*100<=-minimo:
        estado="diferenca_relevante_no_teste";vencedor=ids[0]
    out={"tipo":"ABReport","schema_version":"1.0","experimento_id":exp,"metrica":metrica,
         "grupos":[{"id":i,"expostos":n,"eventos":k,"taxa_pct":100*k/n} for i,n,k in zip(ids,ns,ks)],
         "efeito_b_menos_a_pp":100*delta,"ic95_pp":[100*lo,100*hi],"p_valor":pv,
         "efeito_minimo_pp":minimo,"estado":estado,"vencedor":vencedor,
         "desenho_declarado":condicoes,"metodo":"z bilateral para proporções; IC Newcombe-Wilson; uma comparação",
         "limite":"Pressupostos declarados, não verificados; sem correção para consultas sequenciais ou vários experimentos. Não altera campanha."}
    out["report_id"]=digest(out)
    return out
