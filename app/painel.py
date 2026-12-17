"""Painel desktop local: projetos, importação, filtros, indicadores e séries."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from .armazem import Armazem, resumo, METRICAS
from .analitica import consultar
from .arquivos import exportar_resultado
from collections import defaultdict

def abrir(root, path):
    db = Armazem(path)
    w = tk.Toplevel(root)
    w.title("Analista de Marketing | Central de campanhas")
    w.geometry("1120x760"); w.minsize(780,620)
    topo = ttk.Frame(w); topo.pack(fill="x",padx=14,pady=12)
    ttk.Label(topo,text="CENTRAL DE CAMPANHAS",style="Section.TLabel").pack(side="left")
    ttk.Label(topo,text="  •  Dados próprios agregados e autorizados").pack(side="left")
    filtros = ttk.Frame(w); filtros.pack(fill="x",padx=14)
    proj = tk.StringVar(); mapa={}
    combo=ttk.Combobox(filtros,textvariable=proj,state="readonly",width=24)
    ttk.Label(filtros,text="Projeto").grid(row=0,column=0,sticky="w")
    combo.grid(row=1,column=0,sticky="ew",padx=(0,8))
    campos={}
    for col,(key,label) in enumerate((("inicio","De (AAAA-MM-DD)"),("fim","Até (AAAA-MM-DD)"),("canal","Canal exato"),("campanha","Campanha exata")),1):
        ttk.Label(filtros,text=label).grid(row=0,column=col,sticky="w")
        v=tk.StringVar(); campos[key]=v
        ttk.Entry(filtros,textvariable=v,width=16).grid(row=1,column=col,sticky="ew",padx=(0,8))
        filtros.columnconfigure(col,weight=1)
    acoes=ttk.Frame(w); acoes.pack(fill="x",padx=14,pady=8)
    cards=ttk.Frame(w); cards.pack(fill="x",padx=14)
    valores={}
    for i,(key,label) in enumerate((("impressoes","Impressões"),("cliques","Cliques"),("conversoes","Conversões"),("ctr_pct","CTR"),("conversao_pct","Conv./clique"))):
        f=ttk.LabelFrame(cards,text=label); f.grid(row=0,column=i,sticky="ew",padx=3)
        v=tk.StringVar(value="—"); valores[key]=v
        ttk.Label(f,textvariable=v,font=("Segoe UI",19,"bold")).pack(padx=8,pady=10)
        cards.columnconfigure(i,weight=1)
    status=tk.StringVar(value="Crie um projeto para começar.")
    ttk.Label(w,textvariable=status,wraplength=900).pack(fill="x",padx=14,pady=6)
    canvas=tk.Canvas(w,height=158,bg="#101B2B",highlightthickness=0)
    canvas.pack(fill="x",padx=14,pady=4)
    frame=ttk.Frame(w); frame.pack(fill="both",expand=True,padx=14,pady=8)
    cols=("dia","campanha","produto_id","canal","variante_id",*METRICAS)
    table=ttk.Treeview(frame,columns=cols,show="headings",height=8)
    for k in cols:
        table.heading(k,text=k); table.column(k,width=95,minwidth=75,anchor="w")
    scroll=ttk.Scrollbar(frame,orient="vertical",command=table.yview); table.configure(yscrollcommand=scroll.set)
    h=ttk.Scrollbar(frame,orient="horizontal",command=table.xview); table.configure(xscrollcommand=h.set)
    scroll.pack(side="right",fill="y"); h.pack(side="bottom",fill="x"); table.pack(fill="both",expand=True)
    atual=[]
    def id_projeto():
        if proj.get() not in mapa: raise ValueError("Selecione ou crie um projeto.")
        return mapa[proj.get()]
    def grafico():
        canvas.delete("all")
        dias=defaultdict(list)
        for r in atual: dias[r["dia"]].append(r)
        series=[]
        for d,rs in sorted(dias.items()):
            v=resumo(rs)["totais"]["cliques"]
            series.append((d,v))
        canvas.create_text(12,12,anchor="nw",text="Cliques por dia • últimas 30 datas observadas • cinza = ausente",fill="#EAF3FA")
        series=series[-30:]
        if not series:
            canvas.create_text(12,48,anchor="nw",text="Sem dados para o filtro atual.",fill="#92A6BB"); return
        largura=max(canvas.winfo_width(),300); maximo=max([v or 0 for _,v in series]+[1]); passo=(largura-42)/len(series)
        for i,(d,v) in enumerate(series):
            x=24+i*passo
            altura=0 if v is None else 95*v/maximo
            canvas.create_rectangle(x,132-max(altura,2),x+max(1,passo*.68),132,fill="#677687" if v is None else "#63F3D3",outline="")
            if i==0 or i==len(series)-1:
                canvas.create_text(x,146,text=d[5:],fill="#92A6BB",anchor="w")
    def refresh():
        try:
            rows,r,motor,erro=consultar(db,id_projeto(),**{k:v.get().strip() for k,v in campos.items()})
            atual[:]=rows
            for k,v in valores.items():
                n=r["totais"].get(k) if k in METRICAS else r[k]
                v.set("—" if n is None else (f"{n:.2f}%" if k.endswith("pct") else f"{n:,}".replace(",",".")))
            table.delete(*table.get_children())
            for row in rows[:1000]:
                table.insert("","end",values=["—" if row[k] is None else row[k] for k in cols])
            status.set(f"Motor: {motor} {erro or ''} • {len(rows)} linhas; tabela até 1000. Cobertura por métrica: {r['cobertura']}. {r['limite']}")
            grafico()
        except Exception as exc:
            atual.clear(); table.delete(*table.get_children())
            for v in valores.values(): v.set("—")
            status.set("Consulta inválida: "+str(exc)); grafico()
    def atualizar_projetos(nome=None):
        mapa.clear(); mapa.update({r["nome"]:r["id"] for r in db.projetos()})
        combo.configure(values=list(mapa))
        if nome in mapa: proj.set(nome)
        elif proj.get() not in mapa: proj.set(next(iter(mapa),""))
        if mapa: refresh()
    def criar():
        nome=simpledialog.askstring("Novo projeto","Nome do projeto:",parent=w)
        if nome is None: return
        try: db.criar(nome); atualizar_projetos(nome.strip())
        except Exception as exc: messagebox.showerror("Projeto",str(exc),parent=w)
    def importar():
        try:
            pid=id_projeto()
            arquivo=filedialog.askopenfilename(parent=w,filetypes=[("CSV","*.csv")])
            if not arquivo: return
            if not messagebox.askyesno("Dados autorizados","Confirma dados próprios agregados e autorizados, sem dados pessoais? Dados de aula não devem ser importados.",parent=w): return
            r=db.importar(pid,arquivo); refresh()
            messagebox.showinfo("Importação",f"{r['novos']} novos; {r['repetidos']} repetidos.",parent=w)
        except Exception as exc: messagebox.showerror("Importação",str(exc),parent=w)
    def exportar():
        try:
            pid=id_projeto()
            # Reconsulta: nunca exportar o resultado de filtros desatualizados.
            f={k:v.get().strip() for k,v in campos.items()}
            rows=db.consultar(pid,**f)
            arquivo=filedialog.asksaveasfilename(parent=w,defaultextension=".json",initialfile="resumo-campanhas.json",filetypes=[("JSON","*.json")])
            if arquivo:
                exportar_resultado(arquivo,dict(tipo="CampaignSummary",schema_version="1.0",projeto=proj.get(),filtros=f,**resumo(rows)))
        except Exception as exc: messagebox.showerror("Exportação",str(exc),parent=w)
    def previsao():
        try:
            from .previsao import prever
            f={k:v.get().strip() for k,v in campos.items()}
            if not all(f[k] for k in ("inicio","fim","canal","campanha")):
                raise ValueError("Selecione início, fim, canal e campanha exatos para prever.")
            from datetime import date,timedelta
            start,end=date.fromisoformat(f["inicio"]),date.fromisoformat(f["fim"])
            if not 0<=(end-start).days<366: raise ValueError("Janela de até 366 dias.")
            groups=defaultdict(list)
            for r in db.consultar(id_projeto(),**f):groups[r["dia"]].append(r)
            contextos={ (r["produto_id"],r["variante_id"]) for rs in groups.values() for r in rs }
            obs=[]
            for i in range((end-start).days+1):
                dia=(start+timedelta(days=i)).isoformat();rs=groups.get(dia,[])
                cobertura={(r["produto_id"],r["variante_id"]) for r in rs}==contextos
                obs.append(dict(dia=dia,cliques=resumo(rs)["totais"]["cliques"] if cobertura else None))
            r=prever(dict(natureza="proprio_autorizado",escopo=f["campanha"][:128],horizonte=7,observacoes=obs))
            import json
            t=tk.Toplevel(w);t.title("Previsão exploratória");t.geometry("720x520")
            box=tk.Text(t,wrap="word");box.pack(fill="both",expand=True,padx=12,pady=12)
            box.insert("1.0",json.dumps(r,ensure_ascii=False,indent=2));box.configure(state="disabled")
            def salvar():
                try:
                    arq=filedialog.asksaveasfilename(parent=t,defaultextension=".json",initialfile="forecast-report.json",filetypes=[("JSON","*.json")])
                    if arq:exportar_resultado(arq,dict(relatorio=r,projeto=nome,filtros=f))
                except Exception as exc:messagebox.showerror("Exportação",str(exc),parent=t)
            nome=proj.get()
            ttk.Button(t,text="Exportar previsão e escopo",command=salvar).pack(pady=8)
        except Exception as exc:messagebox.showerror("Previsão",str(exc),parent=w)
    def dashboard():
        try:
            from .dashboard_html import exportar as exportar_html
            rows=db.consultar(id_projeto(),**{k:v.get().strip() for k,v in campos.items()})
            arquivo=filedialog.asksaveasfilename(parent=w,defaultextension=".html",initialfile="dashboard.html",filetypes=[("HTML","*.html")])
            if arquivo:
                motor=exportar_html(arquivo,rows,proj.get())
                messagebox.showinfo("Dashboard local",motor+" — abra o arquivo no navegador, sem rede.",parent=w)
        except Exception as exc:messagebox.showerror("Dashboard",str(exc),parent=w)
    def memoria():
        try:
            from .painel_memoria import abrir
            abrir(w,path,id_projeto(),proj.get())
        except Exception as exc:messagebox.showerror("Memória",str(exc),parent=w)
    for label,fn in (("Novo projeto",criar),("Importar CSV",importar),("Aplicar filtros",refresh),("Exportar resumo",exportar),("Prever 7 dias",previsao),("Memória",memoria),("HTML",dashboard)):
        ttk.Button(acoes,text=label,command=fn).pack(side="left",padx=(0,7))
    combo.bind("<<ComboboxSelected>>",lambda _:refresh())
    canvas.bind("<Configure>",lambda _:grafico())
    atualizar_projetos()
