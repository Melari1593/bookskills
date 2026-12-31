# Agente de medicina interna

Copiloto de consulta para Espacio Clínico · Dra. Karla. Organiza la nota,
busca evidencia con cita y propone un diferencial. **No diagnostica, no
prescribe y no se dirige al paciente.**

Diseño tomado de *La empresa agéntica* (Hodjat y Blondeau, 2026). Patrones
de seguridad de la skill `apoyo-decision-clinica`.

## Estado

| Componente | Estado |
|---|---|
| Módulos deterministas (cálculos, dosis, seudonimización) | Completo y probado |
| Guardián (reglas duras y revisión de salida) | Completo y probado |
| Orquestador con auditoría encadenada | Completo y probado |
| Agentes A1–A4 | Interfaz completa; corre con proveedor simulado |
| Proveedor real (Anthropic) | Adaptador listo; sin probar contra la API |
| Evidencia desde la biblioteca local | Adaptador listo; **falta el índice FTS5** |
| Aplicación web local | Completa y probada (16 pruebas de API) |

El sistema corre de principio a fin sin clave de API, con un proveedor
simulado determinista. Así se pudo probar todo el flujo.

## Ejecutar

### Como aplicación (recomendado)

```bash
cd apps/agente-interna
pip install fastapi uvicorn
python3 -m agente_interna.web
# abra http://127.0.0.1:8787
```

Con el proveedor real y un registro en disco:

```bash
export ANTHROPIC_API_KEY=...
python3 -m agente_interna.web --real --auditoria ./auditoria.jsonl
```

**Escucha solo en 127.0.0.1.** No la exponga a la red sin autenticación:
maneja datos de salud (Ley 1581 de 2012). Si cambia `--host`, la aplicación
lo advierte al arrancar.

La página no carga nada de una CDN, así que el consultorio puede quedarse
sin internet y la interfaz, los cálculos y la validación de dosis siguen
funcionando. Solo el modelo y PubMed necesitan red.

### Como CLI o biblioteca

```bash
python3 -m pytest tests -q          # 100 pruebas
python3 -m agente_interna.cli       # demostración, sin clave de API
```

El proveedor real necesita `ANTHROPIC_API_KEY` en el entorno y el paquete
`anthropic`. La clave nunca se escribe en un archivo del repositorio ni en
el log de auditoría.

## La aplicación

Cuatro vistas:

| Vista | Para qué |
|---|---|
| **Consulta** | Flujo completo. Datos que identifican, signos, nota libre. Devuelve A1 a A4 con sus alertas. |
| **Dosis** | Calculadora renal y validador. El resultado de CrCl pasa solo al validador. |
| **Reglas renales** | Los 100 fármacos de la cola, filtrables por prioridad. |
| **Auditoría** | Verifica la cadena de hash y muestra las últimas entradas. |

Cuatro decisiones de interfaz:

1. **Los datos que identifican van en su propia caja**, con borde marcado y
   la nota de que no salen del equipo. No están mezclados con lo clínico.
2. **Una alerta crítica es un panel que no se cierra**, no una notificación
   emergente. Toma el foco, se anuncia a un lector de pantalla y el
   resultado de los agentes no se dibuja.
3. **Aprobar o rechazar está junto al contenido**, no al final de la página.
   Rechazar exige motivo y el servidor lo valida; no es solo del navegador.
4. **Un campo vacío no se asume normal.** La ayuda de signos vitales lo dice
   y el Guardián emite la alerta de dato faltante.

### La API

| Ruta | Para qué |
|---|---|
| `GET /api/salud` | Proveedor, reglas cargadas, estado de la auditoría |
| `POST /api/calculo/renal` | CrCl, TFGe y TFGe absoluta, con el aviso de que no son intercambiables |
| `POST /api/dosis` | Validación; bloquea si falta la función renal |
| `POST /api/banderas-rojas` | Tamizaje determinista, sin LLM |
| `POST /api/consulta` | Flujo completo |
| `POST /api/aprobacion` | Registra la decisión del profesional |
| `GET /api/auditoria` | Entradas y verificación de la cadena |
| `GET /api/cola-renal` | Los 100 fármacos |

