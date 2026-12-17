"""Capturas de execução real em desktop virtual; somente dados sintéticos temporários."""
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import date,timedelta
import tkinter as tk
from tkinter import ttk
from PIL import ImageGrab
from app.armazem import CAMPOS
from app.memoria import Memoria
from app.tema import instalar
from app.painel import abrir as abrir_campanhas
from app.painel_memoria import abrir as abrir_memoria

def capturar(w,nome):
    w.update_idletasks();w.update()
    assert w.winfo_viewable(), "Janela não mapeada"
    x,y=w.winfo_rootx(),w.winfo_rooty()
    imagem=ImageGrab.grab(bbox=(x,y,x+w.winfo_width(),y+w.winfo_height()))
    imagem.save(Path("capturas")/nome)

def main():
    Path("capturas").mkdir(exist_ok=True)
    with TemporaryDirectory() as temp:
        path=Path(temp)/"demo.sqlite"
        db=Memoria(path)
        pid=db.criar("DEMONSTRAÇÃO SINTÉTICA")
        rows=[",".join(CAMPOS)]
        d=dict(tipo="comparar_padroes",natureza="proprio_autorizado",produto_id="Produto-demo",canal="site",
               atributo="cor",metrica="ctr",valor_a="azul",valor_b="verde",
               inicio="2026-01-01",fim="2026-01-14",observacoes=[])
        for i in range(42):
            dia=(date(2026,1,1)+timedelta(days=i)).isoformat()
            rows.append(f"fixture,{i},Campanha-demo,Produto-demo,site,A,{dia},eventos_unicos_por_dia,1000,{80+i%7*12},{10+i%7}")
            if i<14:
                for cor,n in (("azul",10),("verde",20)):
                    d["observacoes"].append(dict(produto_id="Produto-demo",canal="site",origem_id=f"{i}-{cor}",
                        campanha_id=f"C{i%2}",contexto_id="fixture",dia=dia,valor=cor,
                        expostos=100,eventos=n,natureza="proprio_autorizado",unidade="eventos_unicos_por_dia"))
        db.importar_texto(pid,"\n".join(rows))
        db.registrar(pid,d)
        root=tk.Tk();root.withdraw();instalar(root,"#FBBF24")
        abrir_campanhas(root,path)
        central=next(w for w in root.winfo_children() if isinstance(w,tk.Toplevel))
        central.geometry("1120x760+30+30");central.update()
        assert db.consultar(pid) and len(db.consultar(pid))==42
        capturar(central,"01-central-campanhas.png")
        central.destroy()
        abrir_memoria(root,path,pid,"DEMONSTRAÇÃO SINTÉTICA")
        memoria=next(w for w in root.winfo_children() if isinstance(w,tk.Toplevel))
        memoria.geometry("960x720+30+30");memoria.update()
        assert len(db.catalogo(pid))==2
        capturar(memoria,"02-memoria-padroes.png")
        root.destroy()
    print("Duas janelas reais capturadas; base temporária excluída.")

if __name__=="__main__":main()
