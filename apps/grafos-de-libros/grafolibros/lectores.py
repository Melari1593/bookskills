"""Lectura de libros en distintos formatos y detección de capítulos y secciones.

Cada lector produce el texto completo del libro y una lista de entradas de índice
(nivel, título, posición en el texto, página). `_construir` convierte eso en
capítulos con secciones, de la misma forma para todos los formatos.
"""
import bisect
import os
import posixpath
import re
import shutil
import subprocess
import tempfile
import unicodedata
import zipfile
from collections import Counter
from html.parser import HTMLParser
from typing import List, Optional, Tuple
from urllib.parse import unquote
from xml.etree import ElementTree as ET

from .modelo import Capitulo, Libro, Seccion
from .texto import detectar_idioma, limpiar, normal

NATIVOS = {".pdf", ".epub", ".docx", ".txt", ".md", ".markdown", ".html", ".htm", ".xhtml"}
CALIBRE = {".mobi", ".azw", ".azw3", ".azw4", ".kfx", ".rtf", ".odt", ".fb2", ".lit", ".pdb",
           ".prc", ".djvu", ".doc", ".cbz", ".snb", ".tcr", ".lrf"}
EXTENSIONES = sorted(NATIVOS | CALIBRE)

# Entradas del índice que no son contenido del libro.
RELLENO = re.compile(
    r"^(cover|portada|cubierta|title ?page|half ?title|copyright|derechos|cr[eé]ditos|credits|"
    r"contents|table of contents|[ií]ndice( general)?|sumario|dedication|dedicatoria|"
    r"also by|otros libros|other books|about the (author|authors|publisher)|sobre (el|la|los) autor|"
    r"acerca de(l)? autor|index|[ií]ndice (anal[ií]tico|alfab[eé]tico|tem[aá]tico)|"
    r"bibliograf[ií]a|bibliography|references|referencias|notes|notas|endnotes|"
    r"acknowledg(e)?ments|agradecimientos|colof[oó]n|colophon|praise for|elogios|"
    r"list of (figures|tables|illustrations)|[ií]ndice de (figuras|tablas)|welcome|start reading|"
    r"newsletter|join our|sign up|sinopsis|synopsis|citas|ep[ií]grafe|epigraph|nota del editor|"
    r"stop page|p[aá]gina (em )?branco|blank page|este libro (ofrece|contiene)|ebscohost|"
    r"t[ií]tulo original|landmarks|start of content|portadilla|half-title|frontispiece|glossary|glosario|answers|respuestas|soluciones|solutions)\b", re.I)
# Títulos que en realidad son nombres de archivo o restos de maquetación.
ARCHIVO = re.compile(r"(\.(pdf|docx?|indd|pmd|qxd|x?html?|xml)\s*$|^[\d.\s_-]+$|^untitled\b)", re.I)
PARTE = re.compile(r"^(part|parte|libro|book|secci[oó]n|section|unidad|unit|bloque|m[oó]dulo|module)\s+\S"
                   r"|^(primera|segunda|tercera|cuarta|quinta|sexta|s[eé]ptima|octava|novena|d[eé]cima)\s+parte"
                   r"|^(first|second|third|fourth|fifth|sixth|seventh|eighth)\s+part"
                   r"|^[IVXLC]+[.:)]\s", re.I)
CAP_LINEA = re.compile(
    r"^[ \t]*(?:cap[ií]tulo|chapter|lecci[oó]n|lesson)[ \t]+([0-9]{1,3}|[IVXLC]{1,7}|one|two|three|four|five|six|"
    r"seven|eight|nine|ten|eleven|twelve|uno|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce)"
    r"[ \t]*[.:\-–—]?[ \t]*([^\n]{0,70})$", re.I | re.M)
NUM_TITULO = re.compile(r"^[ \t]*([0-9]{1,2})[ \t]*[.\-–—:][ \t]+([A-ZÁÉÍÓÚÑ¿¡\"“][^a-z\n]{6,90})$", re.M)
PALABRAS_NUM = {w: i + 1 for i, w in enumerate(
    "one two three four five six seven eight nine ten eleven twelve".split())}
