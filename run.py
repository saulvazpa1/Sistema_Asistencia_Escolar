import subprocess
import sys
import time
from pathlib import Path

# Obtiene la ubicación del proyecto.
BASE_DIR = Path(__file__).resolve().parent

# Obtiene la ruta del intérprete de Python.
PYTHON = sys.executable

# Guarda los procesos que se van iniciando.
procesos = []


# Función para iniciar cada programa.
def iniciar(nombre, archivo, argumentos=None):

    # Obtiene la ruta del archivo.
    ruta = BASE_DIR / archivo

    # Comprueba que el archivo exista.
    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró: {ruta}")

    # Prepara el comando para ejecutar Python.
    comando = [PYTHON, str(ruta)]

    # Agrega argumentos si existen.
    if argumentos:
        comando.extend(argumentos)

    # Ejecuta el programa.
    proceso = subprocess.Popen(
        comando,
        cwd=str(BASE_DIR)
    )

    # Guarda el nombre y el proceso.
    procesos.append((nombre, proceso))

    # Muestra el identificador del proceso.
    print(f"{nombre} iniciado. PID: {proceso.pid}")


# Función para cerrar todos los programas.
def cerrar_sistema():
    print("\nCerrando NexoEscolar...")

    # Recorre los procesos en orden inverso.
    for nombre, proceso in reversed(procesos):

        # Comprueba si el proceso sigue activo.
        if proceso.poll() is None:
            print(f"Deteniendo {nombre}...")

            # Solicita que termine.
            proceso.terminate()

    # Comprueba que todos hayan terminado.
    for nombre, proceso in reversed(procesos):
        if proceso.poll() is None:
            try:
                # Espera hasta 10 segundos.
                proceso.wait(timeout=10)

            # Si no termina, lo fuerza a cerrar.
            except subprocess.TimeoutExpired:
                proceso.kill()
                proceso.wait()

    print("NexoEscolar detenido.")


# Punto principal de ejecución.
if __name__ == "__main__":

    print("================================")
    print("       INICIANDO NEXOESCOLAR")
    print("================================")

    try:
        # Inicia el servidor API.
        iniciar(
            "Servidor API",
            "reader/api_server.py",
            ["--host", "0.0.0.0", "--port", "8000"]
        )
        time.sleep(2)

        # Inicia el bot de Telegram.
        iniciar("Bot de Telegram", "bot.py")
        time.sleep(2)

        # Inicia el sistema de escritorio.
        iniciar("Sistema de escritorio", "escritorio.py")
        time.sleep(2)

        # Inicia el lector NFC.
        iniciar(
            "Lector NFC",
            "reader/nexo_reader.py",
            ["--point", "PUERTA_PRINCIPAL"]
        )

        print("\nNexoEscolar está funcionando.")
        print("Presiona Ctrl + C para detener todos los servicios.")

        # Mantiene el sistema funcionando.
        while True:

            # Comprueba que ningún proceso se haya detenido.
            for nombre, proceso in procesos:
                if proceso.poll() is not None:
                    raise RuntimeError(
                        f"El proceso {nombre} se ha detenido."
                    )

            time.sleep(2)

    # Detecta cuando el usuario solicita cerrar el sistema.
    except KeyboardInterrupt:
        print("\nCierre solicitado.")

    # Detecta cualquier otro error.
    except Exception as error:
        print(f"\nERROR: {error}")

    # Siempre ejecuta el cierre de los procesos.
    finally:
        cerrar_sistema()