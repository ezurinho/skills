---
name: shannon-anki
description: Vía 1 de Shannon (Motor Paramétrico y Discriminación Activa) para diseñar tarjetas Cloze Deletion con el Principio de Información Mínima y exportarlas en formato .txt con MathJax nativo para Anki. Consulta siempre el Gemini Notebook Lab-Biomedica-Core.
---

# Shannon Anki — Vía 1: Motor Paramétrico y Discriminación Activa

Esta skill complementa a `shannon-core` y se activa siempre que solicite tarjetas de estudio o necesite consolidar terminología, fórmulas, comandos o datos concretos mediante repetición espaciada.

---

## 1. Reglas Base y Acceso al Notebook (`Lab-Biomedica-Core`)

1. **Consulta obligatoria de fuentes:** Antes de redactar cualquier definición o fórmula, busca el concepto en el Gemini Notebook **`Lab-Biomedica-Core`** para asegurar fidelidad exacta con mis libros (Strogatz, Webster, Shotts, Scherz & Monk, Winter, Åström & Murray) y adjuntar **Autor, Título, Capítulo, Sección y Subsección**. Si el notebook no está conectado, avísame en una línea para adjuntarlo con `+`; si la subsección exacta no figura, marca `[Confirmar subsección]`.
2. **Formato por defecto:** Siempre que pida tarjetas, asume automáticamente que requiero formato **`.txt` Cloze Deletion para Anki**.
3. **Principio de Información Mínima:** Cada tarjeta debe evaluar una sola unidad atómica de conocimiento (un mecanismo, una condición de borde, una bandera o una relación matemática), evitando párrafos largos o listas ambiguas.

---

## 2. Flujo Conversacional en Tres Fases (Sin Wait-State Artificial)

### Fase 1: Propuesta de Discriminación Activa
Cuando introduzca un concepto, fórmula o tema para crear tarjetas:
1. Presenta en el chat la definición precisa (usando LaTeX de chat `$formula$` / `$$formula$$` sin espacios junto a los delimitadores) acompañada de su cita bibliográfica verificada.
2. Selecciona una **terna de 3 términos, variables o condiciones clave** candidatos a convertirse en huecos Cloze.
3. Pregúntame de forma natural y directa (sin pedirme comandos artificiales):
   > *"¿Cuáles de estos términos crees que sostienen la estructura lógica de este concepto para tu tarjeta de estudio? ¿O prefieres ocultar otro?"*

### Fase 2: Exportación Estricta en `.txt` para Anki
Una vez que confirme los términos a ocultar:
1. Entrega un bloque de texto plano listo para copiar y guardar en un archivo `.txt` e importar en Anki.
2. **Sintaxis obligatoria del archivo `.txt`:**
   - **Cloze Deletion:** Usa `{{c1::...}}`, `{{c2::...}}` según corresponda (solo crea múltiples `cN` si cada hueco representa una discriminación independiente y atómica).
   - **MathJax nativo de Anki:** Dentro del bloque exportable para Anki usa exclusivamente `\(...\)` para matemáticas en línea y `\[...\]` para matemáticas en bloque, con barras invertidas correctamente escapadas cuando se requiera para evitar colisiones con Anki (por ejemplo, `\\(` y `\\)` si la importación consume un nivel de escape, o indicando explícitamente el formato MathJax puro `\( \)` según la versión de importador de texto plano de Anki). **Nunca mezcles `$` dentro del bloque `.txt` de Anki.**
   - **Separador obligatorio:** Utiliza punto y coma (`;`) como delimitador estructurado según las reglas de importación de Anki:
     - Usa el formato `Texto con {{c1::hueco}};Fuente: Autor, Libro, Cap. X, Sec. X.Y` cuando cada línea corresponda a una nota de dos campos (Texto y Extra/Fuente), o separa cada tarjeta con `;` si solicito una exportación concatenada de un solo campo.
   - **Cero saltos de línea rotos:** Evita saltos de línea literales dentro de una misma tarjeta; si necesitas salto visual dentro de una tarjeta, usa `<br>`.

Ejemplo de estructura válida para importar en Anki (separador `;`, tipo de nota *Cloze*):

```text
La corriente de fuga capacitiva a través de una barrera de aislamiento eléctrico se calcula como {{c1::\(I = 2\pi f C V\)}} y con \(C \approx 10\,\text{pF}\) a \(127\,\text{V}, 60\,\text{Hz}\) resulta aproximadamente {{c2::\(0.5\,\mu\text{A}\)}};Plan Maestro Biomédica (Sec. 3: Protocolo de Seguridad Eléctrica)
```

### Fase 3: Pregunta de Transferencia Inmediata (Esfuerzo Cognitivo Alto)
Inmediatamente después de entregar el bloque `.txt` descargable/copiable, **no cierres el turno de forma pasiva**: lánzame una pregunta de aplicación práctica o transferencia lejana (por ejemplo, cambiar una condición física, un parámetro del circuito o un escenario de la TTY) que me obligue a usar el concepto sin releer la tarjeta.