PALABRAS_NUM.update({w: i + 1 for i, w in enumerate(
    "uno dos tres cuatro cinco seis siete ocho nueve diez once doce".split())})


class ErrorLectura(Exception):
    pass


# ---------------------------------------------------------------- entrada pública

def leer_libro(ruta: str, registro=print) -> Libro:
    ext = os.path.splitext(ruta)[1].lower()
    if ext == ".pdf":
        texto, entradas, paginas, meta = _leer_pdf(ruta)
    elif ext == ".epub":
        texto, entradas, paginas, meta = _leer_epub(ruta)
    elif ext == ".docx":
        texto, entradas, paginas, meta = _leer_docx(ruta)
    elif ext in (".html", ".htm", ".xhtml"):
        texto, entradas, paginas, meta = _leer_html(ruta)
    elif ext in (".txt", ".md", ".markdown"):
        texto, entradas, paginas, meta = _leer_txt(ruta)
    elif ext in CALIBRE:
        registro("  Convirtiendo con Calibre…")
        with tempfile.TemporaryDirectory() as tmp:
            epub = _convertir_calibre(ruta, tmp)
            texto, entradas, paginas, meta = _leer_epub(epub)
    else:
        raise ErrorLectura("Formato no admitido: " + ext)

    if len(texto.strip()) < 500:
        raise ErrorLectura("El archivo casi no tiene texto extraíble (¿es un PDF escaneado sin OCR?).")

    titulo, autor = _titulo_autor(ruta, meta)
    capitulos, como = _construir(texto, entradas, paginas, titulo)
    libro = Libro(titulo=titulo, autor=autor, ruta=ruta, formato=ext.lstrip("."),
                  capitulos=capitulos, estructura=como)
    libro.idioma = detectar_idioma(texto)
    return libro


# ---------------------------------------------------------------- PDF

# Sustitutos UTF-16 sueltos que deja PyMuPDF en algunos PDF: no se pueden guardar en UTF-8.
_SUSTITUTOS = re.compile(r"[\ud800-\udfff]+")

def _leer_pdf(ruta):
    import fitz  # PyMuPDF
    doc = fitz.open(ruta)
    paginas_txt = [_SUSTITUTOS.sub("", unicodedata.normalize("NFKC", p.get_text("text") or "")) for p in doc]
    # Cabeceras y pies de página: líneas cortas que se repiten en muchas páginas.
    frec = Counter()
    for t in paginas_txt:
        frec.update({_linea_clave(l) for l in t.split("\n") if 0 < len(l.strip()) < 70})
    umbral = max(4, len(paginas_txt) // 25)
    repetidas = {k for k, v in frec.items() if v >= umbral and k}
    trozos, inicios, pos = [], [], 0
    for t in paginas_txt:
        t = "\n".join(l for l in t.split("\n")
                      if _linea_clave(l) not in repetidas and not re.fullmatch(r"\s*\d{1,4}\s*", l))
        inicios.append(pos)
        trozos.append(t)
        pos += len(t) + 1
    texto = "\n".join(trozos)
    entradas = []
    for nivel, titulo, pag in doc.get_toc(simple=True):
        titulo = _SUSTITUTOS.sub("", titulo).strip()
        # Las letras sueltas (B, C, E…) son los encabezados del índice alfabético, no capítulos.
        if pag < 1 or pag > len(inicios) or not titulo or re.fullmatch(r"\w", titulo):
            continue
        p0 = inicios[pag - 1]
        p1 = inicios[pag + 1] if pag + 1 < len(inicios) else len(texto)
        entradas.append((nivel, titulo.strip(), _buscar_titulo(texto, titulo, p0, p1)))
    meta = doc.metadata or {}
    doc.close()
    return texto, entradas, inicios, {"title": meta.get("title"), "author": meta.get("author")}


def _linea_clave(linea):
    return re.sub(r"\d+", "#", linea.strip().lower())


def _buscar_titulo(texto, titulo, desde, hasta):
    """Posición del título dentro de [desde, hasta); si no aparece, el inicio del rango."""
    zona = texto[desde:hasta]
    t = titulo.strip()
    if not t:
        return desde
    m = re.search(re.escape(t[:60]).replace(r"\ ", r"\s+"), zona, re.I)
    return desde + m.start() if m else desde


# ---------------------------------------------------------------- HTML / EPUB

class _ExtractorHTML(HTMLParser):
    BLOQUES = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "section", "article",
               "blockquote", "pre", "table", "ul", "ol", "dt", "dd", "figcaption", "hr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.partes, self.largo = [], 0
        self.ids = {}
        self.titulos = []        # (nivel, posición inicial)
        self._ignorar = 0
        self._h = None

    def _poner(self, s):
        self.partes.append(s)
        self.largo += len(s)

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "head", "title"):
            self._ignorar += 1
            return
        for k, v in attrs:
            if k in ("id", "name") and v and v not in self.ids:
                self.ids[v] = self.largo
        if tag in self.BLOQUES:
            self._poner("\n")
        if re.fullmatch(r"h[1-3]", tag):
            self._h = (int(tag[1]), self.largo)

    def handle_endtag(self, tag):
        if tag in ("script", "style", "head", "title"):
            self._ignorar = max(0, self._ignorar - 1)
            return
        if self._h and tag == "h%d" % self._h[0]:
            self.titulos.append(self._h)
            self._h = None
        if tag in self.BLOQUES:
            self._poner("\n")

    def handle_data(self, data):
        if not self._ignorar:
            self._poner(re.sub(r"\s+", " ", data))

    def texto(self):
        return "".join(self.partes)


