
import ipaddress
import pandas as pd
import streamlit as st

from database import (
    preparar_base_datos,
    obtener_activos,
    guardar_activo
)

# --------------------------------------------------
# CONFIGURACIÓN
# --------------------------------------------------

st.set_page_config(
    page_title="Inventario | PYME Secure Monitor",
    page_icon="🖥️",
    layout="wide"
)

preparar_base_datos()

st.title("🖥️ Inventario de activos")
st.caption(
    "Registro y control de los recursos tecnológicos de la organización."
)

st.divider()

# --------------------------------------------------
# CARGAR ACTIVOS
# --------------------------------------------------

activos = obtener_activos()
datos = pd.DataFrame(activos)

if datos.empty:
    datos = pd.DataFrame(columns=[
        "id", "nombre", "tipo", "ubicacion",
        "responsable", "direccion_ip",
        "descripcion", "fecha_alta"
    ])

# --------------------------------------------------
# INDICADORES
# --------------------------------------------------

total = len(datos)

if total:
    equipos = int((datos["tipo"] == "Equipo").sum())
    servidores = int((datos["tipo"] == "Servidor").sum())
    redes = int((datos["tipo"] == "Red").sum())
    aplicaciones = int(
        datos["tipo"].isin(["Web", "Aplicación"]).sum()
    )
else:
    equipos = servidores = redes = aplicaciones = 0

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total de activos", total)
c2.metric("Equipos", equipos)
c3.metric("Servidores", servidores)
c4.metric("Redes", redes)
c5.metric("Web y aplicaciones", aplicaciones)

st.divider()

# --------------------------------------------------
# FORMULARIO DE REGISTRO
# --------------------------------------------------

st.subheader("➕ Registrar un activo")

with st.form("formulario_activo", clear_on_submit=True):

    col1, col2 = st.columns(2)

    with col1:
        nombre = st.text_input(
            "Nombre o identificador *",
            placeholder="Ejemplo: PC-001"
        )

        tipo = st.selectbox(
            "Tipo de activo *",
            [
                "Equipo",
                "Servidor",
                "Red",
                "Web",
                "Aplicación",
                "Otro"
            ]
        )

        ubicacion = st.text_input(
            "Ubicación",
            placeholder="Ejemplo: Oficina principal"
        )

    with col2:
        responsable = st.text_input(
            "Responsable",
            placeholder="Ejemplo: Departamento IT"
        )

        direccion_ip = st.text_input(
            "Dirección IP",
            placeholder="Ejemplo: 192.168.1.10"
        )

    descripcion = st.text_area(
        "Descripción",
        placeholder="Características o información adicional del activo..."
    )

    enviar = st.form_submit_button(
        "Guardar activo",
        use_container_width=True
    )

    if enviar:
        if not nombre.strip():
            st.error("El nombre del activo es obligatorio.")

        elif any(
            str(a["nombre"]).strip().casefold()
            == nombre.strip().casefold()
            for a in activos
        ):
            st.error("Ya existe un activo con ese nombre.")

        else:
            ip_valida = True

            if direccion_ip.strip():
                try:
                    ipaddress.ip_address(direccion_ip.strip())
                except ValueError:
                    ip_valida = False

            if not ip_valida:
                st.error(
                    "La dirección IP no tiene un formato válido."
                )
            else:
                guardar_activo(
                    nombre=nombre.strip(),
                    tipo=tipo,
                    ubicacion=ubicacion.strip(),
                    responsable=responsable.strip(),
                    direccion_ip=direccion_ip.strip(),
                    descripcion=descripcion.strip()
                )

                st.success("Activo registrado correctamente.")
                st.rerun()

st.divider()

# --------------------------------------------------
# CONSULTA Y FILTRADO
# --------------------------------------------------

st.subheader("📋 Activos registrados")

if not datos.empty:

    col1, col2 = st.columns(2)

    with col1:
        busqueda = st.text_input(
            "Buscar activo",
            placeholder="Escribe un nombre, IP o responsable..."
        )

    with col2:
        tipos = ["Todos"] + sorted(
            datos["tipo"].dropna().unique().tolist()
        )

        tipo_filtro = st.selectbox(
            "Filtrar por tipo",
            tipos
        )

    filtrados = datos.copy()

    if busqueda.strip():
        termino = busqueda.strip()

        campos = [
            "nombre",
            "direccion_ip",
            "responsable",
            "ubicacion"
        ]

        mascara = pd.Series(
            False,
            index=filtrados.index
        )

        for campo in campos:
            mascara |= (
                filtrados[campo]
                .fillna("")
                .astype(str)
                .str.contains(
                    termino,
                    case=False,
                    regex=False
                )
            )

        filtrados = filtrados[mascara]

    if tipo_filtro != "Todos":
        filtrados = filtrados[
            filtrados["tipo"] == tipo_filtro
        ]

    columnas = [
        "id",
        "nombre",
        "tipo",
        "ubicacion",
        "responsable",
        "direccion_ip",
        "fecha_alta"
    ]

    st.dataframe(
        filtrados[columnas],
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Mostrando {len(filtrados)} de {total} activos."
    )

    # Descarga del inventario filtrado
    csv = filtrados.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        "⬇️ Descargar inventario CSV",
        data=csv,
        file_name="inventario_activos.csv",
        mime="text/csv"
    )

else:
    st.info(
        "Todavía no hay activos registrados. "
        "Utiliza el formulario superior para añadir el primero."
    )

st.divider()

st.caption(
    "PYME Secure Monitor | Inventario de activos tecnológicos"
)
