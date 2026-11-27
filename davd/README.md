# Metodología y resultados

El análisis cuenta siniestros por expediente y personas por registro. El índice de prioridad combina el volumen total de siniestros (40 %) y el volumen de siniestros graves o mortales (60 %). Cada componente se normaliza por el máximo del periodo dentro de la misma escala espacial.

## Rankings

- [Distritos](ranking_distritos.csv)
- [Celdas de 500 × 500 metros](ranking_celdas.csv)
- [Intersecciones identificadas en los registros](ranking_intersecciones.csv)

Los CSV contienen el ranking completo por periodo, con punto y coma como separador y coma decimal. Las coordenadas UTM corresponden a la esquina suroeste de cada celda.

## Estimación de gravedad

El modelo Naive Bayes categórico usa el tipo de siniestro, el distrito, la franja horaria, el grupo de día y la meteorología. Se entrenó con 2023–2024 y se evaluó en 2025. El [notebook ejecutado](Madrid_Road_Safety_Analytics.ipynb) muestra las métricas frente a una predicción constante.

## Reproducción

Desde esta carpeta, `python analisis.py` descarga los CSV municipales y genera el panel, los rankings y los resultados agregados. Requiere Python 3.10 o posterior y su biblioteca estándar. Con los datos ya descargados, `python analisis.py --offline` reproduce el análisis sin conexión.

[Datos del Ayuntamiento de Madrid](https://datos.madrid.es/dataset/300228-0-accidentes-trafico-detalle) · [Licencia CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