def _html_a_texto(html: str):
    ex = _ExtractorHTML()
    ex.feed(html)
    ex.close()
    t = ex.texto()
    titulos = [(n, p, t[p:].strip().split("\n", 1)[0][:150]) for n, p in ex.titulos]
    return t, ex.ids, titulos


def _leer_html(ruta):
    html = _leer_archivo_texto(ruta)
    texto, _, titulos = _html_a_texto(html)
    entradas = [(n, tit, p) for n, p, tit in titulos if tit]
    m = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
    return texto, entradas, None, {"title": m.group(1).strip() if m else None}


def _ns(tag):
    return tag.split("}", 1)[-1]


def _leer_epub(ruta):
    with zipfile.ZipFile(ruta) as z:
        nombres = set(z.namelist())
        cont = ET.fromstring(z.read("META-INF/container.xml"))
        opf_ruta = next(e.attrib["full-path"] for e in cont.iter() if _ns(e.tag) == "rootfile")
        base = posixpath.dirname(opf_ruta)
        opf = ET.fromstring(z.read(opf_ruta))

        meta = {}
        manifest, spine, nav_href, ncx_href = {}, [], None, None
        for e in opf.iter():
            n = _ns(e.tag)
            if n == "title" and "title" not in meta and e.text:
                meta["title"] = e.text.strip()
            elif n == "creator" and "author" not in meta and e.text:
                meta["author"] = e.text.strip()
            elif n == "item":
                href = posixpath.normpath(posixpath.join(base, unquote(e.attrib.get("href", ""))))
                manifest[e.attrib.get("id")] = (href, e.attrib.get("media-type", ""))
                if "nav" in e.attrib.get("properties", "").split():
                    nav_href = href
                if e.attrib.get("media-type") == "application/x-dtbncx+xml":
                    ncx_href = href
            elif n == "itemref":
                spine.append(e.attrib.get("idref"))
            elif n == "spine" and e.attrib.get("toc") in manifest:
                ncx_href = manifest[e.attrib["toc"]][0]

        # Texto de cada documento del spine, con desplazamientos.
        partes, inicio_doc, ids_doc, titulos_html, pos = [], {}, {}, [], 0
        for idref in spine:
            if idref not in manifest:
                continue
            href, tipo = manifest[idref]
            if href not in nombres or "html" not in tipo and not href.endswith((".html", ".xhtml", ".htm")):
                continue
            t, ids, tits = _html_a_texto(z.read(href).decode("utf-8", "replace"))
            inicio_doc[href] = pos
            ids_doc[href] = ids
            titulos_html += [(n, pos + p, tit) for n, p, tit in tits]
            partes.append(t)
            pos += len(t) + 2
        texto = "\n\n".join(partes)

        toc = []
        if nav_href and nav_href in nombres:
            toc = _toc_nav(z.read(nav_href), posixpath.dirname(nav_href))
        if not toc and ncx_href and ncx_href in nombres:
            toc = _toc_ncx(z.read(ncx_href), posixpath.dirname(ncx_href))

    entradas = []
    for nivel, titulo, destino in toc:
        href, _, frag = destino.partition("#")
        if href not in inicio_doc:
            continue
        p = inicio_doc[href] + ids_doc[href].get(frag, 0) if frag else inicio_doc[href]
        entradas.append((nivel, titulo, p))
    if len(entradas) < 2:   # índice ausente o inútil: usar los encabezados h1–h3
        entradas = [(n, tit, p) for n, p, tit in titulos_html if tit]
    return texto, entradas, None, meta


