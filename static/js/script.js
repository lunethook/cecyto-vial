

const $ = id => document.getElementById(id);

let accidentes = [];
let imagenesContenido = [];
let imagenesMascota = [];

let sesionActual = {
    rol: "visitante",
    logueado: false
};

let pregunta = 0;
let aciertos = 0;
let respondida = false;

const preguntas = [
    {
        pregunta: "¿Qué debes hacer ante una señal de alto?",
        opciones: ["Detenerte completamente", "Acelerar", "Ignorarla"],
        correcta: 0
    },
    {
        pregunta: "¿Qué protege a los ocupantes de un automóvil?",
        opciones: ["Cinturón de seguridad", "Audífonos", "Teléfono"],
        correcta: 0
    },
    {
        pregunta: "¿Qué debes hacer antes de cruzar una calle?",
        opciones: ["Mirar a ambos lados", "Correr sin mirar", "Usar el celular"],
        correcta: 0
    },
    {
        pregunta: "¿Qué debes evitar al conducir?",
        opciones: ["Las distracciones", "Respetar señales", "Mantener distancia"],
        correcta: 0
    },
    {
        pregunta: "¿Qué debes hacer cuando llueve?",
        opciones: ["Reducir la velocidad", "Acelerar", "Frenar bruscamente"],
        correcta: 0
    },
    {
        pregunta: "¿Qué indica el semáforo rojo?",
        opciones: ["Alto", "Avanzar", "Acelerar"],
        correcta: 0
    },
    {
        pregunta: "¿Por dónde deben cruzar los peatones?",
        opciones: ["Por el paso peatonal", "Entre vehículos", "Por cualquier lugar"],
        correcta: 0
    },
    {
        pregunta: "¿Qué se debe revisar en un vehículo?",
        opciones: ["Frenos y llantas", "Solo la pintura", "La música"],
        correcta: 0
    },
    {
        pregunta: "¿Qué se debe usar al viajar en motocicleta?",
        opciones: ["Casco de protección", "Sandalias", "Audífonos"],
        correcta: 0
    },
    {
        pregunta: "¿Cuál es el objetivo de la seguridad vial?",
        opciones: ["Prevenir accidentes", "Aumentar la velocidad", "Ignorar las reglas"],
        correcta: 0
    }
];


/* =====================================
   funciones generales
===================================== */

