"""Busca un término en los tres grafos de ventas, traza los prerrequisitos e imprime las alertas.

Uso:
  python scripts/ruta.py "testimonio"            # busca en los tres libros
  python scripts/ruta.py "26.2" --libro ai_edge   # sección, capítulo o id de un libro
  python scripts/ruta.py --alertas                # lista todas las alertas
"""
import argparse, json, os, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(os.path.dirname(HERE), "references")
LIBROS = {
    "gitomer": "Little Red Book of Selling (Gitomer, 2004)",
    "mendoza": "Las 12 únicas maneras de captar clientes (Mendoza, 2019)",
    "ai_edge": "The AI Edge (Blount e Iannarino, 2024)",
}


def norm(t):
    t = unicodedata.normalize("NFD", str(t).lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def cargar(libro):
    g = json.load(open(os.path.join(REF, f"{libro}.json"), encoding="utf-8"))
    nodos = {}
    for ch in g["chapters"]:
        cid = f"c:{ch['num']}"
        nodos[cid] = dict(tipo="Capítulo", num=str(ch["num"]), titulo=ch["title"], resumen=ch.get("summary", ""), alerta=ch.get("caution"), orden=len(nodos))
        for s in ch.get("sections", []):
            nodos[f"s:{s['num']}"] = dict(tipo="Sección", num=s["num"], titulo=s["title"], resumen=s.get("summary", ""), alerta=s.get("caution"), pag=s.get("page"), cap=cid, items=s.get("items", []), orden=len(nodos))
    for iid, it in g["items"].items():
        casa = next((k for k, n in nodos.items() if iid in n.get("items", [])), None)
        nodos[f"i:{iid}"] = dict(tipo="Idea", num=iid, titulo=it["title"], resumen=it.get("summary", ""), formula=it.get("formula"), alerta=it.get("caution"), casa=casa, orden=nodos[casa]["orden"] + 0.5 if casa else 9e9)
    req = {}
    for k, pref in (("chapters", "c:"), ("sections", "s:"), ("items", "i:")):
        for a, bs in g["requires"].get(k, {}).items():
            req[pref + str(a)] = [pref + str(b) for b in bs]
    return g, nodos, req


def traza(nid, nodos, req):
    vistos, pila = set(), [nid]
    if nid.startswith("s:"):
        pila += ["i:" + i for i in nodos[nid].get("items", [])]
    while pila:
        x = pila.pop()
        for y in req.get(x, []):
            if y not in vistos:
                vistos.add(y); pila.append(y)
                if y.startswith("s:"):
                    pila += ["i:" + i for i in nodos[y].get("items", [])]
    secs = set()
    for v in vistos:
        if v.startswith("s:"): secs.add(v)
        elif v.startswith("i:") and nodos[v].get("casa"): secs.add(nodos[v]["casa"])
    return sorted(secs, key=lambda s: nodos[s]["orden"]), vistos


def buscar(termino, libro=None):
    t = norm(termino)
    for lb in ([libro] if libro else LIBROS):
        g, nodos, req = cargar(lb)
        exactos = [k for k in nodos if norm(k.split(":", 1)[1]) == t]
        hits = exactos or [k for k, n in nodos.items() if t in norm(" ".join(str(n.get(c) or "") for c in ("num", "titulo", "resumen", "formula", "alerta")))]
        if not hits: continue
        print(f"\n=== {LIBROS[lb]} ===")
        for k in hits[:6]:
            n = nodos[k]
            print(f"\n[{n['tipo']} {n['num']}] {n['titulo']}" + (f" (pág. {n['pag']})" if n.get("pag") else ""))
            if n.get("formula"): print("  Fórmula:", n["formula"])
            if n.get("resumen"): print("  Resumen:", n["resumen"])
            secs, vistos = traza(k, nodos, req)
            if secs: print("  Leer antes:", "; ".join(f"{nodos[s]['num']} {nodos[s]['titulo']}" for s in secs))
            alertas = [nodos[x] for x in [k, *vistos] if nodos[x].get("alerta")]
            for a in alertas:
                print(f"  ⚠ Alerta 2026 ({a['tipo']} {a['num']}): {a['alerta']}")
        if len(hits) > 6: print(f"\n  … {len(hits) - 6} resultados más en este libro.")


def todas():
    for lb in LIBROS:
        _, nodos, _ = cargar(lb)
        print(f"\n=== {LIBROS[lb]} ===")
        for n in sorted(nodos.values(), key=lambda n: n["orden"]):
            if n.get("alerta"): print(f"- {n['tipo']} {n['num']} · {n['titulo']}: {n['alerta']}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("termino", nargs="?")
    ap.add_argument("--libro", choices=list(LIBROS))
    ap.add_argument("--alertas", action="store_true")
    a = ap.parse_args()
    if a.alertas: todas()
    elif a.termino: buscar(a.termino, a.libro)
    else: ap.print_help(); sys.exit(1)
