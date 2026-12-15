"""Generador de grafo con Claude (API de Anthropic).

Una llamada por capítulo (resumen, secciones e ideas clave) y una llamada final que
agrupa los capítulos en bloques y decide los prerrequisitos. Las respuestas llegan
como JSON validado por esquema (structured outputs).
"""
import json
from concurrent.futures import ThreadPoolExecutor, as_completed

import anthropic

from .modelo import Libro
from .texto import ident

MODELOS = {
    # id: (etiqueta, $ entrada por millón, $ salida por millón, fallback de servidor)
    "claude-opus-5-5": ("Claude Opus 5.5 (máxima calidad)", 4.0, 20.0, True),
    "claude-sonnet-5-5": ("Claude Sonnet 5.5 (equilibrado)", 2.0, 10.0, True),
    "claude-haiku-5-5": ("Claude Haiku 5.5 (rápido y barato)", 0.10, 0.50, False),
}
MODELO_POR_DEFECTO = "claude-opus-5-5"
MAX_CHARS_LLAMADA = 450000          # ~110 000 tokens de texto por llamada
PARALELO = 4

SISTEMA_CAPITULO = """Construyes el grafo de conocimiento de un libro para alguien que lo estudia.
Recibes un capítulo y devuelves su estructura:
- summary: 2 o 3 frases que digan lo que el capítulo enseña o sostiene (no «este capítulo trata de…»).
- sections: las secciones del capítulo, en orden. Si se te dan secciones detectadas en el índice, úsalas
  todas, en ese orden y con el título tal como aparece. Si no, divide el capítulo en 2 a 8 secciones
  según su estructura real y ponles un título breve.
- Para cada sección: summary de una frase y entre 0 y 4 ideas clave.
Una idea clave es un concepto, herramienta, modelo, regla, método o hallazgo que el lector querría
recordar o aplicar: entre 3 y 12 por capítulo, sin relleno ni anécdotas. Cada idea lleva:
- id: identificador corto en snake_case, sin acentos (p. ej. «coste_oportunidad»).
- title: nombre breve de la idea.
- summary: una frase que la explique de forma que se entienda sin el libro.
- formula: la fórmula, el esquema o los pasos en una línea si la idea los tiene
  (p. ej. «ROE = beneficio neto / patrimonio neto»); si no, cadena vacía.
Escribe todos los resúmenes y los títulos de las ideas en español, aunque el libro esté en otro idioma.
Básate solo en el texto recibido; no inventes datos que no estén en él."""

SISTEMA_SINTESIS = """Recibes la lista de capítulos de un libro (con su resumen) y las ideas clave que presenta
cada capítulo. Devuelves la organización del grafo del libro, en español:
- subtitle: una frase que diga de qué trata el libro y para qué sirve.
- blocks: entre 2 y 7 bloques temáticos que agrupen capítulos consecutivos. key: identificador corto sin
  espacios; name: nombre breve del bloque; chapters: los números de sus capítulos. Cada capítulo va en
  exactamente un bloque. Si el libro tiene partes, úsalas como bloques cuando tengan sentido.
- chapter_requires: para cada capítulo que lo necesite, los capítulos anteriores (como mucho 3) que hay
  que leer antes para entenderlo. Solo dependencias reales de contenido, no «va después».
- idea_requires: para cada idea que se apoye en otras, las ideas (como mucho 3) que hay que entender
  antes. Usa solo ids de la lista. Omite las ideas sin dependencias."""

ESQUEMA_CAPITULO = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "sections": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "summary": {"type": "string"},
                "ideas": {"type": "array", "items": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "string"},
                        "title": {"type": "string"},
                        "summary": {"type": "string"},
                        "formula": {"type": "string"},
                    },
                    "required": ["id", "title", "summary", "formula"],
                    "additionalProperties": False,
                }},
            },
            "required": ["title", "summary", "ideas"],
            "additionalProperties": False,
        }},
    },
    "required": ["summary", "sections"],
    "additionalProperties": False,
}

