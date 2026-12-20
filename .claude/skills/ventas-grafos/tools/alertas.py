"""Alertas de actualización (verificadas el 2026-11-23) para los tres grafos de ventas.

Cada alerta va en el campo `caution` de un capítulo, sección o ítem.
Uso: python alertas.py  -> escribe references/<libro>.json y alertas.json
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# Fuente por defecto: los JSON de references/. Se puede cambiar con
# python alertas.py gitomer=ruta/grafo.json
SRC = {b: os.path.join(ROOT, "references", f"{b}.json") for b in ("gitomer", "mendoza", "ai_edge")}

LEY2300 = ("Colombia, Ley 2300 de 2023: las llamadas y los mensajes comerciales o publicitarios "
           "(SMS, WhatsApp y otras apps, email, teléfono) solo van de lunes a viernes de 7:00 a 19:00 "
           "y sábados de 8:00 a 15:00, nunca domingos ni festivos. Antes de contactar, consulta el "
           "Registro de Números Excluidos (RNE) de la CRC. Vigila la SIC.")
HABEAS = ("Colombia, Ley 1581 de 2012: para usar datos personales con fines de marketing necesitas "
          "autorización previa, expresa e informada y una política de tratamiento. La SIC puede multar "
          "hasta 2.000 SMLMV.")
SIC_IA = ("Colombia, Circular Externa 002 de 2024 de la SIC: si una herramienta de IA trata datos "
          "personales, el uso debe ser idóneo, necesario, razonable y proporcional. No pegues datos "
          "de prospectos o clientes en una IA sin base legal ni acuerdo de tratamiento.")

ALERTS = {
    "gitomer": {
        "sec": {
            "2.1": "Hoy la investigación previa incluye LinkedIn, el sitio y las redes de la empresa y resúmenes con IA. Verifica todo lo que te dé una IA (ver The AI Edge, cap. 10). En Colombia, los datos de registro mercantil están en el RUES.",
            "4.4": "La cifra de que 30–40 % de los clientes compra por precio y 60–70 % por valor es una afirmación del autor, sin fuente.",
            "6.4": "La táctica de dejar medio mensaje y fingir que se cortó la llamada es engañosa; no la uses. " + LEY2300,
            "9.3": "No copies el mensaje de voz que pide dejar el número de la tarjeta American Express: hoy se parece a un intento de fraude. En Colombia, WhatsApp pesa más que el buzón de voz; aplica igual la Ley 2300.",
            "11.2": "Colombia, Ley 1480 de 2011 (arts. 29–30): lo que anuncia la publicidad obliga al anunciante y la publicidad engañosa se sanciona. Un testimonio debe ser real y verificable; no lo edites para cambiar su sentido ni lo generes con IA.",
            "11.3": "El libro habla de video en VCR. Hoy el testimonio en video es un clip corto para redes, web o WhatsApp, grabado incluso con el celular del cliente, con su autorización de uso de imagen.",
        },
        "item": {
            "face_to_face": LEY2300,
            "sell_appointment": LEY2300,
        },
        "res": {
            "T4": "Los RedBits de 2004 ya no aparecen en gitomer.com. El sitio ofrece hoy el boletín Sales Caffeine, la Learning Academy y una sección de recursos gratuitos (Freesources).",
        },
    },
    "mendoza": {
        "sec": {
            "I.3": HABEAS + " La SIC publicó orientaciones sobre datos para publicidad y marketing (Circular Externa 006 de 2022). El libro cita el RGPD europeo y la ley española, que no aplican en Colombia salvo que vendas a la UE.",
            "2.1": "El libro anticipa que la mitad del retail europeo sería online en 2020; no ocurrió. En Colombia, las ventas en línea de 2025 sumaron $145,4 billones en 684,6 millones de transacciones (CCCE), y en el primer trimestre de 2025 el e-commerce fue cerca del 2,2 % del comercio minorista (DANE).",
            "3.1": "Desde 2024 Google muestra resúmenes con IA (AI Overviews). Ahrefs midió en diciembre de 2025 un CTR 58 % menor para la primera posición cuando aparece uno. Busca también que la IA te cite (GEO), no solo estar primero.",
            "4.2": "En abril de 2025 Google decidió mantener las cookies de terceros en Chrome y no lanzar un aviso nuevo para rechazarlas. Safari y Firefox las bloquean por defecto, así que los datos propios (first-party) siguen siendo más fiables.",
            "4.6": "Universal Analytics dejó de funcionar en julio de 2024 y su historial se borró: hoy se usa GA4.",
            "6.3": HABEAS + " " + LEY2300,
            "6.4": LEY2300,
            "6.5": "Colombia, Ley 1480 de 2011, art. 33: los términos de una promoción obligan a quien la hace, y debes informar las condiciones de tiempo, modo y lugar.",
            "11.1": "Twitter hoy se llama X. En Colombia, WhatsApp Business es un canal central de venta: desde el 1 de julio de 2025 Meta cobra por cada plantilla entregada (las de marketing son las más caras), en lugar de por conversación. Verifica la tarifa vigente en Meta antes de presupuestar.",
            "11.3": "La SIC publicó en 2020 una Guía de buenas prácticas en la publicidad a través de influenciadores. No es obligatoria, pero el Estatuto del Consumidor sí aplica: el influenciador debe dejar claro cuándo un contenido es publicidad pagada.",
            "12.7": SIC_IA + " La política nacional de IA es el CONPES 4144 (febrero de 2025).",
            "M.1": "En la lista de herramientas, Alexa.com cerró el 1 de mayo de 2022 y Universal Analytics en julio de 2024 (hoy GA4).",
        },
        "item": {
            "rgpd": HABEAS,
            "emailing": HABEAS + " " + LEY2300,
            "analitica_web": "Hoy es Google Analytics 4 (GA4); Universal Analytics se apagó en julio de 2024.",
        },
        "res": {
            "R1": "Lista de 2019: Alexa.com cerró en mayo de 2022 y Universal Analytics en julio de 2024. Revisa cada herramienta antes de recomendarla.",
        },
    },
    "ai_edge": {
        "sec": {
            "6.1": "El caso es Mata v. Avianca (Nueva York): en junio de 2023 el juez multó con US$5.000 a los abogados y a su firma por citar casos inventados por ChatGPT y defenderlos después. Avianca es la aerolínea colombiana demandada.",
            "9.1": "Desde 2025 la IA de ventas pasó de asistentes a agentes que ejecutan tareas solos. Salesforce (State of Sales 2026, encuesta de agosto–septiembre de 2025, 4.050 profesionales): 87 % de las organizaciones de ventas usa IA y 54 % de los vendedores ya usó agentes. Es una encuesta de un proveedor de CRM.",
            "19.2": "En la Unión Europea, desde el 2 de agosto de 2026, el art. 50 del AI Act obliga a avisar que una persona habla con una IA, salvo que sea obvio. Colombia no tiene esa regla, pero avisarlo protege la confianza que el libro defiende.",
            "24.1": LEY2300,
            "25.1": "Los agentes de IA ya pueden prospectar las 24 horas. Las reglas para robots del cap. 10 aplican igual, y en Colombia también los horarios de la Ley 2300 y el RNE.",
            "26.3": LEY2300 + " Ajusta cadencia y espaciado a esas franjas.",
            "27.3": SIC_IA,
            "27.4": SIC_IA,
            "33.3": SIC_IA,
            "39.1": "No subas contratos con datos confidenciales a una IA sin acuerdo de confidencialidad o de tratamiento de datos. La revisión con IA no reemplaza al abogado. " + SIC_IA,
        },
        "item": {
            "hallucination": "Caso real: Mata v. Avianca (2023), multa de US$5.000 por citar casos inventados por ChatGPT.",
            "sync_async": LEY2300,
            "intent": SIC_IA,
            "lead_scoring": SIC_IA,
            "research_prompts": SIC_IA,
        },
        "res": {},
    },
}


def apply(book):
    g = json.load(open(SRC[book], encoding="utf-8"))
    a = ALERTS[book]
    seen = set()
    for ch in g["chapters"]:
        for s in ch.get("sections", []):
            if s["num"] in a["sec"]:
                s["caution"] = a["sec"][s["num"]]; seen.add(("sec", s["num"]))
    for iid, txt in a["item"].items():
        assert iid in g["items"], (book, iid)
        g["items"][iid]["caution"] = txt; seen.add(("item", iid))
    for r in g.get("resources", []):
        if r["id"] in a["res"]:
            r["summary"] = a["res"][r["id"]]; seen.add(("res", r["id"]))
    missing = {("sec", k) for k in a["sec"]} - seen
    assert not missing, (book, missing)
    tag = " · Alertas de actualización y notas de Colombia, verificadas el 23-11-2026"
    if tag not in g["meta"].get("subtitle", ""):
        g["meta"]["subtitle"] = g["meta"].get("subtitle", "") + tag
    os.makedirs(os.path.join(ROOT, "references"), exist_ok=True)
    out = os.path.join(ROOT, "references", f"{book}.json")
    json.dump(g, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return sum(len(v) for v in a.values())


if __name__ == "__main__":
    import sys
    for arg in sys.argv[1:]:
        k, _, v = arg.partition("=")
        if k in SRC and v:
            SRC[k] = v
    for b in SRC:
        print(b, apply(b), "alertas")
    json.dump(ALERTS, open(os.path.join(ROOT, "references", "alertas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
