# Ejecución en una carpeta de trabajo nueva

Resolver las rutas de scripts desde esta skill. Ejecutar con Python 3.9+ y una versión reciente de FFmpeg con libx264, AAC y libass para subtítulos. Usar archivos multimedia locales de confianza, nunca listas de reproducción ni rutas de red. No instalar fuentes globalmente. Mantener originales intactos.

~~~sh
python /ruta/scripts/editor.py scan revision toma1.mov toma2.mp4
python /ruta/scripts/musica.py viaje 40 fondo.wav
python /ruta/scripts/editor.py render plan.json final.mp4
~~~

Cada subcarpeta de revisión contiene imágenes y un index.json con tiempos en segundos, pistas y silencios de al menos 350 ms por debajo de −35 dB. Se muestrea al inicio, tras 5 s desde la última captura hasta 120 s de duración de fuente o 10 s en fuentes más largas, y ante cambios visuales fuertes. Revisar también el final. Para precisar un corte usar, por ejemplo, ffmpeg -ss 2 -i toma1.mov -t 2 -vf fps=6,scale=480:-2 detalle%03d.jpg. Revisar el movimiento real si hay dudas. Para videos largos procesar por lotes y verificar espacio.

## Plan mínimo con música

~~~json
{
  "size": [1080,1920],
  "crop": false,
  "cuts": [["toma1.mov",1.2,4.6,0],["toma2.mp4",0.5,3.7,0]],
  "music": "fondo.wav",
  "music_gain": 0.65
}
~~~

Usar segundos de la fuente y ganancia lineal (0 silencia, 1 conserva). Rutas relativas al directorio de ejecución. Ajustar el tamaño al material, usar dimensiones pares. El ajuste predeterminado conserva el cuadro con bandas. Activar crop solo tras verificar el recorte central o preparar planos reencuadrados individualmente. Salida SDR H.264 a 30 fps con AAC estéreo. Convertir HDR a SDR con mapeo tonal verificado antes de usar el script. Para conservar HDR o cambiar cadencia adaptar el proceso. Evitar recodificaciones de prueba a resolución completa.

Omitir music para prescindir de pista. La base sintética ofrece calma (74 BPM), viaje (104) y urbano (122). Generar al menos la duración del video. El mezclador repite música corta, aplica fundidos y reduce la música al detectar señal en el audio principal. Para temas con final definido, preparar primero una versión de la duración exacta. Agregar voice con ruta a una narración alineada desde el segundo cero, incluyendo pausas. Bajar o silenciar ambiente bajo narración. Ajustar niveles escuchando el resultado. Medir con ffmpeg -i final.mp4 -af ebur128=peak=true -f null - y revisar picos y voz antes de entregar.

## Texto opcional

Agregar srt con ruta a un SRT UTF-8 sobre la línea de tiempo final. Mantener dos líneas como máximo, alto contraste y márgenes para la interfaz móvil. Usar family para una fuente instalada, por ejemplo Nunito para un tono cercano, Inter para claridad, Montserrat para énfasis o Playfair Display para estilo editorial. Comprobar disponibilidad con fc-match y revisar el nombre real. Para una TTF u OTF adjunta usar font con su ruta. fc-scan detecta la familia interna, si falta indicarla en family. Usar points para ajustar tamaño en unidades de estilo ASS, comenzar con 18 en horizontal o 13 en vertical. Revisar visualmente glifos y saltos en una muestra antes del render largo. Si se pide SRT separado, entregarlo aparte y omitir srt del render.