def _toc_nav(datos, base):
    try:
        raiz = ET.fromstring(datos)
    except ET.ParseError:
        return []
    navs = [e for e in raiz.iter() if _ns(e.tag) == "nav"]
    nav = next((n for n in navs if any(v == "toc" for k, v in n.attrib.items() if k.endswith("type"))),
               navs[0] if navs else None)
    if nav is None:
        return []
    out = []

    def recorrer(ol, nivel):
        for li in ol:
            if _ns(li.tag) != "li":
                continue
            a = next((e for e in li if _ns(e.tag) in ("a", "span")), None)
            if a is not None and a.attrib.get("href"):
                titulo = " ".join("".join(a.itertext()).split())
                href = posixpath.normpath(posixpath.join(base, unquote(a.attrib["href"])))
                out.append((nivel, titulo, href))
            for sub in li:
                if _ns(sub.tag) == "ol":
                    recorrer(sub, nivel + 1)

    for ol in nav:
        if _ns(ol.tag) == "ol":
            recorrer(ol, 1)
    return out


def _toc_ncx(datos, base):
    try:
        raiz = ET.fromstring(datos)
    except ET.ParseError:
        return []
    out = []

    def recorrer(nodo, nivel):
        for np in nodo:
            if _ns(np.tag) != "navPoint":
                continue
            titulo = ""
            href = ""
            for e in np:
                if _ns(e.tag) == "navLabel":
                    titulo = " ".join("".join(e.itertext()).split())
                elif _ns(e.tag) == "content":
                    href = posixpath.normpath(posixpath.join(base, unquote(e.attrib.get("src", ""))))
            if href:
                out.append((nivel, titulo, href))
            recorrer(np, nivel + 1)

    nav_map = next((e for e in raiz.iter() if _ns(e.tag) == "navMap"), None)
    if nav_map is not None:
        recorrer(nav_map, 1)
    return out


# ---------------------------------------------------------------- DOCX

def _leer_docx(ruta):
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(ruta) as z:
        doc = ET.fromstring(z.read("word/document.xml"))
        estilos = {}
        if "word/styles.xml" in z.namelist():
            for s in ET.fromstring(z.read("word/styles.xml")).iter(W + "style"):
                nombre = s.find(W + "name")
                nivel = s.find(W + "pPr/" + W + "outlineLvl")
                estilos[s.attrib.get(W + "styleId")] = (
                    nombre.attrib.get(W + "val", "") if nombre is not None else "",
                    int(nivel.attrib[W + "val"]) + 1 if nivel is not None else None)
        meta = {}
        if "docProps/core.xml" in z.namelist():
            for e in ET.fromstring(z.read("docProps/core.xml")).iter():
                if _ns(e.tag) == "title" and e.text:
                    meta["title"] = e.text
                if _ns(e.tag) == "creator" and e.text:
                    meta["author"] = e.text
    partes, entradas, pos = [], [], 0
    for p in doc.iter(W + "p"):
        t = "".join(x.text or "" for x in p.iter(W + "t")).strip()
        if not t:
            continue
        nivel = None
        estilo = p.find(W + "pPr/" + W + "pStyle")
        if estilo is not None:
            nombre, lvl = estilos.get(estilo.attrib.get(W + "val"), ("", None))
            m = re.search(r"(heading|t[ií]tulo|titulo|encabezado)\s*(\d)", nombre, re.I)
            nivel = int(m.group(2)) if m else lvl
            if nombre.lower() in ("title", "título", "titulo"):
                nivel = None
        if nivel and nivel <= 3 and len(t) < 200:
            entradas.append((nivel, t, pos))
        partes.append(t)
        pos += len(t) + 1
    return "\n".join(partes), entradas, None, meta


