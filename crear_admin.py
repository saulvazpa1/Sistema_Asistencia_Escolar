# Importa la función para cifrar las contraseñas.
from werkzeug.security import generate_password_hash

# Importa la conexión con la base de datos.
from database.conexion import ConexionDB


# Función para registrar un administrador.
def crear_admin():

    # Muestra el título del registro.
    print("=== REGISTRO DE ADMINISTRADOR ===")

    # Solicita los datos del administrador.
    login = input("Usuario: ").strip()
    nombre = input("Nombre completo: ").strip()
    correo = input("Correo: ").strip()
    password = input("Contraseña: ")

    # Comprueba que todos los campos estén completos.
    if not login or not nombre or not correo or not password:
        print("Todos los campos son obligatorios.")
        return

    # Genera un hash de la contraseña para no guardarla en texto plano.
    password_hash = generate_password_hash(password)

    try:
        # Establece la conexión con PostgreSQL.
        with ConexionDB.conectar() as conexion:

            # Permite ejecutar consultas SQL.
            with conexion.cursor() as cursor:

                # Inserta los datos del administrador en la tabla.
                # RETURNING permite recuperar el ID generado.
                cursor.execute("""
                    INSERT INTO usuarios_administradores (
                        usuario_login,
                        usuario_nombre,
                        usuario_password_hash,
                        usr_correo,
                        usuario_rol
                    )
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING usuario_id
                """, (
                    login,
                    nombre,
                    password_hash,
                    correo,
                    "administrador"
                ))

                # Recupera el ID del administrador registrado.
                usuario_id = cursor.fetchone()[0]

        # Muestra los datos de confirmación del registro.
        print(f"\nAdministrador creado correctamente.")
        print(f"ID: {usuario_id}")
        print(f"Usuario: {login}")

    # Captura errores durante el registro.
    except Exception as error:
        print("Error al crear administrador:", error)


# Punto principal de ejecución.
if __name__ == "__main__":

    # Ejecuta la función de registro.
    crear_admin()