import requests  # Permite hacer solicitudes a internet
from config import TELEGRAM_BOT_TOKEN  # Importa el token del bot


class TelegramService:  # Clase encargada de enviar mensajes

    def enviar_mensaje(self, chat_id, mensaje):  # Recibe el chat y el mensaje

        # Dirección de la API de Telegram
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

        # Datos que se enviarán a Telegram
        datos = {
            "chat_id": chat_id,  # Identificador del chat
            "text": mensaje  # Texto que recibirá el tutor
        }

        try:
            # Envía el mensaje mediante una solicitud POST
            respuesta = requests.post(url, data=datos, timeout=10)

            # Comprueba si ocurrió algún error HTTP
            respuesta.raise_for_status()

            return True  # Indica que la solicitud fue correcta

        except requests.RequestException as error:
            # Muestra el error si no se pudo enviar
            print("Error al enviar mensaje de Telegram:", error)
            return False  # Indica que ocurrió un error