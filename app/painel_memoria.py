"""Bancada de memória: importar lotes e reavaliar evidência acumulada."""
import json
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from .memoria import Memoria
from .incremental import avaliar as aprender
from .arquivos import ler_entrada,exportar_resultado

def abrir(parent,path,pid,nome):
    db=Memoria(path)
    w=tk.Toplevel(parent);w.title("Memória de padrões | "+nome);w.geometry("960x720");w.minsize(720,600)
    ttk.Label(w,text="MEMÓRIA EMPÍRICA  •  "+nome,style="Section.TLabel").pack(anchor="w",padx=14,pady=12)
    ttk.Label(w,text="Observações próprias agregadas. Reavaliação não implica causalidade nem aprendizado de um modelo preditivo.",wraplength=680).pack(anchor="w",padx=14)
    bar=ttk.Frame(w);bar.pack(fill="x",padx=14,pady=8)
    cols=("produto_id","canal","atributo","metrica","valor","inicio","fim","linhas")
    table=ttk.Treeview(w,columns=cols,show="headings",height=6)
    for k in cols:table.heading(k,text=k);table.column(k,width=100,minwidth=65)
    table.pack(fill="x",padx=14)
    form=ttk.Frame(w);form.pack(fill="x",padx=14,pady=10)
    vars={}
    for i,(k,label) in enumerate((("produto_id","Produto"),("canal","Canal"),("atributo","Atributo"),("metrica","Métrica"),("valor_a","Valor A"),("valor_b","Valor B"),("inicio","Início ISO"),("fim","Fim ISO"))):
        v=tk.StringVar(value="ctr" if k=="metrica" else "");vars[k]=v
        row,col=divmod(i,4)
        ttk.Label(form,text=label).grid(row=row*2,column=col,sticky="w")
        if k=="metrica":
            e=ttk.Combobox(form,textvariable=v,values=("ctr","conversao_por_clique"),state="readonly",width=16)
        else:e=ttk.Entry(form,textvariable=v,width=16)
        e.grid(row=row*2+1,column=col,sticky="ew",padx=(0,8));form.columnconfigure(col,weight=1)
    out=tk.Text(w,wrap="word",state="disabled",height=8);out.pack(fill="both",expand=True,padx=14,pady=8)
    saved={}
    def escrever(s):
        out.configure(state="normal");out.delete("1.0","end");out.insert("1.0",s);out.configure(state="disabled")
    def invalidar(*_):
        saved.clear();escrever("Selecione o escopo e reavalie.")
    for v in vars.values():v.trace_add("write",invalidar)
    def refresh():
        table.delete(*table.get_children())
        for r in db.catalogo(pid):table.insert("","end",values=[r[k] for k in cols])
    def resultado_incremental(f):
        return aprender(db,pid,**{k:f[k] for k in ("produto_id","canal","atributo","metrica")})
    def importar():
        file=filedialog.askopenfilename(parent=w,filetypes=[("JSON","*.json")])
        if not file:return
        if not messagebox.askyesno("Dados autorizados","Confirma que o lote contém observações próprias agregadas, sem dados pessoais nem exemplos fictícios?",parent=w):return
        try:
            d=json.loads(ler_entrada(file));r=db.registrar(pid,d);invalidar();refresh()
            inc=resultado_incremental(d)
            escrever(f"Lote registrado: {r['novos']} novos, {r['repetidos']} repetidos.\n"+json.dumps(inc,ensure_ascii=False,indent=2))
        except Exception as exc:messagebox.showerror("Importação",str(exc),parent=w)
    def preencher(_):
        sel=table.selection()
        if not sel:return
        vals=dict(zip(cols,table.item(sel[0],"values")))
        for k in ("produto_id","canal","atributo","metrica","inicio","fim"):vars[k].set(vals[k])
        vars["valor_a"].set(vals["valor"]);vars["valor_b"].set("")
    def avaliar():
        invalidar()
        try:
            f={k:v.get().strip() for k,v in vars.items()}
            r=db.avaliar(pid,**f);saved.update(filtros=f)
            escrever(json.dumps(dict(evidencia=r,aprendizado=resultado_incremental(f)),ensure_ascii=False,indent=2))
        except Exception as exc:messagebox.showerror("Evidência",str(exc),parent=w)
    def exportar():
        try:
            if not saved:raise ValueError("Avalie primeiro o escopo atual.")
            f={k:v.get().strip() for k,v in vars.items()}
            # Reavalia a base, inclusive importações por outras janelas.
            r=db.avaliar(pid,**f)
            file=filedialog.asksaveasfilename(parent=w,defaultextension=".json",initialfile="memoria-padroes.json",filetypes=[("JSON","*.json")])
            if file:exportar_resultado(file,dict(projeto=nome,relatorio=r,aprendizado=resultado_incremental(f)))
        except Exception as exc:messagebox.showerror("Exportação",str(exc),parent=w)
    for label,fn in (("Importar lote de padrões",importar),("Reavaliar evidência",avaliar),("Exportar relatório",exportar)):
        ttk.Button(bar,text=label,command=fn).pack(side="left",padx=(0,8))
    table.bind("<<TreeviewSelect>>",preencher)
    refresh()
