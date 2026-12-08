# Importamos las herramientas de Flask para crear rutas y devolver respuestas JSON.
from flask import Blueprint, jsonify, request

# Importamos JWT para proteger las rutas mediante autenticación.
from flask_jwt_extended import jwt_required

# Importamos la conexión con PostgreSQL.
from database.conexion import ConexionDB


# Creamos el Blueprint de la API y establecemos el prefijo /api.
alumnos_api = Blueprint("alumnos_api", __name__, url_prefix="/api")


# RUTA PARA OBTENER TODOS LOS ALUMNOS.
# Utiliza el método GET para consultar los registros.
@alumnos_api.route("/alumnos", methods=["GET"])
@jwt_required()  # Exige un token válido para acceder a esta ruta.
def obtener_alumnos():
    try:
        # Establece la conexión con PostgreSQL.
        with ConexionDB.conectar() as conexion:

            # Crea un cursor para ejecutar consultas.
            with conexion.cursor() as cursor:

                # Consulta los datos de todos los alumnos.
                cursor.execute("""
                    SELECT
                        alumno_id,
                        alumno_matricula,
                        alumno_nombre,
                        alumno_curp,
                        alumno_grado,
                        alumno_grupo,
                        alumno_especialidad,
                        alumno_estatus,
                        baja_motivo,
                        baja_fecha
                    FROM alumnos
                    ORDER BY alumno_id
                """)

                # Obtiene los nombres de las columnas de la consulta.
                columnas = [col.name for col in cursor.description]

                # Convierte cada fila en un diccionario usando los nombres de las columnas.
                alumnos = [
                    dict(zip(columnas, fila))
                    for fila in cursor.fetchall()
                ]

        # Devuelve los alumnos en formato JSON con código 200.
        return jsonify({
            "exito": True,
            "alumnos": alumnos
        }), 200

    except Exception as error:
        # Muestra el error ocurrido durante la consulta.
        print("ERROR API ALUMNOS:", repr(error))

        # Devuelve un mensaje de error con código 500.
        return jsonify({
            "exito": False,
            "mensaje": "No se pudieron consultar los alumnos."
        }), 500


# RUTA PARA EDITAR UN ALUMNO.
# Utiliza PUT para actualizar los datos de un alumno específico.
@alumnos_api.route("/alumnos/<int:alumno_id>", methods=["PUT"])
@jwt_required()  # Protege la ruta mediante un token válido.
def editar_alumno(alumno_id):

    # Obtiene los datos enviados en formato JSON.
    datos = request.get_json() or {}

    try:
        # Establece la conexión con PostgreSQL.
        with ConexionDB.conectar() as conexion:

            # Crea un cursor para ejecutar la consulta.
            with conexion.cursor() as cursor:

                # Actualiza la información del alumno seleccionado.
                cursor.execute("""
                    UPDATE alumnos
                    SET alumno_matricula = %s,
                        alumno_nombre = %s,
                        alumno_curp = %s,
                        alumno_grado = %s,
                        alumno_grupo = %s,
                        alumno_especialidad = %s
                    WHERE alumno_id = %s
                    RETURNING alumno_id
                """, (
                    datos.get("alumno_matricula"),
                    datos.get("alumno_nombre"),
                    datos.get("alumno_curp"),
                    datos.get("alumno_grado"),
                    datos.get("alumno_grupo"),
                    datos.get("alumno_especialidad"),
                    alumno_id
                ))

                # Comprueba si se encontró el alumno actualizado.
                if not cursor.fetchone():
                    return jsonify({
                        "exito": False,
                        "mensaje": "Alumno no encontrado."
                    }), 404

        # Devuelve un mensaje cuando el alumno se actualizó correctamente.
        return jsonify({
            "exito": True,
            "mensaje": "Alumno actualizado correctamente."
        }), 200

    except Exception as error:
        # Muestra el error ocurrido durante la actualización.
        print("ERROR EDITAR ALUMNO:", repr(error))

        # Devuelve un mensaje de error con código 500.
        return jsonify({
            "exito": False,
            "mensaje": "No se pudo actualizar el alumno."
        }), 500


# RUTA PARA DAR DE BAJA A UN ALUMNO.
# Utiliza PUT para cambiar su estatus y guardar el motivo de la baja.
@alumnos_api.route("/alumnos/<int:alumno_id>/baja", methods=["PUT"])
@jwt_required()  # Exige autenticación mediante JWT.
def dar_baja_alumno(alumno_id):

    # Obtiene los datos enviados en formato JSON.
    datos = request.get_json() or {}

    # Obtiene el motivo de la baja y elimina espacios innecesarios.
    motivo = datos.get("motivo", "").strip()

    # Comprueba que se haya indicado un motivo.
    if not motivo:
        return jsonify({
            "exito": False,
            "mensaje": "Debes indicar el motivo de la baja."
        }), 400

    try:
        # Establece la conexión con PostgreSQL.
        with ConexionDB.conectar() as conexion:

            # Crea un cursor para ejecutar la consulta.
            with conexion.cursor() as cursor:

                # Cambia el estatus del alumno y guarda el motivo y la fecha.
                cursor.execute("""
                    UPDATE alumnos
                    SET alumno_estatus = 'baja',
                        baja_motivo = %s,
                        baja_fecha = CURRENT_TIMESTAMP
                    WHERE alumno_id = %s
                    RETURNING alumno_id
                """, (motivo, alumno_id))

                # Comprueba si se encontró el alumno.
                if not cursor.fetchone():
                    return jsonify({
                        "exito": False,
                        "mensaje": "Alumno no encontrado."
                    }), 404

        # Devuelve un mensaje cuando la baja se realizó correctamente.
        return jsonify({
            "exito": True,
            "mensaje": "Alumno dado de baja correctamente."
        }), 200

    except Exception as error:
        # Muestra el error ocurrido al dar de baja al alumno.
        print("ERROR BAJA ALUMNO:", repr(error))

        # Devuelve un mensaje de error con código 500.
        return jsonify({
            "exito": False,
            "mensaje": "No se pudo dar de baja al alumno."
        }), 500


# RUTA PARA DAR DE ALTA A UN ALUMNO.
# Permite reactivar a un alumno que anteriormente fue dado de baja.
@alumnos_api.route("/alumnos/<int:alumno_id>/alta", methods=["PUT"])
@jwt_required()  # Protege la ruta mediante autenticación JWT.
def dar_alta_alumno(alumno_id):
    try:
        # Establece la conexión con PostgreSQL.
        with ConexionDB.conectar() as conexion:

            # Crea un cursor para ejecutar la consulta.
            with conexion.cursor() as cursor:

                # Cambia el estatus a activo y elimina los datos de la baja.
                cursor.execute("""
                    UPDATE alumnos
                    SET alumno_estatus = 'activo',
                        baja_motivo = NULL,
                        baja_fecha = NULL
                    WHERE alumno_id = %s
                    RETURNING alumno_id
                """, (alumno_id,))

                # Comprueba si se encontró el alumno.
                if not cursor.fetchone():
                    return jsonify({
                        "exito": False,
                        "mensaje": "Alumno no encontrado."
                    }), 404

        # Devuelve un mensaje cuando el alumno fue reactivado.
        return jsonify({
            "exito": True,
            "mensaje": "Alumno reactivado correctamente."
        }), 200

    except Exception as error:
        # Muestra el error ocurrido al reactivar al alumno.
        print("ERROR ALTA ALUMNO:", repr(error))

        # Devuelve un mensaje de error con código 500.
        return jsonify({
            "exito": False,
            "mensaje": "No se pudo reactivar al alumno."
        }), 500