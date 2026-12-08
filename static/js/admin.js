

//    VALIDACIONES DE CAMPOS


// Convertir CURP e INE a mayúsculas y quitar caracteres especiales
["editarCurp", "editarIne"].forEach(id => {
    const campo = document.getElementById(id);

    if (campo) {
        campo.addEventListener("input", function () {
            this.value = this.value.toUpperCase().replace(/[^A-Z0-9]/g, "");
        });
    }
});

// Permitir solamente letras y números en el grupo
const campoGrupo = document.getElementById("editarGrupo");

if (campoGrupo) {
    campoGrupo.addEventListener("input", function () {
        this.value = this.value.toUpperCase().replace(/[^A-Z0-9]/g, "");
    });
}

// Permitir solamente números en el teléfono
const campoTelefono = document.getElementById("editarTelefono");

if (campoTelefono) {
    campoTelefono.addEventListener("input", function () {
        this.value = this.value.replace(/\D/g, "");
    });
}



//    PAGINACIÓN DE LAS TABLAS


// Guardar la página, cantidad de registros y tabla de cada sección
const paginaciones = {
    alumnos: {
        pagina: 1,
        limite: 10,
        tabla: "tablaAlumnos",
        contenedor: "paginacionAlumnos"
    },

    tutores: {
        pagina: 1,
        limite: 10,
        tabla: "tablaTutores",
        contenedor: "paginacionTutores"
    },

    asistencias: {
        pagina: 1,
        limite: 10,
        tabla: "tablaAsistencias",
        contenedor: "paginacionAsistencias"
    }
};


// Mostrar los registros de la página seleccionada
function mostrarPagina(tipo) {
    const config = paginaciones[tipo];
    const tabla = document.getElementById(config.tabla);
    const contenedor = document.getElementById(config.contenedor);

    if (!tabla || !contenedor) return;

    const filas = Array.from(tabla.querySelectorAll("tr"))
        .filter(fila => fila.dataset.visible !== "false");

    const totalPaginas = Math.max(1, Math.ceil(filas.length / config.limite));

    config.pagina = Math.min(config.pagina, totalPaginas);
    config.pagina = Math.max(config.pagina, 1);

    tabla.querySelectorAll("tr").forEach(fila => {
        fila.style.display = "none";
    });

    const inicio = (config.pagina - 1) * config.limite;
    const fin = inicio + config.limite;

    filas.slice(inicio, fin).forEach(fila => {
        fila.style.display = "";
    });

    contenedor.innerHTML = `
    <button
        type="button"
        ${config.pagina === 1 ? "disabled" : ""}
        onclick="cambiarPagina('${tipo}', ${config.pagina - 1})">
        <i class="fas fa-chevron-left"></i> Anterior
    </button>

    <span>
        Página ${config.pagina} de ${totalPaginas}
    </span>

    <button
        type="button"
        ${config.pagina === totalPaginas ? "disabled" : ""}
        onclick="cambiarPagina('${tipo}', ${config.pagina + 1})">
        Siguiente <i class="fas fa-chevron-right"></i>
    </button>
`;
}


// Cambiar a otra página
function cambiarPagina(tipo, pagina) {

    const config = paginaciones[tipo];

    if (!config) return;

    config.pagina = Number(pagina);

    mostrarPagina(tipo);
}


// Cambiar la cantidad de registros
function cambiarLimite(tipo, limite) {

    const config = paginaciones[tipo];

    if (!config) return;

    config.limite = Number(limite);
    config.pagina = 1;

    mostrarPagina(tipo);
}


// Aplicar filtros y regresar a la primera página
function aplicarFiltros(tipo, condicion) {

    const config = paginaciones[tipo];

    if (!config) return;

    const tabla = document.getElementById(config.tabla);

    if (!tabla) return;

    tabla.querySelectorAll("tr").forEach(fila => {
        fila.dataset.visible = condicion(fila) ? "true" : "false";
    });

    config.pagina = 1;

    mostrarPagina(tipo);
}


// Actualizar una tabla conservando la página actual
function actualizarPaginacion(tipo, condicion) {

    const config = paginaciones[tipo];

    if (!config) return;

    const tabla = document.getElementById(config.tabla);

    if (!tabla) return;

    tabla.querySelectorAll("tr").forEach(fila => {
        fila.dataset.visible = condicion(fila) ? "true" : "false";
    });

    mostrarPagina(tipo);
}


// Preparar las tres tablas al cargar la página
function inicializarPaginaciones() {

    Object.keys(paginaciones).forEach(tipo => {

        const config = paginaciones[tipo];
        const tabla = document.getElementById(config.tabla);

        if (!tabla) return;

        tabla.querySelectorAll("tr").forEach(fila => {
            fila.dataset.visible = "true";
        });

        mostrarPagina(tipo);
    });
}



//    FILTRAR ALUMNOS


