# sistente-soporte-qwen3

Asistente de atención al cliente para una tienda ficticia. Recibe consultas en español sobre pedidos, cancelaciones y reembolsos. Usa ejemplos de Bitext para orientar a Qwen y muestra al usuario qué ejemplos se incluyeron.

## Ejecutar en Windows

Se reutiliza el entorno virtual de la carpeta padre. El proyecto usa Python 3.12 y la biblioteca estándar, incluido Tkinter. La inferencia usa Ollama en esta computadora, en `127.0.0.1:11434`, sin credenciales. Los pesos de Qwen3-8B cuantizado ocupan aproximadamente 5,2 GB en disco. La ejecución requiere memoria adicional para procesar la consulta y generar la respuesta. [Ollama para Windows](https://docs.ollama.com/windows) · [Etiqueta del modelo](https://ollama.com/library/qwen3:8b-q4_K_M)

Abre PowerShell en la raíz del clon.

```powershell
Set-Location 'C:\Users\Alejo\Desktop\Proyecto_Modelos\sistente-soporte-qwen3'
git rev-parse --show-toplevel
$python = '..\.venv\Scripts\python.exe'
& $python -c "import sys, tkinter; print(sys.executable); print(sys.version)"
& $python preparar_datos.py
```

Si ya se preparó el índice, puedes pasar directamente a ejecutar `app.py`. En otra computadora puedes crear un entorno propio con `py -3.12 -m venv .venv` y usar `.\.venv\Scripts\python.exe` como intérprete.

Instala [Ollama para Windows](https://ollama.com/download/windows) si aún no está instalado. Ábrelo desde Inicio y usa una terminal nueva si acabas de instalarlo. Ejecuta esto una sola vez para descargar el modelo.

```powershell
ollama pull qwen3:8b-q4_K_M
```

Comprueba que Ollama responde, que el modelo aparece en su lista y abre la demo.

```powershell
Invoke-RestMethod http://127.0.0.1:11434/api/version
ollama list
& '..\.venv\Scripts\python.exe' app.py
```

Cuando el índice y los pesos están en disco, puedes ejecutar la demo sin conexión a Internet. Si la interfaz indica que falta el índice, ejecuta `preparar_datos.py`. Si hay un error de conexión, abre Ollama y verifica la URL de versión. Si Qwen figura como ausente, verifica la etiqueta exacta con `ollama list`. Si falta memoria o se agota el tiempo de espera, prueba en un equipo con más RAM disponible o con aceleración compatible.

### Ejecutar desde PyCharm

1. En **File → Open**, abre `C:\Users\Alejo\Desktop\Proyecto_Modelos\sistente-soporte-qwen3`.
2. En **Settings** busca **Python Interpreter**. Elige **Add Interpreter → Add Local Interpreter**, selecciona un entorno existente y apunta a `C:\Users\Alejo\Desktop\Proyecto_Modelos\.venv\Scripts\python.exe`.
3. En **Run → Edit Configurations → + → Python**, crea la configuración **Asistente de soporte**. Usa `$PROJECT_DIR$/app.py` como **Script path**, `$PROJECT_DIR$` como **Working directory** y el intérprete del proyecto.
4. Con Ollama abierto y los datos preparados, ejecuta la configuración. También puedes hacer clic derecho sobre `app.py` y elegir **Run 'app'**.

[Intérpretes en PyCharm](https://www.jetbrains.com/help/pycharm/configuring-python-interpreter.html) · [Configuraciones de ejecución](https://www.jetbrains.com/help/pycharm/run-debug-configuration-python.html)

## Cómo funciona

```text
Bitext → muestra JSON por intención ─────────────────────┐
                                                          ↓
Consulta → reglas bilingües → hasta dos ejemplos → prompt de Qwen → respuesta en español
```

1. `preparar_datos.py` obtiene el CSV inglés de una revisión fija de Bitext. Verifica las columnas `flags`, `instruction`, `category`, `intent` y `response`. Excluye las consultas con la marca de lenguaje ofensivo (`W`), quita duplicados dentro de cada intención tras normalizar el texto y toma hasta 12 por intención con semilla 42. Guarda el índice y el SHA-256 del CSV en `data/bitext.json`. También acepta `--csv ruta.csv` para repetir la preparación con el archivo descargado.
2. `asistente.py` normaliza mayúsculas, acentos y puntuación. Busca frases o indicios en español e inglés y los vincula a seis etiquetas inglesas de Bitext. Cuando hay un empate o falta evidencia, genera sin ejemplos. Dentro de la intención elegida, ordena los ejemplos según sus coincidencias con términos ingleses de esa clase y, si los hay, con términos ingleses de la consulta. De esta forma, una frase en español como «me devuelvan el dinero» recupera ejemplos etiquetados como `get_refund`.
3. El código envía la consulta y los pares de pregunta y respuesta seleccionados a la API local de Ollama. **Qwen3-8B** redacta la respuesta. La API recibe `"think": false` para generar en modo de respuesta directa. El prompt indica que la tienda es ficticia y pide orientar sin inventar estados, prometer gestiones ni asumir políticas comerciales.
4. `app.py` muestra el texto generado. En **Consulta y ejemplos** puedes ver la consulta, la intención y los ejemplos en inglés que vio el modelo. Desmarca **Usar ejemplos de Bitext** para repetir la consulta con el mismo modelo y los mismos parámetros.

El enfoque es **generación guiada por ejemplos**. Bitext aporta referencias de atención al cliente durante la inferencia. El modelo conserva los pesos publicados. Un ajuste fino requeriría un proceso de entrenamiento independiente. [Dataset de Bitext y licencia CDLA-Sharing-1.0](https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset) · [Ficha original de Qwen3-8B](https://huggingface.co/Qwen/Qwen3-8B) · [API de chat local](https://docs.ollama.com/api/chat)

## Guion para la demostración

1. Envía «Mi pedido todavía no llega, ¿cómo puedo consultar su estado?».
2. Abre **Consulta y ejemplos** y muestra `track_order` y los ejemplos de Bitext en inglés. Explica cómo la frase «no llega» llevó a esa etiqueta.
3. Desmarca la casilla y repite la misma consulta. Compara la utilidad de los pasos y si alguna respuesta da por hecho que conoce el estado del envío.
4. Prueba «Quiero anular mi compra antes de que salga» y «El producto salió defectuoso. ¿Cómo hago para que me devuelvan el dinero?».

## Evaluación y límites

```powershell
$python = '..\.venv\Scripts\python.exe'
& $python -m unittest -v
& $python evaluar.py --solo-seleccion --salida seleccion.json
& $python evaluar.py --caso pedido --caso cancelacion --caso reembolso --salida resultados.json
```

`evaluar.py` usa seis consultas escritas aparte del índice. Ejecuta las seleccionadas con y sin contexto y registra las respuestas, el modelo y sus tiempos. Omite `--caso` para comparar las seis. Se puntúa cada respuesta por idioma, comprensión de la solicitud, utilidad del siguiente paso y ausencia de gestiones o datos inventados. El caso ambiguo permite comprobar si el asistente pide aclarar el trámite. La prueba de selección comprueba que el caso ambiguo no reciba ejemplos. El informe separa [el piloto de Qwen3-8B](EVALUACION.md#prueba-de-qwen3-8b) de las mediciones previas con el modelo de 4B.

Las reglas cubren seis de las 27 intenciones y pueden omitir paráfrasis o consultas con varios motivos. Las respuestas dependen de lo que genere Qwen y requieren revisión. La demo orienta sobre pasos generales, sin conexión a pedidos ni verificación de políticas. La aplicación configura un contexto de 2.048 tokens. El tiempo de respuesta depende de la memoria libre y de la aceleración disponible.
