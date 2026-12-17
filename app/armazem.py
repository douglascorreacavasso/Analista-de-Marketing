"""Armazém local de campanhas: importação CSV transacional, projetos isolados."""
import csv
import io
import json
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path
from .campanhas import texto, analisar
from .arquivos import ler_entrada

CAMPOS = ("fonte", "origem_id", "campanha", "produto_id", "canal",
          "variante_id", "dia", "unidade", "impressoes", "cliques", "conversoes")
METRICAS = CAMPOS[-3:]

def ler_csv(raw):
    reader = csv.DictReader(io.StringIO(raw, newline=""), strict=True)
    if not reader.fieldnames or len(reader.fieldnames) != len(CAMPOS) or set(reader.fieldnames) != set(CAMPOS):
        raise ValueError("Cabeçalho CSV deve conter exatamente: " + ", ".join(CAMPOS))
    rows = []
    for line in reader:
        if len(rows) >= 10000:
            raise ValueError("Máximo de 10000 linhas por lote.")
        if None in line or any(v is None for v in line.values()):
            raise ValueError("Linha incompleta ou colunas extras.")
        r = {k: texto(line, k) for k in CAMPOS[:-3]}
        r["dia"] = date.fromisoformat(r["dia"]).isoformat()
        if r["unidade"] != "eventos_unicos_por_dia":
            raise ValueError("Unidade incompatível.")
        for k in METRICAS:
            v = line[k].strip()
            if v and (not v.isascii() or not v.isdecimal() or len(v)>13 or int(v)>10**12):
                raise ValueError("Contagem inválida: " + k)
            r[k] = int(v) if v else None
        i,c,v = (r[k] for k in METRICAS)
        if (i is not None and c is not None and c>i) or (c is not None and v is not None and v>c) or (i is not None and v is not None and v>i):
            raise ValueError("Contagens incompatíveis.")
        rows.append(r)
    if not rows:
        raise ValueError("CSV sem dados.")
    return rows

class Armazem:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as c, c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS projetos (
                id INTEGER PRIMARY KEY, nome TEXT UNIQUE NOT NULL);
            CREATE TABLE IF NOT EXISTS eventos (
                projeto INTEGER NOT NULL REFERENCES projetos(id),
                fonte TEXT NOT NULL, origem_id TEXT NOT NULL,
                campanha TEXT NOT NULL, produto_id TEXT NOT NULL, canal TEXT NOT NULL,
                variante_id TEXT NOT NULL, dia TEXT NOT NULL, unidade TEXT NOT NULL,
                impressoes INTEGER, cliques INTEGER, conversoes INTEGER,
                PRIMARY KEY(projeto,fonte,origem_id),
                UNIQUE(projeto,campanha,produto_id,canal,variante_id,dia));
            CREATE INDEX IF NOT EXISTS idx_eventos_filtros ON eventos(projeto,dia,canal);
            """)
    def _connect(self):
        c = sqlite3.connect(self.path, timeout=10)
        c.row_factory = sqlite3.Row
        c.execute("PRAGMA foreign_keys=ON")
        return c
    def criar(self, nome):
        nome = texto({"nome":nome}, "nome")
        with closing(self._connect()) as c, c:
            c.execute("INSERT OR IGNORE INTO projetos(nome) VALUES (?)", (nome,))
            return c.execute("SELECT id FROM projetos WHERE nome=?", (nome,)).fetchone()[0]
    def projetos(self):
        with closing(self._connect()) as c:
            return [dict(r) for r in c.execute("SELECT id,nome FROM projetos ORDER BY nome")]
    def importar(self, projeto, path):
        return self.importar_texto(projeto, ler_entrada(path))
    def importar_texto(self, projeto, raw):
        rows = ler_csv(raw)
        novos = repetidos = 0
        with closing(self._connect()) as c, c:
            c.execute("BEGIN IMMEDIATE")
            if not c.execute("SELECT 1 FROM projetos WHERE id=?", (projeto,)).fetchone():
                raise ValueError("Projeto inexistente.")
            for r in rows:
                old = c.execute("SELECT "+",".join(CAMPOS)+" FROM eventos WHERE projeto=? AND fonte=? AND origem_id=?",
                                (projeto,r["fonte"],r["origem_id"])).fetchone()
                if old:
                    if dict(old) != r:
                        raise ValueError("Conflito de origem: "+r["origem_id"])
                    repetidos += 1
                    continue
                try:
                    c.execute("INSERT INTO eventos(projeto,"+",".join(CAMPOS)+") VALUES ("+",".join("?" for _ in range(len(CAMPOS)+1))+")",
                              (projeto,*(r[k] for k in CAMPOS)))
                except sqlite3.IntegrityError as exc:
                    raise ValueError("Outra origem já ocupa a mesma variante/dia; revise a sobreposição.") from exc
                novos += 1
        return {"novos":novos,"repetidos":repetidos}
    def consultar(self, projeto, inicio="", fim="", canal="", campanha=""):
        clauses, args = ["projeto=?"], [projeto]
        for op,v in (("dia>=?",inicio),("dia<=?",fim)):
            if v:
                clauses.append(op); args.append(date.fromisoformat(v).isoformat())
        if inicio and fim and date.fromisoformat(inicio)>date.fromisoformat(fim):
            raise ValueError("Período invertido.")
        for k,v in (("canal",canal),("campanha",campanha)):
            if v:
                clauses.append(k+"=?"); args.append(v)
        with closing(self._connect()) as c:
            return [dict(r) for r in c.execute("SELECT "+",".join(CAMPOS)+" FROM eventos WHERE "+" AND ".join(clauses)+" ORDER BY dia,campanha,canal,variante_id",args)]
    def relatorio_campanha(self, projeto, campanha, produto, canal, inicio, fim):
        rows = self.consultar(projeto,inicio,fim,canal,campanha)
        obs = [dict(r,origem_id=json.dumps([r["fonte"],r["origem_id"]],ensure_ascii=False)) for r in rows if r["produto_id"]==produto]
        # Chave interna curta, determinística, sem colisão por concatenação.
        from hashlib import sha256
        for r in obs:
            r["origem_id"] = sha256(r["origem_id"].encode()).hexdigest()
        return analisar(dict(campanha=campanha,produto_id=produto,canal=canal,inicio=inicio,fim=fim,observacoes=obs))

def resumo(rows):
    """Cobertura das linhas presentes, não comprova cobertura do calendário."""
    totais = {k: sum(r[k] for r in rows) if rows and all(r[k] is not None for r in rows) else None for k in METRICAS}
    i,c,v = (totais[k] for k in METRICAS)
    return dict(linhas=len(rows), totais=totais,
                cobertura={k:sum(r[k] is not None for r in rows) for k in METRICAS},
                ctr_pct=100*c/i if i and c is not None else None,
                conversao_pct=100*v/c if c and v is not None else None,
                limite="Somente linhas importadas; cobertura do calendário não verificada. Eventos podem repetir entre dias.")
