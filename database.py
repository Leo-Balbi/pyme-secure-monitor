import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent / "secure_monitor.db"


def conectar():
    """Abre una conexión con la base de datos y activa claves foráneas."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def preparar_base_datos():
    """Crea las tablas y adapta la tabla antigua si ya existe."""
    with conectar() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS activos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                tipo TEXT NOT NULL,
                ubicacion TEXT,
                responsable TEXT,
                direccion_ip TEXT,
                descripcion TEXT,
                fecha_alta TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS hallazgos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                activo TEXT,
                tipo TEXT,
                riesgo TEXT,
                descripcion TEXT,
                estado TEXT,
                recomendacion TEXT,
                responsable TEXT,
                fecha_registro TEXT,
                fecha_revision TEXT
            )
        """)

        columnas = {
            fila["name"]
            for fila in conn.execute("PRAGMA table_info(hallazgos)").fetchall()
        }

        nuevas_columnas = {
            "recomendacion": "TEXT",
            "responsable": "TEXT",
            "fecha_registro": "TEXT",
            "fecha_revision": "TEXT",
        }

        for nombre, tipo in nuevas_columnas.items():
            if nombre not in columnas:
                conn.execute(f"ALTER TABLE hallazgos ADD COLUMN {nombre} {tipo}")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS historial (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hallazgo_id INTEGER NOT NULL,
                estado_anterior TEXT,
                estado_nuevo TEXT NOT NULL,
                fecha TEXT NOT NULL,
                comentario TEXT,
                FOREIGN KEY (hallazgo_id)
                    REFERENCES hallazgos(id)
                    ON DELETE CASCADE
            )
        """)

        conn.execute(
            """
            UPDATE hallazgos
            SET fecha_registro = ?
            WHERE fecha_registro IS NULL
            """,
            (datetime.now().strftime("%Y-%m-%d %H:%M:%S"),),
        )


def obtener_activos():
    with conectar() as conn:
        return [
            dict(fila)
            for fila in conn.execute("SELECT * FROM activos ORDER BY id DESC").fetchall()
        ]


def guardar_activo(
    nombre, tipo, ubicacion, responsable, direccion_ip, descripcion
):
    with conectar() as conn:
        conn.execute(
            """
            INSERT INTO activos (
                nombre, tipo, ubicacion, responsable,
                direccion_ip, descripcion, fecha_alta
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                nombre,
                tipo,
                ubicacion,
                responsable,
                direccion_ip,
                descripcion,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )


def obtener_hallazgos():
    with conectar() as conn:
        return [
            dict(fila)
            for fila in conn.execute("SELECT * FROM hallazgos ORDER BY id DESC").fetchall()
        ]


def guardar_hallazgo(
    activo, tipo, riesgo, descripcion, estado, recomendacion="", responsable=""
):
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with conectar() as conn:
        cursor = conn.execute(
            """
            INSERT INTO hallazgos (
                activo, tipo, riesgo, descripcion,
                estado, recomendacion, responsable,
                fecha_registro
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                activo,
                tipo,
                riesgo,
                descripcion,
                estado,
                recomendacion,
                responsable,
                fecha,
            ),
        )

        hallazgo_id = cursor.lastrowid

        conn.execute(
            """
            INSERT INTO historial (
                hallazgo_id, estado_anterior,
                estado_nuevo, fecha, comentario
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (hallazgo_id, None, estado, fecha, "Registro inicial del hallazgo"),
        )


def actualizar_estado(hallazgo_id, nuevo_estado, comentario=""):
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with conectar() as conn:
        fila = conn.execute(
            "SELECT estado FROM hallazgos WHERE id = ?",
            (hallazgo_id,),
        ).fetchone()

        if fila is None:
            raise ValueError("No se encontró el hallazgo.")

        estado_anterior = fila["estado"]

        conn.execute(
            """
            UPDATE hallazgos
            SET estado = ?, fecha_revision = ?
            WHERE id = ?
            """,
            (nuevo_estado, fecha, hallazgo_id),
        )

        conn.execute(
            """
            INSERT INTO historial (
                hallazgo_id, estado_anterior,
                estado_nuevo, fecha, comentario
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (hallazgo_id, estado_anterior, nuevo_estado, fecha, comentario),
        )


def obtener_historial(hallazgo_id):
    with conectar() as conn:
        return [
            dict(fila)
            for fila in conn.execute(
                """
                SELECT * FROM historial
                WHERE hallazgo_id = ?
                ORDER BY id DESC
                """,
                (hallazgo_id,),
            ).fetchall()
        ]


def limpiar_datos_prueba():
    """Borra registros de activos, hallazgos e historial para empezar limpio."""
    with conectar() as conn:
        conn.execute("DELETE FROM historial")
        conn.execute("DELETE FROM hallazgos")
        conn.execute("DELETE FROM activos")