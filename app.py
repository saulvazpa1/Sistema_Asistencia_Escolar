
# Importa las herramientas necesarias de Flask.
from flask import Flask, request, render_template

# Importa PostgreSQL y el módulo para trabajar con variables de entorno.
import psycopg
import os

# Importa la API para las funciones de alumnos de la aplicación móvil.
from api.app_alumnos import app_alumnos_api

# Importa las herramientas para cargar variables del archivo .env.
from dotenv import load_dotenv

# Importa el administrador de autenticación mediante JWT.
from flask_jwt_extended import JWTManager

# Importa los modelos de alumno y tutor.
from models.alumno import Alumno
from models.tutor import Tutor

# Importa el servicio encargado de realizar los registros.
from services.registro_service import RegistroService

# Importa la función para validar los datos del formulario.
from services.validaciones import validar_registro

# Importa las rutas del administrador.
from routes.admin import admin_bp

# Importa las API para alumnos, tutores, autenticación y credenciales.
from api.alumnos import alumnos_api
from api.tutores import tutores_api
from api.auth import auth_api
from api.credenciales import credenciales_api

# Carga las variables de configuración del archivo .env.
load_dotenv()

# Crea la aplicación principal de Flask.
app = Flask(__name__)

# Obtiene la clave secreta para proteger las sesiones.
app.secret_key = os.getenv("FLASK_SECRET_KEY")

# Comprueba que exista la clave secreta.
if not app.secret_key:
    raise RuntimeError("No se encontró FLASK_SECRET_KEY en el archivo .env")

# Configura la clave utilizada para los tokens JWT.
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY")

# Inicializa el administrador de JWT.
jwt = JWTManager(app)

# Crea una instancia del servicio de registro.
registro_service = RegistroService()

# Registrar las rutas.
# Cada blueprint agrega un conjunto de rutas a la aplicación.
app.register_blueprint(admin_bp)
app.register_blueprint(alumnos_api)
app.register_blueprint(tutores_api)
app.register_blueprint(auth_api)
app.register_blueprint(credenciales_api)

# Registra las rutas de la aplicación móvil.
app.register_blueprint(app_alumnos_api)


# Muestra en consola las rutas relacionadas con el administrador.
print("\n===== RUTAS DEL ADMIN =====")
for ruta in app.url_map.iter_rules():
    if "admin" in ruta.endpoint:
        print(ruta.endpoint, "->", ruta.rule)
print("===========================\n")


# Función para normalizar los errores de validación.
def normalizar_errores(errores):
    """
    Garantiza que los errores siempre sean un diccionario,
    para evitar problemas al utilizar errores.get() en Jinja2.
    """

    # Si los errores ya son un diccionario, los devuelve.
    if isinstance(errores, dict):
        return errores

    # Si los errores son una lista, los convierte en un diccionario.
    if isinstance(errores, list):
        return {
            "general": " ".join(str(error) for error in errores)
        }

    # Si no existe un formato válido, devuelve un diccionario vacío.
    return {}


# Ruta principal que muestra el formulario de registro.
@app.route("/")
def inicio():

    # Carga la página inicial sin errores ni datos registrados.
    return render_template(
        "index.html",
        errores={},
        valores={},
        enlace=None,
        exito=None
    )


# Ruta que recibe los datos del formulario de registro.
@app.route("/registrar", methods=["POST"])
def registrar():

    # Obtiene los datos enviados desde el formulario.
    datos = request.form.to_dict()

    # Validar los datos recibidos del formulario.
    errores, datos = validar_registro(datos)

    # Convierte los errores a un formato de diccionario.
    errores = normalizar_errores(errores)

    # Muestra en consola los datos y errores encontrados.
    print("DATOS LIMPIOS:", datos)
    print("ERRORES DE VALIDACIÓN:", errores)

    # Si existen errores, regresar al formulario.
    if errores:

        # Vuelve a mostrar el formulario con los errores encontrados.
        return render_template(
            "index.html",
            errores=errores,
            valores=datos,
            enlace=None,
            exito=None
        )

    try:

        # Crea un objeto Alumno con los datos del formulario.
        alumno = Alumno(
            alumno_matricula=datos["matricula"],
            alumno_nombre=datos["alumno"],
            alumno_curp=datos["curp"],
            alumno_grado=datos["grado"],
            alumno_grupo=datos["grupo"],
            alumno_especialidad=datos["especialidad"] or None
        )

        # Crea un objeto Tutor con los datos del formulario.
        tutor = Tutor(
            tutor_nombre=datos["tutor"],
            tutor_telefono=datos["telefono"],
            tutor_correo=datos["correo"] or None,
            tutor_ine=datos["ine"]
        )

        # Registra al alumno en la base de datos.
        alumno_id = registro_service.registrar_alumno(alumno)

        # Registra al tutor en la base de datos.
        tutor_id = registro_service.registrar_tutor(tutor)

        # Relaciona al alumno con su tutor.
        registro_service.relacionar_alumno_tutor(
            alumno_id=alumno_id,
            tutor_id=tutor_id,
            relacion="Tutor",
            es_tutor_principal=True
        )

        # Genera el enlace para vincular al tutor con Telegram.
        enlace = registro_service.generar_enlace_telegram(tutor_id)

        # Muestra un mensaje de éxito junto con el enlace generado.
        return render_template(
            "index.html",
            errores={},
            valores={},
            enlace=enlace,
            exito="¡Alumno y tutor registrados correctamente!"
        )

    # Captura errores cuando se intenta registrar un dato duplicado.
    except psycopg.errors.UniqueViolation as error:

        # Muestra el error en la consola.
        print("ERROR DE REGISTRO DUPLICADO:", repr(error))

        # Obtiene el nombre de la restricción que produjo el error.
        nombre_restriccion = error.diag.constraint_name

        # Inicializa el diccionario de errores.
        errores = {}

        # Comprueba si la matrícula ya está registrada.
        if nombre_restriccion == "uq_alumnos_matricula":

            errores["matricula"] = (
                "Esta matrícula ya se encuentra registrada. "
                "Ingresa una matrícula diferente."
            )

        # Comprueba si la clave de elector ya está registrada.
        elif nombre_restriccion == "uq_tutores_ine":

            errores["ine"] = (
                "Esta clave de elector ya se encuentra registrada."
            )

        # Maneja otros posibles datos duplicados.
        else:

            errores["general"] = (
                "Uno de los datos únicos ya se encuentra registrado. "
                "Verifica la información."
            )

        # Regresa al formulario mostrando el error correspondiente.
        return render_template(
            "index.html",
            errores=errores,
            valores=datos,
            enlace=None,
            exito=None
        )

    # Captura cualquier otro error durante el registro.
    except Exception as error:

        # Muestra el error real en la consola.
        print("ERROR REAL AL REGISTRAR:", repr(error))

        # Muestra un mensaje general en el formulario.
        return render_template(
            "index.html",
            errores={
                "general": (
                    "No fue posible guardar el registro. "
                    "Revisa la consola para conocer el problema."
                )
            },
            valores=datos,
            enlace=None,
            exito=None
        )


# Punto principal de ejecución.
if __name__ == "__main__":

    # Inicia el servidor Flask en la dirección y puerto indicados.
    app.run(
        host="127.0.0.1",
        port=5001,
        debug=True,
        use_reloader=False
    )
