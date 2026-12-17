"""Benchmark reprodutível: consulta SQLite + agregação, e River prequential."""
import json, time, statistics, tempfile, sqlite3, platform
from pathlib import Path
from contextlib import closing
from app.armazem import Armazem
from app.analitica import consultar
from app.incremental import aprender

def medir(db,p,preferir):
    times=[];result=None
    for i in range(6):
        t=time.perf_counter()
        _,r,engine,error=consultar(db,p,preferir=preferir)
        elapsed=(time.perf_counter()-t)*1000
        if i:times.append(elapsed)
        result=(r,engine,error)
    return result,{"mediana_ms":round(statistics.median(times),3),"amostras_ms":[round(x,3) for x in times]}

def main():
    import duckdb,polars,river
    out={"natureza":"sintetico","plataforma":platform.platform(),"python":platform.python_version(),
         "versoes":{"duckdb":duckdb.__version__,"polars":polars.__version__,"river":river.__version__},"consultas":[]}
    for n in (10000,100000):
        with tempfile.TemporaryDirectory() as temp:
            db=Armazem(Path(temp)/"v07.sqlite");p=db.criar("Benchmark")
            with closing(sqlite3.connect(db.path)) as c,c:
                c.executemany("INSERT INTO eventos VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                    ((p,"fixture",str(i),"C","P","site",str(i),"2026-01-01","eventos_unicos_por_dia",1000,None if i%97==0 else i%100,i%10) for i in range(n)))
            a,ta=medir(db,p,False);b,tb=medir(db,p,True)
            assert a[0]==b[0],(a,b)
            assert b[1]=="DuckDB + Polars",b
            out["consultas"].append({"linhas":n,"sqlite_python":ta,"duckdb_polars":tb,
                "razao_baseline_novo":round(ta["mediana_ms"]/tb["mediana_ms"],3),"equivalencia":True})
    rows=[dict(dia=f"{i:04d}",valor=v,expostos=100,eventos=10+i%7+(5 if v=="B" else 0)) for i in range(120) for v in ("A","B")]
    out["incremental"]=aprender(rows)
    assert out["incremental"]["motor"].startswith("River")
    Path("evidencias-v07.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    print("RESULTADO_V07="+json.dumps(out,ensure_ascii=False))
if __name__=="__main__":main()
