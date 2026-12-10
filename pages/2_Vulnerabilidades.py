
import pandas as pd
import streamlit as st

from database import (
    preparar_base_datos,
    obtener_activos,
    obtener_hallazgos,
    guardar_hallazgo,
    actualizar_estado,
    obtener_historial
)

# --------------------------------------------------
# CONFIGURACIÓN
# --------------------------------------------------

st.set_page_config(
    page_title="Vulnerabilidades | PYME Secure Monitor",
    page_icon="🚨",
    layout="wide"
)

preparar_base_datos()

st.title("🚨 Gestión de vulnerabilidades")
st.caption(
    "Identificación, clasificación, seguimiento y resolución "
    "de hallazgos de seguridad."
)

st.divider()

# --------------------------------------------------
# CARGAR INFORMACIÓN
# --------------------------------------------------

hallazgos = obtener_hallazgos()
activos = obtener_activos()

datos = pd.DataFrame(hallazgos)

if datos.empty:
    datos = pd.DataFrame(columns=[
        "id", "activo", "tipo", "riesgo", "descripcion",
        "estado", "recomendacion", "responsable",
        "fecha_registro", "fecha_revision"
    ])

# --------------------------------------------------
# INDICADORES
# --------------------------------------------------

total = len(datos)

if total:
    criticos = int((datos["riesgo"] == "Crítico").sum())
    altos = int((datos["riesgo"] == "Alto").sum())
    medios = int((datos["riesgo"] == "Medio").sum())
    abiertos = int((datos["estado"] == "Abierto").sum())
    revision = int((datos["estado"] == "En revisión").sum())
    resueltos = int((datos["estado"] == "Resuelto").sum())
else:
    criticos = altos = medios = abiertos = revision = resueltos = 0

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total", total)
c2.metric("Críticos", criticos)
c3.metric("Altos", altos)
c4.metric("Abiertos", abiertos)
c5.metric("Resueltos", resueltos)

st.divider()

# --------------------------------------------------
# REGISTRAR VULNERABILIDAD
# --------------------------------------------------

st.subheader("➕ Registrar nuevo hallazgo")

nombres_activos = [
    str(a["nombre"]) for a in activos
]

opciones_activos = ["Seleccionar activo"] + nombres_activos

with st.form("nuevo_hallazgo", clear_on_submit=True):

    col1, col2 = st.columns(2)

    with col1:
        activo = st.selectbox(
            "Activo afectado *",
            opciones_activos
        )

        tipo = st.selectbox(
            "Categoría",
            [
                "Equipo",
                "Servidor",
                "Web",
                "Red",
                "Aplicación",
                "Otro"
            ]
        )

        riesgo = st.selectbox(
            "Nivel de riesgo *",
            ["Crítico", "Alto", "Medio", "Bajo"]
        )

    with col2:
        estado = st.selectbox(
            "Estado inicial",
            ["Abierto", "En revisión", "Resuelto"]
        )

        responsable = st.text_input(
            "Responsable",
            placeholder="Ejemplo: Departamento IT"
        )

    descripcion = st.text_area(
        "Descripción del hallazgo *",
        placeholder="Describe el problema de seguridad detectado..."
    )

    recomendacion = st.text_area(
        "Medida correctiva recomendada",
        placeholder="Explica cómo se podría solucionar..."
    )

    guardar = st.form_submit_button(
        "Guardar vulnerabilidad",
        use_container_width=True
    )

    if guardar:

        if activo == "Seleccionar activo":
            st.error("Debes seleccionar un activo del inventario.")

        elif not descripcion.strip():
            st.error("Debes introducir una descripción.")

        else:
            guardar_hallazgo(
                activo=activo,
                tipo=tipo,
                riesgo=riesgo,
                descripcion=descripcion.strip(),
                estado=estado,
                recomendacion=recomendacion.strip(),
                responsable=responsable.strip()
            )

            st.success("Hallazgo registrado correctamente.")
            st.rerun()