function escapar(valor) {
    return String(valor ?? "").replace(/[&<>"']/g, caracter => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[caracter]);
}

function normalizar(valor) {
    return String(valor || "")
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .toLowerCase()
        .replace(/\.[^.]+$/, "")
        .replace(/[^a-z0-9]+/g, " ")
        .trim();
}

async function peticion(url, opciones = {}) {
    const respuesta = await fetch(url, {
        ...opciones,
        headers: {
            ...(opciones.body ? {
                "Content-Type": "application/json"
            } : {}),
            ...(opciones.headers || {})
        }
    });

    const datos = await respuesta.json().catch(() => ({}));

    if (!respuesta.ok) {
        throw new Error(datos.error || "Ocurrió un error.");
    }

    return datos;
}

function mostrarError(mensaje) {
    alert(mensaje);
}


/* =====================================
   bienvenida
===================================== */

function configurarBienvenida() {
    const bienvenida = $("bienvenida");
    const parametros = new URLSearchParams(window.location.search);

    const omitir = parametros.get("skipWelcome") === "1";
    const yaVista = sessionStorage.getItem("cecytoBienvenidaVista") === "si";

    if (omitir || yaVista) {
        bienvenida.classList.add("oculta");
        sessionStorage.setItem("cecytoBienvenidaVista", "si");

        if (omitir) {
            window.history.replaceState(
                {},
                document.title,
                window.location.pathname
            );
        }
    } else {
        bienvenida.classList.remove("oculta");
        sessionStorage.setItem("cecytoBienvenidaVista", "si");
    }
}

async function entrarSitio() {
    $("bienvenida").classList.add("oculta");
    await iniciarMusica();
    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
}

$("botonEntrar").addEventListener("click", entrarSitio);


/* =====================================
   cargar archivos de la carpeta
===================================== */

async function cargarArchivos() {
    try {
        const datos = await peticion("/api/archivos");

        const imagenes = datos.imagenes || [];

        imagenesMascota = imagenes.filter(imagen => {
            return imagen.mascota === true;
        });

        imagenesContenido = imagenes.filter(imagen => {
            const nombre = normalizar(imagen.nombre);

            return !imagen.mascota &&
                !nombre.includes("logo") &&
                !nombre.includes("banner") &&
                !nombre.includes("fondo") &&
                !nombre.includes("bosque");
        });

        crearStickersMascota();
        colocarImagenesPrevencion();

        if (datos.audio) {
            $("botonMusica").hidden = false;
            intentarReproduccionAutomatica();
        } else {
            $("botonMusica").textContent = "♫ Música no encontrada";
            $("botonMusica").disabled = true;
        }

    } catch (error) {
        console.error("Error cargando archivos:", error);
        $("botonMusica").hidden = true;
    }
}


/* =====================================
   buscar imagen por nombre exacto
===================================== */

function buscarImagenAccidente(accidente) {
    const nombreAccidente = normalizar(accidente.tipo);

    if (!nombreAccidente) {
        return null;
    }

    // Coincidencia exacta entre el nombre del accidente
    // y el nombre del archivo, sin considerar la extensión.
    const coincidencia = imagenesContenido.find(imagen => {
        const nombreArchivo = normalizar(imagen.nombre);
        return nombreArchivo === nombreAccidente;
    });

    // No se asigna otra foto si no se encuentra la correspondiente.
    return coincidencia || null;
}


/* =====================================
   leoparditos interactivos
===================================== */

function crearStickersMascota() {
    const contenedor = $("stickersMascota");
    contenedor.innerHTML = "";

    if (!imagenesMascota.length) {
        console.warn("No se encontraron imágenes de leoparditos.");
        return;
    }

    const mensajes = [
        "¡Cuida tu camino!",
        "¡Respeta las señales!",
        "¡Conduce con cuidado!",
        "¡La prevención importa!",
        "¡Gracias por visitarnos!",
        "¡Usa tu cinturón!",
        "¡Cuida a los peatones!",
        "¡Lleguemos seguros!"
    ];

    imagenesMascota.slice(0, 8).forEach((archivo, indice) => {
        const boton = document.createElement("button");

        boton.type = "button";
        boton.className = "mascota-sticker";
        boton.setAttribute(
            "aria-label",
            "Sticker interactivo del leopardito"
        );

        const imagen = document.createElement("img");
        imagen.src = archivo.url;
        imagen.alt = "Leopardito sticker";
        imagen.loading = "lazy";

        const burbuja = document.createElement("span");
        burbuja.className = "mascota-burbuja";
        burbuja.textContent = mensajes[indice % mensajes.length];

        boton.appendChild(imagen);
        boton.appendChild(burbuja);
        contenedor.appendChild(boton);

        boton.addEventListener("click", () => {
            boton.classList.toggle("activo");
            boton.classList.remove("saltar");

            void boton.offsetWidth;
            boton.classList.add("saltar");
        });

        // Arrastrar stickers con mouse o pantalla táctil.
        let moviendo = false;
        let desplazamientoX = 0;
        let desplazamientoY = 0;

        boton.addEventListener("pointerdown", evento => {
            moviendo = true;

            const rect = boton.getBoundingClientRect();

            desplazamientoX = evento.clientX - rect.left;
            desplazamientoY = evento.clientY - rect.top;

            boton.style.left = rect.left + "px";
            boton.style.top = rect.top + "px";
            boton.style.right = "auto";
            boton.style.bottom = "auto";

            boton.setPointerCapture(evento.pointerId);
        });

        boton.addEventListener("pointermove", evento => {
            if (!moviendo) return;

            const izquierda = Math.max(
                0,
                Math.min(
                    window.innerWidth - boton.offsetWidth,
                    evento.clientX - desplazamientoX
                )
            );

            const arriba = Math.max(
                0,
                Math.min(
                    window.innerHeight - boton.offsetHeight,
                    evento.clientY - desplazamientoY
                )
            );

            boton.style.left = izquierda + "px";
            boton.style.top = arriba + "px";
        });

        boton.addEventListener("pointerup", () => {
            moviendo = false;
        });

        boton.addEventListener("pointercancel", () => {
            moviendo = false;
        });
    });
}


/* =====================================
   música pm.mpeg
===================================== */

function actualizarBotonMusica() {
    const audio = $("musicaFondo");

    $("botonMusica").textContent = audio.paused
        ? "♫ Activar música"
        : "♫ Pausar música";
}

async function iniciarMusica() {
    const audio = $("musicaFondo");

    try {
        await audio.play();
        actualizarBotonMusica();
    } catch (error) {
        $("botonMusica").textContent = "♫ Activar música";
    }
}

function intentarReproduccionAutomatica() {
    const audio = $("musicaFondo");
    audio.volume = 0.35;

    audio.play()
        .then(actualizarBotonMusica)
        .catch(() => {
            $("botonMusica").textContent = "♫ Activar música";
        });
}

$("botonMusica").addEventListener("click", async () => {
    const audio = $("musicaFondo");

    if (audio.paused) {
        await iniciarMusica();
    } else {
        audio.pause();
        actualizarBotonMusica();
    }
});

$("musicaFondo").addEventListener("pause", actualizarBotonMusica);
$("musicaFondo").addEventListener("play", actualizarBotonMusica);


/* =====================================
   navegación
===================================== */

function mostrarSeccion(id) {
    if (
        id === "administracion" &&
        sesionActual.rol !== "admin"
    ) {
        alert("Esta sección es exclusiva del administrador.");
        return;
    }

    document.querySelectorAll(".seccion").forEach(seccion => {
        seccion.classList.remove("activa");
    });

    const destino = $(id);

    if (destino) {
        destino.classList.add("activa");
    }

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
}

document.querySelectorAll("[data-seccion]").forEach(boton => {
    boton.addEventListener("click", () => {
        mostrarSeccion(boton.dataset.seccion);
    });
});

document.querySelectorAll("[data-ir]").forEach(boton => {
    boton.addEventListener("click", () => {
        mostrarSeccion(boton.dataset.ir);
    });
});


/* =====================================
   sesión
===================================== */

async function cargarSesion() {
    try {
        sesionActual = await peticion("/api/sesion");

        if (sesionActual.logueado) {
            $("cuenta").innerHTML = `
                <span class="usuario-saludo">
                    Hola, ${escapar(sesionActual.nombre)}
                    ${sesionActual.rol === "admin" ? " · Administrador" : ""}
                </span>
                <a href="/logout">Cerrar sesión</a>
            `;
        }

        $("botonAdmin").hidden = sesionActual.rol !== "admin";

        $("textoAccesoReporte").textContent = sesionActual.logueado
            ? "Completa el formulario para enviar un reporte."
            : "Inicia sesión para enviar un reporte.";

        $("formReporte").hidden = !sesionActual.logueado;

        return sesionActual;

    } catch (error) {
        console.error(error);

        sesionActual = {
            rol: "visitante",
            logueado: false
        };

        $("formReporte").hidden = true;

        return sesionActual;
    }
}


/* =====================================
   fuentes de los accidentes
===================================== */

function enlaceFuente(fuente, url) {
    if (!url) {
        return `
            <p class="fuente-noticia">
                Fuente no disponible.
            </p>
        `;
    }

    return `
        <p class="fuente-noticia">
            <strong>Fuente:</strong>
            <a href="${escapar(url)}"
               target="_blank"
               rel="noopener noreferrer">
                Consultar noticia en ${escapar(fuente || "el medio")}
            </a>
        </p>
    `;
}


/* =====================================
   mostrar accidentes con su foto exacta
===================================== */

async function cargarAccidentes() {
    try {
        accidentes = await peticion("/api/accidentes");

        if (!accidentes.length) {
            $("listaAccidentes").innerHTML =
                "<article class='tarjeta'>No hay accidentes registrados.</article>";
            return;
        }

        $("listaAccidentes").innerHTML = accidentes.map(accidente => {
            const imagen = buscarImagenAccidente(accidente);

            accidente.imagenUrl = imagen ? imagen.url : "";

            const bloqueImagen = imagen
                ? `
                    <img
                        class="imagen-accidente"
                        src="${escapar(imagen.url)}"
                        alt="${escapar(accidente.tipo)}"
                        loading="lazy"
                        onerror="this.style.display='none'">
                `
                : `
                    <div class="sin-imagen">
                        Imagen no encontrada
                    </div>
                `;

            return `
                <article class="tarjeta">
                    ${bloqueImagen}

                    <span>${escapar(accidente.fecha)}</span>

                    <h3>${escapar(accidente.tipo)}</h3>

                    <p>
                        <strong>Lugar:</strong>
                        ${escapar(accidente.lugar)}
                    </p>

                    <p>${escapar(accidente.descripcion)}</p>

                    ${enlaceFuente(
                        accidente.fuente,
                        accidente.fuente_url
                    )}

                    <button
                        class="boton-principal"
                        onclick="verAccidente(${accidente.id})">
                        Ver información completa
                    </button>
                </article>
            `;
        }).join("");

    } catch (error) {
        $("listaAccidentes").textContent = error.message;
    }
}


/* =====================================
   detalle del accidente
===================================== */

function verAccidente(id) {
    const accidente = accidentes.find(item => item.id === id);

    if (!accidente) return;

    $("detalleAccidente").hidden = false;
    $("listaAccidentes").hidden = true;

    $("tituloDetalle").textContent = accidente.tipo;
    $("lugarDetalle").textContent = "Lugar: " + accidente.lugar;
    $("fechaDetalle").textContent = "Fecha: " + accidente.fecha;
    $("descripcionDetalle").textContent = accidente.descripcion;
    $("causasDetalle").textContent = accidente.causas;
    $("consecuenciasDetalle").textContent = accidente.consecuencias;
    $("prevencionDetalle").textContent = accidente.prevencion;

    const imagen = $("imagenDetalle");

    if (accidente.imagenUrl) {
        imagen.src = accidente.imagenUrl;
        imagen.alt = "Imagen de " + accidente.tipo;
        imagen.hidden = false;
    } else {
        imagen.hidden = true;
    }

    let fuenteDetalle = $("fuenteDetalle");

    if (!fuenteDetalle) {
        fuenteDetalle = document.createElement("div");
        fuenteDetalle.id = "fuenteDetalle";
        $("detalleAccidente").appendChild(fuenteDetalle);
    }

    fuenteDetalle.innerHTML = enlaceFuente(
        accidente.fuente,
        accidente.fuente_url
    );

    mostrarSeccion("accidentes");
}

$("regresarAccidentes").addEventListener("click", () => {
    $("detalleAccidente").hidden = true;
    $("listaAccidentes").hidden = false;
});


/* =====================================
   imágenes de prevención
===================================== */

function colocarImagenesPrevencion() {
    const tarjetas = document.querySelectorAll(".tarjeta-prevencion");

    tarjetas.forEach(tarjeta => {
        const contenedor = tarjeta.querySelector(".imagen-prevencion");

        if (!contenedor) return;

        const palabras = (tarjeta.dataset.palabras || "")
            .split(" ")
            .filter(Boolean);

        const imagen = imagenesContenido.find(archivo => {
            const nombre = normalizar(archivo.nombre);

            return palabras.some(palabra =>
                nombre.includes(normalizar(palabra))
            );
        });

        if (!imagen) {
            contenedor.innerHTML = `
                <div class="sin-imagen">
                    Imagen de prevención
                </div>
            `;
            return;
        }

        contenedor.innerHTML = `
            <img
                src="${escapar(imagen.url)}"
                alt="${escapar(tarjeta.querySelector("h3").textContent)}"
                loading="lazy">
        `;
    });
}


/* =====================================
   estadísticas
===================================== */

async function cargarEstadisticas() {
    try {
        const datos = await peticion("/api/estadisticas");

        $("totalAccidentes").textContent = datos.total;
        $("totalUsuarios").textContent = datos.usuarios;
        $("totalReportes").textContent = datos.reportes;

        const tipos = Object.entries(datos.tipos);

        $("graficaTipos").innerHTML = tipos.length
            ? tipos.map(([tipo, cantidad]) => {
                const porcentaje = datos.total
                    ? cantidad / datos.total * 100
                    : 0;

                return `
                    <div class="grafica-fila">
                        <p>
                            <strong>${escapar(tipo)}</strong>
                            <span>${cantidad}</span>
                        </p>

                        <div class="barra-progreso">
                            <div style="width:${porcentaje}%"></div>
                        </div>
                    </div>
                `;
            }).join("")
            : "<p>No hay datos disponibles.</p>";

    } catch (error) {
        console.error(error);
    }
}


/* =====================================
   cuestionario
===================================== */

function mostrarPregunta() {
    respondida = false;

    const actual = preguntas[pregunta];

    $("numeroPregunta").textContent =
        `Pregunta ${pregunta + 1} de ${preguntas.length}`;

    $("preguntaActual").textContent = actual.pregunta;
    $("mensajeRespuesta").textContent = "";
    $("siguientePregunta").disabled = true;

    $("progreso").style.width =
        `${(pregunta / preguntas.length) * 100}%`;

    $("opcionesPregunta").innerHTML = actual.opciones.map((opcion, indice) => `
        <button type="button" onclick="responder(${indice})">
            ${escapar(opcion)}
        </button>
    `).join("");
}

function responder(indice) {
    if (respondida) return;

    respondida = true;

    const correcta = preguntas[pregunta].correcta;
    const botones = $("opcionesPregunta").querySelectorAll("button");

    botones.forEach((boton, i) => {
        boton.disabled = true;

        if (i === correcta) {
            boton.style.background = "#dce8d1";
        }

        if (i === indice && i !== correcta) {
            boton.style.background = "#f1d9d4";
        }
    });

    if (indice === correcta) {
        aciertos++;
        $("mensajeRespuesta").textContent = "¡Correcto! Muy bien.";
    } else {
        $("mensajeRespuesta").textContent =
            "Respuesta incorrecta. La respuesta correcta es: " +
            preguntas[pregunta].opciones[correcta];
    }

    $("siguientePregunta").disabled = false;
}

$("siguientePregunta").addEventListener("click", () => {
    if (!respondida) return;

    pregunta++;

    if (pregunta < preguntas.length) {
        mostrarPregunta();
        return;
    }

    $("numeroPregunta").textContent = "Resultado final";
    $("preguntaActual").textContent = "¡Terminaste el cuestionario!";
    $("opcionesPregunta").innerHTML = "";
    $("mensajeRespuesta").textContent = "";
    $("progreso").style.width = "100%";

    $("resultadoFinal").hidden = false;

    $("resultadoFinal").innerHTML = `
        <h3>Tu resultado fue ${aciertos} de ${preguntas.length} aciertos.</h3>
        <p>
            ${aciertos >= 8
                ? "¡Excelente! Tienes buenos conocimientos de seguridad vial."
                : "Sigue aprendiendo y vuelve a intentarlo."}
        </p>
    `;

    $("siguientePregunta").hidden = true;
    $("reiniciarCuestionario").hidden = false;
});

$("reiniciarCuestionario").addEventListener("click", () => {
    pregunta = 0;
    aciertos = 0;

    $("resultadoFinal").hidden = true;
    $("siguientePregunta").hidden = false;
    $("reiniciarCuestionario").hidden = true;

    mostrarPregunta();
});


/* =====================================
   reportes
===================================== */

$("formReporte").addEventListener("submit", async evento => {
    evento.preventDefault();

    try {
        const datos = await peticion("/api/reportar", {
            method: "POST",
            body: JSON.stringify({
                lugar: $("lugarReporte").value.trim(),
                descripcion: $("descripcionReporte").value.trim()
            })
        });

        $("mensajeReporte").textContent = datos.mensaje;
        $("formReporte").reset();

        await cargarEstadisticas();

    } catch (error) {
        $("mensajeReporte").textContent = error.message;
    }
});


/* =====================================
   avisos
===================================== */

async function cargarAvisos() {
    try {
        const avisos = await peticion("/api/avisos");

        $("listaAvisos").innerHTML = avisos.length
            ? avisos.map(aviso => `
                <article class="tarjeta">
                    <h3>${escapar(aviso.titulo)}</h3>
                    <p>${escapar(aviso.contenido)}</p>
                    <small>${escapar(aviso.fecha)}</small>
                </article>
            `).join("")
            : "<article class='tarjeta'>Todavía no hay avisos publicados.</article>";

    } catch (error) {
        console.error(error);
    }
}


/* =====================================
   menú administrador
===================================== */

document.querySelectorAll("[data-admin]").forEach(boton => {
    boton.addEventListener("click", () => {
        document.querySelectorAll(".admin-panel").forEach(panel => {
            panel.hidden = true;
        });

        const panel = $("admin-" + boton.dataset.admin);

        if (panel) {
            panel.hidden = false;
        }
    });
});

async function cargarTodoAdmin() {
    try {
        const datos = await peticion("/api/estadisticas");

        $("adminTotalAccidentes").textContent = datos.total;
        $("adminTotalUsuarios").textContent = datos.usuarios;
        $("adminTotalReportes").textContent = datos.reportes;

        await Promise.all([
            cargarAdminAccidentes(),
            cargarAdminReportes(),
            cargarAdminUsuarios(),
            cargarAdminAvisos()
        ]);

    } catch (error) {
        mostrarError(error.message);
    }
}


/* =====================================
   administrar accidentes
===================================== */

async function cargarAdminAccidentes() {
    const lista = await peticion("/api/accidentes");

    accidentes = lista;

    $("adminListaAccidentes").innerHTML = lista.length
        ? lista.map(accidente => `
            <article class="admin-item">
                <h4>${escapar(accidente.tipo)}</h4>

                <p><strong>Lugar:</strong> ${escapar(accidente.lugar)}</p>
                <p><strong>Fecha:</strong> ${escapar(accidente.fecha)}</p>

                ${enlaceFuente(accidente.fuente, accidente.fuente_url)}

                <button onclick="editarAccidente(${accidente.id})">
                    Editar
                </button>

                <button onclick="borrarAccidente(${accidente.id})">
                    Eliminar
                </button>
            </article>
        `).join("")
        : "<p>No hay accidentes registrados.</p>";
}

function pedirDatosAccidente(actual = {}) {
    const campos = [
        ["tipo", "Tipo de accidente"],
        ["lugar", "Lugar"],
        ["fecha", "Fecha (AAAA-MM-DD)"],
        ["descripcion", "Descripción"],
        ["causas", "Causas"],
        ["consecuencias", "Consecuencias"],
        ["prevencion", "Medidas de prevención"]
    ];

    const datos = {};

    for (const [campo, etiqueta] of campos) {
        const valor = prompt(
            etiqueta + ":",
            actual[campo] || ""
        );

        if (valor === null) return null;

        if (!valor.trim()) {
            alert("El campo " + etiqueta + " es obligatorio.");
            return null;
        }

        datos[campo] = valor.trim();
    }

    if (!/^\d{4}-\d{2}-\d{2}$/.test(datos.fecha)) {
        alert("Escribe la fecha con formato AAAA-MM-DD.");
        return null;
    }

    return datos;
}

async function agregarAccidente() {
    const datos = pedirDatosAccidente();

    if (!datos) return;

    try {
        await peticion("/api/admin/accidentes", {
            method: "POST",
            body: JSON.stringify(datos)
        });

        await cargarAdminAccidentes();
        await cargarAccidentes();
        await cargarEstadisticas();

        alert("Accidente agregado correctamente.");

    } catch (error) {
        mostrarError(error.message);
    }
}

async function editarAccidente(id) {
    const actual = accidentes.find(accidente => accidente.id === id);

    if (!actual) return;

    const datos = pedirDatosAccidente(actual);

    if (!datos) return;

    try {
        await peticion(`/api/admin/accidentes/${id}`, {
            method: "PUT",
            body: JSON.stringify(datos)
        });

        await cargarAdminAccidentes();
        await cargarAccidentes();
        await cargarEstadisticas();

        alert("Accidente actualizado correctamente.");

    } catch (error) {
        mostrarError(error.message);
    }
}

async function borrarAccidente(id) {
    if (!confirm("¿Seguro que deseas eliminar este accidente?")) return;

    try {
        await peticion(`/api/admin/accidentes/${id}`, {
            method: "DELETE"
        });

        await cargarAdminAccidentes();
        await cargarAccidentes();
        await cargarEstadisticas();

        alert("Accidente eliminado.");

    } catch (error) {
        mostrarError(error.message);
    }
}


/* =====================================
   administrar reportes
===================================== */

async function cargarAdminReportes() {
    const reportes = await peticion("/api/reportes");

    $("adminListaReportes").innerHTML = reportes.length
        ? reportes.map(reporte => `
            <article class="admin-item">
                <h4>Reporte #${reporte.id}</h4>

                <p><strong>Usuario:</strong>
                    ${escapar(reporte.nombre || "Sin usuario")}
                </p>

                <p><strong>Lugar:</strong> ${escapar(reporte.lugar)}</p>
                <p><strong>Descripción:</strong> ${escapar(reporte.descripcion)}</p>
                <p><strong>Fecha:</strong> ${escapar(reporte.fecha)}</p>
                <p><strong>Estado:</strong> ${escapar(reporte.estado)}</p>

                <label for="estado-${reporte.id}">Cambiar estado:</label>

                <select id="estado-${reporte.id}">
                    <option value="Pendiente" ${reporte.estado === "Pendiente" ? "selected" : ""}>
                        Pendiente
                    </option>
                    <option value="En revisión" ${reporte.estado === "En revisión" ? "selected" : ""}>
                        En revisión
                    </option>
                    <option value="Atendido" ${reporte.estado === "Atendido" ? "selected" : ""}>
                        Atendido
                    </option>
                </select>

                <button onclick="cambiarEstado(${reporte.id})">
                    Guardar estado
                </button>

                <button onclick="eliminarReporte(${reporte.id})">
                    Eliminar reporte
                </button>
            </article>
        `).join("")
        : "<p>No hay reportes registrados.</p>";
}

async function cambiarEstado(id) {
    try {
        const estado = $("estado-" + id).value;

        await peticion(`/api/admin/reporte/${id}/estado`, {
            method: "POST",
            body: JSON.stringify({ estado })
        });

        await cargarAdminReportes();

        alert("Estado actualizado.");

    } catch (error) {
        mostrarError(error.message);
    }
}

async function eliminarReporte(id) {
    if (!confirm("¿Deseas eliminar este reporte?")) return;

    try {
        await peticion(`/api/admin/reporte/${id}`, {
            method: "DELETE"
        });

        await cargarAdminReportes();
        await cargarEstadisticas();

        alert("Reporte eliminado.");

    } catch (error) {
        mostrarError(error.message);
    }
}


/* =====================================
   administrar usuarios
===================================== */

async function cargarAdminUsuarios() {
    const usuarios = await peticion("/api/admin/usuarios");

    $("adminListaUsuarios").innerHTML = usuarios.length
        ? usuarios.map(usuario => `
            <article class="admin-item">
                <h4>${escapar(usuario.nombre)}</h4>
                <p>${escapar(usuario.correo)}</p>
                <p>Rol actual: ${escapar(usuario.rol)}</p>

                <select id="rol-${usuario.id}">
                    <option value="usuario" ${usuario.rol === "usuario" ? "selected" : ""}>
                        Usuario
                    </option>
                    <option value="admin" ${usuario.rol === "admin" ? "selected" : ""}>
                        Administrador
                    </option>
                </select>

                <button onclick="cambiarRol('${usuario.id}')">
                    Cambiar rol
                </button>

                <button onclick="eliminarUsuario('${usuario.id}')">
                    Eliminar usuario
                </button>
            </article>
        `).join("")
        : "<p>No hay usuarios registrados.</p>";
}

async function cambiarRol(id) {
    try {
        const rol = $("rol-" + id).value;

        await peticion(`/api/admin/usuario/${id}/rol`, {
            method: "POST",
            body: JSON.stringify({ rol })
        });

        await cargarAdminUsuarios();
        await cargarEstadisticas();

        alert("Rol actualizado.");

    } catch (error) {
        mostrarError(error.message);
    }
}

async function eliminarUsuario(id) {
    if (!confirm("¿Eliminar este usuario y sus reportes?")) return;

    try {
        await peticion(`/api/admin/usuario/${id}`, {
            method: "DELETE"
        });

        await cargarAdminUsuarios();
        await cargarAdminReportes();
        await cargarEstadisticas();

        alert("Usuario eliminado.");

    } catch (error) {
        mostrarError(error.message);
    }
}


/* =====================================
   administrar avisos
===================================== */


async function cargarAdminAvisos() {
    const contenedor = document.getElementById("adminListaAvisos");

    if (!contenedor) return;

    contenedor.innerHTML = "<p>Cargando avisos...</p>";

    try {
        const avisos = await peticion("/api/avisos");

        contenedor.innerHTML = avisos.length
            ? avisos.map(aviso => `
                <article class="admin-item">
                    <h3>${escapar(aviso.titulo)}</h3>
                    <p>${escapar(aviso.contenido)}</p>
                    <small>${escapar(aviso.fecha)}</small>

                    <button type="button"
                        onclick="eliminarAviso(${aviso.id})">
                        Eliminar aviso
                    </button>
                </article>
            `).join("")
            : "<p>No hay avisos publicados.</p>";

    } catch (error) {
        contenedor.textContent = error.message;
    }
}

async function agregarAviso() {
    const titulo = prompt("Escribe el título del aviso:");

    if (titulo === null || !titulo.trim()) return;

    const contenido = prompt("Escribe el contenido del aviso:");

    if (contenido === null || !contenido.trim()) return;

    try {
        const respuesta = await peticion("/api/admin/avisos", {
            method: "POST",
            body: JSON.stringify({
                titulo: titulo.trim(),
                contenido: contenido.trim()
            })
        });

        alert(respuesta.mensaje);

        await cargarAdminAvisos();
        await cargarAvisos();
        await cargarEstadisticas();

    } catch (error) {
        alert("No se pudo publicar el aviso: " + error.message);
    }
}

async function eliminarAviso(id) {
    if (!confirm("¿Deseas eliminar este aviso?")) return;

    try {
        const respuesta = await peticion(
            `/api/admin/avisos/${id}`,
            { method: "DELETE" }
        );

        alert(respuesta.mensaje);

        await cargarAdminAvisos();
        await cargarAvisos();
        await cargarEstadisticas();

    } catch (error) {
        alert("No se pudo eliminar: " + error.message);
    }
}

document.getElementById("botonAgregarAviso")
    ?.addEventListener("click", agregarAviso);

document.getElementById("botonActualizarAvisos")
    ?.addEventListener("click", cargarAdminAvisos);



/* =====================================
   iniciar la página
===================================== */

async function iniciarPagina() {
    configurarBienvenida();

    await cargarArchivos();
    await cargarSesion();

    await Promise.all([
        cargarAccidentes(),
        cargarEstadisticas(),
        cargarAvisos()
    ]);

    mostrarPregunta();

    if (sesionActual.rol === "admin") {
        await cargarTodoAdmin();
    }
}

iniciarPagina();