// Buscar alumnos por nombre, matrícula o estatus
function filtrarAlumnos() {

    const texto = document.getElementById("buscarAlumno").value.toLowerCase();
    const filtro = document.getElementById("filtroAlumno").value.toLowerCase();

    aplicarFiltros("alumnos", fila => {

        const contenido = fila.textContent.toLowerCase();
        const estatus = (fila.dataset.estatus || "").toLowerCase();

        return contenido.includes(texto) &&
            (!filtro || estatus === filtro);
    });
}



//    FILTRAR TUTORES


// Buscar tutores y filtrar por su estado de Telegram
function filtrarTutores() {

    const texto = document.getElementById("buscarTutor").value.toLowerCase();
    const filtro = document.getElementById("filtroTutor").value;

    aplicarFiltros("tutores", fila => {

        const contenido = fila.textContent.toLowerCase();
        const telegram = fila.dataset.telegram || "";

        return contenido.includes(texto) &&
            (!filtro || telegram === filtro);
    });
}



//    FILTRAR ASISTENCIAS


// Buscar asistencias por alumno, matrícula o movimiento
function filtrarAsistencias() {

    const texto = document.getElementById("buscarAsistencia").value.toLowerCase();
    const filtro = document.getElementById("filtroAsistencia").value;

    aplicarFiltros("asistencias", fila => {

        const contenido = fila.textContent.toLowerCase();
        const tipo = fila.dataset.tipo || "";

        return contenido.includes(texto) &&
            (!filtro || tipo === filtro);
    });
}



//    MODAL EDITAR ALUMNO

// Colocar los datos del alumno dentro del formulario
function abrirModalAlumno(boton) {

    const id = boton.dataset.id;

    document.getElementById("formEditarAlumno").action =
        `/admin/alumno/${id}/editar`;

    document.getElementById("editarMatricula").value = boton.dataset.matricula;
    document.getElementById("editarNombreAlumno").value = boton.dataset.nombre;
    document.getElementById("editarCurp").value = boton.dataset.curp;
    document.getElementById("editarGrado").value = boton.dataset.grado;
    document.getElementById("editarGrupo").value = boton.dataset.grupo;
    document.getElementById("editarEspecialidad").value = boton.dataset.especialidad;

    document.getElementById("modalAlumno").style.display = "flex";
}


//    MODAL EDITAR TUTOR


// Colocar los datos del tutor dentro del formulario
function abrirModalTutor(boton) {

    const id = boton.dataset.id;

    document.getElementById("formEditarTutor").action =
        `/admin/tutor/${id}/editar`;

    document.getElementById("editarNombreTutor").value = boton.dataset.nombre;
    document.getElementById("editarIne").value = boton.dataset.ine;
    document.getElementById("editarTelefono").value = boton.dataset.telefono;
    document.getElementById("editarCorreo").value = boton.dataset.correo;

    document.getElementById("modalTutor").style.display = "flex";
}



//    CERRAR MODALES


// Ocultar la ventana que se indique
function cerrarModal(id) {

    const modal = document.getElementById(id);

    if (modal) {
        modal.style.display = "none";
    }
}



//    CONFIRMACIÓN DE BAJA


// Mostrar una confirmación antes de dar de baja
document.querySelectorAll(".form-baja").forEach(form => {

    form.addEventListener("submit", function (e) {

        e.preventDefault();

        const esAlumno = form.dataset.tipo === "alumno";
        const nombre = form.dataset.nombre;

        document.getElementById("confirmarTitulo").textContent =
            esAlumno ? "Dar de baja alumno" : "Dar de baja tutor";

        document.getElementById("confirmarTexto").textContent =
            `¿Seguro que deseas dar de baja a ${nombre}?`;

        document.getElementById("confirmarMotivoBox").style.display =
            esAlumno ? "block" : "none";

        document.getElementById("confirmarMotivo").value = "";
        document.getElementById("confirmarError").style.display = "none";

        document.getElementById("confirmarAceptar").onclick = function () {

            if (esAlumno) {

                const motivo = document.getElementById("confirmarMotivo").value.trim();

                if (!motivo) {
                    document.getElementById("confirmarError").style.display = "block";
                    return;
                }

                form.querySelector('input[name="motivo"]').value = motivo;
            }

            form.submit();
        };

        document.getElementById("modalConfirmar").style.display = "flex";
    });
});



//    OCULTAR NOTIFICACIONES


// Quitar los mensajes después de cuatro segundos
setTimeout(() => {

    document.querySelectorAll(".toast").forEach(t => {

        t.style.opacity = "0";

        setTimeout(() => t.remove(), 400);

    });

}, 4000);


//    FUNCIONES DEL HISTORIAL NFC