st.divider()

# --------------------------------------------------
# CONSULTAR Y FILTRAR
# --------------------------------------------------

st.subheader("📋 Registro de vulnerabilidades")

if not datos.empty:

    f1, f2, f3 = st.columns(3)

    with f1:
        filtro_riesgo = st.selectbox(
            "Nivel de riesgo",
            ["Todos", "Crítico", "Alto", "Medio", "Bajo"]
        )

    with f2:
        filtro_estado = st.selectbox(
            "Estado",
            ["Todos", "Abierto", "En revisión", "Resuelto"]
        )

    with f3:
        busqueda = st.text_input(
            "Buscar",
            placeholder="Activo o descripción..."
        )

    filtrados = datos.copy()

    if filtro_riesgo != "Todos":
        filtrados = filtrados[
            filtrados["riesgo"] == filtro_riesgo
        ]

    if filtro_estado != "Todos":
        filtrados = filtrados[
            filtrados["estado"] == filtro_estado
        ]

    if busqueda.strip():
        termino = busqueda.strip()

        mascara = (
            filtrados["activo"].fillna("").astype(str)
            .str.contains(termino, case=False, regex=False)
            |
            filtrados["descripcion"].fillna("").astype(str)
            .str.contains(termino, case=False, regex=False)
        )

        filtrados = filtrados[mascara]

    columnas = [
        "id", "activo", "tipo", "riesgo",
        "descripcion", "estado", "responsable",
        "fecha_registro"
    ]

    st.dataframe(
        filtrados[columnas],
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Mostrando {len(filtrados)} de {total} hallazgos."
    )

else:
    st.info("Todavía no existen vulnerabilidades registradas.")

st.divider()

# --------------------------------------------------
# ACTUALIZAR ESTADO
# --------------------------------------------------

st.subheader("🔄 Seguimiento de vulnerabilidades")

if not datos.empty:

    ids = datos["id"].tolist()

    id_seleccionado = st.selectbox(
        "Selecciona el identificador del hallazgo",
        ids
    )

    hallazgo = next(
        h for h in hallazgos
        if h["id"] == id_seleccionado
    )

    st.markdown(
        f"**Activo:** {hallazgo['activo']}  \n"
        f"**Descripción:** {hallazgo['descripcion']}  \n"
        f"**Estado actual:** {hallazgo['estado']}"
    )

    nuevo_estado = st.selectbox(
        "Nuevo estado",
        ["Abierto", "En revisión", "Resuelto"],
        index=[
            "Abierto", "En revisión", "Resuelto"
        ].index(
            hallazgo["estado"]
            if hallazgo["estado"] in [
                "Abierto", "En revisión", "Resuelto"
            ]
            else "Abierto"
        )
    )

    comentario = st.text_area(
        "Comentario del cambio",
        placeholder="Explica qué trabajo se ha realizado..."
    )

    if st.button(
        "Actualizar estado",
        use_container_width=True
    ):

        if nuevo_estado == hallazgo["estado"]:
            st.warning("El estado seleccionado ya está aplicado.")

        else:
            actualizar_estado(
                hallazgo_id=id_seleccionado,
                nuevo_estado=nuevo_estado,
                comentario=comentario.strip()
            )

            st.success("Estado actualizado correctamente.")
            st.rerun()

    st.divider()

    # --------------------------------------------------
    # HISTORIAL
    # --------------------------------------------------

    st.subheader("🕒 Historial de cambios")

    historial = obtener_historial(id_seleccionado)

    if historial:
        historial_df = pd.DataFrame(historial)

        st.dataframe(
            historial_df[
                [
                    "fecha",
                    "estado_anterior",
                    "estado_nuevo",
                    "comentario"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Todavía no hay movimientos registrados.")

st.divider()

st.caption(
    "PYME Secure Monitor | Gestión de vulnerabilidades"
)