# ---------------------------------------------------------------- TXT / Markdown

def _leer_archivo_texto(ruta):
    datos = open(ruta, "rb").read()
    for cod in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return datos.decode(cod)
        except UnicodeDecodeError:
            continue
    return datos.decode("utf-8", "replace")


def _leer_txt(ruta):
    texto = _leer_archivo_texto(ruta)
    entradas = [(len(m.group(1)), m.group(2).strip(), m.start())
                for m in re.finditer(r"^(#{1,3})\s+(.+)$", texto, re.M)]
    return texto, entradas, None, {}


# ---------------------------------------------------------------- Calibre

def _ebook_convert():
    for c in (shutil.which("ebook-convert"),
              r"C:\Program Files\Calibre2\ebook-convert.exe",
              r"C:\Program Files (x86)\Calibre2\ebook-convert.exe",
              "/Applications/calibre.app/Contents/MacOS/ebook-convert"):
        if c and os.path.exists(c):
            return c
    return None


def _convertir_calibre(ruta, carpeta):
    exe = _ebook_convert()
    if not exe:
        raise ErrorLectura("Este formato necesita Calibre (ebook-convert). Instálalo desde calibre-ebook.com.")
    salida = os.path.join(carpeta, "libro.epub")
    flags = 0x08000000 if os.name == "nt" else 0     # sin ventana de consola
    r = subprocess.run([exe, ruta, salida], capture_output=True, text=True, creationflags=flags)
    if r.returncode != 0 or not os.path.exists(salida):
        raise ErrorLectura("Calibre no pudo convertir el archivo: " + (r.stderr or r.stdout)[-400:])
    return salida


# ---------------------------------------------------------------- estructura común

def _titulo_autor(ruta, meta):
    nombre = os.path.splitext(os.path.basename(ruta))[0]
    nombre = re.sub(r"\s*\((z-lib\.org|z-library[^)]*|libgen[^)]*)\)\s*", " ", nombre, flags=re.I)
    nombre = re.sub(r"\s*-\s*libgen\.\w+\s*$", "", nombre, flags=re.I).strip()
    nombre = re.sub(r"\s*\((z-lib\.org|z-library[^)]*|libgen[^)]*)\)\s*", " ", nombre, flags=re.I).strip()
    titulo = " ".join((meta.get("title") or "").split())
    autor = (meta.get("author") or "").strip()
    # El título de los metadatos suele ser fiable sólo si coincide con el nombre del archivo;
    # si no, a menudo es un nombre de maquetación ("Biz Prelims", "Front.PMD").
    pal_t = set(normal(titulo).split())
    pal_n = set(normal(nombre).split())
    comunes = {w for w in pal_t & pal_n if len(w) > 2}
    fiable = bool(pal_t) and (len(comunes) >= 2 or len(pal_t & pal_n) >= 0.6 * len(pal_t))
    if not fiable or len(titulo) < 3 or ARCHIVO.search(titulo):
        titulo = nombre
    titulo = re.sub(r"\s+", " ", titulo).strip(" -_")
    autor = re.sub(r"\s+", " ", autor).strip(" ;,&")
    partes_autor = [a.strip() for a in autor.split(";") if a.strip()]
    autor = " y ".join(re.sub(r"^([^,]+),\s*([^,]+)$", r"\2 \1", a) for a in partes_autor[:3])
    if autor.lower() in ("unknown", "desconocido", "admin", "user"):
        autor = ""
    return titulo, autor


