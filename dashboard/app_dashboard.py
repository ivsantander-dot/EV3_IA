import json
from pathlib import Path

import pandas as pd
import streamlit as st

st.title("Dashboard Observabilidad - Agente Aseguradora del Pacífico")

ruta_log = Path(__file__).resolve().parent.parent / "logs" / "observability_traces.jsonl"

if not ruta_log.exists():
    st.warning("Primero ejecuta src/ejecutar_pruebas.py para generar los logs.")
    st.stop()

filas = []
with open(ruta_log, "r", encoding="utf-8") as f:
    for linea in f:
        if linea.strip():
            filas.append(json.loads(linea))

df = pd.DataFrame(filas)

# Cálculo simple de consistencia en preguntas repetidas
grupos_repetidos = df.groupby("pregunta_segura")
consistentes = 0
total_grupos = 0

for pregunta, grupo in grupos_repetidos:
    if len(grupo) >= 2:
        total_grupos = total_grupos + 1
        mismas_tools = grupo["herramientas"].astype(str).nunique() == 1
        misma_precision = grupo["precision"].nunique() == 1
        if mismas_tools and misma_precision:
            consistentes = consistentes + 1

if total_grupos > 0:
    consistencia_pct = (consistentes / total_grupos) * 100
else:
    consistencia_pct = 100.0

# Filtro por tipo de escenario
tipos = ["Todos"] + list(df["tipo_escenario"].unique())
seleccion = st.selectbox("Filtrar por tipo de escenario:", tipos)

if seleccion != "Todos":
    df = df[df["tipo_escenario"] == seleccion]

# Fila 1: Indicadores de Calidad (IE1)
st.subheader("Indicadores de Calidad y Confiabilidad (IE1)")
c1, c2, c3 = st.columns(3)
c1.metric("Precisión promedio", f"{df['precision'].mean() * 100:.1f}%")
c2.metric("Consistencia (repetidas)", f"{consistencia_pct:.1f}%")
c3.metric("Frecuencia de errores", f"{(df['estado'] == 'error').mean() * 100:.1f}%")

# Fila 2: Indicadores de Desempeño y Recursos (IE2)
st.subheader("Indicadores de Desempeño y Recursos (IE2)")
r1, r2, r3 = st.columns(3)
r1.metric("Latencia promedio", f"{df['latencia_ms'].mean():.1f} ms")
r2.metric("Memoria pico promedio", f"{df['memoria_kb'].mean():.1f} KB")
r3.metric("Tokens aprox. total", int(df["tokens_aprox"].sum()))

# Gráficos
st.subheader("Latencia por escenario (ms)")
st.bar_chart(df.set_index("escenario")["latencia_ms"])

st.subheader("Uso de memoria pico por escenario (KB)")
st.bar_chart(df.set_index("escenario")["memoria_kb"])

st.subheader("Precisión por escenario (0 o 1)")
st.bar_chart(df.set_index("escenario")["precision"])

# Tabla con registros
st.subheader("Registro de trazas")
st.dataframe(
    df[
        [
            "fecha",
            "escenario",
            "estado",
            "latencia_ms",
            "memoria_kb",
            "tokens_aprox",
            "precision",
            "herramientas",
            "pregunta_segura",
        ]
    ]
)