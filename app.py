
import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path

# Configuración de la aplicación
st.set_page_config(
    page_title="PYME Secure Monitor",
    page_icon="🛡️",
    layout="wide"
)

# Base de datos
DB = "secure_monitor.db"
CSV = Path("data/demo_hallazgos.csv")


def conectar():
    return sqlite3.connect(DB)


def preparar_base_datos():
    with conectar() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS hallazgos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                activo TEXT,
                tipo TEXT,
                riesgo TEXT,
                descripcion TEXT,
                estado TEXT
            )
        """)

        total = conn.execute(
            "SELECT COUNT(*) FROM hallazgos"
        ).fetchone()[0]

        if total == 0 and CSV.exists():
            datos = pd.read_csv(CSV)
            datos.to_sql(
                "hallazgos",
                conn,
                if_exists="append",
                index=False
            )


def cargar_datos():
    with conectar() as conn:
        return pd.read_sql_query(
            "SELECT * FROM hallazgos",
            conn
        )


preparar_base_datos()

# Título
st.title("🛡️ PYME Secure Monitor")
st.caption("Sistema de inventario y seguimiento de riesgos informáticos")

st.divider()

# Menú lateral
menu = st.sidebar.selectbox(
    "Selecciona una sección",
    [
        "Dashboard",
        "Registrar hallazgo",
        "Consultar riesgos"
    ]
)

datos = cargar_datos()

if menu == "Dashboard":

    st.header("Panel de seguridad")

    total = len(datos)
    abiertos = len(datos[datos["estado"] == "Abierto"])
    criticos = len(datos[datos["riesgo"] == "Crítico"])
    altos = len(datos[datos["riesgo"] == "Alto"])

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total hallazgos", total)
    c2.metric("Abiertos", abiertos)
    c3.metric("Críticos", criticos)
    c4.metric("Riesgo alto", altos)

    st.subheader("Hallazgos por nivel de riesgo")

    resumen = datos["riesgo"].value_counts()
    st.bar_chart(resumen)

    st.subheader("Últimos registros")
    st.dataframe(datos, use_container_width=True)

elif menu == "Registrar hallazgo":

    st.header("Registrar nuevo hallazgo")

    with st.form("nuevo_hallazgo"):

        activo = st.text_input("Nombre del activo")
        tipo = st.selectbox(
            "Tipo",
            ["Equipo", "Servidor", "Web", "Red"]
        )

        riesgo = st.selectbox(
            "Nivel de riesgo",
            ["Bajo", "Medio", "Alto", "Crítico"]
        )

        descripcion = st.text_area("Descripción")
        estado = st.selectbox(
            "Estado",
            ["Abierto", "En revisión", "Resuelto"]
        )

        enviar = st.form_submit_button("Guardar hallazgo")

        if enviar:
            if activo.strip() and descripcion.strip():

                with conectar() as conn:
                    conn.execute("""
                        INSERT INTO hallazgos
                        (activo, tipo, riesgo, descripcion, estado)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        activo,
                        tipo,
                        riesgo,
                        descripcion,
                        estado
                    ))

                st.success("Hallazgo guardado correctamente.")
                st.rerun()

            else:
                st.error("Completa el activo y la descripción.")

elif menu == "Consultar riesgos":

    st.header("Listado de riesgos")

    filtro = st.selectbox(
        "Filtrar por estado",
        ["Todos", "Abierto", "En revisión", "Resuelto"]
    )

    if filtro != "Todos":
        datos = datos[datos["estado"] == filtro]

    st.dataframe(datos, use_container_width=True)

st.divider()
st.caption("PYME Secure Monitor | Proyecto educativo de ciberseguridad")
