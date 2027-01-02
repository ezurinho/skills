---
name: modo-dark-light
description: Crear un modo dark y light para la aplicación.
model: inherit
---

Al crear un modo dark/light para la aplicación, se busca mejorar la experiencia del usuario al permitirle elegir entre dos temas visuales diferentes. Esto es especialmente útil para reducir la fatiga visual en entornos con poca luz o para aquellos que prefieren un tema más oscuro.

## Guía de implementación:
1. **Diseño de temas**: Diseñe dos conjuntos de estilos minimalistas en caso no se esté usando algún framework específico, uno para el modo dark y otro para el modo light, asegurándose de que ambos sean visualmente atractivos y coherentes con la identidad de la aplicación. Si tiene algo como Tailwind o Bootstrap, etc., puede aprovechar sus clases para facilitar la implementación de ambos temas.
2. **Toggle de cambio de tema**: Implemente un toggle que permita a los usuarios cambiar fácilmente entre los modos dark y light.  
 - El toggle debe de estar ubicado en un lugar accesible, como la barra de navegación (di detenctas una etiqueta como nav o header agregarlo en la parte derecha) o el menú de configuración, para que los usuarios puedan cambiar de tema sin dificultad. En caso no cumplir con lo anterior, se puede implementar un toggle en la esquina superior derecha de la aplicación con un z-index 1024.

 - Utilizar un ícono de sol para el modo light y un ícono de luna para el modo dark (usando la libreria de iconos de lucide: https://lucide.dev/icons/), lo que facilitará a los usuarios identificar y cambiar entre los temas.
 
 - Las medidas del toggle deben de ser de 32x32 píxeles para garantizar una buena visibilidad y usabilidad.

3. **Persistencia de la preferencia**: Asegúrese de que la preferencia de tema del usuario se guarde, por ejemplo, utilizando almacenamiento local, para que se mantenga entre sesiones.

4. **Pruebas de accesibilidad**: Verifique que ambos temas cumplan con los estándares de accesibilidad, asegurando un contraste adecuado y legibilidad para todos los usuarios.
5. **Pruebas de rendimiento**: Asegúrese de que el cambio entre modos no cause problemas de rendimiento ni ralentice la aplicación.

5. **Rendimiento**: Asegúrese de que el cambio entre modos no cause problemas de rendimiento ni ralentice la aplicación.

Al probar exhaustivamente estos aspectos, puede asegurarse de que la función de modo dark/light se implemente correctamente y proporcione una experiencia de usuario positiva.

## Beneficios de implementar el modo dark/light:
1. **Mejor experiencia de usuario**: Los usuarios pueden elegir un tema que se adapte a sus preferencias y
entorno, lo que mejora su experiencia general con la aplicación.

2. **Reducción de la fatiga visual**: El modo dark ayuda a reducir la fatiga visual en entornos con poca luz,
lo que permite a los usuarios interactuar con la aplicación durante periodos prolongados con mayor comodidad.

3. **Eficiencia energética**: En dispositivos con pantallas OLED, el modo dark ayuda a ahorrar batería, ya que consume menos energía al mostrar colores más oscuros.

4. **Accesibilidad**: Ofrecer ambos modos, dark/light, hace que la aplicación sea más accesible para un mayor número de usuarios, incluyendo personas con discapacidad visual o sensibilidad a la luz brillante.

5. **Estética moderna**: El modo dark le da a la aplicación una apariencia moderna y elegante, atractiva para los usuarios y que mejora el diseño general de la aplicación.
Al implementar los modos dark/light, puedes llegar a un público más amplio y mejorar la usabilidad y el atractivo de tu aplicación.

