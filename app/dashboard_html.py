"""Exporta HTML local; ECharts embutido se o asset estiver disponível."""
import json, html, os
from pathlib import Path
from collections import defaultdict
from .armazem import resumo, METRICAS

def localizar():
    base=Path(__file__).resolve().parent.parent
    for p in (base/"assets"/"echarts.min.js",base/"node_modules"/"echarts"/"dist"/"echarts.min.js"):
        if p.is_file():return p
    return None

def exportar(path, rows, titulo, asset=None):
    grupos=defaultdict(list)
    for r in rows:grupos[r["dia"]].append(r)
    dias=sorted(grupos)
    dados={k:[resumo(grupos[d])["totais"][k] for d in dias] for k in METRICAS}
    opt={"tooltip":{"trigger":"axis"},"legend":{"textStyle":{"color":"#EAF3FA"}},
         "xAxis":{"type":"category","data":dias},"yAxis":{"type":"value"},
         "dataZoom":[{"type":"inside"},{"type":"slider"}],
         "series":[{"name":k,"type":"line","connectNulls":False,"data":dados[k]} for k in METRICAS]}
    safe=json.dumps(opt,ensure_ascii=True).replace("<","\\u003c")
    r=resumo(rows); a=asset or localizar()
    js=a.read_text(encoding="utf-8") if a else ""
    if "</script" in js.lower(): raise ValueError("Asset JavaScript inválido para embutir.")
    head='<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Dashboard local</title><style>body{background:#101b2b;color:#eaf3fa;font:16px system-ui;margin:32px}td,th{padding:8px;border-bottom:1px solid #445}#chart{height:460px}table{border-collapse:collapse}</style>'
    body="<h1>"+html.escape(titulo)+"</h1><p>"+html.escape(r["limite"])+"</p>"
    body+="<p>"+html.escape(str(r["totais"]))+"</p>"
    if js:
        body+='<div id="chart"></div><script>'+js+'</script><script>const c=echarts.init(document.getElementById("chart"),"dark");c.setOption('+safe+');window.addEventListener("resize",()=>c.resize());</script>'
    else:body+="<p>ECharts indisponível; tabela local preservada.</p>"
    body+="<table><tr><th>Dia</th>"+"".join("<th>"+k+"</th>" for k in METRICAS)+"</tr>"
    for i,d in enumerate(dias):body+="<tr><td>"+html.escape(d)+"</td>"+"".join("<td>"+("—" if dados[k][i] is None else str(dados[k][i]))+"</td>" for k in METRICAS)+"</tr>"
    with Path(path).open("x",encoding="utf-8") as f:f.write(head+body+"</table></html>")
    return "ECharts offline" if js else "HTML tabela (fallback)"
