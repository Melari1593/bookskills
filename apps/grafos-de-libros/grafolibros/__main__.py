"""Uso:
  python -m grafolibros                       abre la aplicación de escritorio
  python -m grafolibros LIBRO... [opciones]   genera los grafos desde la línea de comandos

Opciones:
  --salida CARPETA       carpeta donde guardar los grafos (por defecto «Grafos de libros» en Documentos)
  --ia [MODELO]          usar Claude (por defecto claude-opus-5-5); sin esta opción, modo local sin IA
"""
import argparse
import os
import sys


def main():
    if len(sys.argv) == 1:
        from .app import main as gui
        gui()
        return
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    from .app import CARPETA_DEFECTO
    from .ia import MODELOS, MODELO_POR_DEFECTO
    from .proceso import procesar_libro

    p = argparse.ArgumentParser(prog="grafolibros", description="Genera grafos de conocimiento de libros.")
    p.add_argument("libros", nargs="+", help="archivos o carpetas con libros")
    p.add_argument("--salida", default=CARPETA_DEFECTO)
    p.add_argument("--ia", nargs="?", const=MODELO_POR_DEFECTO, choices=list(MODELOS), default=None)
    a = p.parse_args()
    from .lectores import EXTENSIONES
    rutas = []
    for r in a.libros:
        if os.path.isdir(r):
            rutas += sorted(os.path.join(r, f) for f in os.listdir(r)
                            if os.path.splitext(f)[1].lower() in EXTENSIONES)
        else:
            rutas.append(r)
    ok = sum(bool(procesar_libro(r, a.salida, "ia:" + a.ia if a.ia else "local")) for r in rutas)
    print("\n%d de %d grafos generados en %s" % (ok, len(rutas), a.salida))
    sys.exit(0 if ok == len(rutas) else 1)


if __name__ == "__main__":
    main()
