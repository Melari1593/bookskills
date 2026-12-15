"""Generador de grafo sin IA: estructura del índice + conceptos por relevancia estadística.

Gratis y sin conexión. Los conceptos son términos (palabras o pares de palabras) que
destacan en un capítulo frente al resto del libro (TF-IDF); los resúmenes son las
primeras frases del texto; los prerrequisitos salen de qué capítulos retoman los
conceptos presentados en capítulos anteriores.
"""
import math
import re
from collections import Counter, defaultdict

from .modelo import Libro
from .texto import STOP, ident, palabras, resumen, frases

MAX_BLOQUES = 6


def _terminos(texto):
    """Contador de unigramas y bigramas con contenido."""
    ws = palabras(texto)
    c = Counter()
    prev = None
    for w in ws:
        if w in STOP or len(w) < 4 or w.isdigit() or "'" in w or "\u2019" in w:
            prev = None
            continue
        c[w] += 1
        if prev:
            c[prev + " " + w] += 1
        prev = w
    return c


def _forma_visible(termino, texto):
    """La forma con mayúsculas/acentos más frecuente del término en el texto."""
    patron = r"\b" + r"[\s\-]+".join(re.escape(p) for p in termino.split()) + r"\b"
    formas = Counter(m.group(0) for m in re.finditer(patron, texto, re.I))
    if not formas:
        return termino.capitalize()
    forma = formas.most_common(1)[0][0]
    forma = " ".join(forma.split())
    return forma[0].upper() + forma[1:] if forma.islower() else forma


def _frase_con(termino, texto):
    pal = termino.split()
    for f in frases(texto):
        fl = f.lower()
        if all(p in fl for p in pal) and 50 <= len(f) <= 320:
            return f
    return ""


def _cuenta(termino, texto_lower):
    return len(re.findall(r"\b" + r"[\s\-]+".join(re.escape(p) for p in termino.split()) + r"\b", texto_lower))


def _no_es_nombre_propio(termino, texto):
    """Descarta unigramas que casi siempre van en mayúscula en mitad de frase
    (personas, empresas, lugares)."""
    if " " in termino:
        return True
    ocurr = re.findall(r"(?<=[a-záéíóúñ,;] )" + re.escape(termino) + r"\b", texto, re.I)
    if len(ocurr) < 2:
        return True
    return sum(o[:1].isupper() for o in ocurr) < 0.7 * len(ocurr)


