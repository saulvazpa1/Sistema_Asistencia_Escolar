# Creamos la clase Alumno para representar a un alumno del sistema.
class Alumno:

    # Constructor: recibe los datos cuando se crea un objeto Alumno.
    def __init__(
        self,
        alumno_matricula,       # Matrícula del alumno.
        alumno_nombre,          # Nombre completo del alumno.
        alumno_curp=None,       # CURP del alumno (opcional).
        alumno_carrera_id=None, # Identificador de la carrera (opcional).
        alumno_grado=None,      # Grado escolar (opcional).
        alumno_grupo=None,      # Grupo al que pertenece (opcional).
        alumno_especialidad=None # Especialidad del alumno (opcional).
    ):
        # Guardamos los datos recibidos dentro del objeto.
        self.alumno_matricula = alumno_matricula
        self.alumno_nombre = alumno_nombre
        self.alumno_curp = alumno_curp
        self.alumno_carrera_id = alumno_carrera_id
        self.alumno_grado = alumno_grado
        self.alumno_grupo = alumno_grupo
        self.alumno_especialidad = alumno_especialidad