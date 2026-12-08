import os  # Permite trabajar con variables de entorno
import secrets  # Permite generar datos aleatorios seguros
import string  # Contiene letras y números
import requests  # Permite comunicarse con Telegram

from dotenv import load_dotenv  # Carga las variables del archivo .env
from werkzeug.security import generate_password_hash  # Protege las contraseñas
from database.conexion import ConexionDB  # Importa la conexión a la base de datos

load_dotenv()  # Carga las configuraciones del archivo .env


def generar_password_temporal(longitud=12):
    """Genera una contraseña temporal aleatoria."""
    # Caracteres que se pueden utilizar en la contraseña
    caracteres = string.ascii_letters + string.digits + "!@#$%"

    # Genera una contraseña con la longitud indicada
    return "".join(secrets.choice(caracteres) for _ in range(longitud))


def _obtener_chat_tutor(cursor, alumno_id):
    """Obtiene el chat de Telegram del tutor principal vinculado."""

    # Busca el chat de Telegram del tutor principal del alumno
    cursor.execute("""
        SELECT t.tutor_telegram_chat_id
        FROM public.alumnos_tutores AS at
        INNER JOIN public.tutores AS t
            ON t.tutor_id = at.tutor_id
        WHERE at.alumno_id = %s
          AND at.es_tutor_principal = TRUE
          AND t.tutor_telegram_vinculado = TRUE
          AND t.tutor_telegram_chat_id IS NOT NULL
        LIMIT 1
    """, (alumno_id,))

    # Obtiene el resultado de la consulta
    resultado = cursor.fetchone()

    # Devuelve el chat encontrado o None si no existe
    return resultado[0] if resultado else None


def _enviar_mensaje_telegram(chat_id, mensaje):
    """Envía un mensaje usando el bot de Telegram."""

    # Obtiene el token del bot desde las variables de entorno
    token = os.getenv("TELEGRAM_BOT_TOKEN")

    # Comprueba si existe el token
    if not token:
        return {
            "enviado": False,
            "mensaje": "No está configurado TELEGRAM_BOT_TOKEN."
        }

    # Dirección de la API de Telegram
    url = f"https://api.telegram.org/bot{token}/sendMessage"

    try:
        # Envía el mensaje al chat indicado
        respuesta = requests.post(
            url,
            json={
                "chat_id": chat_id,
                "text": mensaje
            },
            timeout=15
        )

        # Convierte la respuesta de Telegram a formato JSON
        datos = respuesta.json()

        # Comprueba si Telegram recibió correctamente la solicitud
        if respuesta.ok and datos.get("ok"):
            return {"enviado": True, "mensaje": "Mensaje enviado correctamente."}

        # Devuelve el error indicado por Telegram
        return {
            "enviado": False,
            "mensaje": datos.get("description", "Telegram no pudo enviar el mensaje.")
        }

    except requests.RequestException as error:
        # Devuelve un mensaje si ocurre un problema de conexión
        return {
            "enviado": False,
            "mensaje": f"No se pudo conectar con Telegram: {error}"
        }


def crear_credenciales_alumno(alumno_id):
    """
    Crea una cuenta para el alumno.
    El usuario será su matrícula y la contraseña será temporal.
    """

    # Establece la conexión con la base de datos
    conn = ConexionDB.conectar()
    cursor = conn.cursor()

    try:
        # Busca la matrícula y el nombre del alumno
        cursor.execute("""
            SELECT alumno_matricula, alumno_nombre
            FROM public.alumnos
            WHERE alumno_id = %s
        """, (alumno_id,))

        alumno = cursor.fetchone()

        # Comprueba si el alumno existe
        if not alumno:
            raise ValueError("No se encontró el alumno.")

        # Guarda los datos del alumno en variables
        matricula, nombre = alumno

        # Comprueba si el alumno ya tiene una cuenta
        cursor.execute("""
            SELECT usuario_alumno_id
            FROM public.usuarios_alumnos
            WHERE alumno_id = %s
        """, (alumno_id,))

        if cursor.fetchone():
            raise ValueError("Este alumno ya tiene una cuenta de acceso.")

        # Genera una contraseña temporal
        password_temporal = generar_password_temporal()

        # Convierte la contraseña en un hash para protegerla
        password_hash = generate_password_hash(password_temporal)

        # Registra la nueva cuenta del alumno
        cursor.execute("""
            INSERT INTO public.usuarios_alumnos (
                alumno_id,
                usuario_login,
                usuario_password_hash,
                usuario_activo,
                debe_cambiar_password
            )
            VALUES (%s, %s, %s, TRUE, TRUE)
            RETURNING usuario_alumno_id
        """, (alumno_id, str(matricula), password_hash))

        # Obtiene el identificador de la cuenta creada
        usuario_id = cursor.fetchone()[0]

        # Guarda los cambios en la base de datos
        conn.commit()

        # Devuelve los datos de la cuenta creada
        return {
            "usuario_alumno_id": usuario_id,
            "alumno_id": alumno_id,
            "alumno": nombre,
            "usuario": str(matricula),
            "password_temporal": password_temporal
        }

    except Exception:
        # Deshace los cambios si ocurre un error
        conn.rollback()
        raise

    finally:
        # Cierra el cursor y la conexión
        cursor.close()
        conn.close()


