# Madrid Road Safety Intelligence

## Entrega DAVD · Madrid Road Safety Analytics

La versión implementada analiza los siniestros de tráfico registrados por la Policía Municipal de Madrid entre 2023 y 2025. El panel y el notebook usan un índice de prioridad para orientar inspecciones de seguridad vial por distrito y por celda de 500 metros.

- [Panel interactivo](davd/panel.html). Descarga el HTML y ábrelo en el navegador.
- [Notebook ejecutado](davd/Madrid_Road_Safety_Analytics.ipynb) con el análisis y las conclusiones.
- [Instrucciones de ejecución](davd/README.md) y acceso a los rankings.

El panel incluye comparativas por tipo de siniestro, edad, vehículo y distrito, un ranking específico por cruces y un estimador de gravedad entrenado con 2023–2024 y evaluado en 2025.

## Despliegue en GitHub Pages

En la última fase de la entrega, configura **Settings → Pages → Source → GitHub Actions** y ejecuta **Actions → Publicar panel DAVD → Run workflow** desde `main`. El flujo manual publica el panel y los tres rankings. Cada avance se puede subir antes sin activar el despliegue.

<details>
<summary>Propuesta y planificación inicial</summary>

## Descripción

Madrid Road Safety Intelligence es una aplicación interactiva basada en los datos abiertos oficiales de accidentes de tráfico del Ayuntamiento de Madrid. Permitirá analizar patrones espaciales y temporales, explorar factores asociados a una mayor gravedad y apoyar la priorización de zonas e intersecciones para su estudio.

La aplicación combinará un mapa, gráficos con filtros y un modelo de clasificación de gravedad. Su finalidad será facilitar el análisis de posibles actuaciones sobre infraestructura y señalización, así como la planificación preventiva. El modelo estimará la gravedad condicionada a las características de un accidente, no la probabilidad de que ocurra.

## Objetivos

- Analizar la distribución espacial y temporal de los accidentes registrados.
- Comparar patrones por distrito, tipo de accidente, vehículo y perfil de las personas implicadas.
- Identificar zonas e intersecciones que merezcan un estudio más detallado por la concentración de accidentes y sus consecuencias.
- Explorar características asociadas a accidentes con lesiones graves o fallecimiento registrado.
- Desarrollar y evaluar un modelo que estime la gravedad condicionada a las características de un accidente.
- Desplegar una aplicación interactiva accesible que facilite la consulta y comparación de los resultados.

## Plan de trabajo inicial

| Periodo de 2026 | Trabajo previsto |
| --- | --- |
| 5-11 de octubre | Adquisición y auditoría de los datos de 2019-2025; definición de indicadores. |
| 12-25 de octubre | Análisis exploratorio; desarrollo del mapa y los filtros. |
| 26 de octubre-8 de noviembre | Entrenamiento y evaluación temporal de los modelos de gravedad. |
| 9-22 de noviembre | Integración, comprobaciones y despliegue de la aplicación. |
| 23-30 de noviembre | Documentación y preparación de la presentación. |

</details>
