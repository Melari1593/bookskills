# Grafos de libros

Aplicación de escritorio que convierte libros en grafos de conocimiento interactivos, con el mismo formato que los de `bookskills/grafos`: un HTML con buscador, tres vistas (capítulos, conceptos y completo) y trazado de prerrequisitos, más el JSON de datos, CSV de nodos y aristas, GraphML (Gephi, Cytoscape, networkx) y un README por libro.

## Formatos

| Formato | Cómo se lee |
|---|---|
| PDF | PyMuPDF; capítulos y secciones desde el índice (marcadores) del PDF; quita cabeceras y pies de página repetidos |
| EPUB | índice `nav` (EPUB 3) o `toc.ncx` (EPUB 2); si no hay, los encabezados h1–h3 |
| DOCX | estilos de título (Título 1/2/3, Heading 1/2/3) |
| Markdown, TXT | encabezados `#`, `##`, `###` |
| HTML | encabezados h1–h3 |
| MOBI, AZW, AZW3, RTF, ODT, FB2, DJVU, DOC… | se convierten a EPUB con Calibre (`ebook-convert`), que debe estar instalado |

Si un libro no tiene índice, la app busca títulos del tipo «Capítulo 3» / «Chapter 3» con numeración creciente; si tampoco los hay, lo divide en fragmentos. Los PDF escaneados sin capa de texto (sin OCR) no se pueden leer. El botón **Ver estructura** muestra los capítulos detectados antes de generar.

## Dos modos

- **Local, sin IA**: gratis y sin conexión. Toma la estructura del índice, elige como conceptos los términos que destacan en cada capítulo frente al resto del libro (TF-IDF), resume con las primeras frases del texto y deduce prerrequisitos de qué capítulos retoman conceptos anteriores. Sirve para tener un mapa rápido.
- **Con Claude**: una llamada por capítulo (resumen, secciones e ideas clave con su fórmula o esquema) y una llamada final que agrupa los capítulos en bloques y decide los prerrequisitos. Todo en español aunque el libro esté en otro idioma. Usa la API de Anthropic y se cobra a tu cuenta; el registro muestra el coste estimado antes de empezar y el real al terminar (orientativo: un libro de 300 páginas cuesta del orden de 1 US$ con Opus 5.5, la mitad con Sonnet 5.5 y unos céntimos con Haiku 5.5). Credenciales: `ant auth login`, o la variable `ANTHROPIC_API_KEY`, o pega la clave en la ventana (no se guarda).

## Uso

Ejecutable: `GrafosDeLibros.exe` (un solo archivo, no necesita Python), en [Releases](https://github.com/Melari1593/bookskills/releases) o en `dist\` tras construirlo.

Desde el código:

```powershell
.venv\Scripts\python.exe -m grafolibros
```

Sin argumentos abre la ventana. Con argumentos funciona en línea de comandos:

```powershell
.venv\Scripts\python.exe -m grafolibros "C:\ruta\libro.pdf" "C:\ruta\carpeta" --salida "C:\Grafos" --ia claude-sonnet-5-5
```

Sin `--ia` usa el modo local. Cada libro genera `SALIDA\<titulo>\` con `grafo_<titulo>.html`, `grafo_<titulo>.json`, `grafo_nodes.csv`, `grafo_edges.csv`, `grafo.graphml` y `README.md`. Para subirlo a bookskills, copia esa carpeta a [`grafos/`](../../grafos/).

## Construir el ejecutable

```powershell
.\construir_exe.ps1
```

Con el Python de Anaconda hay que tener `C:\Users\<usuario>\anaconda3\Library\bin` en el `PATH` al crear el entorno y al construir, porque ahí están las DLL de SSL.

## Estructura

- `grafolibros/lectores.py`: lectura de cada formato y detección de capítulos, secciones y partes.
- `grafolibros/local.py`: grafo sin IA.
- `grafolibros/ia.py`: grafo con Claude (salida JSON validada por esquema, reintentos y respaldo del servidor si un filtro rechaza un fragmento).
- `grafolibros/exportar.py`: HTML, JSON, CSV, GraphML y README.
- `grafolibros/plantilla.html`: visor D3 de los grafos de bookskills (carga D3 desde cdnjs, así que el HTML necesita conexión para dibujarse).
- `grafolibros/app.py`: ventana (Tkinter). `grafolibros/__main__.py`: línea de comandos.
