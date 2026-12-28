from contextlib import closing
import json, sqlite3, os
from pathlib import Path
from datetime import datetime, timezone
from .motor import processar
from .arquivos import ler_entrada, exportar_resultado, ResultadoSessao
from .experiencia import rede_local, argumentos, comando_rede
NAMESPACE="analista-marketing"
SERVICO="calcular_indicadores"
NOME="Analista de Marketing"
ID="Marketron.analista-marketing"
COR="#FBBF24"
EXEMPLO='{"impressoes":1000,"cliques":42,"conversoes":3}'

def registrar(banco, entrada, resultado):
    banco=Path(banco)
    banco.parent.mkdir(parents=True,exist_ok=True)
    with closing(sqlite3.connect(banco)) as con, con:
        con.execute("CREATE TABLE IF NOT EXISTS execucoes(id INTEGER PRIMARY KEY, criado_em TEXT, entrada TEXT, resultado TEXT)")
        con.execute("INSERT INTO execucoes(criado_em,entrada,resultado) VALUES (?,?,?)",(datetime.now(timezone.utc).isoformat(),entrada,json.dumps(resultado,ensure_ascii=False)))

def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--autoteste",action="store_true")
    p.add_argument("--autoteste-integracoes",type=Path,help="Resultado de teste sintético local em JSON")
    p.add_argument("--autoteste-cain",type=Path,help="Resultado de teste CAIN sintetico sem persistencia")
    p.add_argument("--entrada",type=Path)
    argumentos(p)
    a=p.parse_args()
    if a.autoteste_cain:
        d=dict(tipo="comparar_padroes",produto_id="P-demo",canal="site",atributo="cor",valor_a="A",valor_b="B",inicio="2026-01-01",fim="2026-01-02",metrica="ctr",natureza="demonstrativo",observacoes=[])
        for i,valor in enumerate(("A","B")):
            d["observacoes"].append(dict(origem_id=valor,produto_id="P-demo",canal="site",campanha_id="C-demo",contexto_id="X",dia=f"2026-01-0{i+1}",valor=valor,expostos=100,eventos=10,natureza="demonstrativo",unidade="eventos_unicos_por_dia"))
        result=processar(json.dumps(d))
        if result.get("cain_exploracao",{}).get("estado")!="cobertura_descritiva_recuperada":raise RuntimeError("CAIN smoke failed")
        with a.autoteste_cain.open("x",encoding="utf-8") as f:json.dump(result,f,ensure_ascii=False)
        return
    if a.autoteste_integracoes:
        from .analitica import agregar
        from .incremental import aprender
        from .dashboard_html import localizar
        rows=[dict(impressoes=100,cliques=20,conversoes=3)]
        r,m,e=agregar(rows)
        inc=aprender([dict(dia=str(i),valor="A",expostos=100,eventos=k) for i,k in enumerate((10,20,30))])
        a.autoteste_integracoes.write_text(json.dumps(dict(motor=m,erro=e,kpis=r,incremental=inc,echarts=bool(localizar())),ensure_ascii=False),encoding="utf-8");return
    if a.autoteste:
        print(json.dumps(processar(EXEMPLO),ensure_ascii=False));return
    if comando_rede(a,NAMESPACE):return
    if a.entrada:
        raw=ler_entrada(a.entrada)
        obj=json.loads(raw)
        if isinstance(obj,dict) and obj.get("tipo") in ("comparar_padroes","prever_cliques") and obj.get("natureza")=="demonstrativo":
            print(json.dumps(processar(raw),ensure_ascii=False));return
        r,eid=rede_local(NAMESPACE).executar(SERVICO,lambda raw:processar(raw,cain_persist="consult"),raw,"externa",a.chamada_id)
        from .cain_marketing import persistir_resultado
        if persistir_resultado(r) is False:r={**r,"cain_memoria":"nao_registrada"}
        print(json.dumps({**r,"experiencia_id":eid},ensure_ascii=False));return
    import tkinter as tk
    from tkinter import ttk,messagebox,filedialog
    if os.name=="nt":
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(ID)
    root=tk.Tk();root.title(NOME+" — 0.7.1 CAIN candidato");root.geometry("950x730");root.minsize(680,600);root.configure(bg="#0A1428")
    from .tema import instalar
    instalar(root,COR)
    base=Path(__file__).resolve().parent.parent/"identidade_visual"
    logo=tk.PhotoImage(file=str(base/"logo.png"));root.iconphoto(True,logo)
    if os.name=="nt":root.iconbitmap(str(base/"app.ico"))
    tk.Label(root,text=NOME,font=("Segoe UI",22,"bold"),bg="#0A1428",fg=COR).pack(pady=18)
    tk.Label(root,text="JSON: impressoes, cliques e conversoes (eventos únicos). Ausente não é zero.",bg="#0A1428",fg="white").pack()
    ttk.Label(root,text="01  ·  Dados de entrada",style="Section.TLabel").pack(anchor="w",padx=22,pady=(8,0))
    entrada=tk.Text(root,height=7,bg="#162740",fg="white",insertbackground="white",wrap="word");entrada.pack(fill="x",padx=22,pady=10)
    barra=ttk.Frame(root);barra.pack(fill="x",padx=22)
    modo=tk.BooleanVar(value=True)
    saida=tk.Text(root,bg="#162740",fg="white",state="disabled",wrap="word")
    sessao=ResultadoSessao()
    def limpar_saida():
        sessao.limpar()
        saida.configure(state="normal");saida.delete("1.0","end");saida.configure(state="disabled")
    def importar():
        path=filedialog.askopenfilename(title="Importar entrada",filetypes=[("JSON ou texto","*.json *.txt"),("Todos","*.*")])
        if not path:return
        try:
            raw=ler_entrada(path);limpar_saida()
            entrada.delete("1.0","end");entrada.insert("1.0",raw)
            messagebox.showinfo("Importado","Confira a entrada e desmarque Modo Aula para registrar e exportar o resultado real.")
        except Exception as exc:messagebox.showerror("Importação",str(exc))
    def exportar():
        try:
            r=sessao.obter(entrada.get("1.0","end-1c"),modo.get())
            if r.get("tipo") not in ("AnalysisReport","ABReport","PatternReport","ForecastReport"):raise ValueError("Use a entrada estruturada de campanha ou A/B.")
            path=filedialog.asksaveasfilename(initialfile={"ABReport":"ab-report.json","PatternReport":"pattern-report.json","ForecastReport":"forecast-report.json","AnalysisReport":"analysis.json"}[r["tipo"]],defaultextension=".json",filetypes=[("JSON","*.json")])
            if path:
                exportar_resultado(path,r);messagebox.showinfo("Exportação","Pacote salvo. Importe no Marketron.")
        except Exception as exc:messagebox.showerror("Exportação",str(exc))

    def exemplo():
        modo.set(True);limpar_saida();entrada.delete("1.0","end");entrada.insert("1.0",EXEMPLO)
    def executar():
        limpar_saida()
        try:
            e=entrada.get("1.0","end-1c")
            obj=json.loads(e)
            if isinstance(obj,dict) and obj.get("tipo") in ("comparar_padroes","prever_cliques") and obj.get("natureza")=="demonstrativo" and not modo.get():
                raise ValueError("Dados demonstrativos exigem Modo Aula.")
            if modo.get():r=processar(e)
            else:
                r,eid=rede_local(NAMESPACE).executar(SERVICO,lambda raw:processar(raw,cain_persist="consult"),e)
                from .cain_marketing import persistir_resultado
                if persistir_resultado(r) is False:r={**r,"cain_memoria":"nao_registrada"}
                r={**r,"experiencia_id":eid}
                registrar(Path(os.environ.get("LOCALAPPDATA",str(Path.home()/".local/share")))/ID/"dados.sqlite",e,r)
            sessao.guardar(e,r,modo.get())
            saida.configure(state="normal");saida.delete("1.0","end");saida.insert("1.0",json.dumps(r,ensure_ascii=False,indent=2));saida.configure(state="disabled")
        except Exception as e:messagebox.showerror("Entrada inválida",str(e))
    ttk.Button(barra,text="Exemplo — Modo Aula",command=exemplo).grid(row=0,column=0,sticky="w")
    ttk.Button(barra,text="Calcular indicadores observados",command=executar,style="Accent.TButton").grid(row=0,column=1,sticky="w",padx=8)
    ttk.Checkbutton(barra,text="Modo Aula — sem gravação de experiência",variable=modo).grid(row=1,column=0,columnspan=2,sticky="w",pady=(4,0))
    arquivos=ttk.Frame(root);arquivos.pack(fill="x",padx=22,pady=(0,8))
    ttk.Button(arquivos,text="Importar arquivo",command=importar).pack(side="left")
    ttk.Button(arquivos,text="Exportar AnalysisReport",command=exportar).pack(side="left",padx=8)
    def laboratorio_ab():
        w=tk.Toplevel(root);w.title("Laboratório A/B");w.geometry("700x620");w.transient(root);w.grab_set()
        ttk.Label(w,text="Comparação de dois grupos independentes — horizonte fixo",wraplength=630).pack(pady=12)
        campos={}
        painel=ttk.Frame(w);painel.pack(fill="x",padx=18)
        for i,(k,label,valor) in enumerate([("experimento_id","Experimento",""),("a_id","Grupo A","A"),("a_n","Expostos A",""),("a_k","Eventos A",""),("b_id","Grupo B","B"),("b_n","Expostos B",""),("b_k","Eventos B",""),("efeito","Efeito mínimo (p.p.)","1")]):
            ttk.Label(painel,text=label).grid(row=i,column=0,sticky="w",pady=4)
            v=tk.StringVar(value=valor);campos[k]=v;ttk.Entry(painel,textvariable=v).grid(row=i,column=1,sticky="ew")
        painel.columnconfigure(1,weight=1)
        met=tk.StringVar(value="ctr")
        ttk.Label(painel,text="Métrica primária").grid(row=8,column=0,sticky="w")
        ttk.Combobox(painel,textvariable=met,values=("ctr","conversao"),state="readonly").grid(row=8,column=1,sticky="ew")
        checks={}
        for k,label in [("randomizado","Alocação aleatória"),("grupos_independentes","Grupos independentes, eventos únicos"),("horizonte_encerrado","Horizonte fixado e coleta encerrada"),("metrica_predefinida","Métrica definida antes da coleta")]:
            v=tk.BooleanVar(value=False);checks[k]=v;ttk.Checkbutton(w,text=label,variable=v).pack(anchor="w",padx=18,pady=3)
        def carregar():
            try:
                p={"tipo":"avaliar_ab","experimento_id":campos["experimento_id"].get(),"metrica":met.get(),
                   "efeito_minimo_pp":float(campos["efeito"].get().replace(",",".")),
                   "grupos":[{"id":campos[k+"_id"].get(),"expostos":int(campos[k+"_n"].get()),"eventos":int(campos[k+"_k"].get())} for k in ("a","b")],
                   **{k:v.get() for k,v in checks.items()}}
                raw=json.dumps(p,ensure_ascii=False,indent=2);processar(raw)
                limpar_saida();entrada.delete("1.0","end");entrada.insert("1.0",raw);w.destroy();executar()
            except Exception as exc:messagebox.showerror("A/B",str(exc),parent=w)
        ttk.Button(w,text="Avaliar grupos",command=carregar).pack(pady=12)
    ttk.Button(arquivos,text="Laboratório A/B",command=laboratorio_ab).pack(side="left",padx=8)

    def exemplo_padroes():
        d=dict(tipo="comparar_padroes",produto_id="P-demo",canal="site",atributo="cor",valor_a="azul",valor_b="verde",inicio="2026-01-01",fim="2026-01-01",metrica="ctr",natureza="demonstrativo",observacoes=[])
        for v,k in (("azul",10),("verde",20)):
            d["observacoes"].append(dict(origem_id=v,produto_id="P-demo",canal="site",campanha_id="C-demo",contexto_id="X",dia="2026-01-01",valor=v,expostos=100,eventos=k,natureza="demonstrativo",unidade="eventos_unicos_por_dia"))
        modo.set(True);limpar_saida();entrada.delete("1.0","end");entrada.insert("1.0",json.dumps(d,ensure_ascii=False,indent=2));executar()
    ttk.Button(arquivos,text="Padrões — exemplo",command=exemplo_padroes).pack(side="left",padx=8)
    def central():
        try:
            if modo.get():
                messagebox.showinfo("Central de campanhas","Desmarque Modo Aula para abrir a base persistente de dados próprios.");return
            from .painel import abrir
            from .experiencia import pasta_dados
            abrir(root,pasta_dados(NAMESPACE)/"campanhas.sqlite")
        except Exception as exc:messagebox.showerror("Central de campanhas",str(exc))
    ttk.Button(barra,text="Central de campanhas",command=central).grid(row=0,column=2,sticky="w",padx=8)

    ttk.Label(root,text="02  ·  Resultado da operação",style="Section.TLabel").pack(anchor="w",padx=22,pady=(4,0))
    saida.pack(fill="both",expand=True,padx=22,pady=14);exemplo();root.mainloop()
if __name__=="__main__":main()