ESQUEMA_SINTESIS = {
    "type": "object",
    "properties": {
        "subtitle": {"type": "string"},
        "blocks": {"type": "array", "items": {
            "type": "object",
            "properties": {"key": {"type": "string"}, "name": {"type": "string"},
                           "chapters": {"type": "array", "items": {"type": "integer"}}},
            "required": ["key", "name", "chapters"], "additionalProperties": False}},
        "chapter_requires": {"type": "array", "items": {
            "type": "object",
            "properties": {"chapter": {"type": "integer"},
                           "requires": {"type": "array", "items": {"type": "integer"}}},
            "required": ["chapter", "requires"], "additionalProperties": False}},
        "idea_requires": {"type": "array", "items": {
            "type": "object",
            "properties": {"idea": {"type": "string"},
                           "requires": {"type": "array", "items": {"type": "string"}}},
            "required": ["idea", "requires"], "additionalProperties": False}},
    },
    "required": ["subtitle", "blocks", "chapter_requires", "idea_requires"],
    "additionalProperties": False,
}


class ErrorIA(Exception):
    pass


def estimar_coste(libro: Libro, modelo: str) -> float:
    _, p_in, p_out, _ = MODELOS[modelo]
    tokens_in = len(libro.texto) / 3.6 + 1500 * (len(libro.capitulos) + 1)
    tokens_out = 2500 * len(libro.capitulos) + 4000      # incluye el razonamiento del modelo
    return (tokens_in * p_in + tokens_out * p_out) / 1e6


class _Contador:
    def __init__(self):
        self.entrada = self.salida = 0

    def sumar(self, uso):
        self.entrada += getattr(uso, "input_tokens", 0) or 0
        self.salida += getattr(uso, "output_tokens", 0) or 0

    def coste(self, modelo):
        _, p_in, p_out, _ = MODELOS[modelo]
        return (self.entrada * p_in + self.salida * p_out) / 1e6


def _llamar(cliente, modelo, sistema, usuario, esquema, contador, esfuerzo="medium"):
    kwargs = dict(
        model=modelo,
        max_tokens=32000,
        system=sistema,
        messages=[{"role": "user", "content": usuario}],
        output_config={"effort": esfuerzo, "format": {"type": "json_schema", "schema": esquema}},
    )
    try:
        if MODELOS[modelo][3]:
            # Si un filtro de seguridad rechaza la petición, el servidor la reintenta con otro modelo.
            flujo = cliente.beta.messages.stream(betas=["server-side-fallback-2026-07-01"],
                                                 fallbacks="default", **kwargs)
        else:
            flujo = cliente.messages.stream(**kwargs)
        with flujo as stream:
            msg = stream.get_final_message()
    except anthropic.AuthenticationError:
        raise ErrorIA("La clave de API no es válida. Revísala o usa `ant auth login`.")
    except anthropic.PermissionDeniedError:
        raise ErrorIA("La clave no tiene permiso para usar %s." % modelo)
    except anthropic.NotFoundError:
        raise ErrorIA("El modelo %s no está disponible para esta cuenta." % modelo)
    except anthropic.RateLimitError:
        raise ErrorIA("Límite de uso de la API alcanzado incluso tras reintentar. Prueba más tarde.")
    except anthropic.BadRequestError as e:
        raise ErrorIA("Petición rechazada por la API: %s" % e.message)
    except anthropic.APIStatusError as e:
        raise ErrorIA("Error de la API (%s): %s" % (e.status_code, e.message))
    except anthropic.APIConnectionError:
        raise ErrorIA("No hay conexión con la API de Anthropic. Revisa tu conexión a internet.")
    contador.sumar(msg.usage)
    if msg.stop_reason == "refusal":
        raise ErrorIA("Claude declinó procesar este fragmento.")
    if msg.stop_reason == "max_tokens":
        raise ErrorIA("La respuesta se cortó por longitud.")
    texto = next((b.text for b in msg.content if b.type == "text"), "")
    try:
        return json.loads(texto)
    except json.JSONDecodeError:
        raise ErrorIA("La respuesta no era JSON válido.")


