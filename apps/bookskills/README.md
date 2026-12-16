# Bookskills Knowledge Engine v0.2.0

Desde la raíz del repositorio ejecuta `python -m http.server 8000` y abre `http://localhost:8000/apps/bookskills/`. El grafo SVG carga el JSON, permite filtrar y seleccionar nodos. La búsqueda es textual.

Regenera con `python apps/bookskills/generate.py` y valida con `python apps/bookskills/validate.py`. GitHub Actions sincroniza cambios en SKILL.md en main; requiere permiso de escritura. Nuevas skills quedan sin clasificar hasta editar su categoría en el índice. Relaciones inferidas, no dependencias.

## Changelog
- 0.2.0: grafo SVG, generador y sincronización CI.
- 0.1.0: catálogo, orquestador y validador.
