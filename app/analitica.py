"""Consulta analítica somente leitura: SQLite permanece fonte canônica."""
from .armazem import resumo, METRICAS
import os
from contextlib import closing

def agregar(rows, preferir=True):
    if not preferir or os.getenv("ANALISTA_MOTOR")=="sqlite" or not rows:
        return resumo(rows), "SQLite/Python", None
    try:
        import polars as pl
        import duckdb
        frame=pl.DataFrame({k:[r[k] for r in rows] for k in METRICAS},
                           schema={k:pl.Int64 for k in METRICAS})
        cols=", ".join(f"count({k}), sum({k})" for k in METRICAS)
        with closing(duckdb.connect(":memory:",config={"threads":2})) as con:
            con.register("dados",frame.to_arrow())
            vals=con.execute("SELECT "+cols+" FROM dados").fetchone()
        n=len(rows)
        cobertura={k:vals[2*i] for i,k in enumerate(METRICAS)}
        totais={k:int(vals[2*i+1]) if cobertura[k]==n else None for i,k in enumerate(METRICAS)}
        i,c,v=(totais[k] for k in METRICAS)
        return dict(linhas=n,totais=totais,cobertura=cobertura,
                    ctr_pct=100*c/i if i and c is not None else None,
                    conversao_pct=100*v/c if c and v is not None else None,
                    limite="Somente linhas importadas; cobertura do calendário não verificada. Eventos podem repetir entre dias."),"DuckDB + Polars",None
    except Exception as exc:
        return resumo(rows),"SQLite/Python",type(exc).__name__+": "+str(exc)[:200]

def consultar(db, projeto, preferir=True, **filtros):
    rows=db.consultar(projeto,**filtros)
    r,motivo,erro=agregar(rows,preferir)
    return rows,r,motivo,erro
