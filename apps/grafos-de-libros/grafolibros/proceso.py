"""Procesa un libro de principio a fin: leer, generar el grafo y escribir los archivos."""
import os
import time

from .exportar import escribir
from .lectores import leer_seguro, resumen_estructura


def procesar_libro(ruta, salida, modo="local", clave=None, registro=print,
                   progreso=lambda a, b: None, cancelado=lambda: False):
    """modo: "local" o "ia:<modelo>". Devuelve el dict de rutas escritas, o None si falla."""
    t0 = time.time()
    registro("\n▶ %s" % os.path.basename(ruta))
    libro = leer_seguro(ruta, registro)
    if not libro:
        return None
    registro("  «%s»%s — %s" % (libro.titulo, (" de " + libro.autor) if libro.autor else "",
                                 resumen_estructura(libro)))
    progreso(0, 1)
    try:
        if modo.startswith("ia:"):
            from .ia import ErrorIA, generar_ia
            try:
                grafo = generar_ia(libro, modelo=modo.split(":", 1)[1], clave=clave, registro=registro,
                                   progreso=progreso, cancelado=cancelado)
            except ErrorIA as e:
                registro("  ✗ %s" % e)
                return None
        else:
            from .local import generar_local
            grafo = generar_local(libro, registro=registro, cancelado=cancelado)
    except InterruptedError:
        registro("  Cancelado.")
        return None
    rutas = escribir(grafo, libro, salida, modo)
    registro("  ✓ Grafo listo en %.0f s: %s" % (time.time() - t0, rutas["html"]))
    return rutas
