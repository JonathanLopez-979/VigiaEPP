
import streamlit as st
import pandas as pd
import os

# Configuracion de la pagina
st.set_page_config(
    page_title="Sistema de Monitoreo EPP",
    page_icon="🦺",
    layout="wide"
)

st.title("Sistema de Monitoreo de EPP")
st.write("Panel de seguimiento de incidencias de seguridad laboral")

archivo_csv = "incidentes_epp.csv"

# Verificar que exista el archivo
if not os.path.exists(archivo_csv):
    st.warning("Todavia no existe el archivo de incidencias.")
    st.stop()

# Leer los registros
try:
    datos = pd.read_csv(archivo_csv, encoding="utf-8-sig")
except pd.errors.EmptyDataError:
    st.warning("El archivo de incidencias esta vacio.")
    st.stop()

# Verificar que tenga registros
if datos.empty:
    st.info("Todavia no se han registrado incidencias.")
    st.stop()

# Calcular estadisticas
total = len(datos)

falta_casco = (
    datos["Incumplimiento"] == "FALTA CASCO"
).sum()

falta_chaleco = (
    datos["Incumplimiento"] == "FALTA CHALECO"
).sum()

personas = datos["ID Persona"].nunique()

# Boton para actualizar
if st.button("Actualizar informacion"):
    st.rerun()

st.divider()

# Mostrar indicadores
st.subheader("Resumen de incidencias")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total de incidencias", total)
col2.metric("Falta de casco", int(falta_casco))
col3.metric("Falta de chaleco", int(falta_chaleco))
col4.metric("IDs registrados", personas)

st.divider()

# Grafica
st.subheader("Incidencias por tipo")

grafica = pd.DataFrame({
    "Tipo de incidencia": ["Falta de casco", "Falta de chaleco"],
    "Cantidad": [int(falta_casco), int(falta_chaleco)]
})

st.bar_chart(
    grafica.set_index("Tipo de incidencia")
)

st.divider()

# Historial
st.subheader("Historial de incidencias")

# Ordenar por fecha y hora
datos["Fecha y hora"] = pd.to_datetime(
    datos["Fecha"] + " " + datos["Hora"],
    format="%d/%m/%Y %H:%M:%S",
    errors="coerce"
)

datos = datos.sort_values(
    by="Fecha y hora",
    ascending=False
)

st.dataframe(
    datos.drop(columns=["Fecha y hora"]),
    use_container_width=True,
    hide_index=True
)