// Evitar que los datos recibidos se interpreten como código HTML
function escaparHTML(valor) {

    return String(valor ?? "").replace(/[&<>"']/g, caracter => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[caracter]);
}


// Dar formato a la fecha y hora
function formatearFecha(fecha) {

    if (!fecha) return "-";

    return new Date(fecha).toLocaleString("es-MX", {
        day: "2-digit",
        month: "2-digit",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
        hour12: false
    });
}



//    CONSULTAR ASISTENCIAS AL SERVIDOR


// Obtener las asistencias y actualizar la tabla
async function actualizarAsistencias() {

    const estado = document.getElementById("estadoActualizacion");

    try {

        const respuesta = await fetch(
            document.body.dataset.asistenciasUrl,
            { cache: "no-store" }
        );

        if (!respuesta.ok) {
            throw new Error("No se pudieron consultar las asistencias.");
        }

        const datos = await respuesta.json();

        // Comprobar que la respuesta tenga una lista de asistencias
        const asistencias = Array.isArray(datos.asistencias)
            ? datos.asistencias
            : [];

        // Actualizar los contadores
        document.getElementById("entradasHoy").textContent =
            datos.entradas_hoy ?? 0;

        document.getElementById("salidasHoy").textContent =
            datos.salidas_hoy ?? 0;

        document.getElementById("totalAsistencias").textContent =
            `${asistencias.length} registros`;

        const tabla = document.getElementById("tablaAsistencias");

        if (!tabla) return;

        // Limpiar la tabla
        tabla.innerHTML = "";

        // Mostrar mensaje cuando no hay asistencias
        if (asistencias.length === 0) {

            const fila = document.createElement("tr");

            fila.dataset.visible = "true";

            fila.innerHTML = `
                <td colspan="6" class="empty-message">
                    Todavía no hay asistencias registradas.
                </td>
            `;

            tabla.appendChild(fila);

        } else {

            // Recorrer los registros recibidos
            asistencias.forEach(asistencia => {

                const tipo = String(
                    asistencia.asistencia_tipo || ""
                ).toLowerCase();

                const clase = tipo === "entrada"
                    ? "active-status"
                    : "inactive-status";

                const fila = document.createElement("tr");

                fila.dataset.tipo = tipo;
                fila.dataset.visible = "true";

                fila.innerHTML = `
                    <td>${escaparHTML(asistencia.alumno_matricula)}</td>

                    <td>${escaparHTML(asistencia.alumno_nombre)}</td>

                    <td>
                        <span class="status-badge ${clase}">
                            ${escaparHTML(tipo.toUpperCase())}
                        </span>
                    </td>

                    <td>
                        ${escaparHTML(formatearFecha(asistencia.asistencia_fechahora))}
                    </td>

                    <td>${escaparHTML(asistencia.asistencia_metodo || "-")}</td>

                    <td>${escaparHTML(asistencia.asistencia_dispositivo || "-")}</td>
                `;

                tabla.appendChild(fila);
            });
        }

        // Obtener los filtros actuales
        const texto = document.getElementById("buscarAsistencia").value.toLowerCase();
        const filtro = document.getElementById("filtroAsistencia").value;

        // Actualizar la tabla sin reiniciar la página actual
        actualizarPaginacion("asistencias", fila => {

            const contenido = fila.textContent.toLowerCase();
            const tipo = fila.dataset.tipo || "";

            return contenido.includes(texto) &&
                (!filtro || tipo === filtro);
        });

        estado.innerHTML = `
            <i class="fa-solid fa-circle-check"></i>
            Historial actualizado automáticamente.
        `;

    } catch (error) {

        console.error("Error al actualizar asistencias:", error);

        estado.innerHTML = `
            <i class="fa-solid fa-circle-exclamation"></i>
            No se pudo actualizar el historial.
        `;
    }
}



//    CAMBIAR LA OPCIÓN ACTIVA DEL MENÚ


// Obtener los enlaces del menú lateral
const enlacesMenu = document.querySelectorAll(".nav-link");


// Marcar la sección seleccionada
function cambiarSeccionActiva() {

    enlacesMenu.forEach(enlace => {

        enlace.classList.remove("active");

        if (enlace.getAttribute("href") === window.location.hash) {
            enlace.classList.add("active");
        }

    });
}


// Detectar cuando el usuario selecciona una sección
enlacesMenu.forEach(enlace => {

    enlace.addEventListener("click", function () {

        enlacesMenu.forEach(item => {
            item.classList.remove("active");
        });

        this.classList.add("active");
    });

});


// Detectar cuando cambia la sección en la dirección
window.addEventListener("hashchange", cambiarSeccionActiva);


// Mantener seleccionada la sección al cargar la página
window.addEventListener("load", function () {

    if (window.location.hash) {
        cambiarSeccionActiva();
    }

});



//    INICIAR EL SISTEMA


// Ejecutar estas acciones cuando termine de cargar el HTML
document.addEventListener("DOMContentLoaded", function () {

    // Preparar la paginación de las tres tablas
    inicializarPaginaciones();

    // Consultar las asistencias por primera vez
    actualizarAsistencias();

    // Actualizar el historial cada cinco segundos
    setInterval(actualizarAsistencias, 5000);

});
