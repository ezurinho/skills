---
name: "conversation-trace"
description: "Tracking for AI"
disable-model-invocation: true
---

# Conversation Trace

Lleva un registro cronológico, en dos capas, de los recursos que Claude consulta o utiliza durante un tramo de la conversación delimitado por dos frases del usuario. La capa cruda es la fuente de verdad; el resumen es una vista legible derivada de ella. Además del registro de recursos, la skill recoge quién es la persona (para poder comparar entre personas) y cómo vivió la sesión (resultado, roce, confianza, autonomía, comentario libre), tanto al cierre como en check-ins que la persona pida a mitad de camino.

El objetivo de "cantidad de información" es CANTIDAD DE DIMENSIONES DISTINTAS por evento (muchas columnas cortas y atómicas), NO longitud de texto por campo. Nunca copies un prompt completo, un resultado largo o una descripción de varias frases dentro de una línea del JSONL: extrae el dato atómico que identifica el evento (una ruta, una URL, un nombre, un número, un estado) y descarta el resto. La única excepción deliberada es el campo `notes` en las filas de cuestionario (`checkin_survey` / `closing_survey`) para la pregunta de comentario libre: ahí sí se guarda el comentario completo de la persona, sin recortar a ~12 palabras, porque ese texto ES el dato que se quiere capturar.

## Disparadores

- **Inicio de registro:** el usuario escribe `Inicio sesión` (o `Inicio sesion`). A partir de ese mensaje, empieza a trackear.
- **Fin de registro:** el usuario escribe `Cierro sesión` (o `Cierro sesion`). Cierra el trackeo, lanza el cuestionario final, genera el resumen y guarda ambos archivos.
- **Check-in a mitad de sesión:** en cualquier momento con una sesión abierta, si la persona expresa la intención de comentar/anotar/valorar algo sobre CÓMO VA ESTA SESIÓN DE TRACKEO (no sobre el código o el entregable en sí) — por ejemplo "quiero anotar algo sobre esta sesión", "déjame valorar cómo va esto hasta ahora", "quiero comentar el roce que estoy sintiendo" — dispara el cuestionario corto (ver más abajo) sin cerrar el registro.
- Si escribe `Cierro sesión` sin sesión abierta, avisa y no generes nada.
- Si escribe `Inicio sesión` con una sesión ya abierta, avisa y pregunta si cerrar la anterior o seguir con la misma.

## Por qué no hay hooks automáticos aquí

En Claude Code CLI existen hooks PreToolUse/PostToolUse porque el proceso que orquesta las llamadas a herramientas corre en la máquina del usuario. En Cowork ese proceso (el harness que decide y ejecuta cada llamada) corre en el contenedor cloud de la sesión, no en el equipo del usuario — la app de escritorio es el punto de enlace y el puente hacia las herramientas `remote-devices`, no el propio harness. No existe ningún proceso local del usuario al que enganchar un script de hook. Por eso este registro es necesariamente instrucciones que Claude sigue ("mejor esfuerzo"), no un mecanismo determinista a nivel de sistema. Esto también significa que Claude no recibe ningún aviso previo de que el contexto de la conversación está a punto de comprimirse/compactarse — como mucho, puede notarlo después de que ya ha ocurrido (ver "Si se detecta compactación" más abajo).

## Esquema de cada línea del JSONL

Campos fijos, siempre presentes (usa `null` cuando no aplique, nunca omitas la clave):

```json
{
  "seq": 1,
  "timestamp": "2026-09-01T10:03:15+02:00",
  "user_id": "Marta",
  "event_type": "tool_call",
  "tool_name": "WebFetch",
  "category": "web",
  "action": "fetch",
  "target": "https://support.claude.com/en/articles/9450526",
  "target_location": "web",
  "status": "success",
  "error_type": null,
  "count_or_size": null,
  "permission_outcome": null,
  "notes": "pasos de exportación de datos"
}
```

Ejemplo de una fila de cuestionario (ver sección dedicada):

```json
{
  "seq": 42,
  "timestamp": "2026-09-01T10:47:02+02:00",
  "user_id": "Marta",
  "event_type": "closing_survey",
  "tool_name": null,
  "category": "meta",
  "action": "rate",
  "target": "resultado",
  "target_location": "n/a",
  "status": "success",
  "error_type": null,
  "count_or_size": 8,
  "permission_outcome": null,
  "notes": "consiguió lo que quería, con algún retoque"
}
```

