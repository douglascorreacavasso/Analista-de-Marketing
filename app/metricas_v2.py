"""Consolida eventos agregados de intervalos disjuntos; não mede causalidade."""
import argparse, csv, json
from collections import defaultdict
from pathlib import Path

METRICAS=("impressoes","cliques","conversoes")
def consolidar(linhas):
    grupos=defaultdict(list); vistos={}
    for r in linhas:
        chave=tuple(r[k].strip() for k in ("fonte","id"))
        grupo=tuple(r[k].strip() for k in ("campanha","canal","periodo"))
        if not all(chave+grupo): raise ValueError("Identificadores e período obrigatórios")
        vals=tuple(None if not r.get(k,"").strip() else int(r[k]) for k in METRICAS)
        if any(v is not None and v<0 for v in vals): raise ValueError("Contagem negativa")
        dado=(grupo,vals)
        if chave in vistos:
            if vistos[chave]!=dado: raise ValueError("Conflito de eventos")
            continue
        vistos[chave]=dado; grupos[grupo].append(vals)
    rel=[]
    for grupo,rows in sorted(grupos.items()):
        totais={}; cobertura={}
        for i,k in enumerate(METRICAS):
            presentes=[v[i] for v in rows if v[i] is not None]
            cobertura[k]=[len(presentes),len(rows)]
            totais[k]=sum(presentes) if len(presentes)==len(rows) else None
        imp,cli,conv=(totais[k] for k in METRICAS)
        rel.append({"campanha":grupo[0],"canal":grupo[1],"periodo":grupo[2],"totais":totais,"cobertura":cobertura,
                    "ctr":cli/imp if imp and cli is not None else None,"conversoes_por_clique":conv/cli if cli and conv is not None else None})
    return {"schema":"AnalysisReport/2","grupos":rel,"eventos_unicos":len(vistos),"limite":"Somente intervalos disjuntos e métricas equivalentes; não valida sobreposição nem atribuição."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("csv",type=Path);p.add_argument("saida",type=Path);a=p.parse_args()
    with a.csv.open(encoding="utf-8-sig",newline="") as f: r=consolidar(csv.DictReader(f))
    with a.saida.open("x",encoding="utf-8") as f: json.dump(r,f,ensure_ascii=False,indent=2)
if __name__=="__main__": main()
