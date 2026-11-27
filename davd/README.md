# Madrid Road Safety Analytics

Proyecto DAVD sobre los siniestros de tráfico registrados por la Policía Municipal de Madrid en 2023–2025.

- Abre **panel.html** para presentar el análisis. Funciona en el navegador sin conexión. El selector cambia el periodo en todas las visualizaciones. Las celdas del mapa y del gráfico horario muestran su detalle al pasar el cursor o pulsar.
- Abre **Madrid_Road_Safety_Analytics.ipynb** en Jupyter para consultar el análisis ejecutado, las comprobaciones y las conclusiones. Mantén el notebook junto a **analisis.py**, **modelo.py** y **panel_template.html**.
- Los ficheros **ranking_distritos.csv**, **ranking_celdas.csv** y **ranking_intersecciones.csv** contienen todos los puestos por periodo. Usan punto y coma y coma decimal. Las coordenadas indican la esquina suroeste de cada celda UTM de 500 × 500 metros.
- Ejecuta `python analisis.py` desde esta carpeta para descargar los CSV oficiales y regenerar el panel, los rankings y **resultados.json**. El script requiere Python 3.10 o posterior y usa solo la biblioteca estándar. Tras la primera descarga, puedes ejecutar `python analisis.py --offline` para reutilizar los archivos de **data/**.

El estimador de gravedad usa un Naive Bayes categórico entrenado con 2023–2024 y evaluado con 2025. Desde el panel se pueden probar combinaciones de tipo de siniestro, distrito, franja horaria, día y meteorología y consultar las métricas frente a la referencia constante.

El índice da un 40 % de peso al volumen y un 60 % al volumen de siniestros graves o mortales, con normalización por el máximo del periodo y la escala. Su uso es priorizar inspecciones según los registros observados.

Fuente y licencia. [Ayuntamiento de Madrid, Accidentes de tráfico de la ciudad de Madrid](https://datos.madrid.es/dataset/300228-0-accidentes-trafico-detalle) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
