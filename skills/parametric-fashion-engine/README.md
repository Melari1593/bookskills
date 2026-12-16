# Parametric Fashion Engine v0.1
Prototipo funcional de geometría rectangular; no es un motor completo de patronaje Donnanno/Bunka.
Instalar Python 3 y reportlab: `pip install reportlab`.
Desde esta carpeta: `python scripts/pattern.py --hip 100 --waist 75 --length 60 --out output`.
Pruebas: `python -m unittest discover -s tests`.
Cortar dos paneles iguales, unir laterales, formar jareta superior y dobladillo inferior. Seleccionar elástico mediante prueba de ajuste y dejar abertura de inserción. El PDF es de página grande, no mosaico A4. Comprobar cuadrado de 50 mm. Los valores predeterminados son decisiones de prototipo modificables, no reglas de los libros. Validación física y compatibilidad CAD pendientes.
