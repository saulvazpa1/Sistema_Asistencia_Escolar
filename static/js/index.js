
const campos = {
    matricula: document.getElementById("matricula"),
    alumno: document.getElementById("alumno"),
    curp: document.getElementById("curp"),
    carrera_id: document.getElementById("carrera_id"),
    grado: document.getElementById("grado"),
    grupo_id: document.getElementById("grupo_id"),
    tiene_especialidad: document.getElementById("tiene_especialidad"),
    especialidad: document.getElementById("especialidad"),
    tutor: document.getElementById("tutor"),
    ine: document.getElementById("ine"),
    telefono: document.getElementById("telefono"),
    correo: document.getElementById("correo")
};


// VALIDAR CAMPOS DEL FORMULARIO
function validarCampo(nombre) {

    const campo = campos[nombre];
    const mensaje = document.getElementById("error-" + nombre);

    const valor = campo.value.trim();

    let error = "";

    const patronNombre =
        /^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+(?:[ '-][A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+)*$/;

    switch (nombre) {

        case "matricula":
            if (!valor) {
                error = "Ingresa la matrícula asignada por la institución.";
            }
            break;

        case "alumno":
            if (!valor) {
                error = "Ingresa el nombre completo del alumno.";
            } else if (!patronNombre.test(valor)) {
                error = "Utiliza solamente letras, espacios, acentos, guiones o apóstrofes. Ejemplo: José Luis Pérez.";
            }
            break;

        case "tutor":
            if (!valor) {
                error = "Ingresa el nombre completo del tutor.";
            } else if (!patronNombre.test(valor)) {
                error = "Utiliza solamente letras, espacios, acentos, guiones o apóstrofes. Ejemplo: María López García.";
            }
            break;

        case "curp":
            if (!valor) {
                error = "Ingresa la CURP del alumno.";
            } else if (!/^[A-Za-z0-9]{18}$/.test(valor)) {
                error = "La CURP debe contener exactamente 18 caracteres alfanuméricos.";
            }
            break;

        case "carrera_id":
            if (!valor) {
                error = "Selecciona una carrera.";
            }
            break;

        case "grado":
            if (!valor) {
                error = "Ingresa el grado del alumno.";
            } else if (!/^\d+$/.test(valor) ||
                       Number(valor) < 1 ||
                       Number(valor) > 25) {
                error = "El grado debe ser un número entero del 1 al 25.";
            }
            break;

        case "grupo_id":
            if (!valor) {
                error = "Selecciona un grupo.";
            }
            break;

        case "tiene_especialidad":
            if (!valor) {
                error = "Indica si el alumno tiene área de especialidad.";
            }
            break;

        case "especialidad":
            if (campos.tiene_especialidad.value === "si" && !valor) {
                error = "Escribe el área de especialidad.";
            } else if (valor.length > 100) {
                error = "La especialidad no puede superar los 100 caracteres.";
            }
            break;

        case "ine":
            if (!valor) {
                error = "Ingresa la clave de elector de la INE.";
            } else if (!/^[A-Za-z0-9]{18}$/.test(valor)) {
                error = "Debe tener exactamente 18 caracteres, únicamente letras y números.";
            }
            break;

        case "telefono":
            if (!valor) {
                error = "Ingresa el número telefónico del tutor.";
            } else if (!/^[0-9]{10}$/.test(valor)) {
                error = "Escribe exactamente 10 números, sin espacios ni guiones. Ejemplo: 2461234567.";
            }
            break;

        case "correo":
            if (valor && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(valor)) {
                error = "Escribe un correo válido. Ejemplo: usuario@gmail.com.";
            }
            break;
    }

    mensaje.textContent = error;

    if (error) {
        campo.classList.add("campo-invalido");
        campo.classList.remove("campo-valido");
    } else {
        campo.classList.remove("campo-invalido");

        if (valor) {
            campo.classList.add("campo-valido");
        } else {
            campo.classList.remove("campo-valido");
        }
    }

    return error === "";
}


// CONVERTIR CURP E INE A MAYÚSCULAS
campos.curp.addEventListener("input", function() {
    this.value = this.value.toUpperCase();
});

campos.ine.addEventListener("input", function() {
    this.value = this.value.toUpperCase();
});


// MOSTRAR U OCULTAR ESPECIALIDAD
function mostrarEspecialidad() {

    const mostrar = campos.tiene_especialidad.value === "si";

    document.getElementById("contenedor_especialidad").style.display =
        mostrar ? "block" : "none";

    campos.especialidad.required = mostrar;

    if (!mostrar) {
        campos.especialidad.value = "";
        campos.especialidad.classList.remove(
            "campo-invalido",
            "campo-valido"
        );

        document.getElementById("error-especialidad").textContent = "";
    }
}


campos.tiene_especialidad.addEventListener("change", function() {

    mostrarEspecialidad();

    validarCampo("tiene_especialidad");

    if (this.value === "si") {
        validarCampo("especialidad");
    }

});

mostrarEspecialidad();


// VALIDAR MIENTRAS SE ESCRIBE Y AL SALIR DEL CAMPO
Object.keys(campos).forEach(nombre => {

    const campo = campos[nombre];

    campo.addEventListener("input", () => {
        validarCampo(nombre);
    });

    campo.addEventListener("blur", () => {
        validarCampo(nombre);
    });

});


// VALIDAR ANTES DE ENVIAR EL FORMULARIO
document.getElementById("formularioRegistro")
    .addEventListener("submit", function(event) {

        let formularioValido = true;

        Object.keys(campos).forEach(nombre => {

            if (nombre === "especialidad" &&
                campos.tiene_especialidad.value !== "si") {
                return;
            }

            if (!validarCampo(nombre)) {
                formularioValido = false;
            }

        });

        if (!formularioValido) {
            event.preventDefault();
        }

    });
