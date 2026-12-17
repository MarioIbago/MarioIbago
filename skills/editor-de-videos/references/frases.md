# Subtítulos animados por frases

1. Alinear las palabras con el montaje definitivo. Conservar el sentido, las negaciones y los nombres. Mostrar la frase entera desde el inicio de la intervención. Si es larga, dividir por cláusulas o pausas naturales, sin separar artículos de sustantivos ni dejar una palabra aislada. Evitar el efecto de una palabra por pantalla.
2. Usar una o dos líneas. Como guía, buscar 12–17 caracteres por segundo y al menos un segundo por bloque cuando la voz lo permita. Medir la frase con la fuente real y el énfasis al máximo. En vertical reservar aproximadamente 10 % a la izquierda, 15 % a la derecha y 22 % abajo para la interfaz. En horizontal centrar en el tercio inferior. Ajustar para no cubrir caras o información.
3. Elegir una idea por frase, normalmente una o dos palabras significativas, una cifra o un nombre. Al oírla, aumentar su tamaño un 20–30 % en unos 120 ms y estabilizarlo ligeramente por encima del resto. Mantener el resto legible, sin parpadeo. Usar contraste y contorno. Evitar saltos de línea durante el cambio. Si se pide movimiento reducido, sustituir la escala por color estable.
4. Usar ASS con libass sobre el montaje sin SRT incrustado. Ejemplo para 1080 × 1920 a partir de una frase hipotética en la que la playa empieza 850 ms después del inicio del bloque. Los tiempos de t son relativos al bloque en milisegundos. Sustituir por marcas reales. Para fuentes adjuntas usar fontsdir y la familia interna. Para una versión vertical mantener las palabras horizontales y los saltos naturales.

~~~ass
[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Frase,Montserrat,72,&H00FFFFFF,&H00FFFFFF,&H00161310,&H80000000,-1,0,0,0,100,100,0,0,1,4,1,2,110,165,440,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:02.40,Frase,,0,0,0,,{\an5\pos(512,1320)}Hoy fuimos a
Dialogue: 0,0:00:00.00,0:00:02.40,Frase,,0,0,0,,{\an5\pos(512,1415)}{\t(850,970,\fscx128\fscy128\1c&H9DDDFF&)\t(970,1120,\fscx114\fscy114)}la playa{\rFrase}
~~~

Ejecutar ffmpeg -i montaje.mp4 -vf "ass=frases.ass" -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a copy -movflags +faststart final.mp4 para una entrada MP4 compatible. Revisar antes, durante y después del énfasis. Si el texto se desplaza, fijar cada línea por separado con posición explícita. Para SRT aparte exportar también una copia de texto plano sin las etiquetas ASS.