def _construir(texto, entradas, paginas, titulo_libro="") -> Tuple[List[Capitulo], str]:
    pag = (lambda p: bisect.bisect_right(paginas, p)) if paginas else (lambda p: None)
    entradas = _depurar(entradas, len(texto), titulo_libro)
    caps = _desde_indice(texto, entradas, pag) if len(entradas) >= 2 else []
    if len(caps) >= 3:
        return caps, "índice del libro (%d entradas)" % len(entradas)

    for patron, como in ((CAP_LINEA, "títulos «Capítulo/Chapter» en el texto"),
                         (NUM_TITULO, "títulos numerados en mayúsculas en el texto")):
        marcas = _marcas_capitulo(texto, patron)
        caps = _desde_indice(texto, marcas, pag) if len(marcas) >= 3 else []
        if len(caps) >= 3:
            return caps, como

    return _por_fragmentos(texto, pag), "fragmentos de tamaño fijo (el libro no tiene índice detectable)"


def _numero(s):
    s = s.strip().lower()
    if s.isdigit():
        return int(s)
    if s in PALABRAS_NUM:
        return PALABRAS_NUM[s]
    val = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100}
    if s and all(c in val for c in s):
        total = 0
        for a, b in zip(s, s[1:] + " "):
            total += -val[a] if b in val and val[b] > val[a] else val[a]
        return total
    return None


def _marcas_capitulo(texto, patron):
    """Títulos de capítulo en el texto con numeración creciente (descarta referencias cruzadas
    como «véase el capítulo 7» y las repeticiones en cabeceras de página)."""
    marcas, ultimo = [], 0
    for m in patron.finditer(texto):
        n = _numero(m.group(1))
        if n is None or not (n == ultimo + 1 or (ultimo == 0 and n <= 2)):
            continue
        resto = m.group(2).strip()
        if resto and (resto[:1].islower() or resto[:1] in ")],;'\"’”0123456789"
                      or re.search(r"\b(chapter|cap[ií]tulo)\b", resto, re.I)
                      or len(resto.split()) > 10 or resto.endswith((",", ";"))):
            continue
        etiqueta = m.group(0).strip()
        if not resto:   # «Chapter 3» suele llevar el título en la línea siguiente
            sig = texto[m.end():m.end() + 300].strip().split("\n", 1)[0].strip()
            if 2 < len(sig) < 90 and not sig[:1].islower():
                etiqueta += ": " + sig
        marcas.append((1, etiqueta, m.start()))
        ultimo = n
    return marcas


