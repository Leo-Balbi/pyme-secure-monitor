from database import (
    preparar_base_datos,
    limpiar_datos_prueba,
    guardar_activo,
    guardar_hallazgo,
)


def cargar_semilla():
    preparar_base_datos()
    limpiar_datos_prueba()

    activos_ejemplo = [
        (
            "SRV-01",
            "Servidor",
            "Sala de equipos / Rack local",
            "Administración de Sistemas",
            "192.168.1.10",
            "Servidor interno de archivos y facturación (entorno laboratorio)",
        ),
        (
            "FW-01",
            "Red",
            "Entrada principal",
            "Soporte de Red",
            "192.168.1.1",
            "Firewall perimetral y router de oficina",
        ),
        (
            "PC-01",
            "Equipo",
            "Oficina administración",
            "Departamento IT",
            "192.168.1.25",
            "Estación de trabajo de usuario estándar",
        ),
        (
            "WEB-01",
            "Web",
            "Entorno de pruebas / DMZ",
            "Desarrollo / Sistemas",
            "192.168.1.50",
            "Portal web corporativo en entorno autorizado de pruebas",
        ),
    ]

    for activo in activos_ejemplo:
        guardar_activo(*activo)

    hallazgos_ejemplo = [
        (
            "WEB-01",
            "Web",
            "Crítico",
            "Cabeceras de seguridad HTTP ausentes y versión de servidor expuesta en entorno de pruebas.",
            "Abierto",
            "Configurar cabeceras HSTS, X-Content-Type-Options y ocultar versión del servidor.",
            "Departamento IT",
        ),
        (
            "SRV-01",
            "Servidor",
            "Alto",
            "Servicio de administración remota expuesto sin restricción estricta de IP origen.",
            "Abierto",
            "Limitar acceso por VPN o lista blanca de IP y exigir autenticación multifactor.",
            "Administración de Sistemas",
        ),
        (
            "PC-01",
            "Equipo",
            "Medio",
            "Actualizaciones de ofimática y navegador pendientes de aplicar.",
            "En revisión",
            "Aplicar parche mensual y verificar política de actualización automática.",
            "Departamento IT",
        ),
        (
            "FW-01",
            "Red",
            "Bajo",
            "Regla antigua de diagnóstico temporal pendiente de revisión periódica.",
            "Resuelto",
            "Eliminar regla temporal y documentar revisión trimestral de firewall.",
            "Soporte de Red",
        ),
    ]

    for hallazgo in hallazgos_ejemplo:
        guardar_hallazgo(*hallazgo)

    print("Datos ficticios de prueba cargados correctamente.")


if __name__ == "__main__":
    cargar_semilla()