
import subprocess
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PYTHON = sys.executable

procesos = []


def iniciar(nombre, archivo, argumentos=None):
    ruta = BASE_DIR / archivo

    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró: {ruta}")

    comando = [PYTHON, str(ruta)]

    if argumentos:
        comando.extend(argumentos)

    proceso = subprocess.Popen(
        comando,
        cwd=str(BASE_DIR)
    )

    procesos.append((nombre, proceso))
    print(f"{nombre} iniciado. PID: {proceso.pid}")


def cerrar_sistema():
    print("\nCerrando NexoEscolar...")

    for nombre, proceso in reversed(procesos):
        if proceso.poll() is None:
            print(f"Deteniendo {nombre}...")
            proceso.terminate()

    for nombre, proceso in reversed(procesos):
        if proceso.poll() is None:
            try:
                proceso.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proceso.kill()
                proceso.wait()

    print("NexoEscolar detenido.")


if __name__ == "__main__":
    print("================================")
    print("       INICIANDO NEXOESCOLAR")
    print("================================")

    try:
        iniciar(
            "Servidor API",
            "reader/api_server.py",
            ["--host", "0.0.0.0", "--port", "8000"]
        )
        time.sleep(2)

        iniciar("Bot de Telegram", "bot.py")
        time.sleep(2)

        iniciar("Sistema de escritorio", "escritorio.py")
        time.sleep(2)

        iniciar(
            "Lector NFC",
            "reader/nexo_reader.py",
            ["--point", "PUERTA_PRINCIPAL"]
        )

        print("\nNexoEscolar está funcionando.")
        print("Presiona Ctrl + C para detener todos los servicios.")

        while True:
            for nombre, proceso in procesos:
                if proceso.poll() is not None:
                    raise RuntimeError(
                        f"El proceso {nombre} se ha detenido."
                    )

            time.sleep(2)

    except KeyboardInterrupt:
        print("\nCierre solicitado.")

    except Exception as error:
        print(f"\nERROR: {error}")

    finally:
        cerrar_sistema()
