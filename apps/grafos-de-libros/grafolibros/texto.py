"""Utilidades de texto: limpieza, frases, palabras vacías, slugs e idioma."""
import re
import unicodedata

STOP_ES = set("""
a al algo algunas algunos ante antes aquel aquella aquellas aquellos aqui así asi aun aunque cada casi como con contra cual
cuales cualquier cuando cuanto de del desde donde dos el él ella ellas ello ellos en entre era eran eres es esa esas ese
eso esos esta está estaba estaban estamos estan están estar estas este esto estos fue fueron ha había habia han hasta hay
haya he hemos la las le les lo los más mas me mi mis mismo mucho muchos muy nada ni no nos nosotros o otra otras otro otros
para pero poco por porque puede pueden que qué quien se sea ser si sí sido siempre sin sino sobre solo sólo son su sus tal
también tambien tan tanto te tener tiene tienen todo todos tu tus un una uno unos usted va vamos ya yo cómo cuál dónde
puedes hacer hace hacen cosa cosas forma parte vez veces tiempo año años día días bien gran grandes mayor menos mejor nuevo
nueva primer primera según segun cada dentro durante embargo además ademas así mientras luego entonces quizá aquí ahí
este esta debe deben ejemplo capítulo capitulo página pagina libro tenía tenían había sería serían será serán
""".split())

STOP_EN = set("""
a about above after again against all also am an and any are as at be because been before being below between both but by
can could did do does doing down during each few for from further had has have having he her here hers herself him himself
his how i if in into is it its itself just me more most my myself no nor not now of off on once only or other our ours
ourselves out over own same she should so some such than that the their theirs them themselves then there these they this
those through to too under until up very was we were what when where which while who whom why will with would you your yours
yourself yourselves one two first new many much may might must also however even like make makes made get gets got use used
using way ways well thing things time times year years day days people really good great lot lots need needs want wants
chapter page book let lets see said say says know take takes going go goes come comes look looks every within without
another around back still yet often since part per something someone anything everything often usually always never
""".split())

STOP = STOP_ES | STOP_EN

PALABRA = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ][A-Za-zÀ-ÖØ-öø-ÿ'’\-]+")
FRASE = re.compile(r"(?<=[.!?…])\s+(?=[A-ZÁÉÍÓÚÑ¿¡\"“])")


def limpiar(texto: str) -> str:
    texto = texto.replace("­", "").replace("\r", "")
    texto = unicodedata.normalize("NFKC", texto)              # ligaduras: "ﬁ" -> "fi"
    texto = re.sub("­[ \t]*\n?[ \t]*", "", texto)         # guiones blandos restantes
    texto = re.sub(r"(\w)-[ \t]*\n[ \t]*([a-záéíóúñ])", r"\1\2", texto)   # palabra cortada al final de línea
    texto = re.sub(r"[ \t ]+", " ", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto.strip()


def frases(texto: str):
    plano = re.sub(r"\s*\n\s*", " ", texto)
    for f in FRASE.split(plano):
        f = f.strip()
        if f:
            yield f


def resumen(texto: str, max_chars: int = 300, min_len: int = 50) -> str:
    """Primeras frases con contenido (no títulos sueltos) hasta max_chars."""
    out = ""
    lineas = texto.strip().split("\n")
    k = 0
    while k < min(len(lineas) - 1, 8) and len(lineas[k].strip()) < 70 \
            and not lineas[k].rstrip().endswith((".", "!", "?", ":", "…")):
        k += 1                      # saltar los títulos sueltos del principio
    texto = "\n".join(lineas[k:])
    for f in frases(texto):
        if len(f) < min_len or not re.search(r"[a-záéíóúñ]{3}", f):
            continue
        if sum(c.isupper() for c in f) > len(f) * 0.5:
            continue
        nuevo = (out + " " + f).strip()
        if len(nuevo) > max_chars:
            if not out:
                out = f[: max_chars - 1].rsplit(" ", 1)[0] + "…"
            break
        out = nuevo
        if len(out) > max_chars * 0.6:
            break
    return out


def palabras(texto: str):
    return [w.lower().strip("'’-") for w in PALABRA.findall(texto)]


def detectar_idioma(texto: str) -> str:
    muestra = palabras(texto[:200000])
    es = sum(w in STOP_ES for w in muestra)
    en = sum(w in STOP_EN for w in muestra)
    return "es" if es >= en else "en"


def slug(texto: str, max_len: int = 60) -> str:
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-zA-Z0-9]+", "-", t).strip("-").lower()
    return (t[:max_len].rstrip("-")) or "libro"


def ident(texto: str, max_len: int = 40) -> str:
    return slug(texto, max_len).replace("-", "_") or "idea"


def normal(texto: str) -> str:
    """Forma comparable de un título: minúsculas, sin acentos ni signos."""
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()