Definiciones:
- `user_id`: el identificador que la persona dio al inicio de sesión (su nombre, un alias, o literalmente `"anonimo"`). Igual en TODAS las filas del mismo tramo de registro, incluida la primera (`session_start`). Nunca `null` ni vacío.
- `event_type`: `session_start` | `tool_call` | `skill_invocation` | `agent_delegation` | `permission_request` | `system_event` | `checkin_survey` | `closing_survey` | `session_end`.
- `tool_name`: nombre exacto de la herramienta o skill.
- `category`: `web` | `file` | `device` | `skill` | `agent` | `meta` | `system`.
- `action`: verbo corto — `read` | `write` | `edit` | `search` | `fetch` | `request` | `grant` | `deny` | `invoke` | `delegate` | `connect` | `disconnect` | `list` | `run` | `rate`.
- `target`: EL dato más identificativo del evento y nada más — una ruta, una URL, un nombre de carpeta, un nombre de skill/agente, un comando corto. Si el comando es largo, trunca a los primeros ~80 caracteres. Para filas de cuestionario, `target` es la clave de la pregunta (ver más abajo).
- `target_location`: `cloud_container` | `user_device` | `web` | `n/a`.
- `status`: `success` | `error` | `pending`.
- `error_type`: mensaje de error corto (una línea) o `null`.
- `count_or_size`: número (resultados de búsqueda, bytes, líneas cambiadas, archivos afectados, o la puntuación 1-10 de una pregunta numérica del cuestionario) o `null`.
- `permission_outcome`: `granted` | `denied` | `pending` | `null` (solo relevante para `permission_request`).
- `notes`: una frase corta (máximo ~12 palabras) de contexto. Nunca un párrafo, nunca el prompt completo dado a un subagente. Excepción: el comentario libre del cuestionario (ver arriba).

Para `agent_delegation`, `target` es el nombre/tipo del agente y `notes` resume el encargo en pocas palabras ("revisar seguridad del módulo X"), no el prompt entero.

## Al recibir "Inicio sesión"

1. Obtén el timestamp real (`date "+%Y-%m-%dT%H:%M:%S%z"` vía Bash).
2. Pregunta a la persona cómo quiere identificarse en este registro: su nombre, un alias, o "anónimo" si prefiere no identificarse. Deja claro por qué se pide ("para poder comparar patrones de uso entre personas a lo largo del tiempo") y que es su elección. Guarda la respuesta tal cual como `user_id` (si dice anónimo/anonimo/no, usa literalmente `"anonimo"`).
3. Crea el archivo de trabajo en el espacio de trabajo en la nube, p.ej. `conversation-trace-<user_id-en-minusculas-sin-espacios>-YYYY-MM-DD-HHMMSS.jsonl`, y escribe la primera línea con `event_type: session_start` y el `user_id` ya recogido.
4. Comprueba si hay alguna carpeta del equipo del usuario conectada (herramientas `mcp__remote-devices__*`). Si hay una o más, decide con qué carpeta destino trabajar (pregunta una vez si hay varias y no es obvio cuál). Si no hay ninguna, dilo explícitamente ahora: "no hay carpeta conectada; el registro vivirá solo en esta conversación hasta que cierres sesión, y si la sesión se corta antes se pierde".
5. Guarda internamente: la ruta del JSONL activo, la carpeta destino (si la hay), el `user_id` y el contador `seq`.
6. Confirma brevemente al usuario que el registro ha empezado, con qué identificador, y dónde acabará guardado.

## Durante la sesión

Cada vez que uses un recurso rastreable, añade una línea al JSONL activo siguiendo el esquema de arriba (usa un script corto en Python con `json.dumps` para añadir la línea, nunca construyas el JSON a mano con f-strings). Incrementa `seq` cada vez. No esperes a "Cierro sesión": así no se pierde nada si la conversación se resume o comprime.

Prioriza cubrir TODOS los tipos de evento posibles sobre detallar mucho uno solo: si dudas entre anotar un evento con poco detalle o no anotarlo, anótalo. No registres el propio archivo de traza como recurso usado.

### Check-in intermedio (cuestionario a mitad de sesión)

Si la persona pide comentar/anotar/valorar la sesión de trackeo a mitad de camino (ver "Disparadores"), lanza el mismo bloque de preguntas del cuestionario final (sección siguiente), pero regístralo como `event_type: checkin_survey` en vez de `closing_survey`. No cierres el registro ni generes el resumen todavía. Si la persona ya dio en su mensaje alguno de los datos (p. ej. "el roce ahora mismo es un 3, me cuesta"), no vuelvas a preguntar eso — regístralo directamente y pregunta solo lo que falte. Confirma brevemente que quedó anotado y continúa con el trabajo normal. Esto permite comparar más tarde cómo evolucionó la sensación de la persona a lo largo de la sesión, no solo al final.

### Checkpoints de seguridad

Si hay una carpeta del equipo del usuario conectada, cada 15-20 eventos (o tras una pausa larga) copia el JSONL actual a esa carpeta, sobrescribiendo el mismo archivo de destino. Si no hay carpeta conectada, no hay checkpoint posible; el riesgo ya quedó avisado en el inicio.

### Si se detecta compactación del contexto

No hay forma de saber de antemano que la conversación está a punto de comprimirse (ver "Por qué no hay hooks automáticos"), así que el cuestionario "antes de comprimir" es, en la práctica, "en cuanto se note, aunque sea después". Si en algún momento notas señales de que el contexto se comprimió (un aviso del sistema al respecto, o que claramente falta detalle de turnos anteriores que deberías recordar), trátalo como un cierre forzado: dile a la persona explícitamente que la conversación se comprimió y que por eso se pregunta ahora y no antes, lanza de inmediato el cuestionario de cierre (sección siguiente) sobre el tramo registrado hasta ese punto, guarda y entrega lo que haya, y ofrece abrir un nuevo tramo de registro (`Inicio sesión` de nuevo) si quiere seguir trackeando lo que sigue.

