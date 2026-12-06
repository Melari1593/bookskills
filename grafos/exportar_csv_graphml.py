#!/usr/bin/env python3
"""Exporta un grafo.json del formato `grafo-de-libro` a nodes.csv, edges.csv y .graphml.

El HTML interactivo sigue siendo el entregable principal; estos archivos permiten
abrir el mismo grafo en Gephi, Cytoscape o networkx sin volver a extraerlo.

Uso:  python3 grafos/exportar_csv_graphml.py <grafo.json> <prefijo-de-salida>
Ej.:  python3 grafos/exportar_csv_graphml.py grafos/x/grafo_x.json grafos/x/grafo_x
"""
import csv
import json
import sys
from xml.sax.saxutils import escape


def cargar(ruta):
    with open(ruta, encoding="utf-8") as fh:
        return json.load(fh)


def construir(g):
    """Devuelve (nodos, aristas). Nodo: id, label, tipo, bloque, pagina, resumen."""
    nodos, aristas = [], []
    bloques = g.get("blocks", {})

    for cap in g.get("chapters", []):
        cid = cap["num"]
        nodos.append(dict(id=cid, label=cap["title"], tipo="capitulo",
                          bloque=bloques.get(cap.get("block"), {}).get("name", ""),
                          pagina=cap.get("page", ""), resumen=cap.get("summary", "")))
        for sec in cap.get("sections", []):
            sid = sec["num"]
            nodos.append(dict(id=sid, label=sec["title"], tipo="seccion",
                              bloque=bloques.get(cap.get("block"), {}).get("name", ""),
                              pagina=sec.get("page", ""), resumen=sec.get("summary", "")))
            aristas.append(dict(origen=cid, destino=sid, relacion="contiene"))
            for it in sec.get("items", []):
                aristas.append(dict(origen=sid, destino=it, relacion="presenta"))

    for iid, it in g.get("items", {}).items():
        etiqueta = it.get("title", iid)
        extra = it.get("formula") or it.get("ref") or ""
        nodos.append(dict(id=iid, label=etiqueta, tipo="concepto", bloque="",
                          pagina=extra, resumen=it.get("summary", "")))

    for r in g.get("resources", []):
        nodos.append(dict(id=r["id"], label=r.get("title", r["id"]), tipo="recurso",
                          bloque="", pagina=r.get("page", ""), resumen=""))
        for usa in r.get("usedBy", []):
            aristas.append(dict(origen=r["id"], destino=usa, relacion="usado_en"))

    req = g.get("requires", {})
    for grupo in ("chapters", "sections", "items"):
        for destino, origenes in req.get(grupo, {}).items():
            for origen in origenes:
                aristas.append(dict(origen=origen, destino=destino, relacion="prerrequisito"))

    return nodos, aristas


def escribir_csv(ruta, filas, campos):
    with open(ruta, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=campos)
        w.writeheader()
        w.writerows(filas)


def escribir_graphml(ruta, nodos, aristas):
    claves = [("label", "string"), ("tipo", "string"), ("bloque", "string"),
              ("pagina", "string"), ("resumen", "string")]
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<graphml xmlns="http://graphml.graphdrawing.org/xmlns">']
    for k, t in claves:
        out.append(f'  <key id="{k}" for="node" attr.name="{k}" attr.type="{t}"/>')
    out.append('  <key id="relacion" for="edge" attr.name="relacion" attr.type="string"/>')
    out.append('  <graph id="G" edgedefault="directed">')
    for n in nodos:
        out.append(f'    <node id="{escape(str(n["id"]))}">')
        for k, _ in claves:
            out.append(f'      <data key="{k}">{escape(str(n.get(k, "")))}</data>')
        out.append("    </node>")
    for i, a in enumerate(aristas):
        out.append(f'    <edge id="e{i}" source="{escape(str(a["origen"]))}" '
                   f'target="{escape(str(a["destino"]))}">')
        out.append(f'      <data key="relacion">{escape(a["relacion"])}</data>')
        out.append("    </edge>")
    out += ["  </graph>", "</graphml>"]
    with open(ruta, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        raise SystemExit(2)
    origen, prefijo = sys.argv[1], sys.argv[2]
    nodos, aristas = construir(cargar(origen))
    escribir_csv(f"{prefijo}_nodes.csv", nodos,
                 ["id", "label", "tipo", "bloque", "pagina", "resumen"])
    escribir_csv(f"{prefijo}_edges.csv", aristas, ["origen", "destino", "relacion"])
    escribir_graphml(f"{prefijo}.graphml", nodos, aristas)
    print(f"{len(nodos)} nodos y {len(aristas)} aristas -> "
          f"{prefijo}_nodes.csv, {prefijo}_edges.csv, {prefijo}.graphml")


if __name__ == "__main__":
    main()
