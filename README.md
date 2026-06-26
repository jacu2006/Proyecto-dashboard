# Dashboard - Wine Quality (UCI)

Dashboard interactivo construido con **Flask + Dash + Plotly** para analizar el
dataset [Wine Quality](https://archive.ics.uci.edu/dataset/186/wine+quality)
de UCI Machine Learning Repository (Cortez et al., 2009).

## Integrantes
- [Nombre Apellido - Cédula]
- [Nombre Apellido - Cédula]
- [Nombre Apellido - Cédula]

## Contenido del dataset
- 11 variables fisicoquímicas (acidez, azúcar residual, alcohol, pH, etc.)
- 1 variable de salida: `quality` (puntaje sensorial de 0 a 10)
- Dos subconjuntos: vino tinto y vino blanco ("Vinho Verde", Portugal)
- Sin valores nulos reportados (se verifica de todas formas en el código)

## Instalación

```bash
pip install -r requirements.txt
```

## Datos

1. Descargar el dataset desde:
   https://archive.ics.uci.edu/static/public/186/wine+quality.zip
2. Extraer `winequality-red.csv` y `winequality-white.csv`
3. Colocarlos dentro de la carpeta `data/` en la raíz del proyecto.

```
proyecto/
├── app.py
├── requirements.txt
├── README.md
└── data/
    ├── winequality-red.csv
    └── winequality-white.csv
```

## Ejecución

```bash
python app.py
```

Abrir en el navegador: http://127.0.0.1:8050

## Funcionalidades del dashboard

- **Histograma** de la variable seleccionada (reacciona a dropdown + filtro de tipo)
- **Scatter plot** variable vs. calidad con línea de tendencia (reacciona a dropdown + filtro de tipo)
- **Boxplot** de calidad por tipo de vino (reacciona al filtro de tipo)
- **Heatmap** de correlación entre todas las variables (estático)

## Tratamiento de datos

- Verificación de nulos (el dataset original no presenta nulos)
- Eliminación de duplicados exactos
- Imputación de respaldo con `ffill`/`bfill` en caso de aparecer nulos

## Referencia

Cortez, P., Cerdeira, A., Almeida, F., Matos, T., & Reis, J. (2009).
*Wine Quality* [Dataset]. UCI Machine Learning Repository.
https://doi.org/10.24432/C56S3T
