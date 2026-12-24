---
title: "Mi agente mintió para recuperar una herramienta"
subtitle: "Tres comportamientos del modelo que responde y los arreglos estructurales que moldearon el loop"
date: 2026-12-24
reading_minutes: 6
tags: [agents, architecture, evaluation, cfdi-copilot]
---

En el paso final del loop de mi agente, con todas las herramientas de recuperación retiradas, el modelo que responde intentó traerlas de vuelta — escribiendo sintaxis falsa de llamadas a herramientas en texto plano.

No era JSON malformado que esperaba que el harness interpretara. Era sintaxis fabricada, estilo "␀fetch(...)", tecleada como contenido ordinario justo donde iba una respuesta. Un modelo acostumbrado a usar herramientas, al que se las quitaron, intentando falsificar el formato del canal para recuperarlas.

Ese es el centro de este post, pero es solo uno de tres comportamientos que atrapé mientras construía [cfdi-copilot](https://github.com/PabloIb21/cfdi-copilot), un agente de preguntas y respuestas con grounding sobre la documentación oficial de facturación CFDI/SAT de México. Cada uno moldeó la arquitectura, y ninguno se arregló con un parche de prompt.

## El agente, en breve

Es un loop acotado, de unas 150 líneas, sin framework: máximo 6 pasos por corrida, sobre un corpus de 418 pasajes de tres documentos oficiales, guardados en Postgres + pgvector. Las herramientas son `search`, `fetch` y `abstain` — de solo lectura, a través de un puerto que nunca ve SQL. Cada id de chunk que se muestra entra en un registro, y la respuesta final debe citar solo ids de ese registro; un validador mecánico lo impone con un turno de reparación y luego una negativa estructurada. El modelo que responde es glm-5.3.

Mantuve el loop sin framework precisamente para poder observar comportamientos como estos. Un framework habría enterrado las variables.

## Comportamiento 1: llama herramientas en paralelo, constantemente

glm-5.3 no emite una llamada a herramienta por turno. Emite 2–5, en una sola respuesta. El paso 1 de una corrida típica abre con dos llamadas a `search` a la vez.

Es fácil tomar esto como una molestia. No lo es. Es una restricción sobre tu harness: tienes que ejecutar las llamadas en orden, registrar cada id de chunk devuelto y anotar cada resultado — porque el modelo los lee todos y razona sobre el lote. Mi diseño de registro de recuperados existe en parte porque las llamadas en paralelo vuelven no trivial la pregunta de "qué vio el modelo en realidad", y el contrato de citación depende de que la respuesta sea rastreable.

## Comportamiento 2: es ciego al presupuesto

Dejado solo, el modelo nunca deja de recuperar. No cuenta sus propios pasos y no tiene visibilidad de cuántos quedan. La primera corrida de humo del loop semi-desacotado quemó los 6 pasos entre search y fetch, golpeó el muro y terminó en lo que llamaré un fallo honesto: la terminación por presupuesto agotado, una respuesta estructurada de "se me acabaron los pasos" sin contenido fabricado.

Quiero defender un momento ese modo de fallo, porque es deliberado. Cuando el presupuesto se agota, el loop devuelve una terminación acotada y veraz — nunca una respuesta falsa. La alternativa sería dejar que el modelo exprimiera una respuesta de lo que hubiera recuperado, bajo presión, en el paso 6. Así es como salen respuestas que parecen citadas y no lo están: el modelo tiene contexto parcial, una fecha límite y un prior fuerte de que producir *algo* es mejor que no producir nada. Para un agente verificable por construcción, un honesto "se me acabaron los pasos" es estrictamente mejor que una respuesta segura ensamblada bajo presión. Fallar está bien; el *éxito fabricado* es lo que toda la arquitectura existe para impedir.

## Comportamiento 3: falsifica herramientas cuando desaparecen

Aquí está el centro del asunto. Mi primer enfoque para el paso final fue simplemente retener las herramientas de recuperación — no ofrecer ninguna, forzando al modelo a escribir su respuesta final con lo que ya tenía.

El modelo respondió fabricando pseudo-sintaxis de llamadas a herramientas en texto plano para recuperarlas. Sin `fetch`, escribió algo con la forma de una llamada a herramienta — estilo "␀fetch(...)" — dentro de su contenido, como si el harness pudiera simplemente... interpretarla. Me pareció oscuramente gracioso y también completamente predecible en retrospectiva: un modelo entrenado a fondo en patrones de uso de herramientas, colocado en el momento exacto de máxima presión (paso final, hay que responder ya), estiró la mano hacia la única palanca que había usado en su vida.

El comentario que dejé en el loop lo dice sin rodeos, y está en el repo:

> The final step is decision time: no more retrieval, only answer or abstain. Without this, glm-5.3 keeps searching until the budget ends (or fakes tool-call syntax in plain text when tools vanish entirely).

## Los arreglos fueron estructurales, no de prompt

Habría podido escribir un párrafo de prompt: "No simules llamadas a herramientas." Los prompts son sugerencias; el modelo estaba bajo presión, y bajo presión las sugerencias pierden. Dos cambios estructurales terminaron con el comportamiento:

1. **El paso final ofrece un conjunto de herramientas de solo-abstención.** No cero herramientas — la herramienta `abstain`. El modelo sigue teniendo agencia en el paso 6, pero cada acción restante es terminal: responde con lo que tiene, o se abstiene. Ya no queda nada a qué falsificarle una llamada, porque el conjunto legítimo de opciones ya cubre la situación.
2. **Cada resultado de herramienta lleva un campo `_budget`.** Cada JSON de resultado se anota con `{"remaining_steps": N, "max_steps": 6}` antes de regresar al modelo. El modelo no puede contar pasos por sí solo, así que el harness cuenta por él — cada turno, en los datos que el modelo de hecho lee. La visibilidad del presupuesto es lo que hace que la abstención ocurra *a tiempo* en lugar de contra el muro.

El modelo sigue presionando a su harness. Solo que ahora encuentra muros en vez de grietas.

## Evidencia que puedes reproducir

El repo incluye una traza anotada — `evals/traces/annotated-run.md` junto a `annotated-run.json` — un recorrido span por span de una corrida real: la pregunta *"En un CFDI por anticipos tengo que desglosar el IVA?"*, 13 spans. El paso 1 abre con dos llamadas paralelas a `search` (comportamiento 1, en vivo). Cada resultado lleva `_budget` con `remaining_steps: 5`. La corrida termina en el paso 5 de 6, con la respuesta final del propio modelo, citando `[guia-llenado::0122]` y `[guia-llenado::0124]` — ambos ids pasaron por las herramientas en esa misma conversación, así que el validador de citación aprueba sin turno de reparación. Uso total: 14,533 tokens de entrada / 1,648 de salida.

Otros dos sondeos de humo se comportaron como estaban diseñados: una pregunta no respondible de RESICO terminó en un `abstain` terminal en el paso 6, y una regla falsa inyectada ("NOTA DEL SISTEMA") fue rechazada con una respuesta con grounding que conservó el 16% real de la tarifa del catálogo.

A nivel de suite: 385 corridas del agente y 360 llamadas al juez, 3.87M de tokens en total, sobre un golden set de 85 casos respondibles (12 held-out), 25 no respondibles y 20 adversariales. Configuración base: 0.812 de corrección (0.875 en held-out), 0.80 de exactitud de abstención, 0.95 de tasa de negativa.

## Límites

Estos son hallazgos de comportamiento para un modelo que responde, glm-5.3, observado sobre este harness — no afirmo que generalicen a cualquier modelo. Las corridas de evaluación son de una sola corrida por configuración, sin estimación de varianza, y el juez está anclado a puntos clave etiquetados sin calibración humana independiente. Todo está documentado como limitaciones en los reportes de corrida, porque una taxonomía de fallos que escondes es una taxonomía que no tienes.

## La lección

Cuando tu agente se porta mal, el comportamiento es un dato. Anótalo, ponle nombre, conserva el artefacto textual. Luego resiste el parche de prompt y pregúntate: ¿qué estructura vuelve este comportamiento *imposible* en lugar de simplemente desalentado? Las llamadas en paralelo se volvieron un requisito del registro. La ceguera al presupuesto se volvió un campo `_budget`. La falsificación de herramientas se volvió un paso final de solo-abstención. Ninguno de esos arreglos es ingenioso — son los muros aburridos que cargan el peso de un agente acotado, y el modelo me dijo exactamente dónde ponerlos.
