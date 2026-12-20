---
name: "ventas-grafos"
description: "Grafos de Gitomer, Mendoza y The AI Edge más fuentes de bookskills (Cialdini, diseño de servicios de salud, validación de precios), con alertas 2026 y normas de Colombia. Úsala para consultar, comparar o armar un plan de ventas."
---

<!-- argument-hint: [tema, sección, idea o negocio] -->

# Grafos de ventas: tres libros, actualizados a 2026

Mapa conjunto de tres libros de ventas en español, con alertas de actualización y notas de Colombia verificadas el 23-11-2026:

| Libro | Contenido del grafo | Alertas | Mapa publicado |
|---|---|---|---|
| *The Little Red Book of Selling* (Jeffrey Gitomer, 2004) | 15 capítulos, 59 secciones, 50 ideas, 4 herramientas | 9 | https://claude.ai/artifact/Ahs6Y6HALPbwrHcF4ESAd1 |
| *Las 12 únicas maneras de captar clientes* (Mónica Mendoza Castillo, Planeta, 2019) | 17 capítulos, 54 secciones con página impresa, 52 conceptos, 3 recursos | 16 | https://claude.ai/artifact/G6ciah1YtXcM7wknQXqeDz |
| *The AI Edge* (Jeb Blount y Anthony Iannarino, Wiley, 2024) | 42 capítulos en 7 partes, 118 secciones, 70 ideas, 13 grupos de ejercicios | 15 | https://claude.ai/artifact/LyzyBvit7HJY73FBeXDPuB |

Usa esta skill también cuando pregunten por prospección, citas, preguntas de descubrimiento, testimonios, objeciones, WhatsApp comercial, IA en ventas, persuasión, validación de precios o diseño de servicios de salud, aunque no nombren los libros.

## Archivos

Los archivos van en el repositorio GitHub `Melari1593/bookskills`, carpeta `.claude/skills/ventas-grafos/`. Si no están en la sesión, clona o lee el repositorio.

| Archivo | Contenido |
|---|---|
| `references/gitomer.json`, `mendoza.json`, `ai_edge.json` | Capítulos, secciones, ideas (`title`, `formula`, `summary`, `caution`) y prerrequisitos |
| `references/alertas.json` | Texto de cada alerta, por libro y por nodo |
| `assets/grafo_<libro>.html` | Mapa interactivo con buscador, vistas, «Trazar prerrequisitos» y recuadro «Actualización 2026» |
| `scripts/ruta.py` | Busca un término en los tres libros, traza las secciones previas e imprime las alertas |
| `tools/` | Plantilla con el campo `caution`, `build_graph.py`, `validate_graph.py` y `alertas.py` |

Si el repositorio no está disponible, usa los mapas publicados y las tablas de esta página. Dilo en la respuesta.

## Consultar

1. Ejecuta `python scripts/ruta.py "término"`. Acepta un tema (`testimonio`), una sección (`26.2`), un capítulo o un id de idea (`seven_elements`). Para un solo libro, agrega `--libro gitomer|mendoza|ai_edge`.
2. Antes de explicar una relación, lee el `summary` de los nodos en el JSON. Un arco `A → B` significa que B es antecedente de A. Los arcos son una interpretación pedagógica, no una cita de los autores.
3. Entrega la ruta de lectura en el orden del libro.
4. Si la respuesta toca normas, cifras, herramientas o canales, incluye las alertas que imprime `ruta.py`.
5. `formula` y `summary` dicen lo que dice el libro. La actualización va solo en `caution`. Cuando cites una cifra o una herramienta del libro, da también su alerta.
6. Para modificar un grafo, edita el JSON y regenera el HTML con `python tools/build_graph.py references/<libro>.json assets/grafo_<libro>.html`.

## Concordancia entre libros

| Tema | Gitomer | Mendoza | The AI Edge |
|---|---|---|---|
| Por qué compran y confianza | 0.1, 4.5 | II.1 (valor percibido) | 4.2, 19 |
| Investigar antes de la visita | 2.1 | I.2 | 33 |
| Marca personal y contenido | 3 | 3.2, 11 | 29 |
| Networking | 5 | 10 | 29.2 (familiaridad) |
| Prospección y citas | 6 | 1.2, 6 | 23–28 |
| Preguntas y descubrimiento | 7 | — | 31–34 |
| Diferenciación | 9 | II.1, 12 | 28 |
| Riesgo y objeciones | 10 | — | 35 |
| Prueba social | 11 | 9.2 (referidos) | 38 |
| Decisor, propuesta y cierre | 6.3 | — | 30, 36, 37 |
| Medición y CRM | — | M.1 | 40 |
| Fidelización | 4.5 | F.1 | 40 |
| Mentalidad y tiempo | 1, 12, 12.5 | I.4 | 11–17 |
| IA | — | 12.7 | Todo el libro |

