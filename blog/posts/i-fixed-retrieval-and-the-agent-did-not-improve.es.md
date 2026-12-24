---
title: "Arreglé el retrieval y el agente no mejoró"
subtitle: "Un arreglo de retrieval de manual, medido de extremo a extremo a través del agente, que movió la métrica del producto exactamente cero"
date: 2026-12-24
reading_minutes: 6
tags: [retrieval, evaluation, rag, cfdi-copilot]
---

Mi evaluación de retrieval decía que la mitad léxica de la búsqueda híbrida estaba rota: 66 de mis 85 preguntas doradas no encontraban nada. Implementé el arreglo de manual, volví a correr todo el pipeline y lo medí de extremo a extremo a través del agente. La corrección pasó de 0.812 a 0.812.

Cero. Esto es lo que me enseñó sobre disciplina de evaluación.

## La mitad rota

[cfdi-copilot](https://github.com/PabloIb21/cfdi-copilot) es un agente de preguntas y respuestas con grounding sobre la documentación oficial de facturación CFDI/SAT de México — 418 pasajes en Postgres + pgvector, retrieval híbrido que fusiona BM25-en-Postgres con búsqueda vectorial vía RRF (k=60). Ambas mitades corren en cada consulta.

La evaluación de retrieval mide el recall de los chunks dorados sobre las 85 preguntas respondibles del golden set, y la mitad léxica estaba francamente débil:

| sistema | recall@10 | recall@20 | MRR@10 |
| --- | --- | --- | --- |
| léxico (BM25, spanish) | 0.129 | 0.129 | 0.118 |
| vectorial (qwen3-embedding-8b, 1024d) | 0.894 | 0.965 | 0.538 |
| híbrido (RRF k=60) | **0.894** | **0.965** | **0.546** |

La causa era precisa: `plainto_tsquery` une todos los tokens con AND. Una pregunta real en español — diez o más palabras de contenido — se convierte en una conjunción que ningún pasaje individual satisface, así que 66/85 preguntas no encontraron nada y el recall@10 léxico se quedó en 0.129 contra el 0.894 de la mitad vectorial. El arreglo de manual era `websearch_to_tsquery`, que en lugar de AND une los tokens de la consulta con OR. Estándar, bien documentado, obviamente correcto en la capa de retrieval.

## Midiéndolo de la única manera que cuenta

Aquí es donde dan ganas de parar: desplegar el arreglo, recorrer la evaluación de retrieval, ver subir el recall léxico, hacer ship. Yo no hice eso. La métrica de retrieval es un proxy; el producto son las respuestas del agente, calificadas por un LLM-as-judge (minimax-m3, separado del modelo que responde glm-5.3, anclado a puntos clave etiquetados). Así que el arreglo websearch entró y la *evaluación completa del agente* corrió sobre el mismo golden set, mismo corpus, mismo juez, mismas reglas de calificación.

Cada fila de abajo es una corrida completa:

| corrida | config | corrección | tokens/caso | Δ corrección |
| --- | --- | --- | --- | --- |
| t6-base | glm-5.3, k=5 | **0.812** | 10,524 | — |
| t6-websearch | lexical=websearch | 0.812 | 10,896 | +0.000 |
| t6-flash | glm-5.3-flash | 0.729 | 8,546 | −0.082 |
| t6-k3 | glm-5.3, k=3 | 0.835* | 10,044 | +0.024 |

\* ruido: 21 veredictos por caso cambiaron en ese delta; se quedó k=5.

La fila flash juega el papel para el que existe — ayudarte a decidir — : el modelo más pequeño cuesta 8.2 puntos de corrección por −21% de tokens de entrada, −67% de tokens de salida y −39% de latencia. Pero la fila que importa aquí es websearch: una mejora de retrieval real y verificada que cambió la corrección del agente exactamente nada.

## El giro: rotación debajo de una media plana

El 0.812 plano esconde movimiento. Comparando las corridas base y websearch caso por caso, 27/85 veredictos por caso cambiaron — 13 a peor, 14 a mejor. Mismo modelo, mismo corpus, mismo juez, mismas reglas; el agregado es idéntico y casi un tercio de los veredictos individuales no coinciden.

Eso es pura varianza entre corridas de LLM. El agente es no determinista, el juez es no determinista, y la superficie por caso entre dos corridas es ruidosa aunque la distribución sea estable. La media no la puede ver; solo la rotación puede. Así que la manera honesta de leer estas tablas es: los deltas de una sola corrida por debajo de ~0.03 están dentro de la varianza entre corridas, y cualquier afirmación de antes/después necesita la rotación por caso reportada junto a las medias, no solo el número titular. Por eso también la fila k=3, +0.024, no se adoptó — 21 veredictos cambiados bajo un delta más pequeño que el piso de ruido no son evidencia de mejora; k=5 se quedó.

Las rebanadas pequeñas se mueven igual si las dejas: el conjunto held-out son 12 preguntas, y la corrida flash sacó 0.917 en él — *más alto* que el 0.875 de la base — mientras sacaba 8.2 puntos menos en el total. Nunca narres una rebanada de 12 casos contra una de 85.

## Lección uno: la métrica del subsistema mintió sobre dónde estaban los fallos

¿Por qué un arreglo de retrieval genuino no movió al agente? Porque la mitad vectorial de la búsqueda híbrida ya cargaba el recall: 0.894 recall@10, 0.965 recall@20. El chunk dorado estaba frente al contexto del modelo en la abrumadora mayoría de los casos, por la vía vectorial. La mitad léxica estaba rota, sí — pero no era el cuello de botella. Los fallos reales del agente viven aguas abajo, en la síntesis y la citación: respuestas que tenían el pasaje correcto y torcieron los puntos clave, respuestas parciales, ocasionalmente un veredicto inconcluso del juez contado como cero.

Las métricas de retrieval me dijeron dónde era débil el retrieval. No me dijeron que el producto era débil *por el retrieval*. Solo el número de extremo a extremo podía decirlo, y dijo que no.

## Lección dos: reporta el cambio que NO adoptaste

El arreglo de `websearch_to_tsquery` funciona, está implementado y no está en producción — y la tabla de antes/después documenta exactamente eso, con el delta en cero. Creo que esa fila vale más que una ganancia de cien puntos de corrección afirmada a lo loco. Es la diferencia entre una suite de evaluación que existe para confirmar lo que construiste y una que existe para decidir qué haces ship. Los resultados negativos también son evidencia. Si tu post, tu README o tu reporte solo contienen los cambios que adoptaste, tus lectores deberían preguntarse qué más corriste.

## Límites

Todos estos son números de una sola corrida por configuración, sin repetición ni estimación de varianza; el juez está anclado a los puntos clave etiquetados del golden set y no está calibrado contra revisión humana independiente — limitaciones documentadas en cada reporte, no notas al pie que esté escondiendo. El 0.812 de referencia aguantó a 0.875 en los 12 casos held-out, que es lo más parecido que tengo a una verificación fuera de muestra.

## La lección

Cuando mejoras un subsistema y la métrica del producto no se mueve, aprendiste dos cosas por el precio de una corrida: el subsistema no era el cuello de botella, y tu pipeline de medición es lo suficientemente honesto para decírtelo. Arregla lo que la métrica de extremo a extremo inculpa, no lo que la métrica del subsistema avergüenza. Y cuando publiques el resultado, publica la fila plana, los veredictos volteados y el cambio que rechazaste — [el repo](https://github.com/PabloIb21/cfdi-copilot) lo tiene todo, reportes y artefactos, exactamente como corrió.
