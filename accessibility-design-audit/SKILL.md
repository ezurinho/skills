---
name: accessibility-design-audit
description: Auditar y mejorar la accesibilidad de diseños, prototipos, componentes y sistemas de diseño en Figma desde UX/UI, usando WCAG 2.2 A y AA y separando requisitos normativos de buenas prácticas. Usar para auditorías de accesibilidad de diseño, revisión de contraste, foco, navegación, formularios, contenido, movimiento, responsive, componentes o checklists en Figma. Limitar el análisis a decisiones y anotaciones de diseño; no entrar en HTML, ARIA ni código.
---

# Auditoría de accesibilidad de diseño en Figma

Evaluar lo que puede decidirse o verificarse en diseño. No declarar conformidad WCAG completa: una auditoría de Figma no permite comprobar por sí sola implementación, tecnologías de asistencia ni comportamiento final.

## Flujo de trabajo

1. Confirmar alcance: pantallas, componentes, variantes, breakpoints, flujos críticos y nivel objetivo. Usar WCAG 2.2 AA si no se especifica otro.
2. Inspeccionar el archivo de Figma con los métodos de la sección "Inspección en Figma". Si no se puede inspeccionar, pedir capturas, prototipo o exportaciones necesarias y declarar la limitación.
3. Leer [references/wcag-2.2-design-reference.md](references/wcag-2.2-design-reference.md) antes de citar criterios, umbrales o niveles.
4. Auditar estados base, hover, focus, active, selected, disabled, loading, empty, success y error cuando correspondan.
5. Revisar cada hallazgo en todos los componentes, variantes y tokens que puedan compartir la causa.
6. Entregar hallazgos trazables y propuestas a nivel de diseño. Separar requisito WCAG, recomendación y comprobación pendiente en producto implementado.

## Inspección en Figma

Trabajar sobre valores reales, no sobre percepción visual.

- Usar Dev Mode o el panel de inspección para leer valores efectivos: color con opacidad aplicada, tamaño y peso de fuente, dimensiones de área de interacción, espaciado.
- Contraste: calcularlo con los colores compuestos finales, resolviendo capas, opacidades y efectos. Comprobar cada estado (base, hover, focus, active, selected, disabled, error) y cada modo de color de las variables (claro, oscuro, alto contraste u otros definidos).
- Cuando el fondo sea un degradado, una imagen o un vídeo, no estimar. Medir el punto más desfavorable o declarar **No tengo suficientes datos** e indicar qué composición hace falta.
- Reflow y texto ampliado: revisar constraints, auto-layout, min y max width, y truncamientos para prever el comportamiento a 320 CSS px de ancho o 256 CSS px de alto y con texto al 200 %.
- Estados de foco: revisarlos en las variantes del componente, no solo en la instancia de la pantalla.
- Estructura semántica prevista: leer nombres de capa, estilos de texto y anotaciones para inferir jerarquía de encabezados, grupos, listas y tablas. Anotar la intención sin prescribir marcado.
- Comprobar que las decisiones se apoyan en tokens, estilos y variables, no en valores sueltos que impidan una corrección reutilizable.

## Áreas de revisión

### Percepción visual y contenido

- Medir contraste con los colores efectivos, incluidas transparencias, degradados, imágenes y todos los estados.
- Comprobar que color, posición, forma o dirección no sean el único medio para comunicar información o instrucciones.
- Revisar jerarquía, orden de lectura previsto, imágenes informativas, iconos, gráficas y contenido audiovisual.
- Identificar texto incrustado en imágenes cuando podría representarse como texto.

### Layout, zoom y adaptación

- Revisar diseños y componentes para reflow equivalente a 320 CSS px de ancho o 256 CSS px de alto, según la orientación del contenido.
- Comprobar que el diseño admite texto ampliado al 200 % y los ajustes de espaciado de texto definidos por WCAG sin pérdida de contenido ni funcionalidad.
- Señalar contenido bidimensional que entra en una excepción legítima, como tablas de datos o diagramas que requieren dos dimensiones.

### Interacción y navegación

- Diseñar foco visible para toda interacción por teclado y un orden lógico que conserve significado y operabilidad.
- Revisar que contenido activado por hover o foco pueda mantenerse, descartarse y no desaparezca de forma inesperada.
- Comprobar alternativas a gestos multipunto, gestos basados en trazado y arrastre.
- Revisar tamaño y separación de targets según 2.5.8. Tratar 44 × 44 CSS px como mejora AAA, no como mínimo AA.
- Revisar que el foco no quede oculto por cabeceras, banners, overlays u otro contenido creado por el producto.

### Formularios, ayuda y autenticación

- Diseñar labels visibles, instrucciones necesarias, requisitos previos, estados de error específicos y sugerencias de corrección.
- Incluir prevención o reversibilidad para decisiones legales, financieras, de datos o de evaluación, según aplique.
- Evitar pedir de nuevo información ya introducida en el mismo proceso cuando pueda seleccionarse o reutilizarse.
- Mantener mecanismos de ayuda en un orden relativo consistente.
- No diseñar autenticación que dependa únicamente de recordar, transcribir o resolver una prueba cognitiva sin alternativa o asistencia permitida.

### Movimiento, tiempo y destellos

- Proporcionar control para contenido automático o en movimiento cuando lo exige WCAG.
- Diseñar una experiencia equivalente con movimiento reducido para animación activada por interacción, salvo que sea esencial.
- Señalar cualquier contenido con destellos para validación específica; no inferir cumplimiento solo desde un frame estático.

### Consistencia y sistema de diseño

- Revisar tokens de color, tipografía, espaciado y foco antes que instancias aisladas.
- Comprobar que componentes con la misma función se identifiquen de forma consistente.
- Proponer correcciones en el nivel reutilizable más alto posible: token, componente, variante, patrón o plantilla.

## Reglas de exactitud

- No convertir recomendaciones como texto de cuerpo de 16 px, interlineado de 1.5 o líneas de 80 caracteres en requisitos WCAG.
- No usar px como equivalencia directa de los umbrales tipográficos de 18 pt y 14 pt bold. Para web, tratarlos aproximadamente como 24 CSS px y 18.5 CSS px, respectivamente, y comprobar la fuente real.
- No afirmar que todo borde de control necesita 3:1. Evaluar la información visual necesaria para identificar el control y sus estados, con las excepciones de 1.4.11.
- No exigir un único H1 como criterio WCAG. Exigir títulos y labels descriptivos y una jerarquía coherente; anotar la estructura semántica prevista sin prescribir código.
- No asignar severidad automáticamente por número o nivel WCAG. Basarla en impacto, alcance, frecuencia y bloqueo del flujo.
- Si faltan datos necesarios, escribir literalmente: **No tengo suficientes datos** y especificar qué falta.

## Formato de entrega

Incluir primero alcance, material revisado, limitaciones y resumen por severidad. Para cada hallazgo documentar:

| Campo | Contenido |
|---|---|
| Ubicación | Pantalla, frame, componente, variante o token |
| Hallazgo | Problema observable, sin mezclarlo con la solución |
| Evidencia | Valores medidos, estado y comparación relevante |
| Referencia | Criterio WCAG 2.2 y nivel, o “buena práctica” |
| Impacto | Personas y tarea afectadas |
| Severidad | Crítica, alta, media o baja, con justificación |
| Recomendación | Cambio concreto en Figma, preferentemente reutilizable |
| Verificación | Cómo comprobar la corrección y qué queda pendiente en desarrollo |

No presentar como aprobado lo que solo pueda verificarse en el producto implementado.