def _procesar_capitulo(cliente, modelo, libro, i, contador):
    cap = libro.capitulos[i]
    cabecera = "Libro: «%s»%s.\nCapítulo %d de %d: «%s».\n" % (
        libro.titulo, (" de " + libro.autor) if libro.autor else "", i + 1, len(libro.capitulos), cap.titulo)
    if cap.parte:
        cabecera += "Pertenece a: «%s».\n" % cap.parte
    if cap.secciones:
        cabecera += "Secciones detectadas en el índice (úsalas todas, en este orden):\n" + "\n".join(
            "- " + s.titulo for s in cap.secciones) + "\n"
    texto = cap.texto
    trozos = [texto[k:k + MAX_CHARS_LLAMADA] for k in range(0, len(texto), MAX_CHARS_LLAMADA)]
    resultado = {"summary": "", "sections": []}
    for n, trozo in enumerate(trozos):
        extra = "" if len(trozos) == 1 else "(Parte %d de %d del texto de este capítulo.)\n" % (n + 1, len(trozos))
        r = _llamar(cliente, modelo, SISTEMA_CAPITULO,
                    cabecera + extra + "\n<texto_del_capitulo>\n" + trozo + "\n</texto_del_capitulo>",
                    ESQUEMA_CAPITULO, contador)
        resultado["summary"] = resultado["summary"] or r.get("summary", "")
        resultado["sections"] += r.get("sections", [])
    return resultado


