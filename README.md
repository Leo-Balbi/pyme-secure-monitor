# 🛡️ PYME Secure Monitor

Sistema educativo de inventario y seguimiento de riesgos de ciberseguridad orientado a pequeñas empresas, desarrollado en Python y Streamlit.

## Objetivo

Proporcionar una herramienta ligera y visual para registrar activos tecnológicos, documentar hallazgos de seguridad, gestionar su seguimiento con historial de cambios, importar resultados XML de Nmap y generar informes resumidos en entornos de laboratorio y sistemas autorizados.

## Tecnologías

- **Python**
- **Streamlit** (interfaz web y dashboard interactivo)
- **Pandas** (manipulación, filtrado y exportación de datos)
- **Plotly** (visualización de métricas y distribución de riesgos)
- **SQLite** (almacenamiento local estructurado con historial de cambios)
- **ReportLab** (generación de informes PDF)
- **Nmap** (importación de salidas XML de laboratorio)
- **Power BI** (análisis y visualización complementaria a partir de datos exportados)

## Funcionalidades implementadas

- **Panel y hallazgos:** indicadores clave (KPIs), gráficos de riesgo y estado, filtrado por estado, riesgo y activo, y formulario de registro de hallazgos.
- **Seguimiento e historial:** actualización de estado (`Abierto`, `En revisión`, `Resuelto`) con comentarios y registro auditable de cambios en SQLite.
- **Inventario de activos:** alta y consulta de activos tecnológicos (`Servidor`, `Equipo`, `Red`, `Web`, `Aplicación`, `Otro`) con IP, ubicación y responsable.
- **Importación de XML de Nmap:** carga de archivos `.xml` (o del ejemplo ficticio `ejemplo_nmap.xml`) para registrar hosts nuevos y generar hallazgos por puertos abiertos evitando duplicados activos.
- **Exportación:** descarga de hallazgos en CSV y generación de informe en PDF.

## Puesta en marcha en local

1. Clona el repositorio y entra en la carpeta del proyecto:
   ```bash
   git clone [https://github.com/Leo-Balbi/pyme-secure-monitor.git](https://github.com/Leo-Balbi/pyme-secure-monitor.git)
   cd pyme-secure-monitor