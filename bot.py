
import os
import time
import hashlib
import requests
import psycopg

from dotenv import load_dotenv
from database.conexion import ConexionDB

from services.credenciales_alumnos import (
    crear_credenciales_alumno,
    enviar_credenciales_por_telegram
)

# Carga las variables de configuración del archivo .env.
load_dotenv()

# Obtiene el token del bot de Telegram.
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Construye la dirección de la API de Telegram.
BASE_URL = f"https://api.telegram.org/bot{TOKEN}"


# Clase que contiene las funciones del bot de Telegram.
class BotTelegram:

    # Función para enviar mensajes a un usuario.
    def responder(self, chat_id, texto):

        # Envía el mensaje mediante la API de Telegram.
        respuesta = requests.post(
            f"{BASE_URL}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": texto
            },
            timeout=15
        )

        # Comprueba que el mensaje se haya enviado correctamente.
        respuesta.raise_for_status()

    # Procesa el comando /start y vincula la cuenta de Telegram.
    def procesar_start(self, chat_id, telegram_id, texto):

        # Separa el comando y el código de vinculación.
        partes = texto.split(maxsplit=1)

        # Comprueba que el usuario haya enviado un código válido.
        if len(partes) != 2 or not partes[1].startswith("link_"):
            self.responder(
                chat_id,
                "¡Hola! Registra al alumno en el formulario "
                "web y utiliza el botón Vincular Telegram."
            )
            return

        # Obtiene el código de vinculación.
        codigo = partes[1][5:]

        # Convertir el código en un hash.
        codigo_hash = hashlib.sha256(
            codigo.encode()
        ).hexdigest()

        # Establece la conexión con la base de datos.
        with ConexionDB.conectar() as db:

            # Permite ejecutar consultas SQL.
            with db.cursor() as cursor:

                # Buscar la vinculación.
                cursor.execute("""
                    SELECT
                        v.vinculacion_id,
                        v.tutor_id
                    FROM vinculaciones_telegram v
                    WHERE v.vinculacion_token_hash = %s
                      AND v.vinculacion_activa = TRUE
                      AND v.vinculacion_fecha_uso IS NULL
                      AND v.vinculacion_fecha_expiracion > CURRENT_TIMESTAMP
                    FOR UPDATE
                """, (codigo_hash,))

                # Recupera el resultado de la consulta.
                vinculacion = cursor.fetchone()

                # Comprueba si el código de vinculación es válido.
                if not vinculacion:
                    self.responder(
                        chat_id,
                        "Este enlace no es válido o ya fue utilizado. "
                        "Genera uno nuevo desde el formulario."
                    )
                    return

                # Obtiene los identificadores de la vinculación y del tutor.
                vinculacion_id, tutor_id = vinculacion

                # Vincular Telegram con el tutor.
                cursor.execute("""
                    UPDATE tutores
                    SET tutor_telegram_id = %s,
                        tutor_telegram_chat_id = %s,
                        tutor_telegram_vinculado = TRUE
                    WHERE tutor_id = %s
                """, (
                    str(telegram_id),
                    str(chat_id),
                    tutor_id
                ))

                # Marcar enlace como utilizado.
                cursor.execute("""
                    UPDATE vinculaciones_telegram
                    SET vinculacion_fecha_uso = CURRENT_TIMESTAMP,
                        vinculacion_activa = FALSE
                    WHERE vinculacion_id = %s
                """, (vinculacion_id,))

                # Consultar el alumno relacionado con el tutor.
                cursor.execute("""
                    SELECT
                        a.alumno_id,
                        a.alumno_nombre
                    FROM alumnos_tutores at
                    INNER JOIN alumnos a
                        ON at.alumno_id = a.alumno_id
                    WHERE at.tutor_id = %s
                    ORDER BY at.es_tutor_principal DESC
                    LIMIT 1
                """, (tutor_id,))

                # Guarda los datos del alumno encontrado.
                resultado = cursor.fetchone()

        # Verificar que exista un alumno relacionado.
        if not resultado:

            self.responder(
                chat_id,
                "✅ Telegram se vinculó correctamente, pero no "
                "se encontró un alumno relacionado con el tutor."
            )
            return

        # Obtiene el identificador y nombre del alumno.
        alumno_id, nombre_alumno = resultado

        # Crear automáticamente la cuenta del alumno.
        try:

            # Genera las credenciales de acceso del alumno.
            credenciales = crear_credenciales_alumno(alumno_id)

            # Enviar las credenciales al tutor.
            envio = enviar_credenciales_por_telegram(
                alumno_id,
                credenciales
            )

            # Comprueba si las credenciales se enviaron correctamente.
            if envio["enviado"]:

                self.responder(
                    chat_id,
                    "✅ ¡Telegram vinculado correctamente!\n\n"
                    f"Alumno: {nombre_alumno}\n\n"
                    "🎓 La cuenta escolar del alumno fue creada "
                    "correctamente.\n\n"
                    "Te hemos enviado los datos de acceso en "
                    "un mensaje separado.\n\n"
                    "El alumno deberá cambiar su contraseña "
                    "en su primer inicio de sesión."
                )

            else:

                # Informa que no fue posible enviar las credenciales.
                self.responder(
                    chat_id,
                    "✅ Telegram se vinculó correctamente.\n\n"
                    f"Alumno: {nombre_alumno}\n\n"
                    "⚠️ La cuenta escolar fue creada, pero no "
                    "se pudieron enviar las credenciales.\n\n"
                    f"Motivo: {envio['mensaje']}"
                )

        # Maneja errores relacionados con la creación de credenciales.
        except ValueError as error:

            self.responder(
                chat_id,
                "✅ Telegram se vinculó correctamente.\n\n"
                f"Alumno: {nombre_alumno}\n\n"
                f"⚠️ No se creó una cuenta nueva: {error}"
            )

        # Captura cualquier otro error inesperado.
        except Exception as error:

            # Muestra el error en la consola.
            print(
                "Error al crear la cuenta del alumno:",
                error
            )

            self.responder(
                chat_id,
                "✅ Telegram se vinculó correctamente.\n\n"
                f"Alumno: {nombre_alumno}\n\n"
                "⚠️ Ocurrió un error al crear la cuenta escolar. "
                "Será necesario revisarlo desde el panel administrativo."
            )

    # Función principal para mantener activo el bot.
    def iniciar(self):

        # Comprueba que exista el token de Telegram.
        if not TOKEN:
            print("Falta TELEGRAM_BOT_TOKEN en el archivo .env")
            return

        try:

            # Elimina el webhook para utilizar la recepción de mensajes.
            requests.post(
                f"{BASE_URL}/deleteWebhook",
                json={"drop_pending_updates": False},
                timeout=15
            ).raise_for_status()

        # Maneja errores al conectarse con Telegram.
        except requests.RequestException as error:

            print("Error al conectar con Telegram:", error)
            return

        # Variable que controla los mensajes recibidos.
        offset = None

        print("Bot activo. Esperando mensajes...")

        # Mantiene el bot funcionando continuamente.
        while True:

            try:

                # Configura los parámetros para recibir mensajes.
                parametros = {"timeout": 25}

                # Agrega el identificador del siguiente mensaje.
                if offset is not None:
                    parametros["offset"] = offset

                # Solicita los mensajes nuevos a Telegram.
                respuesta = requests.get(
                    f"{BASE_URL}/getUpdates",
                    params=parametros,
                    timeout=35
                )

                # Comprueba que la solicitud haya sido correcta.
                respuesta.raise_for_status()

                # Recorre los mensajes recibidos.
                for update in respuesta.json().get("result", []):

                    # Actualiza el identificador para evitar repetir mensajes.
                    offset = update["update_id"] + 1

                    # Obtiene el contenido del mensaje.
                    mensaje = update.get("message")

                    # Ignora mensajes vacíos o sin texto.
                    if not mensaje or "text" not in mensaje:
                        continue

                    # Obtiene los identificadores y el texto del mensaje.
                    chat_id = mensaje["chat"]["id"]
                    telegram_id = mensaje["from"]["id"]
                    texto = mensaje["text"].strip()

                    try:

                        # Comprueba si el mensaje contiene el comando /start.
                        if texto.startswith("/start"):

                            # Procesa la solicitud de vinculación.
                            self.procesar_start(
                                chat_id,
                                telegram_id,
                                texto
                            )

                        else:

                            # Responde cuando recibe otro tipo de mensaje.
                            self.responder(
                                chat_id,
                                "Para vincular tu cuenta, utiliza "
                                "el botón Vincular Telegram "
                                "del formulario."
                            )

                    # Maneja errores de Telegram o PostgreSQL.
                    except (requests.RequestException, psycopg.Error) as error:

                        print(
                            "Error al procesar mensaje:",
                            error
                        )

                    # Maneja otros errores inesperados.
                    except Exception as error:

                        print(
                            "Error inesperado al procesar mensaje:",
                            error
                        )

            # Maneja problemas de conexión con Telegram.
            except requests.RequestException as error:

                print(
                    "Error de conexión con Telegram:",
                    error
                )

                time.sleep(3)

            # Maneja problemas de conexión con PostgreSQL.
            except psycopg.Error as error:

                print(
                    "Error de conexión con PostgreSQL:",
                    error
                )

                time.sleep(3)


# Punto principal de ejecución.
if __name__ == "__main__":

    # Crea una instancia del bot.
    bot = BotTelegram()

    # Inicia el bot y comienza a recibir mensajes.
    bot.iniciar()
