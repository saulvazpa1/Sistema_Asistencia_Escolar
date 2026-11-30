
"""
NexoEscolar - Conexión a PostgreSQL.

Lee las tablas existentes de la base de datos mediante reflexión.
No crea, modifica ni elimina tablas.
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass

from sqlalchemy import MetaData, Table, create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.exc import NoSuchTableError


# ---------------------------------------------------------------------
# TABLAS PRINCIPALES DEL SENSOR NFC

REQUIRED_COLUMNS: dict[str, tuple[str, ...]] = {
    "credenciales_digitales": (
        "credencial_id",
        "alumno_id",
        "credencial_uid",
        "credencial_token_hash",
        "credencial_activa",
        "credencial_fecha_expiracion",
        "credencial_ultimo_uso",
    ),
    "alumnos": (
        "alumno_id",
        "alumno_matricula",
        "alumno_nombre",
        "alumno_estatus",
        "baja_fecha",
    ),
    "asistencias": (
        "asistencia_id",
        "alumno_id",
        "asistencia_tipo",
        "asistencia_fechahora",
        "asistencia_metodo",
        "asistencia_dispositivo",
        "asistencia_observaciones",
        "usuario_id",
    ),
}


# ---------------------------------------------------------------------
# TABLAS DEL SISTEMA DE LOGIN

LOGIN_COLUMNS: dict[str, tuple[str, ...]] = {
    "usuarios_alumnos": (
        "usuario_alumno_id",
        "alumno_id",
        "usuario_login",
        "usuario_password_hash",
        "usuario_activo",
        "usuario_ultimo_acceso",
    ),
    "carreras": (
        "carrera_id",
        "carrera_nombre",
    ),
    "grupos": (
        "grupo_id",
        "grupo_nombre",
    ),
}


# ---------------------------------------------------------------------
# TABLAS DE NOTIFICACIONES TELEGRAM

NOTIFICATION_COLUMNS: dict[str, tuple[str, ...]] = {
    "alumnos_tutores": (
        "alumno_id",
        "tutor_id",
        "es_tutor_principal",
    ),
    "tutores": (
        "tutor_id",
        "tutor_nombre",
        "tutor_telegram_id",
        "tutor_telegram_chat_id",
        "tutor_telegram_vinculado",
        "tutor_activo",
    ),
    "notificaciones": (
        "notificacion_id",
        "asistencia_id",
        "alumno_id",
        "tutor_id",
        "tutor_telegram_id",
        "tutor_telegram_chat_id",
        "notificacion_tipo",
        "notificacion_mensaje",
        "notificacion_fechahora",
        "notificacion_estatus",
        "notificacion_error",
        "telegram_message_id",
    ),
}


# ---------------------------------------------------------------------
# EXCEPCIONES

class SchemaError(Exception):
    """La base de datos no tiene las tablas o columnas necesarias."""


# ---------------------------------------------------------------------
# ESTRUCTURAS DE TABLAS

@dataclass(frozen=True)
class Tables:
    credenciales: Table
    alumnos: Table
    asistencias: Table


@dataclass(frozen=True)
class LoginTables(Tables):
    usuarios: Table
    carreras: Table
    grupos: Table


@dataclass(frozen=True)
class NotificationTables:
    alumnos_tutores: Table
    tutores: Table
    notificaciones: Table


# ---------------------------------------------------------------------
# CONEXIÓN A POSTGRESQL

def make_engine(url: str | None = None) -> Engine:
    url = url or os.environ.get("DATABASE_URL", "")

    if not url:
        sys.exit(
            "Falta DATABASE_URL. Crea el archivo .env junto a nexo_reader.py con:\n"
            "DATABASE_URL=postgresql+psycopg2://usuario:clave@localhost:5432/nombre_de_tu_bd"
        )

    return create_engine(url, pool_pre_ping=True)


# ---------------------------------------------------------------------
# REFLEXIÓN Y VALIDACIÓN DE TABLAS

def _reflect(
    engine: Engine,
    required: dict[str, tuple[str, ...]],
    metadata: MetaData,
) -> dict[str, Table]:
    """Lee las tablas existentes y comprueba sus columnas obligatorias."""

    loaded: dict[str, Table] = {}

    for name, columns in required.items():
        try:
            table = Table(
                name,
                metadata,
                autoload_with=engine,
            )

        except NoSuchTableError as exc:
            raise SchemaError(
                f"No existe la tabla {name!r} en la base de datos."
            ) from exc

        missing = [
            column
            for column in columns
            if column not in table.c
        ]

        if missing:
            raise SchemaError(
                f"A la tabla {name!r} le faltan las columnas: "
                f"{', '.join(missing)}"
            )

        loaded[name] = table

    return loaded


# ---------------------------------------------------------------------
# CARGAR TABLAS DEL SENSOR NFC

def load_tables(engine: Engine) -> Tables:
    """Carga las tres tablas necesarias para registrar asistencias."""

    loaded = _reflect(
        engine,
        REQUIRED_COLUMNS,
        MetaData(),
    )

    return Tables(
        credenciales=loaded["credenciales_digitales"],
        alumnos=loaded["alumnos"],
        asistencias=loaded["asistencias"],
    )


# ---------------------------------------------------------------------
# CARGAR TABLAS DEL LOGIN

def load_login_tables(engine: Engine) -> LoginTables:
    """Carga las tablas del sensor y las necesarias para el login."""

    metadata = MetaData()

    base = _reflect(
        engine,
        REQUIRED_COLUMNS,
        metadata,
    )

    extra = _reflect(
        engine,
        LOGIN_COLUMNS,
        metadata,
    )

    return LoginTables(
        credenciales=base["credenciales_digitales"],
        alumnos=base["alumnos"],
        asistencias=base["asistencias"],
        usuarios=extra["usuarios_alumnos"],
        carreras=extra["carreras"],
        grupos=extra["grupos"],
    )


# ---------------------------------------------------------------------
# CARGAR TABLAS DE NOTIFICACIONES TELEGRAM

def load_notification_tables(engine: Engine) -> NotificationTables:
    """Carga las tablas necesarias para enviar y registrar notificaciones."""

    loaded = _reflect(
        engine,
        NOTIFICATION_COLUMNS,
        MetaData(),
    )

    return NotificationTables(
        alumnos_tutores=loaded["alumnos_tutores"],
        tutores=loaded["tutores"],
        notificaciones=loaded["notificaciones"],
    )