Desacuerdos que debes señalar:

- **Llamada en frío.** Gitomer la llama pérdida de tiempo y prefiere networking. *The AI Edge* pone la prospección síncrona (teléfono, en persona) como el camino más corto. Mendoza la presenta como una opción dura entre doce.
- **Automatización.** *The AI Edge* advierte contra el vendedor que solo usa canales asíncronos. Mendoza trata el e-mailing y el marketing directo como canales válidos. Recomienda mezclar canales y respetar la Ley 2300.
- **Profesional o amigable.** Gitomer dice que el vendedor amigable y con humor gana al «profesional». Los otros dos no tratan el humor.

## Fuentes complementarias (repositorio bookskills)

Seis grafos del repositorio `Melari1593/bookskills`, carpeta `grafos/`, completan los tres libros. Revisados el 17-12-2026.

| Grafo (carpeta en `grafos/`) | Úsalo para | Nodos clave | Calidad |
|---|---|---|---|
| `hbr-10-must-reads` (*HBR's 10 Must Reads*, 2023) | Persuasión ética | Cap. 2, Cialdini: simpatía, reciprocidad, prueba social, consistencia, autoridad y escasez | Curado |
| `unprepared-to-entrepreneur` (Barlow, 2021) | Embudo, networking y pitch | Cap. 4: embudo de marketing con CRM. Cap. 5: regla 3-2-1. Cap. 10: cinco tipos de pitch | Curado |
| `mario-a-pfannstiel-christoph-rasche-service-design-and-servi` (Springer, 2019) | Diseñar servicios de salud centrados en el paciente | Nodo cap. 5 (pág. 57): mejorar pasos pequeños, como agendar, aumenta la adherencia. Nodo cap. 11 (pág. 153): mapas de viaje y blueprints de servicio | Automático |
| `testing-business-ideas` | Validar oferta y precio antes de lanzar | Entrevista de cliente (trabajos, dolores, ganancias y disposición a pagar), carta de intención, campaña de email | Automático |
| `starting-a-business-quickstart-guide` (Colwell) | Posicionar el precio y segmentar | Matriz precio/calidad, B2C frente a B2B, avatar de cliente, diferenciación enfocada | Automático |
| `the-business-book` (DK) | Nicho y diferenciación | Nicho, propuesta única de venta, diferenciación, costos de cambio | Automático |

Concordancia con los tres libros principales:

| Tema | Complemento |
|---|---|
| Por qué compran | Cialdini (simpatía, autoridad); Pfannstiel (valor centrado en el paciente) |
| Precio | *Testing Business Ideas* (disposición a pagar); Colwell (matriz precio/calidad) |
| Diferenciación | DK (propuesta única, nicho); Colwell (diferenciación enfocada) |
| Networking y pitch | Barlow (regla 3-2-1, cinco tipos de pitch) |
| Prueba social | Cialdini (prueba social y consistencia) |
| Servicio y fidelización | Pfannstiel (mapa de viaje, blueprint); DK (costos de cambio) |

Reglas para estas fuentes:

1. Si el subtítulo del grafo dice «generado sin IA a partir del texto», el grafo es automático. Sus resúmenes son frases sueltas del libro. Lee el `summary` en el JSON antes de citarlo.
2. Los grafos automáticos numeran los capítulos contando prefacio y créditos. Cita «nodo cap. N del grafo», no el número del índice del libro. Da la página solo si el nodo la trae.
3. Para buscar en estos grafos, usa `grep` o un script sobre `grafos/<carpeta>/grafo_*.json` (claves `chapters`, `items` y `requires`). `scripts/ruta.py` solo cubre los tres libros principales.
4. *Buyology* (Lindstrom, carpeta `buyology-verdades-y-mentiras-de-por-que-compramos-spanish-ed`) trata neuromarketing. Sus estudios con resonancia magnética no se publicaron en revistas revisadas por pares. Úsalo solo como ilustración, nunca como evidencia.
5. Usa a Cialdini para persuadir sin engañar. No inventes escasez ni urgencia: la Ley 1480 sanciona la publicidad engañosa.

## Alertas (resumen)

Verificadas el 23-11-2026. El texto completo está en `alertas.json` y en cada mapa.

| Libro | Nodo | Alerta |
|---|---|---|
| Gitomer | 2.1 | Investigar hoy incluye LinkedIn, redes e IA verificada. En Colombia, RUES para datos mercantiles. |
| Gitomer | 4.4 | El 30–40 % que compra por precio es una cifra del autor, sin fuente. |
| Gitomer | 6.4, 9.3 | No uses el «medio mensaje» ni el buzón que pide la tarjeta American Express. Aplica la Ley 2300. |
| Gitomer | 11.2, 11.3 | Testimonios reales y verificables (Ley 1480, arts. 29–30). Video corto con autorización de imagen. |
| Gitomer | T4 | Los RedBits ya no existen; hoy hay Sales Caffeine, Learning Academy y Freesources. |
| Mendoza | I.3, 6.3 | Colombia aplica la Ley 1581 de 2012, no el RGPD. Autorización previa, expresa e informada. |
| Mendoza | 2.1 | La mitad del retail europeo online en 2020 no ocurrió. Colombia 2025: $145,4 billones en ventas en línea (CCCE). |
| Mendoza | 3.1 | Con AI Overviews, el CTR de la posición 1 cae 58 % (Ahrefs, dic. 2025). Optimiza también para citas de IA. |
| Mendoza | 4.2 | Chrome mantuvo las cookies de terceros (abril de 2025); Safari y Firefox las bloquean. |
| Mendoza | 4.6, M.1, R1 | Universal Analytics se apagó en julio de 2024 (hoy GA4). Alexa.com cerró en mayo de 2022. |
| Mendoza | 6.4 | Telemarketing: horarios de la Ley 2300 y consulta del RNE. |
| Mendoza | 6.5 | Promociones: Ley 1480, art. 33 (tiempo, modo y lugar). |
| Mendoza | 11.1 | Twitter es X. WhatsApp Business cobra por plantilla desde el 1 de julio de 2025. |
| Mendoza | 11.3 | Guía de la SIC sobre influenciadores (2020): no obligatoria, pero aplica el Estatuto del Consumidor. |
| Mendoza | 12.7 | Circular SIC 002 de 2024 y CONPES 4144 de 2025. |
| AI Edge | 6.1 | Mata v. Avianca: multa de US$5.000 en junio de 2023. |
| AI Edge | 9.1 | Ya hay agentes de IA: 87 % de organizaciones usa IA y 54 % de vendedores usó agentes (Salesforce 2026; encuesta de proveedor). |
| AI Edge | 19.2 | UE, AI Act art. 50, desde el 2 de agosto de 2026: avisar cuando alguien habla con una IA. |
| AI Edge | 24.1, 25.1, 26.3 | Cadencias y agentes dentro de los horarios de la Ley 2300, con consulta del RNE. |
| AI Edge | 27.3, 27.4, 33.3, 39.1 | Datos de prospectos en IA: Circular SIC 002 de 2024. No subas datos personales ni contratos sin base legal. |

## Normas de Colombia que aplican siempre

1. **Ley 2300 de 2023 («Dejen de fregar»).** Para contactos comerciales o publicitarios por SMS, apps de mensajería, email o teléfono: lunes a viernes de 7:00 a 19:00, sábados de 8:00 a 15:00. No contactes domingos ni festivos.
2. **Registro de Números Excluidos (RNE) de la CRC.** Consúltalo antes de enviar mensajes comerciales.
3. **Ley 1581 de 2012.** Pide autorización previa, expresa e informada. Publica una política de tratamiento de datos.
4. **Circular Externa 002 de 2024 de la SIC.** Si usas IA con datos personales, el uso debe ser idóneo, necesario, razonable y proporcional.
5. **Ley 1480 de 2011.** La publicidad obliga al anunciante. Las promociones informan tiempo, modo y lugar.

Esto es información general, no asesoría legal. Para un caso concreto, recomienda consultar a un abogado. Si han pasado más de seis meses desde la verificación, busca de nuevo la norma y di la fecha.

## Aplicar a un negocio

Cuando pidan un plan de ventas, un guion o una estrategia para un negocio concreto:

1. **Pregunta los datos que falten.** Qué vende, a quién (empresa o consumidor), ciudad, ticket promedio, canales actuales, presupuesto, quién vende y qué ya funcionó. Si hay memoria del negocio, úsala y pregunta solo lo que falte.
2. **Define por qué compran.** Usa Gitomer 0.1, la ventaja competitiva de Mendoza (II.1: diferente, difícil de copiar y valorada) y el ICP de *The AI Edge* (27.2). Si el negocio es un servicio de salud, dibuja el viaje del paciente (Pfannstiel, nodo cap. 11) y marca los pasos pequeños que más fricción causan (nodo cap. 5).
3. **Valida el precio.** Antes de fijarlo, haz de 5 a 10 entrevistas sobre disposición a pagar o pide cartas de intención (*Testing Business Ideas*). Ubica el precio en la matriz precio/calidad frente a la competencia (Colwell).
3. **Elige 2 a 5 maneras de captar.** Usa la caja de herramientas de Mendoza (II.4) y la matriz de Ansoff (II.3). Justifica cada una por target y presupuesto.
4. **Diseña la prospección.** Usa los siete elementos de *The AI Edge* (26.2). Mezcla canales síncronos y asíncronos. Pon la cadencia dentro de la Ley 2300 y agrega la consulta del RNE.
5. **Escribe los mensajes y las preguntas.** Usa preguntas poderosas (Gitomer 7.2) y tipos de preguntas de descubrimiento (*The AI Edge* 34.3). Si usas IA para redactar, aplica las reglas para robots (10.1) y edita para que suene humano (22.2).
6. **Prepara la prueba y el cierre.** Testimonios reales (Gitomer 11), removedores de riesgo (Gitomer 10.2) y prevención de objeciones (*The AI Edge* 35). Revisa cada mensaje con los seis principios de Cialdini (HBR, cap. 2), sin escasez ni urgencia falsas.
7. **Mide y fideliza.** Registra el canal de origen de cada cliente (Mendoza M.1), cuida el CRM (*The AI Edge* 40) y define acciones de fidelización (Mendoza F.1).
8. **Entrega un plan accionable.** Incluye acciones por semana, mensajes listos y una lista de verificación legal (Ley 2300, RNE, Ley 1581, Ley 1480). Si el plan es un documento para guardar, hazlo como documento.


Para investigar el mercado, usa también `investigacion-mercado`. Para comparar los sitios web, canales de venta y modelos de negocio de la competencia, usa `analisis-de-paginas` (repositorio bookskills). Para la marca, `identidad-de-marca`. Para objeciones, cuentas y llamadas, las skills `sales:*` disponibles.

## Fuentes de la actualización

- Ley 2300 de 2023: https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=213990
- ABC del RNE (CRC, 2026): https://www.crcom.gov.co/sites/default/files/webcrc/documents/2026-08/ABC-ACTUALIZACION-REGISTRO-NUMEROS-EXCLUIDOS-200826.pdf
- Ley 1581 de 2012: https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=49981
- Circular Externa 002 de 2024 (SIC): https://sedeelectronica.sic.gov.co/sites/default/files/normativa/Circular%20Externa%20No.%20002%20del%2021%20de%20agosto%20de%202024.pdf
- Ley 1480 de 2011: https://www.alcaldiabogota.gov.co/sisjur/normas/Norma1.jsp?i=44306
- Comercio electrónico Colombia 2025 (CCCE): https://www.elcolombiano.com/negocios/comercio-electronico-colombia-ventas-145-billones-2025-CD33740640
- AI Overviews y CTR (Ahrefs, dic. 2025): https://ahrefs.com/es/blog/ai-overviews-reduce-clicks-update/
- Cookies de terceros en Chrome (abril de 2025): https://www.hunton.com/privacy-and-cybersecurity-law-blog/google-announces-next-steps-for-privacy-sandbox-and-tracking-protections-in-chrome-browser
- Fin de Universal Analytics: https://support.google.com/analytics/answer/11583528
- Cierre de Alexa.com: https://www.seroundtable.com/alexa-com-going-away-32568.html
- Precio por mensaje de WhatsApp Business (julio de 2025): https://www.wati.io/es/blog/estructura-de-precios-de-la-plataforma-de-whatsapp-business-2026/
- Guía de influenciadores de la SIC: https://www.lafm.com.co/colombia/superindustria-emite-guia-de-buenas-practicas-para-influenciadores
- CONPES 4144 de 2025: https://dnp.gov.co/publicaciones/Planeacion/Paginas/conpes-4144-hoja-de-ruta-colombia-inteligencia-artificial-retos-actuales-transformacion-futura.aspx
- Mata v. Avianca: https://abajournal.com/web/article/lawyers-who-doubled-down-and-defended-chatgpts-fake-cases-must-pay-5k-judge-says
- Salesforce State of Sales 2026: https://www.salesforce.com/news/stories/state-of-sales-report-announcement-2026/
- AI Act, art. 50: https://www.cooley.com/news/insight/2026/2026-08-03-eu-ai-act-transparency-obligations-take-effect-2-august-2026
- Gitomer hoy: https://gitomer.com/

## Alcance y límites

- Los EPUB de Gitomer y *The AI Edge* no tienen páginas impresas ni numeran secciones. Sus números de sección son propios del grafo. Mendoza sí trae página impresa.
- Los títulos de *The AI Edge* están traducidos. Los resúmenes son paráfrasis, no citas.
- Los prerrequisitos y la concordancia entre libros son una interpretación pedagógica.
- De las seis fuentes complementarias, solo *HBR's 10 Must Reads* y *Unprepared to Entrepreneur* están curadas. Las otras cuatro son grafos automáticos, con resúmenes literales y sin prerrequisitos confiables.
- Las normas son de Colombia. Si el negocio vende a otro país, verifica su ley.
- Las cifras de mercado y las tarifas cambian. Verifica antes de presupuestar.