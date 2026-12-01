const $ = id => document.getElementById(id);
const db = window.supabaseClient;
let user = null, profile = null, accidentes = [], esAdmin = false;

const preguntas = [
{pregunta:"¿Qué debes hacer ante una señal de alto?",opciones:["Detenerte completamente","Acelerar","Ignorarla"],correcta:0},
{pregunta:"¿Qué protege a los ocupantes de un automóvil?",opciones:["Cinturón de seguridad","Audífonos","Teléfono"],correcta:0},
{pregunta:"¿Qué debes hacer antes de cruzar una calle?",opciones:["Mirar a ambos lados","Correr sin mirar","Usar el celular"],correcta:0},
{pregunta:"¿Qué debes evitar al conducir?",opciones:["Las distracciones","Respetar señales","Mantener distancia"],correcta:0},
{pregunta:"¿Qué debes hacer cuando llueve?",opciones:["Reducir la velocidad","Acelerar","Frenar bruscamente"],correcta:0},
{pregunta:"¿Qué indica el semáforo rojo?",opciones:["Alto","Avanzar","Acelerar"],correcta:0},
{pregunta:"¿Por dónde deben cruzar los peatones?",opciones:["Por el paso peatonal","Entre vehículos","Por cualquier lugar"],correcta:0},
{pregunta:"¿Qué se debe revisar en un vehículo?",opciones:["Frenos y llantas","Solo la pintura","La música"],correcta:0},
{pregunta:"¿Qué se debe usar al viajar en motocicleta?",opciones:["Casco de protección","Sandalias","Audífonos"],correcta:0},
{pregunta:"¿Cuál es el objetivo de la seguridad vial?",opciones:["Prevenir accidentes","Aumentar la velocidad","Ignorar las reglas"],correcta:0}
];
let pregunta=0, aciertos=0, respondida=false;

