import io
import xml.etree.ElementTree as ET
from database import conectar, guardar_activo, guardar_hallazgo

try:
    import defusedxml.ElementTree as SafeET
except ImportError:
    SafeET = None


PUERTOS_RIESGO = {
    21: ("Alto", "FTP sin cifrar (posible exposición de credenciales). Restringir o usar SFTP."),
    23: ("Crítico", "Telnet sin cifrar. Deshabilitar y usar SSH."),
    445: ("Crítico", "SMB expuesto. Verificar segmentación de red, firewall y parches."),
    3389: ("Alto", "Escritorio remoto (RDP) expuesto. Exigir VPN y MFA."),
    3306: ("Alto", "Base de datos expuesta en red. Restringir acceso solo a hosts autorizados."),
    1433: ("Alto", "SQL Server expuesto en red. Limitar por firewall y red interna."),
    80: ("Medio", "Servicio HTTP sin cifrar. Evaluar redirección a HTTPS/TLS."),
    8080: ("Medio", "Puerto HTTP/Proxy alternativo detectado. Revisar si es necesario y autenticado."),
    22: ("Bajo", "Servicio SSH detectado. Verificar acceso por clave y limitar intentos."),
}


def _parsear_xml_bytes(contenido_bytes: bytes):
    if SafeET is not None:
        return SafeET.fromstring(contenido_bytes)
    return ET.fromstring(contenido_bytes)


def _clasificar_puerto(puerto: int, servicio: str):
    if puerto in PUERTOS_RIESGO:
        return PUERTOS_RIESGO[puerto]
    return (
        "Medio",
        f"Servicio '{servicio}' detectado en puerto {puerto}. Revisar si es necesario y mantener actualizado.",
    )


def importar_xml_nmap(contenido_bytes: bytes, responsable_defecto: str = "Auditoría / Sistemas"):
    """
    Lee un XML de Nmap, registra hosts nuevos en 'activos' y crea hallazgos
    por puertos abiertos evitando duplicados exactos abiertos en el mismo activo.
    Devuelve un resumen con contadores.
    """
    raiz = _parsear_xml_bytes(contenido_bytes)

    activos_existentes = {
        (fila["direccion_ip"] or "").strip(): fila["nombre"]
        for fila in conectar().execute("SELECT nombre, direccion_ip FROM activos").fetchall()
    }

    hallazgos_existentes = {
        (fila["activo"], fila["descripcion"])
        for fila in conectar()
        .execute("SELECT activo, descripcion FROM hallazgos WHERE estado != 'Resuelto'")
        .fetchall()
    }

    hosts_procesados = 0
    activos_creados = 0
    hallazgos_creados = 0
    omitidos_duplicados = 0

    for host in raiz.findall("host"):
        estado_elem = host.find("status")
        if estado_elem is not None and estado_elem.get("state") != "up":
            continue

        ip = ""
        for addr in host.findall("address"):
            if addr.get("addrtype") in ("ipv4", "ipv6"):
                ip = (addr.get("addr") or "").strip()
                break

        hostname = ""
        hostnames_elem = host.find("hostnames")
        if hostnames_elem is not None:
            hn_elem = hostnames_elem.find("hostname")
            if hn_elem is not None:
                hostname = (hn_elem.get("name") or "").strip()

        if not ip and not hostname:
            continue

        hosts_procesados += 1

        if ip in activos_existentes:
            nombre_activo = activos_existentes[ip]
        else:
            nombre_activo = hostname if hostname else f"HOST-{ip}"
            guardar_activo(
                nombre=nombre_activo,
                tipo="Servidor" if any(k in nombre_activo.upper() for k in ("SRV", "DB", "WEB")) else "Equipo",
                ubicacion="Red analizada (Nmap XML)",
                responsable=responsable_defecto,
                direccion_ip=ip,
                descripcion=f"Detectado mediante importación XML de Nmap ({hostname or 'sin hostname'})",
            )
            activos_existentes[ip] = nombre_activo
            activos_creados += 1

        ports_elem = host.find("ports")
        if ports_elem is None:
            continue

        for port_elem in ports_elem.findall("port"):
            state_elem = port_elem.find("state")
            if state_elem is None or state_elem.get("state") != "open":
                continue

            protocolo = (port_elem.get("protocol") or "tcp").upper()
            try:
                puerto_num = int(port_elem.get("portid", "0"))
            except ValueError:
                puerto_num = 0

            service_elem = port_elem.find("service")
            servicio = service_elem.get("name", "desconocido") if service_elem is not None else "desconocido"
            producto = service_elem.get("product", "") if service_elem is not None else ""
            version = service_elem.get("version", "") if service_elem is not None else ""
            detalle_srv = " ".join(x for x in (producto, version) if x).strip()

            riesgo, recomendacion = _clasificar_puerto(puerto_num, servicio)

            descripcion = (
                f"Puerto {puerto_num}/{protocolo} abierto ({servicio}"
                f"{f' - {detalle_srv}' if detalle_srv else ''}) en {ip or nombre_activo}."
            )

            clave = (nombre_activo, descripcion)
            if clave in hallazgos_existentes:
                omitidos_duplicados += 1
                continue

            guardar_hallazgo(
                activo=nombre_activo,
                tipo="Red",
                riesgo=riesgo,
                descripcion=descripcion,
                estado="Abierto",
                recomendacion=recomendacion,
                responsable=responsable_defecto,
            )
            hallazgos_existentes.add(clave)
            hallazgos_creados += 1

    return {
        "hosts_procesados": hosts_procesados,
        "activos_creados": activos_creados,
        "hallazgos_creados": hallazgos_creados,
        "omitidos_duplicados": omitidos_duplicados,
    }