def enviar_credenciales_por_telegram(alumno_id, credenciales):
    """Envía las credenciales al tutor principal del alumno."""

    # Se conecta a la base de datos
    conn = ConexionDB.conectar()
    cursor = conn.cursor()

    try:
        # Busca el chat de Telegram del tutor principal
        chat_id = _obtener_chat_tutor(cursor, alumno_id)

        # Comprueba si existe un tutor vinculado
        if not chat_id:
            return {
                "enviado": False,
                "mensaje": "No se encontró un tutor principal vinculado a Telegram."
            }

    finally:
        # Cierra la conexión con la base de datos
        cursor.close()
        conn.close()

    # Prepara el mensaje con las credenciales del alumno
    mensaje = (
        "¡Hola! Se ha creado la cuenta escolar del alumno.\n\n"
        f"Alumno: {credenciales['alumno']}\n\n"
        "DATOS DE ACCESO:\n"
        f"Usuario: {credenciales['usuario']}\n"
        f"Contraseña temporal: {credenciales['password_temporal']}\n\n"
        "El alumno deberá cambiar su contraseña cuando inicie sesión "
        "por primera vez.\n\n"
        "Por seguridad, comparte estos datos únicamente con el alumno."
    )

    # Envía las credenciales al tutor por Telegram
    return _enviar_mensaje_telegram(chat_id, mensaje)


def obtener_usuarios_alumnos():
    """Obtiene las cuentas de acceso junto con los datos de sus alumnos."""

    # Se conecta a la base de datos
    conn = ConexionDB.conectar()
    cursor = conn.cursor()

    try:
        # Consulta las cuentas y los datos de los alumnos
        cursor.execute("""
            SELECT
                ua.usuario_alumno_id,
                ua.alumno_id,
                a.alumno_matricula,
                a.alumno_nombre,
                ua.usuario_login,
                ua.usuario_activo,
                ua.debe_cambiar_password,
                ua.usuario_fecha_creacion,
                ua.usuario_ultimo_acceso
            FROM public.usuarios_alumnos AS ua
            INNER JOIN public.alumnos AS a
                ON a.alumno_id = ua.alumno_id
            ORDER BY ua.usuario_fecha_creacion DESC
        """)

        # Obtiene los nombres de las columnas
        columnas = [columna.name for columna in cursor.description]

        # Obtiene todos los registros de la consulta
        resultados = cursor.fetchall()

        # Lista donde se guardarán los usuarios
        usuarios = []

        # Recorre cada registro obtenido
        for fila in resultados:
            # Convierte cada fila en un diccionario
            usuario = dict(zip(columnas, fila))

            # Convierte las fechas a texto
            for campo, valor in usuario.items():
                if hasattr(valor, "isoformat"):
                    usuario[campo] = valor.isoformat()

            # Agrega el usuario a la lista
            usuarios.append(usuario)

        # Devuelve la lista de usuarios
        return usuarios

    finally:
        # Cierra el cursor y la conexión
        cursor.close()
        conn.close()


def restablecer_password_alumno(alumno_id):
    """Genera una nueva contraseña temporal y la envía al tutor."""

    # Se conecta a la base de datos
    conn = ConexionDB.conectar()
    cursor = conn.cursor()

    try:
        # Busca el nombre de usuario del alumno
        cursor.execute("""
            SELECT usuario_login
            FROM public.usuarios_alumnos
            WHERE alumno_id = %s
        """, (alumno_id,))

        resultado = cursor.fetchone()

        # Comprueba si el alumno tiene una cuenta
        if not resultado:
            raise ValueError("El alumno no tiene una cuenta de acceso.")

        # Guarda el nombre de usuario
        usuario_login = resultado[0]

        # Genera una nueva contraseña temporal
        password_temporal = generar_password_temporal()

        # Protege la nueva contraseña mediante un hash
        password_hash = generate_password_hash(password_temporal)

        # Actualiza la contraseña en la base de datos
        cursor.execute("""
            UPDATE public.usuarios_alumnos
            SET usuario_password_hash = %s,
                debe_cambiar_password = TRUE
            WHERE alumno_id = %s
        """, (password_hash, alumno_id))

        # Guarda los cambios
        conn.commit()

        # Busca el chat de Telegram del tutor
        chat_id = _obtener_chat_tutor(cursor, alumno_id)

    except Exception:
        # Deshace los cambios si ocurre un error
        conn.rollback()
        raise

    finally:
        # Cierra el cursor y la conexión
        cursor.close()
        conn.close()

    # Comprueba si existe un tutor vinculado
    if not chat_id:
        return {
            "usuario": usuario_login,
            "password_actualizada": True,
            "telegram_enviado": False,
            "mensaje": "La contraseña se actualizó, pero no se encontró un tutor principal vinculado a Telegram."
        }

    # Prepara el mensaje con la nueva contraseña temporal
    mensaje = (
        "Se ha restablecido la contraseña de acceso del alumno.\n\n"
        f"Usuario: {usuario_login}\n"
        f"Nueva contraseña temporal: {password_temporal}\n\n"
        "El alumno deberá cambiarla al iniciar sesión."
    )

    # Envía la nueva contraseña al tutor
    envio = _enviar_mensaje_telegram(chat_id, mensaje)

    # Devuelve el resultado del restablecimiento
    return {
        "usuario": usuario_login,
        "password_actualizada": True,
        "telegram_enviado": envio["enviado"],
        "mensaje": envio["mensaje"]
    }