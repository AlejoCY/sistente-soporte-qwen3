# Evaluación local

## Prueba de Qwen3-8B

El 28 de noviembre de 2026, Ollama 0.40.19 descargó, verificó y cargó el modelo `qwen3:8b-q4_K_M` en el equipo Windows de prueba. Al iniciar la primera petición registró 7,4 GiB de RAM total y 976 MiB libres. La huella del modelo fue `500a1f067a9f782620b40bee6f7b0c89e17ae61f686b92c24933e4ca4b2b8b41`.

Se reutilizó la consulta reservada de seguimiento de pedido, con un contexto de 2.048 tokens y el modo de razonamiento desactivado. El selector recuperó `bitext-25427` y `bitext-25832` para la variante con ejemplos. Ambas solicitudes, con y sin Bitext, agotaron el límite de 240 segundos. El registro de Ollama muestra dos solicitudes a `/api/chat` que terminaron a los cuatro minutos. El piloto verifica la instalación y la carga del modelo. La calidad de las respuestas y su latencia se podrán medir en un equipo que complete la generación.

## Evaluación previa con Qwen3-4B-Instruct-2507

El 28 de noviembre de 2026 comparé tres consultas en español con Qwen3-4B-Instruct-2507 cuantizado en Q4_K_M, ejecutado en Windows con Ollama 0.40.19. Ollama reportó generación por CPU y un contexto de 2.048 tokens. Las seis respuestas completas, sus tiempos y los identificadores de los ejemplos están en [resultados de la prueba](evaluacion/resultados-locales.json).

### Método

Escribí las consultas de evaluación aparte del índice de Bitext. Para cada consulta mantuve el mismo modelo, los parámetros de generación y la instrucción base. La variante con Bitext incluyó los dos ejemplos recuperados en inglés. Revisé si la respuesta estaba en español, entendía la solicitud, ofrecía el paso esperado y evitaba afirmar acciones, estados, plazos o políticas concretas sin respaldo.

### Resultados de generación

| Consulta | Sin Bitext | Con Bitext |
| --- | --- | --- |
| Seguimiento de pedido | En español. Identifica el seguimiento y sugiere revisar el historial o contactar a soporte. | En español. Identifica el seguimiento y señala el historial. La alternativa de visitar la página oficial es menos concreta. |
| Cancelación | En español. Sugiere revisar el estado e intentar cancelar si el pedido aún no se procesó. | En español. Indica dónde buscar el botón de cancelación y ofrece un paso adicional claro, contactar al soporte oficial. |
| Reembolso | En español. Indica contactar a soporte y revisar la política de devolución, los dos pasos esperados. | En español. Indica cómo iniciar la solicitud mediante soporte. Omite revisar la política y da por disponibles canales genéricos de teléfono, correo y chat. |

Las seis respuestas identificaron el motivo y dieron un siguiente paso utilizable. Ninguna afirmó que hubiera consultado un pedido, realizado una cancelación o concedido un reembolso. Ambas respuestas de seguimiento supusieron que la tienda muestra el historial en una sección de pedidos. En una tienda desconocida, esas instrucciones resultan más precisas cuando se expresan como posibilidades.

Bitext aportó una ruta más específica en la cancelación. La variante sin ejemplos dio una mejor alternativa de soporte en seguimiento y conservó la recomendación de revisar la política en reembolsos. Los tres pares muestran cambios de redacción y de detalle. El tamaño de la prueba es insuficiente para afirmar una mejora general.

Los tiempos HTTP observados fueron de 18,39 a 49,56 segundos. Durante una prueba preliminar, un resultado de seguimiento imitó el idioma de los ejemplos y salió en inglés. Se reforzó la instrucción de responder en español después de los ejemplos y se repitió la comparación. El archivo adjunto registra la ejecución posterior al cambio.

También ejecuté la consulta inicial desde la ventana de Tkinter. La respuesta en español apareció en 27,7 segundos. La pestaña de detalle mostró la consulta, la intención `track_order` y los ejemplos de Bitext usados.

### Resultados del selector

En seis consultas reservadas, el selector asignó la intención esperada en los cinco casos identificables y se abstuvo en el caso ambiguo. En la tabla, «sin ejemplos» indica que la consulta seguiría a Qwen sin contexto de Bitext.

| Caso | Intención obtenida | Filas usadas por el selector |
| --- | --- | --- |
| Seguimiento de pedido | `track_order` | `bitext-25427`, `bitext-25832` |
| Cancelación | `cancel_order` | `bitext-143`, `bitext-815` |
| Reembolso | `get_refund` | `bitext-16499`, `bitext-16660` |
| Seguimiento de abono | `track_refund` | `bitext-26129`, `bitext-26217` |
| Cargo por cancelación | `check_cancellation_fee` | `bitext-3142`, `bitext-3805` |
| Solicitud ambigua | Sin intención | Sin ejemplos |

La huella SHA-256 del CSV fue `6f81102b0100b97b8468eb04368033a23206bf1fde9d53500d5806ec1001a434`. La huella del modelo según Ollama fue `0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0`.
