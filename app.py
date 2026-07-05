"""
Dashboard - Análisis de Calidad de Vinos (Wine Quality Dataset)
UCI Machine Learning Repository: https://archive.ics.uci.edu/dataset/186/wine+quality

Integrantes: Javier Acuña - 8-1032-2295
             Rafael Rivera - 8-1037-533

Cómo correr:
    1. pip install -r requirements.txt
    2. Colocar winequality-red.csv y winequality-white.csv dentro de la carpeta data/
       (descargar desde https://archive.ics.uci.edu/static/public/186/wine+quality.zip)
    3. python app.py
    4. Abrir http://127.0.0.1:8050 en el navegador
"""

import os
import pandas as pd
import numpy as np
import plotly.express as px
from dash import Dash, dcc, html, Input, Output
from flask import Flask

# ---------------------------------------------------------------------------
# 1. BACKEND: CARGA Y TRATAMIENTO DE DATOS
# ---------------------------------------------------------------------------

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


def cargar_dataset():
    """
    Carga los dos archivos del dataset Wine Quality (tinto y blanco),
    les agrega una columna 'tipo' para poder diferenciarlos y los une
    en un solo DataFrame.
    """
    ruta_red = os.path.join(DATA_DIR, "winequality-red.csv")
    ruta_white = os.path.join(DATA_DIR, "winequality-white.csv")

    # El archivo original de UCI usa ';' como separador, no ','
    df_red = pd.read_csv(ruta_red, sep=";")
    df_white = pd.read_csv(ruta_white, sep=";")

    df_red["tipo"] = "Tinto"
    df_white["tipo"] = "Blanco"

    df = pd.concat([df_red, df_white], ignore_index=True)
    return df


def tratar_datos(df):
    """
    Tratamiento de datos para el documento de la tarea:
    - El dataset de UCI no reporta valores nulos, pero igual lo verificamos.
    - Se eliminan duplicados exactos.
    - Se revisan outliers extremos en variables clave (no se eliminan,
      solo se reportan, ya que pueden representar vinos reales de muy
      buena o muy mala calidad).
    """
    nulos_antes = df.isnull().sum().sum()
    duplicados_antes = df.duplicated().sum()

    df = df.drop_duplicates().reset_index(drop=True)

    # Si en algún momento aparecieran nulos (ej. al usar otro dataset
    # similar), este es el tratamiento sugerido en el laboratorio de
    # datos faltantes: forward-fill seguido de backward-fill.
    if df.isnull().sum().sum() > 0:
        df = df.ffill().bfill()  # fillna(method=...) está deprecado en pandas >= 2.2

    print(f"[Tratamiento de datos] Nulos detectados: {nulos_antes}")
    print(f"[Tratamiento de datos] Duplicados eliminados: {duplicados_antes}")

    return df


df = tratar_datos(cargar_dataset())

# Variables numéricas disponibles para los controles del dashboard.
# Usamos select_dtypes(include="number") en lugar de comparar dtype != "object"
# porque en pandas modernos (Python 3.13+) las columnas de texto pueden tener
# StringDtype u otros tipos que no son "object", y se colarían en la lista.
variables_numericas = [
    c for c in df.select_dtypes(include="number").columns if c != "quality"
]

# ---------------------------------------------------------------------------
# 2. FRONTEND: DASHBOARD CON FLASK + DASH + PLOTLY
# ---------------------------------------------------------------------------

# Dash corre sobre un servidor Flask. Lo creamos explícito para poder
# referenciarlo (server) si luego se necesita desplegar en PythonAnywhere.
server = Flask(__name__)
app = Dash(__name__, server=server)
app.title = "Dashboard - Wine Quality"


def generar_heatmap():
    """Gráfica estática: matriz de correlación entre variables y calidad."""
    corr = df[variables_numericas + ["quality"]].corr()
    fig = px.imshow(
        corr,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        title="Matriz de correlación entre variables fisicoquímicas y calidad",
    )
    return fig

