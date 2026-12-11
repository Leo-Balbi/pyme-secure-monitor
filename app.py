from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px

from database import (
    preparar_base_datos,
    obtener_hallazgos,
    guardar_hallazgo,
    obtener_activos,
    guardar_activo,
    actualizar_estado,
    obtener_historial,
)
from nmap_parser import importar_xml_nmap
from reporte import generar_pdf_informe

# --------------------------------------------------
# CONFIGURACIÓN GENERAL
# --------------------------------------------------

st.set_page_config(
    page_title="PYME Secure Monitor",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

preparar_base_datos()

# --------------------------------------------------
# ESTILOS
# --------------------------------------------------

st.markdown(
    """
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
""",
    unsafe_allow_html=True,
)

# --------------------------------------------------
# CARGAR DATOS
# --------------------------------------------------

registros = obtener_hallazgos()
datos = pd.DataFrame(registros)

if datos.empty:
    datos = pd.DataFrame(
        columns=[
            "id",
            "activo",
            "tipo",
            "riesgo",
            "descripcion",
            "recomendacion",
            "responsable",
            "estado",
            "fecha_registro",
            "fecha_revision",
        ]
    )

activos_lista = obtener_activos()
nombres_activos = [a["nombre"] for a in activos_lista]

# --------------------------------------------------
# BARRA LATERAL: EXPORTACIÓN
# --------------------------------------------------

with st.sidebar:
    st.header("📤 Exportar datos")
    st.caption("Descarga un resumen para revisión o Power BI.")

    if not datos.empty:
        csv_bytes = datos.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="⬇️ Descargar CSV de hallazgos",
            data=csv_bytes,
            file_name="hallazgos_pyme.csv",
            mime="text/csv",
            use_container_width=True,
        )

    pdf_bytes = generar_pdf_informe(registros, activos_lista)
    st.download_button(
        label="📄 Descargar informe PDF",
        data=pdf_bytes,
        file_name="informe_pyme_secure_monitor.pdf",
        mime="application/pdf",
        use_container_width=True,
    )

# --------------------------------------------------
# CABECERA
# --------------------------------------------------

st.title("🛡️ PYME Secure Monitor")

st.markdown(
    '<p class="subtitle">Plataforma de inventario, '
    "seguimiento y gestión de riesgos de ciberseguridad.</p>",
    unsafe_allow_html=True,
)

st.divider()

# --------------------------------------------------
# INDICADORES
# --------------------------------------------------

total = len(datos)

if total > 0:
    abiertos = int((datos["estado"] == "Abierto").sum())
    revision = int((datos["estado"] == "En revisión").sum())
    resueltos = int((datos["estado"] == "Resuelto").sum())
    criticos = int((datos["riesgo"] == "Crítico").sum())
else:
    abiertos = revision = resueltos = criticos = 0

st.subheader("Resumen de seguridad")

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total hallazgos", total)
c2.metric("Abiertos", abiertos)
c3.metric("En revisión", revision)
c4.metric("Resueltos", resueltos)
c5.metric("Críticos", criticos)

st.divider()

# --------------------------------------------------
# PESTAÑAS PRINCIPALES
# --------------------------------------------------

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "📊 Panel y hallazgos",
        "🔄 Seguimiento e historial",
        "💻 Inventario de activos",
        "🔍 Importar Nmap",
    ]
)

