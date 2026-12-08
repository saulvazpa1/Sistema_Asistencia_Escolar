# Importamos las herramientas de Flask para crear rutas, recibir datos y devolver respuestas JSON.
from flask import Blueprint, jsonify, request

# Importamos JWT para proteger las rutas mediante autenticación.
from flask_jwt_extended import jwt_required

# Importamos la conexión con PostgreSQL.
from database.conexion import ConexionDB


# Creamos el Blueprint de tutores y establecemos el prefijo /api.
tutores_api = Blueprint("tutores_api", __name__, url_prefix="/api")


# RUTA PARA OBTENER TODOS LOS TUTORES.
# Utiliza GET para consultar los tutores registrados.
@tutores_api.route("/tutores", methods=["GET"])
@jwt_required()  # Exige un token válido para acceder a esta ruta.
def obtener_tutores():
    try:
        # Establece la conexión con PostgreSQL.
        with ConexionDB.conectar() as conexion:

            # Crea un cursor para ejecutar consultas.
            with conexion.cursor() as cursor:

                # Consulta la información de todos los tutores.
                cursor.execute("""
                    SELECT
                        tutor_id,
                        tutor_nombre,
                        tutor_ine,
                        tutor_telefono,
                        tutor_correo,
                        tutor_telegram_vinculado,
                        tutor_activo
                    FROM tutores
                    ORDER BY tutor_id
                """)

                # Obtiene los nombres de las columnas de la consulta.
                columnas = [col.name for col in cursor.description]

                # Convierte cada registro en un diccionario.
                tutores = [
                    dict(zip(columnas, fila))
                    for fila in cursor.fetchall()
                ]

        # Devuelve la lista de tutores en formato JSON.
        return jsonify({
            "exito": True,
            "tutores": tutores
        }), 200

    except Exception as error:
        # Muestra el error ocurrido durante la consulta.
        print("ERROR API TUTORES:", repr(error))

        # Devuelve un mensaje de error con código 500.
        return jsonify({
            "exito": False,
            "mensaje": "No se pudieron consultar los tutores."
        }), 500


# RUTA PARA EDITAR UN TUTOR.
# Utiliza PUT para actualizar sus datos.
@tutores_api.route("/tutores/<int:tutor_id>", methods=["PUT"])
@jwt_required()  # Protege la ruta mediante un token válido.
def editar_tutor(tutor_id):

    # Obtiene los datos enviados desde la solicitud en formato JSON.
    datos = request.get_json() or {}

    try:
        # Establece la conexión con PostgreSQL.
        with ConexionDB.conectar() as conexion:

            # Crea un cursor para ejecutar la consulta.
            with conexion.cursor() as cursor:

                # Actualiza la información del tutor seleccionado.
                cursor.execute("""
                    UPDATE tutores
                    SET tutor_nombre = %s,
                        tutor_ine = %s,
                        tutor_telefono = %s,
                        tutor_correo = %s
                    WHERE tutor_id = %s
                    RETURNING tutor_id
                """, (
                    datos.get("tutor_nombre"),
                    datos.get("tutor_ine"),
                    datos.get("tutor_telefono"),
                    datos.get("tutor_correo"),
                    tutor_id
                ))

                # Comprueba si se encontró el tutor actualizado.
                if not cursor.fetchone():
                    return jsonify({
                        "exito": False,
                        "mensaje": "Tutor no encontrado."
                    }), 404

        # Devuelve un mensaje cuando la actualización fue exitosa.
        return jsonify({
            "exito": True,
            "mensaje": "Tutor actualizado correctamente."
        }), 200

    except Exception as error:
        # Muestra el error ocurrido durante la actualización.
        print("ERROR EDITAR TUTOR:", repr(error))

        # Devuelve un mensaje de error con código 500.
        return jsonify({
            "exito": False,
            "mensaje": "No se pudo actualizar el tutor."
        }), 500


# RUTA PARA DAR DE BAJA A UN TUTOR.
# Utiliza PUT para cambiar su estado a inactivo.
@tutores_api.route("/tutores/<int:tutor_id>/baja", methods=["PUT"])
@jwt_required()  # Exige autenticación mediante JWT.
def dar_baja_tutor(tutor_id):
    try:
        # Establece la conexión con PostgreSQL.
        with ConexionDB.conectar() as conexion:

            # Crea un cursor para ejecutar la consulta.
            with conexion.cursor() as cursor:

                # Cambia el estado del tutor a FALSE (inactivo).
                cursor.execute("""
                    UPDATE tutores
                    SET tutor_activo = FALSE
                    WHERE tutor_id = %s
                    RETURNING tutor_id
                """, (tutor_id,))

                # Comprueba si se encontró el tutor.
                if not cursor.fetchone():
                    return jsonify({
                        "exito": False,
                        "mensaje": "Tutor no encontrado."
                    }), 404

        # Devuelve la confirmación de la baja.
        return jsonify({
            "exito": True,
            "mensaje": "Tutor dado de baja correctamente."
        }), 200

    except Exception as error:
        # Muestra el error ocurrido al dar de baja al tutor.
        print("ERROR BAJA TUTOR:", repr(error))

        # Devuelve un mensaje de error con código 500.
        return jsonify({
            "exito": False,
            "mensaje": "No se pudo dar de baja al tutor."
        }), 500


# RUTA PARA DAR DE ALTA A UN TUTOR.
# Permite reactivar a un tutor que estaba inactivo.
@tutores_api.route("/tutores/<int:tutor_id>/alta", methods=["PUT"])
@jwt_required()  # Protege la ruta mediante un token válido.
def dar_alta_tutor(tutor_id):
    try:
        # Establece la conexión con PostgreSQL.
        with ConexionDB.conectar() as conexion:

            # Crea un cursor para ejecutar la consulta.
            with conexion.cursor() as cursor:

                # Cambia el estado del tutor a TRUE (activo).
                cursor.execute("""
                    UPDATE tutores
                    SET tutor_activo = TRUE
                    WHERE tutor_id = %s
                    RETURNING tutor_id
                """, (tutor_id,))

                # Comprueba si se encontró el tutor.
                if not cursor.fetchone():
                    return jsonify({
                        "exito": False,
                        "mensaje": "Tutor no encontrado."
                    }), 404

        # Devuelve la confirmación de la reactivación.
        return jsonify({
            "exito": True,
            "mensaje": "Tutor reactivado correctamente."
        }), 200

    except Exception as error:
        # Muestra el error ocurrido al reactivar al tutor.
        print("ERROR ALTA TUTOR:", repr(error))

        # Devuelve un mensaje de error con código 500.
        return jsonify({
            "exito": False,
            "mensaje": "No se pudo reactivar al tutor."
        }), 500