function escapar(v){return String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
function fecha(v){return v?new Date(v).toLocaleDateString("es-MX"):"";}
function aviso(m){const el=$("mensajeAcceso"); if(el)el.textContent=m; else alert(m);}
function abrirAcceso(){ $("modalAcceso").hidden=false; }
function cerrarAcceso(){ $("modalAcceso").hidden=true; }
function setTab(registro){$("formLogin").hidden=registro;$("formRegistro").hidden=!registro;$("mensajeAcceso").textContent="";}
$("botonEntrar")?.addEventListener("click",()=>{ $("bienvenida")?.classList.add("oculta"); window.scrollTo({top:0,behavior:"smooth"});});
$("botonAdmin")?.addEventListener("click",()=>{ if(esAdmin) mostrarSeccion("administracion"); else abrirAcceso();});
$("cerrarAcceso")?.addEventListener("click",cerrarAcceso);
$("tabLogin")?.addEventListener("click",()=>setTab(false));
$("tabRegistro")?.addEventListener("click",()=>setTab(true));
$("cuenta")?.addEventListener("click",()=>user?cerrarSesion():abrirAcceso());

$("formLogin")?.addEventListener("submit",async e=>{
 e.preventDefault(); const b=e.submitter;b.disabled=true;
 const {error}=await db.auth.signInWithPassword({email:$("loginCorreo").value.trim(),password:$("loginPassword").value});
 b.disabled=false;if(error){aviso("No se pudo iniciar sesión: "+error.message);return;}cerrarAcceso();await iniciar();
});
$("formRegistro")?.addEventListener("submit",async e=>{
 e.preventDefault();const b=e.submitter;b.disabled=true;
 const nombre=$("registroNombre").value.trim(),email=$("registroCorreo").value.trim(),password=$("registroPassword").value;
 const {data,error}=await db.auth.signUp({email,password,options:{data:{nombre}}});
 b.disabled=false;if(error){aviso("No se pudo crear la cuenta: "+error.message);return;}
 $("formRegistro").reset();aviso(data.session?"Cuenta creada. Ya puedes ingresar.":"Cuenta creada. Confirma tu correo y después inicia sesión.");
});
async function cerrarSesion(){const {error}=await db.auth.signOut();if(error)alert(error.message);else{user=null;profile=null;await iniciar();}}
function mostrarSeccion(id){document.querySelectorAll(".seccion").forEach(s=>s.classList.remove("activa"));const s=$(id);if(s){s.classList.add("activa");s.scrollIntoView({behavior:"smooth"});} if(id==="administracion"&&esAdmin)cargarAdmin();}
document.querySelectorAll("[data-seccion], [data-ir]").forEach(b=>b.addEventListener("click",e=>{
 const id=b.dataset.seccion||b.dataset.ir;
 if(!id||!$(id))return;
 if(id==="administracion"&&!esAdmin){abrirAcceso();return;}
 e.preventDefault();
 mostrarSeccion(id);
}));

// Navegación principal: los elementos del menú son botones data-seccion.
document.querySelectorAll("nav button[data-seccion]").forEach(b=>b.addEventListener("click",()=>mostrarSeccion(b.dataset.seccion)));

async function cargarSesion(){
 const {data}=await db.auth.getUser();user=data.user||null;profile=null;esAdmin=false;
 if(user){const r=await db.from("perfiles").select("id,nombre,correo,rol").eq("id",user.id).maybeSingle();if(r.error)console.error(r.error);profile=r.data;esAdmin=profile?.rol==="admin";}
 $("cuenta").textContent=user?`Hola, ${profile?.nombre||user.email} · Cerrar sesión`:"Iniciar sesión / Registrarse";
 $("botonAdmin").hidden=!esAdmin;
 $("textoAccesoReporte").textContent=user?"Comparte información sobre una situación vial.":"Inicia sesión para enviar un reporte.";
 $("formReporte").querySelector("button[type=submit]").disabled=!user;
}
async function cargarAccidentes(){
 const {data,error}=await db.from("accidentes").select("*").order("created_at",{ascending:false});
 if(error){$("listaAccidentes").innerHTML=`<article class="tarjeta">No se pudieron cargar los accidentes: ${escapar(error.message)}</article>`;return;}
 accidentes=data||[];
 $("listaAccidentes").innerHTML=accidentes.length?accidentes.map(a=>`<article class="tarjeta accidente-item"><h3>${escapar(a.tipo)}</h3><p><strong>Lugar:</strong> ${escapar(a.lugar)}</p><p>${escapar(a.descripcion)}</p><button class="boton-principal" onclick="verAccidente(${a.id})">Ver detalles</button></article>`).join(""):"<article class='tarjeta'>Todavía no hay accidentes registrados.</article>";
}
window.verAccidente=id=>{const a=accidentes.find(x=>x.id===id);if(!a)return;$("listaAccidentes").hidden=true;$("detalleAccidente").hidden=false;$("imagenDetalle").hidden=true;$("tituloDetalle").textContent=a.tipo;$("lugarDetalle").textContent="Lugar: "+a.lugar;$("fechaDetalle").textContent="Fecha: "+(a.fecha||"No especificada");$("descripcionDetalle").textContent=a.descripcion;$("causasDetalle").textContent=a.causas;$("consecuenciasDetalle").textContent=a.consecuencias;$("prevencionDetalle").textContent=a.prevencion;};
$("regresarAccidentes")?.addEventListener("click",()=>{$("detalleAccidente").hidden=true;$("listaAccidentes").hidden=false;});
async function cargarAvisos(){const {data,error}=await db.from("avisos").select("*").order("fecha",{ascending:false});$("listaAvisos").innerHTML=error?`<article class="tarjeta">${escapar(error.message)}</article>`:(data||[]).map(a=>`<article class="tarjeta"><h3>${escapar(a.titulo)}</h3><p>${escapar(a.contenido)}</p><small>${fecha(a.fecha)}</small></article>`).join("")||"<article class='tarjeta'>Todavía no hay avisos publicados.</article>";}
async function cargarEstadisticas(){
 const [a,u,r]=await Promise.all([db.from("accidentes").select("tipo"),db.from("perfiles").select("id",{count:"exact",head:true}),db.from("reportes").select("id",{count:"exact",head:true})]);
 $("totalAccidentes").textContent=a.data?.length??"—";$("totalUsuarios").textContent=u.count??"—";$("totalReportes").textContent=r.count??"—";
 const tipos={};(a.data||[]).forEach(x=>tipos[x.tipo]=(tipos[x.tipo]||0)+1);const total=a.data?.length||0;
 $("graficaTipos").innerHTML=Object.entries(tipos).map(([t,n])=>`<div class="grafica-fila"><p><strong>${escapar(t)}</strong><span>${n}</span></p><div class="barra-progreso"><div style="width:${total?n/total*100:0}%"></div></div></div>`).join("")||"<p>No hay datos disponibles.</p>";
}
$("formReporte")?.addEventListener("submit",async e=>{e.preventDefault();if(!user){abrirAcceso();return;}const {error}=await db.from("reportes").insert({usuario_id:user.id,lugar:$("lugarReporte").value.trim(),descripcion:$("descripcionReporte").value.trim()});$("mensajeReporte").textContent=error?"No se pudo enviar: "+error.message:"Reporte enviado correctamente.";if(!error){e.target.reset();await cargarEstadisticas();}});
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


async function cargarAdmin(){
 if(!esAdmin)return;
 const [acc,reps,users,avs]=await Promise.all([
 db.from("accidentes").select("*").order("created_at",{ascending:false}),
 db.from("reportes").select("*, perfiles(nombre,correo)").order("fecha",{ascending:false}),
 db.from("perfiles").select("*").order("created_at",{ascending:false}),
 db.from("avisos").select("*").order("fecha",{ascending:false})
 ]);
 $("adminTotalAccidentes").textContent=acc.data?.length??"—";$("adminTotalUsuarios").textContent=users.data?.length??"—";$("adminTotalReportes").textContent=reps.data?.length??"—";
 $("adminListaAccidentes").innerHTML=(acc.data||[]).map(a=>`<article class="admin-item"><h4>${escapar(a.tipo)}</h4><p>${escapar(a.lugar)}</p><button onclick="editarAccidente(${a.id})">Editar</button> <button onclick="borrarAccidente(${a.id})">Eliminar</button></article>`).join("")||"Sin accidentes.";
 $("adminListaReportes").innerHTML=(reps.data||[]).map(r=>`<article class="admin-item"><h4>Reporte #${r.id}</h4><p>${escapar(r.perfiles?.nombre||"Usuario")} · ${escapar(r.lugar)}</p><p>${escapar(r.descripcion)}</p><select id="estado-${r.id}"><option ${r.estado==="Pendiente"?"selected":""}>Pendiente</option><option ${r.estado==="En revisión"?"selected":""}>En revisión</option><option ${r.estado==="Atendido"?"selected":""}>Atendido</option></select><button onclick="estadoReporte(${r.id})">Guardar estado</button><button onclick="borrarReporte(${r.id})">Eliminar</button></article>`).join("")||"Sin reportes.";
 $("adminListaUsuarios").innerHTML=(users.data||[]).map(p=>`<article class="admin-item"><h4>${escapar(p.nombre)}</h4><p>${escapar(p.correo)} · ${escapar(p.rol)}</p><select id="rol-${p.id}"><option value="usuario" ${p.rol==="usuario"?"selected":""}>Usuario</option><option value="admin" ${p.rol==="admin"?"selected":""}>Administrador</option></select><button onclick="cambiarRol('${p.id}')">Guardar rol</button></article>`).join("")||"Sin usuarios.";
 $("adminListaAvisos").innerHTML=(avs.data||[]).map(a=>`<article class="admin-item"><h4>${escapar(a.titulo)}</h4><p>${escapar(a.contenido)}</p><button onclick="borrarAviso(${a.id})">Eliminar</button></article>`).join("")||"Sin avisos.";
}
function pedirAccidente(a={}){const tipo=prompt("Tipo de accidente:",a.tipo||"");if(tipo===null)return null;const lugar=prompt("Lugar:",a.lugar||"");if(lugar===null)return null;const fechaV=prompt("Fecha:",a.fecha||"");if(fechaV===null)return null;const descripcion=prompt("Descripción:",a.descripcion||"");if(descripcion===null)return null;const causas=prompt("Causas:",a.causas||"");if(causas===null)return null;const consecuencias=prompt("Consecuencias:",a.consecuencias||"");if(consecuencias===null)return null;const prevencion=prompt("Prevención:",a.prevencion||"");if(prevencion===null)return null;return {tipo,lugar,fecha:fechaV,descripcion,causas,consecuencias,prevencion};}
window.agregarAccidente=async()=>{const v=pedirAccidente();if(!v)return;const {error}=await db.from("accidentes").insert(v);if(error)alert(error.message);else{await cargarAccidentes();await cargarEstadisticas();await cargarAdmin();}};
window.editarAccidente=async id=>{const a=accidentes.find(x=>x.id===id);const v=pedirAccidente(a||{});if(!v)return;const {error}=await db.from("accidentes").update(v).eq("id",id);if(error)alert(error.message);else{await cargarAccidentes();await cargarAdmin();}};
window.borrarAccidente=async id=>{if(!confirm("¿Eliminar este accidente?"))return;const {error}=await db.from("accidentes").delete().eq("id",id);if(error)alert(error.message);else{await cargarAccidentes();await cargarEstadisticas();await cargarAdmin();}};
window.estadoReporte=async id=>{const estado=$("estado-"+id).value;const {error}=await db.from("reportes").update({estado}).eq("id",id);if(error)alert(error.message);else await cargarAdmin();};
window.borrarReporte=async id=>{if(!confirm("¿Eliminar este reporte?"))return;const {error}=await db.from("reportes").delete().eq("id",id);if(error)alert(error.message);else{await cargarEstadisticas();await cargarAdmin();}};
window.cambiarRol=async id=>{const rol=$("rol-"+id).value;const {error}=await db.from("perfiles").update({rol}).eq("id",id);if(error)alert(error.message);else await cargarAdmin();};
window.agregarAviso=async()=>{const titulo=prompt("Título del aviso:");if(!titulo)return;const contenido=prompt("Contenido:");if(!contenido)return;const {error}=await db.from("avisos").insert({titulo,contenido});if(error)alert(error.message);else{await cargarAvisos();await cargarAdmin();}};
window.borrarAviso=async id=>{if(!confirm("¿Eliminar aviso?"))return;const {error}=await db.from("avisos").delete().eq("id",id);if(error)alert(error.message);else{await cargarAvisos();await cargarAdmin();}};
$("botonAgregarAviso")?.addEventListener("click",()=>window.agregarAviso());
$("botonActualizarAvisos")?.addEventListener("click",()=>cargarAdmin());
document.querySelectorAll("[data-admin]").forEach(b=>b.addEventListener("click",()=>{document.querySelectorAll(".admin-panel").forEach(p=>p.hidden=true);$("admin-"+b.dataset.admin).hidden=false;}));
async function iniciar(){
 if(!db||!window.SUPABASE_PUBLISHABLE_KEY||window.SUPABASE_PUBLISHABLE_KEY.includes("PEGA_AQUI")){console.error("Configura la clave publicable en static/js/supabase-config.js");}
 await cargarSesion();
 await Promise.all([cargarAccidentes(),cargarAvisos(),cargarEstadisticas()]);
 mostrarPregunta();
}
db.auth.onAuthStateChange(()=>setTimeout(iniciar,0));
iniciar();