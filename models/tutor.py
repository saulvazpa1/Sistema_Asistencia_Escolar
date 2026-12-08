# Creamos la clase Tutor para representar a un tutor del sistema.
class Tutor:

    # Constructor: recibe los datos cuando se crea un objeto Tutor.
    def __init__(
        self,
        tutor_nombre,          # Nombre del tutor (obligatorio).
        tutor_telefono=None,   # Teléfono (opcional).
        tutor_correo=None,     # Correo electrónico (opcional).
        tutor_ine=None         # Clave de elector (opcional).
    ):
        # Guardamos los datos como atributos privados.
        self.__tutor_nombre = tutor_nombre
        self.__tutor_telefono = tutor_telefono
        self.__tutor_correo = tutor_correo
        self.__tutor_ine = tutor_ine

    # Devuelve el nombre del tutor.
    def get_tutor_nombre(self):
        return self.__tutor_nombre

    # Devuelve el teléfono del tutor.
    def get_tutor_telefono(self):
        return self.__tutor_telefono

    # Devuelve el correo electrónico del tutor.
    def get_tutor_correo(self):
        return self.__tutor_correo

    # Devuelve la clave de elector del tutor.
    def get_tutor_ine(self):
        return self.__tutor_ine