app.layout = html.Div(
    style={"fontFamily": "Arial, sans-serif", "margin": "30px"},
    children=[
        html.H1("Dashboard de Análisis - Calidad de Vinos (Vinho Verde)"),
        html.P(
            "Dataset: UCI Machine Learning Repository - Wine Quality "
            "(Cortez et al., 2009). Variables fisicoquímicas vs. calidad "
            "sensorial (0-10)."
        ),

        html.Hr(),

        # --------------------- CONTROLES (CALLBACKS) ---------------------
        html.Div(
            style={"display": "flex", "gap": "40px", "marginBottom": "20px"},
            children=[
                html.Div([
                    html.Label("Variable a analizar:"),
                    dcc.Dropdown(
                        id="dropdown-variable",
                        options=[{"label": v, "value": v} for v in variables_numericas],
                        value="alcohol",
                        clearable=False,
                    ),
                ], style={"width": "300px"}),

                html.Div([
                    html.Label("Tipo de vino:"),
                    dcc.RadioItems(
                        id="radio-tipo",
                        options=[
                            {"label": "Ambos", "value": "Ambos"},
                            {"label": "Tinto", "value": "Tinto"},
                            {"label": "Blanco", "value": "Blanco"},
                        ],
                        value="Ambos",
                        inline=True,
                    ),
                ]),
            ],
        ),

        # --------------------- GRÁFICAS (mínimo 4) ---------------------
        html.Div(
            style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "20px"},
            children=[
                dcc.Graph(id="grafica-histograma"),   # Reacciona a los 2 controles
                dcc.Graph(id="grafica-scatter"),      # Reacciona a los 2 controles
                dcc.Graph(id="grafica-boxplot"),       # Reacciona al filtro de tipo
                dcc.Graph(id="grafica-heatmap", figure=generar_heatmap()),  # Estática: correlación entre variables
            ],
        ),
    ],
)

# ---------------------------------------------------------------------------
# 3. CALLBACKS (mínimo 2 requeridos)
# ---------------------------------------------------------------------------


def filtrar_por_tipo(tipo):
    if tipo == "Ambos":
        return df
    return df[df["tipo"] == tipo]


@app.callback(
    Output("grafica-histograma", "figure"),
    Input("dropdown-variable", "value"),
    Input("radio-tipo", "value"),
)
def actualizar_histograma(variable, tipo):
    """Callback 1: actualiza el histograma según la variable y el tipo de vino elegidos."""
    datos = filtrar_por_tipo(tipo)
    fig = px.histogram(
        datos,
        x=variable,
        color="tipo" if tipo == "Ambos" else None,
        nbins=30,
        title=f"Distribución de '{variable}' ({tipo})",
        marginal="box",
    )
    return fig


@app.callback(
    Output("grafica-scatter", "figure"),
    Input("dropdown-variable", "value"),
    Input("radio-tipo", "value"),
)
def actualizar_scatter(variable, tipo):
    """Callback 2: actualiza el scatter (variable elegida vs. calidad) según el tipo de vino."""
    datos = filtrar_por_tipo(tipo)
    fig = px.scatter(
        datos,
        x=variable,
        y="quality",
        color="tipo" if tipo == "Ambos" else None,
        title=f"Relación entre '{variable}' y la calidad ({tipo})",
        opacity=0.6,
    )
    return fig


# ---------------------------------------------------------------------------
# 4. GRÁFICAS ESTÁTICAS (no requieren callback, pero cuentan para el mínimo de 4)
# ---------------------------------------------------------------------------

@app.callback(
    Output("grafica-boxplot", "figure"),
    Input("radio-tipo", "value"),  # se actualiza igual al cambiar el filtro, aunque no es obligatorio
)
def actualizar_boxplot(tipo):
    datos = filtrar_por_tipo(tipo)
    fig = px.box(
        datos,
        x="tipo" if tipo == "Ambos" else None,
        y="quality",
        points="outliers",
        title="Distribución de la calidad por tipo de vino",
    )
    return fig


# ---------------------------------------------------------------------------
# 5. EJECUCIÓN
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True, port=8050)
