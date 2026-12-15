"""Escribe un grafo en el formato de bookskills/grafos: HTML interactivo, JSON, CSV, GraphML y README."""
import csv
import json
import os
import re
from xml.sax.saxutils import escape

from .texto import slug

PLANTILLA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plantilla.html")


def nodos_y_aristas(g):
    """Igual que grafos/exportar_csv_graphml.py del repositorio bookskills."""
    nodos, aristas = [], []
    bloques = g.get("blocks", {})
    for cap in g.get("chapters", []):
        cid = cap["num"]
        bloque = bloques.get(cap.get("block"), {}).get("name", "")
        nodos.append(dict(id=cid, label=cap["title"], tipo="capitulo", bloque=bloque,
                          pagina=cap.get("page", ""), resumen=cap.get("summary", "")))
        for sec in cap.get("sections", []):
            sid = sec["num"]
            nodos.append(dict(id=sid, label=sec["title"], tipo="seccion", bloque=bloque,
                              pagina=sec.get("page", ""), resumen=sec.get("summary", "")))
            aristas.append(dict(origen=cid, destino=sid, relacion="contiene"))
            for it in sec.get("items", []):
                aristas.append(dict(origen=sid, destino=it, relacion="presenta"))
    for iid, it in g.get("items", {}).items():
        nodos.append(dict(id=iid, label=it.get("title", iid), tipo="concepto", bloque="",
                          pagina=it.get("formula") or it.get("ref") or "", resumen=it.get("summary", "")))
    req = g.get("requires", {})
    for grupo in ("chapters", "sections", "items"):
        for destino, origenes in req.get(grupo, {}).items():
            for origen in origenes:
                aristas.append(dict(origen=origen, destino=destino, relacion="prerrequisito"))
    return nodos, aristas


def _graphml(nodos, aristas):
    campos = ["label", "tipo", "bloque", "pagina", "resumen"]
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<graphml xmlns="http://graphml.graphdrawing.org/xmlns">']
    out += ['  <key id="%s" for="node" attr.name="%s" attr.type="string"/>' % (c, c) for c in campos]
    out.append('  <key id="relacion" for="edge" attr.name="relacion" attr.type="string"/>')
    out.append('  <graph id="G" edgedefault="directed">')
    for n in nodos:
        out.append('    <node id="%s">' % escape(str(n["id"]), {'"': "&quot;"}))
        out += ['      <data key="%s">%s</data>' % (c, escape(str(n[c]))) for c in campos]
        out.append("    </node>")
    for i, a in enumerate(aristas):
        out.append('    <edge id="e%d" source="%s" target="%s"><data key="relacion">%s</data></edge>' % (
            i, escape(str(a["origen"]), {'"': "&quot;"}), escape(str(a["destino"]), {'"': "&quot;"}),
            a["relacion"]))
    out += ["  </graph>", "</graphml>"]
    return "\n".join(out) + "\n"


def html_del_grafo(g):
    with open(PLANTILLA, encoding="utf-8") as fh:
        plantilla = fh.read()
    datos = json.dumps(g, ensure_ascii=False).replace("</", "<\\/")
    return plantilla.replace("/*__GRAPH__*/null", datos, 1)


def _sin_sustitutos(x):
    """Quita los sustitutos UTF-16 sueltos que traen algunos PDF: no se pueden
    codificar en UTF-8 y hacían fallar la escritura a mitad del archivo."""
    if isinstance(x, str):
        return re.sub(r"[\ud800-\udfff]+", "", x)
    if isinstance(x, dict):
        return {_sin_sustitutos(k): _sin_sustitutos(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_sin_sustitutos(v) for v in x]
    return x


def escribir(g, libro, carpeta_salida, modo):
    g = _sin_sustitutos(g)
    nombre = slug(libro.titulo)
    carpeta = os.path.join(carpeta_salida, nombre)
    os.makedirs(carpeta, exist_ok=True)
    base = "grafo_" + nombre.replace("-", "_")
    rutas = {}

    rutas["json"] = os.path.join(carpeta, base + ".json")
    datos_json = json.dumps(g, ensure_ascii=False, indent=1)  # serializa antes de abrir: sin archivos a medias
    with open(rutas["json"], "w", encoding="utf-8") as fh:
        fh.write(datos_json)

    rutas["html"] = os.path.join(carpeta, base + ".html")
    with open(rutas["html"], "w", encoding="utf-8") as fh:
        fh.write(html_del_grafo(g))

    nodos, aristas = nodos_y_aristas(g)
    rutas["nodos"] = os.path.join(carpeta, "grafo_nodes.csv")
    with open(rutas["nodos"], "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["id", "label", "tipo", "bloque", "pagina", "resumen"])
        w.writeheader()
        w.writerows(nodos)
    rutas["aristas"] = os.path.join(carpeta, "grafo_edges.csv")
    with open(rutas["aristas"], "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["origen", "destino", "relacion"])
        w.writeheader()
        w.writerows(aristas)
    rutas["graphml"] = os.path.join(carpeta, "grafo.graphml")
    with open(rutas["graphml"], "w", encoding="utf-8") as fh:
        fh.write(_graphml(nodos, aristas))

    n_caps = len(g["chapters"])
    n_secs = sum(len(c.get("sections", [])) for c in g["chapters"])
    n_req = sum(len(v) for grupo in g.get("requires", {}).values() for v in grupo.values())
    metodo = ("generado con Claude (%s) a partir del texto del libro" % modo.split(":", 1)[1]
              if modo.startswith("ia:") else
              "generado sin IA: estructura del índice y conceptos por relevancia estadística (TF-IDF)")
    rutas["readme"] = os.path.join(carpeta, "README.md")
    with open(rutas["readme"], "w", encoding="utf-8") as fh:
        fh.write(
            "# Grafo de *%s*\n\n" % libro.titulo
            + ("Autoría: %s\n\n" % libro.autor if libro.autor else "")
            + "[`%s.html`](%s.html) es el mapa interactivo del libro: %d capítulos, %d secciones, "
              "%d conceptos clave y %d prerrequisitos, en %d bloques (%s). Tiene buscador, tres vistas "
              "(capítulos, conceptos y completo) y trazado de prerrequisitos.\n\n"
            % (base, base, n_caps, n_secs, len(g.get("items", {})), n_req, len(g.get("blocks", {})),
               "; ".join(b["name"] for b in g.get("blocks", {}).values()))
            + "Los datos están en [`%s.json`](%s.json); `grafo_nodes.csv`, `grafo_edges.csv` y "
              "`grafo.graphml` abren el mismo grafo en Gephi, Cytoscape o networkx.\n\n" % (base, base)
            + "Método: %s. Fuente: `%s` (%s).\n" % (metodo, os.path.basename(libro.ruta), libro.formato))
    return rutas
