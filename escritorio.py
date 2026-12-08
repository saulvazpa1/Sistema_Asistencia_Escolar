import socket
import threading
import time

import webview
from app import app

# Puerto donde funcionará el panel de administrador.
PUERTO = 5001


# Función para iniciar el servidor Flask.
def iniciar_flask():
    app.run(
        host="127.0.0.1",
        port=PUERTO,
        debug=False,
        use_reloader=False
    )


# Función para comprobar que el servidor esté funcionando.
def esperar_servidor():

    # Realiza hasta 50 intentos de conexión.
    for _ in range(50):
        try:
            # Intenta conectarse al servidor mediante el puerto.
            with socket.create_connection(
                ("127.0.0.1", PUERTO),
                timeout=0.5
            ):
                return True

        # Si no logra conectarse, espera un momento.
        except OSError:
            time.sleep(0.2)

    # Indica que el servidor no respondió.
    return False


# Punto principal de ejecución.
if __name__ == "__main__":

    # Inicia Flask en un hilo independiente.
    threading.Thread(
        target=iniciar_flask,
        daemon=True
    ).start()

    # Comprueba que Flask haya iniciado correctamente.
    if not esperar_servidor():
        print("No se pudo iniciar el servidor Flask.")
        raise SystemExit(1)

    # Crea la ventana de escritorio del administrador.
    webview.create_window(
        "Panel Administrador",
        f"http://127.0.0.1:{PUERTO}/admin",
        width=1200,
        height=800,
    )

    # Muestra la ventana de la aplicación.
    webview.start()