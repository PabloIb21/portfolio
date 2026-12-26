---
title: "Cuánto cuesta una tool description"
subtitle: "135 runs medidos sobre un MCP server: +34% de tokens compraron un agente disciplinado"
date: 2026-12-26
reading_minutes: 6
tags: [agents, mcp, evaluation, cfdi-copilot]
---

Mi agente responde preguntas sobre facturación electrónica mexicana con citas a la documentación oficial del SAT. Hace unas semanas dejé de asumir que eso funcionaba y empecé a medirlo. Esta vez la pregunta era distinta: acababa de exponer los tres tools del agente — búsqueda en el corpus, lectura de pasajes, validación de citas — como un [MCP server](https://modelcontextprotocol.io) que agentes externos como Claude Desktop u OpenCode pueden consumir. Antes de decirle a nadie "cualquier agente ya puede usar mis tools", quería saber algo que casi nadie mide: **¿la forma en que documentás tus tools cambia cómo los usan los agentes?**

La respuesta honesta es sí, y no en la dirección que esperaba. Las tool descriptions no hicieron al modelo más inteligente. Lo hicieron *disciplinado* — y tengo los recibos.

## El setup

El server es una capa delgada en TypeScript por stdio que proxeya el backend FastAPI existente: una sola fuente de verdad, cero lógica de retrieval re-implementada en TS. Para medirlo construí un harness de evals de tool-use sobre 45 tareas derivadas textualmente de mi [golden set etiquetado](https://github.com/PabloIb21/cfdi-copilot): 40 preguntas respondibles de CFDI con pasajes de oro, más 5 no respondibles que el corpus no puede sustentar.

Un detalle importa más que ningún otro: **los prompts de las tareas no traen instrucciones de uso de tools.** Nada de "busca primero", nada de "cita tus fuentes". Si los prompts le enseñan al agente qué hacer, estaría midiendo obediencia a prompts, no diseño de tools. Lo único que un agente externo recibe de mi server son las tres tool descriptions.

Un agente externo acotado (glm-5.3, máximo seis pasos) cuyos *únicos* tools son los del server corre cada tarea contra el stack vivo. Un modelo juez separado (minimax-m3) califica las respuestas con la misma disciplina que los evals del agente — respuestas sustantivas sin cita reprueban automáticamente — más una compuerta mecánica que marca cualquier pasaje citado que los tools nunca hayan devuelto. La fabricación es detectable por construcción.

Tres variantes, tres corridas completas, adoptar o revertir estrictamente por los números:

| corrida | variante | completion | tool choice | tokens/run |
| --- | --- | --- | --- | --- |
| mcp-base | descriptions tal como se escribieron primero | 0.675 | 0.756 | 15,545 |
| mcp-desc | descriptions ricas y explícitas sobre el comportamiento | 0.688 | **0.889** | 21,201 |
| mcp-k10 | hint "usá k=10 para preguntas amplias" | 0.738 | 0.667 | 16,459 |

"Tool choice" es la métrica que me importa: buscó antes de responder, fetcheó el pasaje completo por cada chunk que citó, y nunca citó un id que los tools no devolvieron.

## Qué compraron las descriptions

La variante adoptada reescribió las tres descriptions para decir lo que todos callan: el snippet de búsqueda son 280 caracteres y *no alcanza para sustentar una respuesta*; leé el pasaje completo antes de citar; validá tus citas justo antes de responder. Sentido común, escrito en el único canal que un agente externo lee.

Tool choice saltó de 0.756 a 0.889. El agente empezó a **leer los pasajes completos antes de citarlos**, que es todo el punto de un corpus fundamentado. En las cinco tareas no respondibles pasó de 2/5 rechazos honestos a **5/5** — con el contrato explícito, dejó de intentar exprimir una respuesta de snippets sin relación y lo dijo.

¿Y completion? 0.675 → 0.688. Dentro del ruido de una sola corrida con n=40, que es exactamente por lo que no adopto por completion. El precio de la disciplina fue **+34% de tokens por run** ($0.0253 → $0.0339 a precio de lista): un agente que lee lo que cita, simplemente lee más.

## La fila que casi conservo

El hint de k=10 es el incómodo. *Subió completion* seis puntos — la métrica del titular, la que mejor se ve en una tabla. Y degradó la métrica que importa: tool choice cayó a 0.667, porque una primera búsqueda más ancha tienta al agente a citar desde snippets que nunca fetcheó.

Eso es una regresión vestida de mejora. La revertí; el hint sobrevive solo como un knob explícito `--search-k-hint`, apagado por defecto. Si hubiera optimizado por completion, habría shipeado la variante que hace que el agente *parezca* mejor mientras fundamenta menos — exactamente el modo de falla que los evals existen para atrapar.

## Límites, dichos sin rodeos

Una corrida por variante, así que los deltas de 1–6pp en completion están dentro del ruido — mis decisiones descansan en los deltas grandes de tool choice (±9–13pp), no en los chicos. El agente del harness es un proxy; una sesión real de Claude Desktop puede comportarse distinto. El juez está anclado a los labels heredados del golden. Los costos son estimaciones a precio de lista, no facturas. Cero citas fabricadas en los 135 runs, que se lo atribuyo a las defensas estructurales haciendo su trabajo.

La lección que me queda: **una tool description es un contrato de API que resulta estar escrita en prosa.** Escribila como documentación y los agentes van a hojearla. Escribila como lo que es — qué devuelve el tool, qué no devuelve, qué tenés que hacer antes de responder — y los agentes externos se comportan más parecido al agente cuidadoso que diseñaste.

El server, el harness y el artifact del before/after están en [el repo](https://github.com/PabloIb21/cfdi-copilot). También hay un playground donde la misma traza streamea en vivo, tool calls y costo en tokens incluidos — el GIF en la sección MCP del README es una sesión real, no un mock.