# ==================================================
# PESTAÑA 1: PANEL, GRÁFICOS, FILTROS Y ALTA
# ==================================================
with tab1:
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
                hole=0.55,
            )

            fig_riesgo.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(t=20, b=20, l=20, r=20),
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
                text="Cantidad",
            )

            fig_estado.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(t=20, b=20, l=20, r=20),
            )

            st.plotly_chart(fig_estado, use_container_width=True)
        else:
            st.info("Los gráficos aparecerán cuando registres datos.")

    st.divider()

    st.subheader("Registro de hallazgos")

    if total > 0:
        filtro1, filtro2, filtro3 = st.columns(3)

        with filtro1:
            estados = ["Todos"] + sorted(
                datos["estado"].dropna().unique().tolist()
            )
            estado_seleccionado = st.selectbox("Filtrar por estado", estados)

        with filtro2:
            riesgos = ["Todos"] + sorted(
                datos["riesgo"].dropna().unique().tolist()
            )
            riesgo_seleccionado = st.selectbox("Filtrar por riesgo", riesgos)

        with filtro3:
            activos_filtro = ["Todos"] + sorted(
                datos["activo"].dropna().unique().tolist()
            )
            activo_seleccionado = st.selectbox("Filtrar por activo", activos_filtro)

        filtrados = datos.copy()

        if estado_seleccionado != "Todos":
            filtrados = filtrados[filtrados["estado"] == estado_seleccionado]

        if riesgo_seleccionado != "Todos":
            filtrados = filtrados[filtrados["riesgo"] == riesgo_seleccionado]

        if activo_seleccionado != "Todos":
            filtrados = filtrados[filtrados["activo"] == activo_seleccionado]

        columnas = [
            col
            for col in [
                "id",
                "activo",
                "tipo",
                "riesgo",
                "descripcion",
                "recomendacion",
                "responsable",
                "estado",
                "fecha_registro",
            ]
            if col in filtrados.columns
        ]

        st.dataframe(filtrados[columnas], use_container_width=True, hide_index=True)
    else:
        st.info(
            "No hay hallazgos todavía. "
            "Puedes registrar el primero desde el formulario inferior o ejecutar seed.py."
        )

    st.divider()

    st.subheader("Registrar un nuevo hallazgo")

    with st.form("formulario_hallazgo", clear_on_submit=True):
        col1, col2 = st.columns(2)

        with col1:
            if nombres_activos:
                opcion_activo = st.selectbox(
                    "Seleccionar activo registrado",
                    ["-- Escribir manualmente --"] + nombres_activos,
                )
            else:
                opcion_activo = "-- Escribir manualmente --"

            activo_manual = st.text_input(
                "Activo afectado",
                placeholder="Ejemplo: PC-001 o SRV-01",
            )

            tipo = st.selectbox(
                "Tipo de activo",
                ["Equipo", "Servidor", "Web", "Red", "Aplicación", "Otro"],
            )

            riesgo = st.selectbox(
                "Nivel de riesgo",
                ["Bajo", "Medio", "Alto", "Crítico"],
            )

        with col2:
            estado = st.selectbox(
                "Estado",
                ["Abierto", "En revisión", "Resuelto"],
            )

            responsable = st.text_input(
                "Responsable",
                placeholder="Ejemplo: Departamento IT",
            )

        descripcion = st.text_area(
            "Descripción del hallazgo",
            placeholder="Explica qué problema se ha identificado...",
        )

        recomendacion = st.text_area(
            "Recomendación",
            placeholder="Indica qué medida correctiva se propone...",
        )

        guardar = st.form_submit_button("Guardar hallazgo", use_container_width=True)

        if guardar:
            activo_final = (
                activo_manual.strip()
                if opcion_activo == "-- Escribir manualmente --"
                else opcion_activo
            )

            if not activo_final or not descripcion.strip():
                st.error("Debes completar el activo y la descripción.")
            else:
                guardar_hallazgo(
                    activo=activo_final,
                    tipo=tipo,
                    riesgo=riesgo,
                    descripcion=descripcion.strip(),
                    estado=estado,
                    recomendacion=recomendacion.strip(),
                    responsable=responsable.strip(),
                )
                st.success("Hallazgo registrado correctamente.")
                st.rerun()