def generar_ia(libro: Libro, modelo=MODELO_POR_DEFECTO, clave=None, registro=print,
               progreso=lambda hechos, total: None, cancelado=lambda: False) -> dict:
    cliente = anthropic.Anthropic(api_key=clave or None, max_retries=4, timeout=900)
    contador = _Contador()
    n = len(libro.capitulos)
    registro("  Coste estimado con %s: ≈ %.2f US$" % (MODELOS[modelo][0], estimar_coste(libro, modelo)))

    resultados = [None] * n
    errores = []
    with ThreadPoolExecutor(max_workers=PARALELO) as pool:
        futuros = {}
        for i in range(n):
            futuros[pool.submit(_procesar_capitulo, cliente, modelo, libro, i, contador)] = i
        hechos = 0
        for fut in as_completed(futuros):
            i = futuros[fut]
            if cancelado():
                for f in futuros:
                    f.cancel()
                raise InterruptedError
            try:
                resultados[i] = fut.result()
                registro("  ✓ Capítulo %d/%d: %s" % (i + 1, n, libro.capitulos[i].titulo[:60]))
            except ErrorIA as e:
                errores.append(i)
                registro("  ✗ Capítulo %d: %s" % (i + 1, e))
                if "clave" in str(e).lower() or "conexión" in str(e).lower():
                    for f in futuros:
                        f.cancel()
                    raise
            hechos += 1
            progreso(hechos, n + 1)
    if len(errores) == n:
        raise ErrorIA("No se pudo procesar ningún capítulo.")

    # --- montar capítulos, secciones e ideas con ids únicos
    capitulos, items, orden_idea = [], {}, {}
    for i, (cap, r) in enumerate(zip(libro.capitulos, resultados)):
        num = i + 1
        secs = []
        for j, s in enumerate((r or {}).get("sections", [])):
            ids = []
            for idea in s.get("ideas", []):
                iid = ident(idea.get("id") or idea.get("title", ""), 40)
                base, k = iid, 2
                while iid in items:
                    iid = "%s_%d" % (base, k)
                    k += 1
                it = {"title": idea.get("title", iid), "summary": idea.get("summary", "")}
                if idea.get("formula"):
                    it["formula"] = idea["formula"]
                items[iid] = it
                orden_idea[iid] = (num, j, len(ids))
                ids.append(iid)
            pagina = cap.secciones[j].pagina if j < len(cap.secciones) else None
            secs.append({"num": "%d.%d" % (num, j + 1), "title": s.get("title", ""),
                         **({"page": pagina} if pagina else {}),
                         "summary": s.get("summary", ""), "items": ids})
        if r is None:
            secs = [{"num": "%d.%d" % (num, j + 1), "title": s.titulo, "summary": "", "items": []}
                    for j, s in enumerate(cap.secciones)]
        capitulos.append({"num": num, "title": cap.titulo, **({"page": cap.pagina} if cap.pagina else {}),
                          "summary": (r or {}).get("summary", "(No se pudo procesar este capítulo.)"),
                          "sections": secs})

    if cancelado():
        raise InterruptedError
    # --- síntesis: bloques y prerrequisitos
    registro("  Organizando bloques y prerrequisitos…")
    partes = []
    for c in libro.capitulos:
        if c.parte and c.parte not in partes:
            partes.append(c.parte)
    lineas = []
    for c in capitulos:
        lineas.append("Capítulo %d: %s%s\n  Resumen: %s\n  Ideas: %s" % (
            c["num"], c["title"],
            ("  [parte: %s]" % libro.capitulos[c["num"] - 1].parte) if libro.capitulos[c["num"] - 1].parte else "",
            c["summary"],
            "; ".join("%s (%s)" % (iid, items[iid]["title"]) for s in c["sections"] for iid in s["items"]) or "—"))
    usuario = "Libro: «%s»%s.\n%s\n%s" % (
        libro.titulo, (" de " + libro.autor) if libro.autor else "",
        ("Partes del libro: " + " | ".join(partes) + "\n") if partes else "", "\n".join(lineas))
    try:
        s = _llamar(cliente, modelo, SISTEMA_SINTESIS, usuario, ESQUEMA_SINTESIS, contador, esfuerzo="high")
    except ErrorIA as e:
        registro("  ✗ Síntesis: %s. Se usan bloques por posición y sin prerrequisitos." % e)
        s = {"subtitle": "", "blocks": [], "chapter_requires": [], "idea_requires": []}
    progreso(n + 1, n + 1)

    bloques, bloque_de = {}, {}
    for b in s.get("blocks", []):
        clave = ident(b.get("key") or b.get("name", ""), 24) or "b%d" % (len(bloques) + 1)
        while clave in bloques:
            clave += "_"
        bloques[clave] = {"name": b.get("name", clave)}
        for nc in b.get("chapters", []):
            bloque_de.setdefault(nc, clave)
    if not bloques:
        bloques = {"b1": {"name": "Contenido"}}
    previo = next(iter(bloques))
    for c in capitulos:
        previo = bloque_de.get(c["num"], previo)
        c["block"] = previo
    bloques = {k: v for k, v in bloques.items() if any(c["block"] == k for c in capitulos)}

    req_caps = {}
    for r in s.get("chapter_requires", []):
        c, previos = r.get("chapter"), [p for p in r.get("requires", []) if isinstance(p, int)]
        validos = sorted({p for p in previos if 1 <= p < (c or 0) <= n})[:3]
        if validos:
            req_caps[str(c)] = validos
    req_items = {}
    for r in s.get("idea_requires", []):
        b = r.get("idea")
        if b not in orden_idea:
            continue
        validos = [a for a in r.get("requires", []) if a in orden_idea and a != b and orden_idea[a] < orden_idea[b]]
        if validos:
            req_items[b] = validos[:3]

    n_secs = sum(len(c["sections"]) for c in capitulos)
    sub = s.get("subtitle", "").strip()
    resumen_cifras = "%d capítulos, %d secciones y %d ideas clave" % (n, n_secs, len(items))
    registro("  Tokens: %d de entrada, %d de salida (≈ %.2f US$)" % (
        contador.entrada, contador.salida, contador.coste(modelo)))
    return {
        "meta": {
            "title": libro.titulo + " — grafo",
            "subtitle": ((libro.autor + ". ") if libro.autor else "") + (sub + " " if sub else "")
                        + "(" + resumen_cifras + ")",
            "chapterLabel": "Capítulo", "sectionLabel": "Sección", "pageLabel": "pág.",
            "itemLabel": "Idea clave", "itemLabelPlural": "Ideas clave",
            "searchHint": "Buscar capítulo, sección o idea…",
        },
        "blocks": bloques,
        "chapters": capitulos,
        "items": items,
        "requires": {"chapters": req_caps, "items": req_items},
    }