def generar_local(libro: Libro, registro=print, cancelado=lambda: False) -> dict:
    caps = libro.capitulos
    n = len(caps)
    registro("  Calculando conceptos clave de %d capítulos…" % n)
    cuentas = [_terminos(c.texto) for c in caps]
    df = Counter()
    for c in cuentas:
        df.update(c.keys())

    # --- conceptos por capítulo (TF-IDF, preferencia por bigramas)
    elegidos_por_cap = []
    usados = {}
    for i, (cap, c) in enumerate(zip(caps, cuentas)):
        if cancelado():
            raise InterruptedError
        largo = max(1, sum(c.values()))
        k = 3 if len(cap.texto) < 15000 else 5 if len(cap.texto) < 60000 else 7
        puntos = []
        for t, tf in c.items():
            bigrama = " " in t
            if tf < (3 if bigrama else 5):
                continue
            idf = math.log((n + 1) / (df[t] + 0.5))
            bonus = 2.5 if bigrama else 1.0
            puntos.append((tf / largo * 1000 * idf * bonus, t))
        puntos.sort(reverse=True)
        elegidos = []
        for _, t in puntos:
            if any(t in e or e in t for e in elegidos):
                continue
            if t in usados:            # ya es concepto de un capítulo anterior
                continue
            if not _no_es_nombre_propio(t, cap.texto):
                continue
            elegidos.append(t)
            if len(elegidos) >= k:
                break
        for t in elegidos:
            usados[t] = i
        elegidos_por_cap.append(elegidos)

    # --- capítulos, secciones e ideas
    capitulos_json, items = [], {}
    item_de_termino, seccion_de_item = {}, {}
    for i, (cap, terms) in enumerate(zip(caps, elegidos_por_cap)):
        num = i + 1
        secciones = cap.secciones or []
        secs_json = []
        if secciones:
            for j, s in enumerate(secciones):
                secs_json.append({"num": "%d.%d" % (num, j + 1), "title": s.titulo,
                                  **({"page": s.pagina} if s.pagina else {}),
                                  "summary": resumen(s.texto, 220), "items": []})
            textos_sec = [s.texto.lower() for s in secciones]
        else:
            secs_json.append({"num": "%d.1" % num, "title": "Ideas clave", "summary": "", "items": []})
            textos_sec = [cap.texto.lower()]
        for t in terms:
            iid = ident(t)
            base, k = iid, 2
            while iid in items:
                iid = "%s_%d" % (base, k)
                k += 1
            veces = [_cuenta(t, ts) for ts in textos_sec]
            j = max(range(len(veces)), key=lambda x: veces[x]) if any(veces) else 0
            texto_home = secciones[j].texto if secciones else cap.texto
            items[iid] = {"title": _forma_visible(t, cap.texto),
                          "summary": _frase_con(t, texto_home) or _frase_con(t, cap.texto)}
            secs_json[j]["items"].append(iid)
            item_de_termino[t] = iid
            seccion_de_item[iid] = (i, j)
        capitulos_json.append({"num": num, "title": cap.titulo, **({"page": cap.pagina} if cap.pagina else {}),
                               "summary": resumen(cap.texto, 320), "sections": secs_json,
                               "_parte": cap.parte})

    # --- prerrequisitos entre capítulos: el capítulo j retoma conceptos del i < j
    registro("  Calculando prerrequisitos…")
    textos_lower = [c.texto.lower() for c in caps]
    req_caps = {}
    for j in range(1, n):
        if cancelado():
            raise InterruptedError
        puntos = []
        for i in range(j):
            s = sum(min(_cuenta(t, textos_lower[j]), 5) for t in elegidos_por_cap[i])
            if s >= 3:
                puntos.append((s, i + 1))
        puntos.sort(reverse=True)
        if puntos:
            req_caps[str(j + 1)] = [c for _, c in puntos[:2]]

    # --- prerrequisitos entre ideas: la sección donde se presenta B menciona A (de un capítulo anterior)
    req_items = defaultdict(list)
    for t_b, id_b in item_de_termino.items():
        ib, jb = seccion_de_item[id_b]
        texto_b = (caps[ib].secciones[jb].texto if caps[ib].secciones else caps[ib].texto).lower()
        cand = []
        for t_a, id_a in item_de_termino.items():
            ia, _ = seccion_de_item[id_a]
            if ia >= ib:
                continue
            v = _cuenta(t_a, texto_b)
            if v >= 2:
                cand.append((v, id_a))
        cand.sort(reverse=True)
        if cand:
            req_items[id_b] = [a for _, a in cand[:2]]

    bloques = _bloques(capitulos_json, elegidos_por_cap, items, item_de_termino)
    for c in capitulos_json:
        c.pop("_parte", None)
    n_secs = sum(len(c["sections"]) for c in capitulos_json)
    autor = (libro.autor + ", ") if libro.autor else ""
    return {
        "meta": {
            "title": libro.titulo + " — grafo",
            "subtitle": "%s%d capítulos, %d secciones y %d conceptos clave (generado sin IA a partir del texto)"
                        % (autor, len(capitulos_json), n_secs, len(items)),
            "chapterLabel": "Capítulo", "sectionLabel": "Sección", "pageLabel": "pág.",
            "itemLabel": "Concepto clave", "itemLabelPlural": "Conceptos",
            "searchHint": "Buscar capítulo, sección o concepto…",
        },
        "blocks": bloques,
        "chapters": capitulos_json,
        "items": items,
        "requires": {"chapters": req_caps, "items": dict(req_items)},
    }


def _bloques(capitulos_json, elegidos, items, item_de_termino):
    """Usa las partes del libro si las tiene; si no, agrupa capítulos consecutivos."""
    bloques = {}
    if any(c.get("_parte") for c in capitulos_json):
        actual = None
        for c in capitulos_json:
            nombre = c.get("_parte") or ("Introducción" if actual is None else "Cierre")
            clave = ident(nombre, 24) or "bloque"
            if clave not in bloques:
                bloques[clave] = {"name": nombre}
            c["block"] = clave
            actual = clave
        return bloques
    n = len(capitulos_json)
    nb = min(MAX_BLOQUES, max(1, math.ceil(n / 5)))
    tam = math.ceil(n / nb)
    for b in range(nb):
        grupo = capitulos_json[b * tam:(b + 1) * tam]
        if not grupo:
            continue
        idx = [c["num"] - 1 for c in grupo]
        temas = [items[item_de_termino[t]]["title"] for i in idx for t in elegidos[i][:1] if t in item_de_termino][:2]
        rango = "Capítulos %d–%d" % (grupo[0]["num"], grupo[-1]["num"]) if len(grupo) > 1 \
            else "Capítulo %d" % grupo[0]["num"]
        clave = "b%d" % (b + 1)
        bloques[clave] = {"name": rango + (": " + ", ".join(temas) if temas else "")}
        for c in grupo:
            c["block"] = clave
    return bloques