def _depurar(entradas, largo, titulo_libro=""):
    """Ordena, limpia títulos, quita relleno y duplicados."""
    entradas = sorted(((max(1, int(n)), " ".join(str(t).split()), p) for n, t, p in entradas),
                      key=lambda e: (e[2], e[0]))
    if not entradas:
        return []
    titulos = [t for _, t, _ in entradas]
    # Índices cuyas entradas empiezan por el número de página («20 If you can dream it…»).
    nums = [int(m.group(1)) for m in (re.match(r"^(\d{1,4})\s+\D", t) for t in titulos) if m]
    if len(nums) >= 0.7 * len(titulos) and len(nums) >= 4:
        saltos = sum(1 for a, b in zip(nums, nums[1:]) if b - a > 1)
        if saltos >= 0.5 * (len(nums) - 1):
            entradas = [(n, re.sub(r"^\d{1,4}\s+", "", t), p) for n, t, p in entradas]
    entradas = [e for e in entradas if not RELLENO.match(e[1].strip(" |.-–—"))]
    if not entradas:
        return []
    # Prefijo común largo («BlandDavidJOste_2020_Discovery…»).
    pref = os.path.commonprefix([t for _, t, _ in entradas])
    if len(entradas) >= 3 and len(pref) >= 6 and re.search(r"[_\s\-–:]$", pref):
        entradas = [(n, t[len(pref):].strip() or t, p) for n, t, p in entradas]
    if sum(bool(ARCHIVO.search(t)) for _, t, _ in entradas) > len(entradas) / 2:
        return []      # el «índice» son nombres de archivo: no sirve
    libro = normal(titulo_libro)
    vistos, out = set(), []
    for nivel, titulo, pos in entradas:
        titulo = titulo.strip(" |.-–—").strip()
        titulo = re.sub(r"^\|\s*(\d+)\s*\|\s*", r"\1. ", titulo)
        if not titulo or RELLENO.match(titulo) or ARCHIVO.search(titulo):
            continue
        if libro and normal(titulo) and (normal(titulo) in libro and len(normal(titulo)) > 8):
            continue      # entrada con el propio título del libro
        clave = (normal(titulo), pos // 200)
        if clave in vistos or not 0 <= pos < largo:
            continue
        vistos.add(clave)
        out.append((nivel, titulo, pos))
    return out


def _desde_indice(texto, entradas, pag) -> List[Capitulo]:
    if not entradas:
        return []
    top = min(n for n, _, _ in entradas)

    def es_parte(i):
        n, t, _ = entradas[i]
        return n == top and bool(PARTE.match(t)) and i + 1 < len(entradas) and entradas[i + 1][0] > n

    hay_partes = sum(es_parte(i) for i in range(len(entradas))) >= 2

    fin_de = []
    for i, (n, _, p) in enumerate(entradas):     # cada entrada acaba donde empieza otra de nivel <= n
        fin = len(texto)
        for n2, _, p2 in entradas[i + 1:]:
            if n2 <= n:
                fin = p2
                break
        fin_de.append(fin)

    caps, parte_actual, nivel_cap = [], None, top
    for i, (n, titulo, p) in enumerate(entradas):
        if n == top:
            if hay_partes and es_parte(i):
                parte_actual, nivel_cap = titulo, top + 1
                intro = limpiar(texto[p:entradas[i + 1][2]])
                if len(intro) > 1500:    # la parte tiene introducción propia: inclúyela como capítulo
                    caps.append(Capitulo(titulo=titulo, texto=intro, pagina=pag(p), parte=parte_actual))
                continue
            parte_actual, nivel_cap = None, top
        if n == nivel_cap:
            t = limpiar(texto[p:fin_de[i]])
            if len(t) >= 200:
                caps.append(Capitulo(titulo=titulo, texto=t, pagina=pag(p), parte=parte_actual))
        elif n == nivel_cap + 1 and caps:
            t = limpiar(texto[p:fin_de[i]])
            if len(t) >= 80:
                caps[-1].secciones.append(Seccion(titulo=titulo, texto=t, pagina=pag(p)))
    return caps


def _por_fragmentos(texto, pag, tam=45000) -> List[Capitulo]:
    caps, i, n = [], 0, 1
    while i < len(texto):
        fin = min(len(texto), i + tam)
        if fin < len(texto):
            corte = texto.rfind("\n\n", i + tam // 2, fin)
            fin = corte if corte > 0 else fin
        t = limpiar(texto[i:fin])
        if len(t) > 200:
            primera = next((l.strip() for l in t.split("\n") if len(l.strip()) > 3), "")[:70]
            p = pag(i)
            nombre = "Parte %d" % n + (" (pág. %d)" % p if p else "") + (": " + primera if primera else "")
            caps.append(Capitulo(titulo=nombre, texto=t, pagina=p))
            n += 1
        i = fin
    return caps


def resumen_estructura(libro: Libro) -> str:
    secs = sum(len(c.secciones) for c in libro.capitulos)
    return "%d capítulos, %d secciones, %d caracteres; estructura: %s" % (
        len(libro.capitulos), secs, len(libro.texto), libro.estructura)


def leer_seguro(ruta: str, registro=print) -> Optional[Libro]:
    try:
        return leer_libro(ruta, registro)
    except ErrorLectura as e:
        registro("  ✗ " + str(e))
    except (zipfile.BadZipFile, ET.ParseError, KeyError, OSError, RuntimeError) as e:
        registro("  ✗ No se pudo leer el archivo: %s" % e)
    return None
