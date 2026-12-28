# Phytotherapy Academy v0.5 — Virtual Extraction & Formulation Laboratory
28 de diciembre de 2026 · M03, semanas 5–6 · uso docente offline

## Cómo usar el laboratorio
Abre `lab.html` en un navegador moderno. El archivo contiene todas las semillas, cálculos, casos, fuentes y grafo; no envía datos. Los enlaces a fuentes y a los visores previos son externos o requieren el ZIP descomprimido. No es una guía de extracción, una formulación real ni un método analítico validado.

| Práctica | Semana | Trabajo y entregable |
|---|---|---|
| Formas galénicas | 5 | Comparar infusión, decocción, maceración, extractos hidroalcohólicos y oleosos, extracto seco y aceite esencial; registrar parte, medio, proceso y estado físico sin fijar parámetros operativos. |
| Balance y DER | 5 | Lote A: 100 g secos → 20 g de extracto seco genuino → agregar 5 g de excipiente sin marcador → 25 g de mezcla. Dibuja el balance y separa extracción de formulación. Ejercicio equivalente al ejemplo 20 g → 4 g de v0.1. |
| Marcador y formulación | 5 | Comparar concentración, masa y recuperación; documentar las bases (masa tal como se recibe), cambiar excipiente y explicar la diferencia. |
| TLC, HPLC | 6 | Calcular Rf, ajustar recta y reconocer valores fuera del rango; interpretar la huella y explicar selectividad, exactitud, precisión, LOD, LOQ, aptitud del sistema y por qué R² aislado no valida el método. |
| Estabilidad y CoA | 6 | Comparar lecturas sintéticas, revisar certificados A–C y completar una ficha de brechas. No asumir que un documento existente prueba cumplimiento. |
| Comparabilidad | 6 | Contrastar lotes A/B, ambos de un mismo taxón ficticio; identificar por qué coincidencia de rendimiento no permite transferir una afirmación del atlas. |

## Modelo y límites
- DER genuino (EMA Q&A, 2023): masa de partida tal como se usa / masa de extracto genuino tal como se obtiene, sin excipiente posterior. En el modelo seco/seco coincide con el DER seco. En A/B se mantiene rendimiento seco 20 %, pero DER genuino cambia de 5:1 a 2,5:1. Nunca convertir a dosis.
- Rendimiento seco = 100 × sólidos del extracto / sólidos de la materia prima. Se asume agua como único volátil, sin adición de sólidos durante extracción y excipiente después. No modela pérdidas de solvente, reacciones químicas, cinéticas ni extracción real.
- Relación solvente/materia prima = volumen inicial declarado / masa de materia tal como se recibe; no es una recomendación de proporción ni equivale a DER.
- Marcador en mg/g de materia tal como se recibe: masa inicial = concentración inicial × masa inicial; masa recuperada = concentración del extracto × masa de extracto genuino. Recuperación aparente = masa recuperada / masa inicial × 100; >100 % requiere revisar datos, método y supuestos. Falta de concentración inicial o cero devuelve «no evaluada». Concentración en mezcla se calcula suponiendo excipiente sin marcador. No representa potencia.
- HPLC: mínimos cuadrados con cinco puntos ficticios (x: 0, 10, 20, 30, 40 mg/L; y: 10, 210, 410, 610, 810 u.a.). Recta y=20x+10, R²=1 por construcción. Interpolar solo dentro del intervalo; factor de dilución ≥1. No hay cromatogramas, recuperación analítica, precisión, selectividad, robustez ni validación real.
- TLC: Rf = distancia mancha/frente de solvente desde origen común. HPTLC mejora control de separación/detección respecto a métodos menos estandarizados, pero requiere validación. LC-MS y GC-MS son opciones de caracterización instrumental según analito, volatilidad y matriz; no se simulan espectros ni identificación estructural real. Ningún Rf o tiempo de retención aislado demuestra identidad.
- Estabilidad: 100 × lectura final/inicial, en la misma base y método hipotético; no estima vida útil, especificaciones, almacenamiento seguro ni eficacia. La hoja de dossier registra documentación; incluso 9/9 no autoriza liberación. Los tres certificados son ficticios y no contienen resultados analíticos reales ni límites regulatorios.

## Actividades y evaluación
Ocho ejercicios con solución desplegable en HTML; 3 lotes, 3 certificados y 9 controles. Entrega una ficha de proceso, diagrama de balance (materia prima → extracto genuino → mezcla), tabla de comparabilidad, ficha CoA y reflexión sobre extrapolación. Rúbrica orientativa (20 puntos): 5 balance y bases correctas; 5 marcador y cromatografía; 5 trazabilidad y brechas de calidad; 5 distinción evidencia/resultado simulado y límites. No se registra progreso ni datos personales.

## Reproducibilidad
```sh
python data/build_lab.py
python lab.py validate
python lab.py lots
python lab.py build
python -m unittest discover -s tests -p 'test_*.py'
node tests/lab_ui.cjs
node tests/safety_ui.cjs
```
El grafo JSON/GraphML añade relaciones docentes a la capa v0.4 preservándola; `data/lab_results.csv` almacena resultados calculados de los tres lotes; `data/lab.json` incluye datos, fuentes y casos. Los controles no tienen umbrales reales. `data/plantilla_dossier.csv` es un formato en blanco para práctica documental. Todos los números son inventados, no mediciones de menta o jengibre. No se conectan lotes ficticios a afirmaciones clínicas ni a reglas de seguridad como si hubieran sido evaluados.

## Referencias metodológicas
Se consultaron siete fuentes institucionales (enlaces y alcance en el visor y `data/lab.json`): EMA, OMS y FDA. No constituyen una auditoría normativa colombiana; los criterios aplicables deben confirmarse para producto, categoría, jurisdicción y fecha. Para v0.6: medicina tradicional y farmacología de redes, con evidencia separada.
