
import streamlit as st
import pandas as pd
import plotly.express as px

from database import (
    preparar_base_datos,
    obtener_hallazgos,
    guardar_hallazgo
)

# --------------------------------------------------
# CONFIGURACIÓN GENERAL
# --------------------------------------------------

st.set_page_config(
    page_title="PYME Secure Monitor",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

preparar_base_datos()

# --------------------------------------------------
# ESTILOS
# --------------------------------------------------

st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    [data-testid="stMetric"] {
        background-color: #1B2836;
        border: 1px solid #304254;
        padding: 18px;
        border-radius: 12px;
    }

    [data-testid="stMetricLabel"] {
        color: #AAB8C5;
    }

    [data-testid="stMetricValue"] {
        color: #00BFA6;
    }

    h1, h2, h3 {
        color: #F2F5F7;
    }

    .subtitle {
        color: #AAB8C5;
        font-size: 15px;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# CABECERA
# --------------------------------------------------

st.title("🛡️ PYME Secure Monitor")

st.markdown(
    '<p class="subtitle">Plataforma de inventario, '
    'seguimiento y gestión de riesgos de ciberseguridad.</p>',
    unsafe_allow_html=True
)

st.divider()

# --------------------------------------------------
# CARGAR DATOS
# --------------------------------------------------

registros = obtener_hallazgos()
datos = pd.DataFrame(registros)

if datos.empty:
    datos = pd.DataFrame(columns=[
        "id", "activo", "tipo", "riesgo",
        "descripcion", "estado", "fecha_registro"
    ])

# --------------------------------------------------
# INDICADORES
# --------------------------------------------------

total = len(datos)

if total > 0:
    abiertos = int((datos["estado"] == "Abierto").sum())
    revision = int((datos["estado"] == "En revisión").sum())
    resueltos = int((datos["estado"] == "Resuelto").sum())
    criticos = int((datos["riesgo"] == "Crítico").sum())
    altos = int((datos["riesgo"] == "Alto").sum())
else:
    abiertos = revision = resueltos = criticos = altos = 0

st.subheader("Resumen de seguridad")

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total hallazgos", total)
c2.metric("Abiertos", abiertos)
c3.metric("En revisión", revision)
c4.metric("Resueltos", resueltos)
c5.metric("Críticos", criticos)

st.divider()

# --------------------------------------------------
# GRÁFICOS
# --------------------------------------------------

st.subheader("Análisis de riesgos")

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### Hallazgos por nivel de riesgo")

    if total > 0:
        resumen_riesgo = (
            datos["riesgo"]
            .fillna("Sin clasificar")
            .value_counts()
            .rename_axis("Nivel")
            .reset_index(name="Cantidad")
        )

        fig_riesgo = px.pie(
            resumen_riesgo,
            names="Nivel",
            values="Cantidad",
            hole=0.55
        )

        fig_riesgo.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=20, b=20, l=20, r=20)
        )

        st.plotly_chart(fig_riesgo, use_container_width=True)
    else:
        st.info("Todavía no hay hallazgos registrados.")

with col2:
    st.markdown("#### Estado de los hallazgos")

    if total > 0:
        resumen_estado = (
            datos["estado"]
            .fillna("Sin estado")
            .value_counts()
            .rename_axis("Estado")
            .reset_index(name="Cantidad")
        )

        fig_estado = px.bar(
            resumen_estado,
            x="Estado",
            y="Cantidad",
            text="Cantidad"
        )

        fig_estado.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=20, b=20, l=20, r=20)
        )

        st.plotly_chart(fig_estado, use_container_width=True)
    else:
        st.info("Los gráficos aparecerán cuando registres datos.")

st.divider()

# --------------------------------------------------
# FILTROS
# --------------------------------------------------

st.subheader("Registro de hallazgos")

if total > 0:
    filtro1, filtro2 = st.columns(2)

    with filtro1:
        estados = ["Todos"] + sorted(
            datos["estado"].dropna().unique().tolist()
        )
        estado_seleccionado = st.selectbox(
            "Filtrar por estado",
            estados
        )

    with filtro2:
        riesgos = ["Todos"] + sorted(
            datos["riesgo"].dropna().unique().tolist()
        )
        riesgo_seleccionado = st.selectbox(
            "Filtrar por riesgo",
            riesgos
        )

    filtrados = datos.copy()

    if estado_seleccionado != "Todos":
        filtrados = filtrados[
            filtrados["estado"] == estado_seleccionado
        ]

    if riesgo_seleccionado != "Todos":
        filtrados = filtrados[
            filtrados["riesgo"] == riesgo_seleccionado
        ]

    columnas = [
        columna for columna in [
            "id", "activo", "tipo", "riesgo",
            "descripcion", "estado", "fecha_registro"
        ]
        if columna in filtrados.columns
    ]

    st.dataframe(
        filtrados[columnas],
        use_container_width=True,
        hide_index=True
    )

else:
    st.info(
        "No hay hallazgos todavía. "
        "Puedes registrar el primero desde el formulario inferior."
    )

st.divider()

# --------------------------------------------------
# REGISTRO RÁPIDO
# --------------------------------------------------

st.subheader("Registrar un nuevo hallazgo")

with st.form("formulario_hallazgo", clear_on_submit=True):

    col1, col2 = st.columns(2)

    with col1:
        activo = st.text_input(
            "Activo afectado",
            placeholder="Ejemplo: PC-001"
        )

        tipo = st.selectbox(
            "Tipo de activo",
            ["Equipo", "Servidor", "Web", "Red", "Aplicación", "Otro"]
        )

        riesgo = st.selectbox(
            "Nivel de riesgo",
            ["Bajo", "Medio", "Alto", "Crítico"]
        )

    with col2:
        estado = st.selectbox(
            "Estado",
            ["Abierto", "En revisión", "Resuelto"]
        )

        responsable = st.text_input(
            "Responsable",
            placeholder="Ejemplo: Departamento IT"
        )

    descripcion = st.text_area(
        "Descripción del hallazgo",
        placeholder="Explica qué problema se ha identificado..."
    )

    recomendacion = st.text_area(
        "Recomendación",
        placeholder="Indica qué medida correctiva se propone..."
    )

    guardar = st.form_submit_button(
        "Guardar hallazgo",
        use_container_width=True
    )

    if guardar:
        if not activo.strip() or not descripcion.strip():
            st.error(
                "Debes completar el activo y la descripción."
            )
        else:
            guardar_hallazgo(
                activo=activo.strip(),
                tipo=tipo,
                riesgo=riesgo,
                descripcion=descripcion.strip(),
                estado=estado,
                recomendacion=recomendacion.strip(),
                responsable=responsable.strip()
            )

            st.success("Hallazgo registrado correctamente.")
            st.rerun()

# --------------------------------------------------
# PIE DE PÁGINA
# --------------------------------------------------

st.divider()

st.caption(
    "PYME Secure Monitor | Proyecto educativo de ciberseguridad "
    "| Datos de demostración y entornos autorizados."
)