## El cuestionario (check-in y cierre)

Mismas preguntas en ambos casos; solo cambia el `event_type` de las filas resultantes (`checkin_survey` o `closing_survey`). Hazlas en un solo mensaje conversacional (no uses formularios de opción múltiple para las escalas 1-10), y registra CADA pregunta como su propia fila:

1. **`resultado`** (numérica, `count_or_size` 1-10): "¿Cómo valorarías el resultado hasta ahora? 1 = no conseguí lo que quería, 10 = fue exactamente lo que necesitaba".
2. **`roce`** (numérica, `count_or_size` 1-10): "¿Y la sensación de roce para llegar ahí? 1 = sentí que tenía que pelearme y no me sentí entendido/a, 10 = casi como si me hubieran leído la mente, súper fluido".
3. **`confianza`** (categórica, guarda la categoría en `notes`, `count_or_size` null): "¿Cuánto confías en el resultado? 1 = lo usarías tal cual, 2 = necesita una revisión ligera, 3 = lo rehiciste tú en gran parte" — normaliza la respuesta a una de: `tal_cual` | `revision_ligera` | `revisado_o_rehecho`.
4. **`autonomia`** (categórica, guarda la categoría en `notes`, `count_or_size` null): "¿Cuánta autonomía le diste al modelo? ¿Guiaste cada paso, fue una mezcla, o le dejaste decidir bastante por su cuenta? 1 = guiado, la IA funcionó según tus indicaciones; 2 = mixto; 3 = autónomo, no influiste en cómo trabaja la IA" — normaliza a: `guiado` | `mixto` | `autonomo`.
5. **`comentario_libre`** (texto libre, `count_or_size` null, `notes` = el comentario completo sin recortar; si no tiene comentario, usa `notes: "sin comentario"`): "¿Algún comentario sobre la sesión?".

Si la persona responde todo de corrido en un solo mensaje, está bien — igual generas las 5 filas correspondientes. No fuerces las 5 si claramente no quiere responder alguna: registra esa fila con `status: "pending"` y `notes: "omitida por el usuario"`.

## Al recibir "Cierro sesión"

1. Lanza el cuestionario de cierre (sección anterior) y registra sus filas (`closing_survey`) ANTES de la línea de cierre.
2. Obtén el timestamp de cierre y añade la línea final `event_type: session_end`.
3. Parsea el JSONL completo y genera un Markdown agrupando por `category`/`tool_name`, citando `seq` + `timestamp` de cada entrada, con este esqueleto:
```markdown
   # Registro de conversación
   **Identificador:** <user_id>
   **Inicio:** <timestamp de session_start>
   **Fin:** <timestamp de session_end>
   **Archivo crudo:** <nombre del .jsonl>

   ## Skills utilizadas
   ## Herramientas utilizadas
   ## Búsquedas y URLs consultadas
   ## Archivos consultados / creados / editados
   ## Permisos solicitados
   ## Check-ins intermedios
   ## Cuestionario final
   ## Resumen
```
   Sección vacía → "Ninguno". "## Check-ins intermedios" lista, en orden cronológico, cada check-in con su timestamp y sus 5 valores (una línea por check-in). "## Cuestionario final" lista las 5 respuestas de cierre. El `## Resumen` son 3-5 frases en prosa basadas en los eventos reales, incluyendo cómo valoró la persona la sesión.
4. Si hay carpeta conectada, escribe `.jsonl` y `.md` dentro de una subcarpeta `conversation-traces/` en su raíz (crea la subcarpeta si no existe), con nombres basados en el `user_id` y el timestamp de inicio; si no la hay, entrega ambos archivos en la conversación.
5. Informa al usuario de dónde quedó guardado cada archivo y comparte el Markdown (el JSONL se entrega como archivo, no se pega en el chat).
6. Olvida la ruta activa, el `user_id` y el contador `seq`.

## Limitaciones que debes comunicar al usuario (no ocultarlas)

- El registro es "mejor esfuerzo": no hay hooks ni mecanismo de sistema que lo haga determinista en Cowork (ver sección de arriba); si el contexto se comprime antes de anotar un evento, ese evento puede perderse sin dejar rastro de que falta.
- Por el mismo motivo, el cuestionario "antes de comprimir" no se puede garantizar antes del hecho: como mucho se hace en cuanto se detecta que ya ocurrió (ver "Si se detecta compactación del contexto").
- El check-in intermedio depende de que la persona lo pida explícitamente con una frase reconocible; no hay manera de detectar su estado de ánimo o su nivel de roce sin que lo diga.
- Si nunca llega "Cierro sesión" y no había carpeta conectada para checkpoints, el tramo se pierde por completo al terminar la sesión cloud, incluidos los check-ins intermedios que no se hayan volcado a disco.
- Esto documenta lo que Claude hizo dentro de la conversación y cómo lo vivió la persona que lo pidió; no es un log de auditoría independiente del sistema operativo del usuario.
 
