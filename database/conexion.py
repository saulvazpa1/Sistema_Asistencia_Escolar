# Importamos la librería para trabajar con PostgreSQL.
import psycopg

# Importamos la configuración de conexión a la base de datos.
from config import DB_CONFIG


# Creamos la clase encargada de manejar la conexión.
class ConexionDB:

    # Permite utilizar este método sin crear un objeto de la clase.
    @staticmethod
    def conectar():
        """
        Establece una conexión con PostgreSQL.
        """

        try:
            # Intenta conectarse a PostgreSQL usando los datos de configuración.
            conexion = psycopg.connect(**DB_CONFIG)

            # Devuelve la conexión para que otras partes del sistema puedan utilizarla.
            return conexion

        except psycopg.Error as error:
            # Muestra el error si no se pudo establecer la conexión.
            print(f"Error al conectar con PostgreSQL: {error}")

            # Vuelve a lanzar el error para que pueda manejarse en otra parte del sistema.
            raise