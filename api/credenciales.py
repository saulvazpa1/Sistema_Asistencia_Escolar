# Importamos las herramientas de Flask para crear rutas y devolver respuestas JSON.
from flask import Blueprint, jsonify

# Importamos JWT para proteger las rutas mediante autenticación.
from flask_jwt_extended import jwt_required

# Importamos las funciones que administran las credenciales de los alumnos.
from services.credenciales_alumnos import (
    crear_credenciales_alumno,
    enviar_credenciales_por_telegram,
    obtener_usuarios_alumnos,
    restablecer_password_alumno
)

# Creamos el Blueprint encargado de las rutas de credenciales.
credenciales_api = Blueprint("credenciales_api", __name__)


# RUTA PARA CREAR UNA CUENTA DE ALUMNO.
# Utiliza POST porque realiza la creación de una nueva cuenta.
@credenciales_api.route(
    "/api/alumnos/<int:alumno_id>/credenciales",
    methods=["POST"]
)
@jwt_required()  # Exige un token válido para acceder a la ruta.
def crear_cuenta_alumno(alumno_id):
    try:
        # Genera las credenciales de acceso para el alumno indicado.
        credenciales = crear_credenciales_alumno(alumno_id)

        # Intenta enviar las credenciales al tutor mediante Telegram.
        envio = enviar_credenciales_por_telegram(
            alumno_id,
            credenciales
        )

        # Devuelve la confirmación de creación y el resultado del envío.
        return jsonify({
            "exito": True,
            "mensaje": "Cuenta del alumno creada correctamente.",
            "usuario": credenciales["usuario"],
            "telegram_enviado": envio["enviado"],
            "mensaje_telegram": envio["mensaje"]
        }), 201

    # Captura errores relacionados con los datos o condiciones de la cuenta.
    except ValueError as error:
        return jsonify({
            "exito": False,
            "mensaje": str(error)
        }), 400

    # Captura cualquier otro error durante la creación de la cuenta.
    except Exception as error:
        return jsonify({
            "exito": False,
            "mensaje": f"Error al crear la cuenta: {str(error)}"
        }), 500


# RUTA PARA CONSULTAR LAS CUENTAS DE LOS ALUMNOS.
# Utiliza GET para obtener los usuarios registrados.
@credenciales_api.route(
    "/api/usuarios-alumnos",
    methods=["GET"]
)
@jwt_required()  # Protege la ruta mediante un token válido.
def listar_usuarios_alumnos():
    try:
        # Obtiene la lista de usuarios de los alumnos desde el servicio.
        usuarios = obtener_usuarios_alumnos()

        # Devuelve los usuarios en formato JSON.
        return jsonify({
            "exito": True,
            "usuarios": usuarios
        }), 200

    # Captura errores durante la consulta de las cuentas.
    except Exception as error:
        return jsonify({
            "exito": False,
            "mensaje": f"Error al consultar las cuentas: {str(error)}"
        }), 500


# RUTA PARA RESTABLECER LA CONTRASEÑA DE UN ALUMNO.
# Utiliza POST porque genera y establece una nueva contraseña.
@credenciales_api.route(
    "/api/alumnos/<int:alumno_id>/restablecer-password",
    methods=["POST"]
)
@jwt_required()  # Exige autenticación mediante JWT.
def restablecer_password(alumno_id):
    try:
        # Genera una nueva contraseña y realiza el proceso de restablecimiento.
        resultado = restablecer_password_alumno(alumno_id)

        # Devuelve la confirmación y los datos del resultado obtenido.
        return jsonify({
            "exito": True,
            "mensaje": "Contraseña restablecida correctamente.",
            **resultado
        }), 200

    # Captura errores relacionados con el alumno o sus credenciales.
    except ValueError as error:
        return jsonify({
            "exito": False,
            "mensaje": str(error)
        }), 400

    # Captura cualquier otro error durante el restablecimiento.
    except Exception as error:
        return jsonify({
            "exito": False,
            "mensaje": f"Error al restablecer la contraseña: {str(error)}"
        }), 500