# ==================================================
# PESTAÑA 2: CAMBIO DE ESTADO E HISTORIAL
# ==================================================
with tab2:
    st.subheader("Actualizar estado de un hallazgo")

    if total > 0:
        opciones_hallazgo = {
            f"#{fila['id']} | {fila['activo']} | {fila['riesgo']} ({fila['estado']})": fila
            for fila in registros
        }

        seleccion_label = st.selectbox(
            "Elige un hallazgo",
            list(opciones_hallazgo.keys()),
        )
        hallazgo_actual = opciones_hallazgo[seleccion_label]

        st.write(f"**Descripción:** {hallazgo_actual.get('descripcion') or '-'}")
        st.write(f"**Recomendación:** {hallazgo_actual.get('recomendacion') or '-'}")

        with st.form("form_estado", clear_on_submit=True):
            estados_posibles = ["Abierto", "En revisión", "Resuelto"]
            estado_actual = hallazgo_actual.get("estado") or "Abierto"
            idx_estado = (
                estados_posibles.index(estado_actual)
                if estado_actual in estados_posibles
                else 0
            )

            nuevo_estado = st.selectbox("Nuevo estado", estados_posibles, index=idx_estado)
            comentario = st.text_input(
                "Comentario de seguimiento",
                placeholder="Ej.: Parche aplicado en entorno de pruebas",
            )
            btn_actualizar = st.form_submit_button("Actualizar estado")

            if btn_actualizar:
                actualizar_estado(
                    hallazgo_id=hallazgo_actual["id"],
                    nuevo_estado=nuevo_estado,
                    comentario=comentario.strip(),
                )
                st.success("Estado actualizado y guardado en el historial.")
                st.rerun()

        st.divider()
        st.markdown("#### Historial del hallazgo seleccionado")

        historial_rows = obtener_historial(hallazgo_actual["id"])
        if historial_rows:
            st.dataframe(
                pd.DataFrame(historial_rows),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("Sin movimientos registrados todavía.")
    else:
        st.info("Registra al menos un hallazgo para gestionar su seguimiento.")

# ==================================================
# PESTAÑA 3: INVENTARIO DE ACTIVOS
# ==================================================
with tab3:
    st.subheader("Activos tecnológicos registrados")

    if activos_lista:
        st.dataframe(
            pd.DataFrame(activos_lista),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("Todavía no hay activos registrados.")

    st.divider()
    st.subheader("Añadir nuevo activo")

    with st.form("form_activo", clear_on_submit=True):
        c_a1, c_a2 = st.columns(2)

        with c_a1:
            nombre_activo = st.text_input(
                "Nombre / Identificador",
                placeholder="Ejemplo: SRV-02",
            )
            tipo_activo = st.selectbox(
                "Tipo",
                ["Servidor", "Equipo", "Red", "Web", "Aplicación", "Otro"],
            )
            ip_activo = st.text_input(
                "Dirección IP (laboratorio/interna)",
                placeholder="Ejemplo: 192.168.1.15",
            )

        with c_a2:
            ubicacion_activo = st.text_input(
                "Ubicación / Área",
                placeholder="Ejemplo: Oficina / Rack",
            )
            responsable_activo = st.text_input(
                "Responsable",
                placeholder="Ejemplo: Sistemas",
            )

        desc_activo = st.text_area(
            "Descripción / Rol en la PYME",
            placeholder="Función del activo y notas relevantes...",
        )

        btn_guardar_activo = st.form_submit_button("Guardar activo")

        if btn_guardar_activo:
            if not nombre_activo.strip():
                st.error("Debes indicar el nombre o identificador del activo.")
            else:
                guardar_activo(
                    nombre=nombre_activo.strip(),
                    tipo=tipo_activo,
                    ubicacion=ubicacion_activo.strip(),
                    responsable=responsable_activo.strip(),
                    direccion_ip=ip_activo.strip(),
                    descripcion=desc_activo.strip(),
                )
                st.success("Activo guardado correctamente.")
                st.rerun()

# ==================================================
# PESTAÑA 4: IMPORTAR XML DE NMAP
# ==================================================
with tab4:
    st.subheader("Importar resultados XML de Nmap")
    st.caption(
        "Solo para entornos de laboratorio y sistemas autorizados. "
        "Genera salidas con: nmap -sV -oX salida.xml <objetivo_autorizado>"
    )

    responsable_nmap = st.text_input(
        "Responsable asignado a los hallazgos importados",
        value="Auditoría / Sistemas",
    )

    archivo_subido = st.file_uploader("Subir archivo XML de Nmap", type=["xml"])

    ejemplo_path = Path(__file__).resolve().parent / "ejemplo_nmap.xml"
    usar_ejemplo = st.button("Cargar ejemplo_nmap.xml (datos ficticios)")

    contenido_xml = None
    if archivo_subido is not None:
        contenido_xml = archivo_subido.getvalue()
    elif usar_ejemplo and ejemplo_path.exists():
        contenido_xml = ejemplo_path.read_bytes()

    if contenido_xml is not None:
        try:
            resumen = importar_xml_nmap(
                contenido_xml,
                responsable_defecto=responsable_nmap.strip() or "Auditoría / Sistemas",
            )
            st.success(
                f"Importación completada: {resumen['hosts_procesados']} hosts activos, "
                f"{resumen['activos_creados']} activos nuevos, "
                f"{resumen['hallazgos_creados']} hallazgos creados "
                f"({resumen['omitidos_duplicados']} duplicados omitidos)."
            )
            st.rerun()
        except Exception as exc:
            st.error(f"No se pudo procesar el XML: {exc}")

# --------------------------------------------------
# PIE DE PÁGINA
# --------------------------------------------------

st.divider()

st.caption(
    "PYME Secure Monitor | Proyecto educativo de ciberseguridad "
    "| Datos de demostración y entornos autorizados."
)