# -*- coding: utf-8 -*-
"""Genera diagramas ER en Mermaid (uno por servicio) leyendo el esquema real de PostgreSQL.
Uso: python generar_er.py "<cadena psql>"   ej.: "-h localhost -p 5432 -U postgres -d rumbo"
Salida: er_<esquema>.mmd en esta carpeta (renderizar con mermaid-cli: mmdc -i er_x.mmd -o er_x.png)."""
import os, subprocess, sys

ESQUEMAS = ["identidad", "negocio", "inteligencia", "marketplace", "telemetria"]
AQUI = os.path.dirname(os.path.abspath(__file__))
CONN = sys.argv[1].split() if len(sys.argv) > 1 else []

def q(sql):
    out = subprocess.run(["psql", *CONN, "-At", "-F", "\t", "-c", sql], capture_output=True, text=True, check=True).stdout
    filas = [l.split("\t") for l in out.splitlines() if l.strip()]
    n = max((len(f) for f in filas), default=0)
    return [f + [""] * (n - len(f)) for f in filas]

def tipo(t):
    return {"USER-DEFINED": "enum", "timestamp with time zone": "timestamptz", "character varying": "varchar",
            "ARRAY": "array"}.get(t, t).replace(" ", "_")

def er(esq):
    cols = q(f"""select c.table_name, c.column_name, c.data_type,
                 coalesce((select 'PK' from information_schema.table_constraints tc
                   join information_schema.key_column_usage k using (constraint_schema, constraint_name)
                   where tc.constraint_type='PRIMARY KEY' and tc.table_schema=c.table_schema
                     and tc.table_name=c.table_name and k.column_name=c.column_name limit 1),''),
                 coalesce((select 'FK' from information_schema.table_constraints tc
                   join information_schema.key_column_usage k using (constraint_schema, constraint_name)
                   where tc.constraint_type='FOREIGN KEY' and tc.table_schema=c.table_schema
                     and tc.table_name=c.table_name and k.column_name=c.column_name limit 1),'')
               from information_schema.columns c
               where c.table_schema='{esq}' order by c.table_name, c.ordinal_position""")
    fks = q(f"""select cl.relname, rcl.relname, con.confdeltype
                from pg_constraint con join pg_class cl on cl.oid=con.conrelid
                join pg_class rcl on rcl.oid=con.confrelid join pg_namespace n on n.oid=cl.relnamespace
                where con.contype='f' and n.nspname='{esq}' order by 1,2""")
    unicos = {r[0] for r in q(f"""select cl.relname||'.'||a.attname from pg_constraint con
                 join pg_class cl on cl.oid=con.conrelid join pg_namespace n on n.oid=cl.relnamespace
                 join pg_attribute a on a.attrelid=cl.oid and a.attnum=con.conkey[1]
                 where n.nspname='{esq}' and con.contype in ('u','p') and array_length(con.conkey,1)=1""")}
    accion = {"c": "CASCADE", "r": "RESTRICT", "n": "SET NULL", "a": "NO ACTION"}
    lineas = ["erDiagram"]
    tablas = {}
    for t, c, ty, pk, fk in cols:
        tablas.setdefault(t, []).append((c, tipo(ty), " ".join(x for x in (pk, fk) if x)))
    for t, cs in tablas.items():
        lineas.append(f"  {t} {{")
        for c, ty, k in cs:
            lineas.append(f"    {ty} {c}{(' ' + k.replace(' ', ',')) if k else ''}")
        lineas.append("  }")
    for hijo, padre, d in fks:
        # Si la FK del hijo es única (1:1) se dibuja ||--o|, si no ||--o{
        card = "||--o|" if any(u.startswith(hijo + ".") and u.split(".")[1].endswith("_id") for u in unicos
                              if u.split(".")[1] in [c for c, _, k in tablas[hijo] if "FK" in k]) else "||--o{"
        lineas.append(f'  {padre} {card} {hijo} : "{accion.get(d, d)}"')
    return "\n".join(lineas) + "\n"

if __name__ == "__main__":
    for e in ESQUEMAS:
        with open(os.path.join(AQUI, f"er_{e}.mmd"), "w", encoding="utf-8") as f:
            f.write(er(e))
        print("ok", e)
