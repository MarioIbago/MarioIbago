# Del storyboard al video

Distinguir una referencia de estilo de una petición de gráficos. Si se piden iconos o se da libertad creativa para ilustrar un viaje, elegir pocos motivos del destino o las actividades reales. Si solo se piden iconos estáticos, omitir el storyboard salvo indicación contraria. No incorporar animación por defecto.

## Cuando haya animaciones

1. Antes de animar, seleccionar fotogramas de los clips y ordenar escenas según la historia. Usar ImageGen con los fotogramas pertinentes y la referencia aportada para generar un storyboard en blanco y negro. Ejemplo de encargo para un viaje: «Cuatro viñetas en cuadrícula 2×2, a lápiz negro sobre blanco, encuadre vertical por panel. Llegada en tren, salida a la plaza, paseo y atardecer. Conserva las composiciones de los fotogramas adjuntos. Indica movimiento con flechas, reserva el tercio inferior y evita texto». Adaptar al contenido real. Dividir secuencias largas en hojas.
2. Guardar y revisar la imagen. Asignar a cada viñeta un identificador por posición, clip y tiempos de origen, intervalo en montaje, elemento, posición inicial y final, trayectoria, aceleración y relación con el sonido. Corregir inconsistencias antes de producir. Mostrar el storyboard al usuario cuando sea posible. Continuar sin esperar salvo que haya pedido aprobarlo.
3. Reutilizar esa misma imagen como referencia visual de ImageGen al generar los recursos finales. Solicitar un PNG por icono, fondo transparente real, trazos consistentes, contorno limpio, sin letras, flechas de dirección ni marcos. Elegir color desde los clips o la referencia del usuario. Comprobar transparencia y legibilidad. Para un viaje pueden servir un tren, una maleta o un marcador de mapa. Evitar tapar caras, acciones o subtítulos. Para una ruta exacta usar coordenadas verificadas y dibujar el trazado con código.
4. Ejecutar el plan de viñetas sobre el metraje. Para iconos usar el script indicado abajo. Para animaciones complejas implementar las capas, trayectorias, poses o geometría con código apropiado y componerlas con FFmpeg. El storyboard guía la ejecución, no aparece como diapositiva en el resultado. Comparar inicio, mitad y final de cada animación con su viñeta, revisar continuidad y corregir antes de subir. Alinear con el audio definitivo.
5. Si ImageGen no está disponible, explicar la limitación. Ofrecer una alternativa de bocetos con código o usar material proporcionado sin atribuirlo a ImageGen. No cargar material en servicios externos por cuenta propia.

## Composición de iconos

Ejecutar python /ruta/scripts/iconos.py montaje.mp4 capas.json final.mp4. Usar una lista como esta en capas.json.

~~~json
[{"panel":"A1","png":"tren.png","start":0.4,"end":2.6,"width":0.09,"from":[0.05,0.15],"to":[0.18,0.15]}]
~~~

Tiempos en segundos finales. Ancho relativo al cuadro, posiciones relativas al espacio disponible desde arriba a la izquierda. Usar posiciones iguales para un elemento fijo. Evitar superposición con textos. El movimiento se suaviza al inicio y al final. Verificar de nuevo audio, duración y decodificación tras componer. Conservar el tablero y plan de edición en la sesión, subir solo el video salvo petición adicional.