Documentación interactiva en `/api/docs`.

Una consulta bloqueada responde **200, no un error**: un bloqueo clínico es
un resultado válido del sistema, no un fallo de la petición. Hay una prueba
que lo fija.

## Arquitectura

```
Orquestador  (plano de control, auditoría, control humano)
├── paso 0  Seudonimización        privacidad.py   [código]
├── paso 1  Banderas rojas          guardian.py     [código]
├── A1      Estructuración          agentes.py      [LLM]
├── A2      Evidencia con cita      agentes.py      [LLM + RAG]
├── A3      Diferencial × 3         agentes.py      [LLM + concordancia]
├── Guardián Revisión de salida     guardian.py     [código + LLM]
├── A4      Documentación           agentes.py      [LLM]
└── Módulos de código, sin agente:
    calculadoras.py  ·  dosis.py
```

Cada agente tiene un rol y un contexto acotado. El orquestador enruta y
registra; no razona ni redacta, para no volverse un cuello de botella.

## Seis decisiones que valen la pena mirar

1. **El modelo nunca ve identificadores.** `privacidad.py` los sustituye
   antes y los devuelve después (patrón `sly_data`). Si queda alguno, el
   flujo falla en vez de continuar. Hay una prueba que lo verifica sobre
   lo que el proveedor recibió de verdad.

2. **Las banderas rojas corren antes que el LLM.** Con qSOFA ≥ 2, dolor
   torácico con ECG alterado, déficit neurológico agudo o SpO2 < 90 %, el
   flujo se detiene sin gastar una sola llamada al modelo. Probado.

3. **Un dato que falta no se asume normal.** Si faltan signos para
   calcular qSOFA, el Guardián lo dice. No calcula con ceros.

4. **Una cita inventada bloquea el flujo.** Toda cita debe existir en los
   pasajes recuperados. El Guardián la contrasta y, si no está, detiene la
   consulta.

5. **El contrato de dosis es compartido.** La regla de pregabalina existe
   dos veces: en TypeScript, en la skill, y en Python, aquí. Las dos
   ejecutan los mismos casos de `fixtures/casos-dosis.json`. Si alguien
   cambia un umbral en un solo lado, la prueba de contrato falla.

6. **La auditoría está encadenada por hash.** Cada entrada lleva el hash
   de la anterior. `verificar()` detecta tanto una alteración como el
   borrado de una entrada. El registro guarda seudónimos, decisiones,
   fuentes y conteos; nunca identificadores ni claves.

## Control humano

| Paso | Quién decide |
|---|---|
| Estructuración, evidencia, cálculos | Sistema; la médica revisa (sobre el ciclo) |
| Diferencial, documentación | La médica aprueba antes de seguir (en el ciclo) |
| Diagnóstico final, prescripción, órdenes | **Solo la médica.** El sistema no actúa |

Está en `CONTROL_POR_PASO`, con una prueba que verifica que prescripción y
diagnóstico final siguen en `SOLO_HUMANO`.

## Lo que falta

1. **Índice de la biblioteca.** `BibliotecaLocal` llama al script de la
   skill `rag-biblioteca-medica`, pero el índice FTS5 hay que construirlo
   con los libros. Sin índice, el adaptador lo reporta; no inventa.
2. **Conector de PubMed** como segunda fuente de `Evidencia`.
3. **Prueba contra la API real.** El adaptador de Anthropic está escrito
   pero no se ha ejecutado.
4. **Conjunto de evaluación retrospectivo** con los 50 casos cerrados y
   diagnóstico conocido (fase 1 del piloto).

## Límites

- Apoya la decisión clínica. No la reemplaza.
- Las escalas (qSOFA, NEWS2, CHA₂DS₂-VA) están implementadas según su
  publicación original. NEWS2 usa la escala 1 de SpO2; no aplica a
  pacientes con meta de 88 a 92 %.
- Normas que aplican en Colombia: Ley 1581 de 2012, Resolución 1995 de
  1999, Ley 2015 de 2020 y Decreto 4725 de 2005. Ninguna revisión legal
  se ha hecho sobre este código.
