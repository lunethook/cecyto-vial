import os
from functools import wraps
from urllib.parse import quote

import requests
from dotenv import load_dotenv
from flask import (
    Flask, request, jsonify, session, redirect,
    send_from_directory, render_template
)

# cargar variables locales sin incluirlas en git
CARPETA = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(CARPETA, ".env"))

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_PUBLISHABLE_KEY = os.environ.get("SUPABASE_PUBLISHABLE_KEY", "")
SUPABASE_SECRET_KEY = os.environ.get("SUPABASE_SECRET_KEY", "")
CECYTO_SECRET_KEY = os.environ.get("CECYTO_SECRET_KEY", "")

app = Flask(
    __name__,
    template_folder=os.path.join(CARPETA, "templates"),
    static_folder=os.path.join(CARPETA, "static"),
    static_url_path="/static"
)
app.secret_key = CECYTO_SECRET_KEY or "clave-local-no-usar-en-produccion"
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "false").lower() == "true"
)

CARPETA_IMAGENES = os.path.join(CARPETA, "static", "img")
CARPETA_AUDIO = os.path.join(CARPETA, "static", "audio")

EXTENSIONES_IMAGEN = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
EXTENSIONES_AUDIO = {".mpeg", ".mp3", ".wav", ".ogg"}

ACCIDENTES_REALES = [
    {
        "tipo": "Choque en desviación de Altamirano",
        "lugar": "Carretera Toluca-Villa Victoria, desviación de Altamirano",
        "fecha": "2025-01-03",
        "descripcion": (
            "Un Nissan y un Volkswagen estuvieron involucrados en un choque. "
            "El reporte periodístico informó que tres personas resultaron "
            "lesionadas y fueron trasladadas a un hospital de la región."
        ),
        "causas": (
            "La nota menciona que uno de los vehículos habría invadido el carril. "
            "Las autoridades determinarían la responsabilidad del accidente."
        ),
        "consecuencias": (
            "Tres personas lesionadas, una de ellas quedó atrapada en el vehículo. "
            "También se registraron daños materiales."
        ),
        "prevencion": (
            "Respetar los carriles, evitar maniobras imprudentes, mantener "
            "una distancia segura y conducir con atención."
        ),
        "fuente": "DigitalMex",
        "fuente_url": (
            "https://digitalmex.mx/seguridad/story/55088/"
            "fatal-choque-en-la-toluca-villa-victoria-deja-tres-heridos-"
            "una-victima-quedo-prensada"
        )
    },
    {
        "tipo": "Choque entre camionetas en Laguna Seca",
        "lugar": "Kilómetro 33, paraje Laguna Seca, autopista Toluca-Villa Victoria",
        "fecha": "2025-01-08",
        "descripcion": (
            "Dos camionetas, una Ford roja y una Ford Limited gris, "
            "se vieron involucradas en un choque en el paraje Laguna Seca."
        ),
        "causas": (
            "La causa definitiva no estaba determinada en la nota. "
            "El reporte indicó que la Fiscalía investigaría las circunstancias."
        ),
        "consecuencias": (
            "Dos mujeres fallecieron y cuatro personas resultaron lesionadas, "
            "entre ellas dos menores de edad."
        ),
        "prevencion": (
            "Respetar los límites de velocidad, mantener distancia, evitar "
            "distracciones y revisar las condiciones del vehículo antes de viajar."
        ),
        "fuente": "DigitalMex",
        "fuente_url": (
            "https://www.digitalmex.mx/seguridad/story/55222/"
            "brutal-choque-toluca-villa-victoria-deja-dos-muertos-"
            "cuatro-heridos-incluidos-dos-ninos"
        )
    },
    {
        "tipo": "Colisión en El Monumento",
        "lugar": "Carretera Toluca-Zitácuaro, zona de El Monumento, Villa Victoria",
        "fecha": "2025-08-02",
        "descripcion": (
            "Una camioneta Hyundai Creta blanca y un Nissan Versa, "
            "identificado en la nota como unidad de transporte público, "
            "se vieron involucrados en una colisión."
        ),
        "causas": (
            "El medio describió una maniobra de corte de circulación. "
            "La determinación de responsabilidades correspondía a las autoridades."
        ),
        "consecuencias": (
            "Cinco personas resultaron lesionadas. Dos mujeres necesitaron "
            "traslado médico y fueron reportadas estables."
        ),
        "prevencion": (
            "Verificar antes de cambiar de carril, respetar la preferencia "
            "de paso, mantener distancia y conducir con precaución."
        ),
        "fuente": "Quadratín Estado de México",
        "fuente_url": (
            "https://edomex.quadratin.com.mx/"
            "se-registra-choque-aparatoso-carretera-toluca-zitacuaro/"
        )
    },
    {
        "tipo": "Choque de tres automóviles en la Universidad",
        "lugar": "Kilómetro 47, cerca de la Universidad de Villa Victoria",
        "fecha": "2025-08-31",
        "descripcion": (
            "Tres vehículos Volkswagen —un Jetta gris, un Jetta A3 negro "
            "y un Pointer azul marino— estuvieron involucrados en un choque "
            "en la carretera Toluca-Zitácuaro. La noticia fue publicada "
            "el 1 de septiembre de 2025."
        ),
        "causas": (
            "La nota no establece una causa definitiva. Las autoridades "
            "realizaron diligencias para investigar los hechos."
        ),
        "consecuencias": (
            "Una joven de 21 años falleció y seis personas resultaron lesionadas. "
            "La circulación se vio afectada durante la atención del accidente."
        ),
        "prevencion": (
            "Respetar la distancia entre vehículos, evitar distracciones, "
            "mantener una velocidad adecuada y atender las señales viales."
        ),
        "fuente": "Quadratín Estado de México",
        "fuente_url": (
            "https://edomex.quadratin.com.mx/"
            "pierde-vida-mujer-choque-toluca-zitacuaro-hay-6-heridos/"
        )
    },
    {
        "tipo": "Salida del camino en Curva de la Gringa",
        "lugar": "Kilómetro 51, Curva de la Gringa, carretera Toluca-Zitácuaro",
        "fecha": "2026-09-13",
        "descripcion": (
            "Una camioneta Toyota Hilux blanca salió de la carretera "
            "y se impactó contra un árbol en el paraje conocido como "
            "Curva de la Gringa."
        ),
        "causas": (
            "La noticia describe la salida del camino, pero no establece "
            "una causa definitiva del accidente."
        ),
        "consecuencias": (
            "El conductor falleció en el lugar. Protección Civil y el "
            "Servicio de Urgencias del Estado de México acudieron al sitio."
        ),
        "prevencion": (
            "Adecuar la velocidad a las curvas, evitar distracciones, "
            "mantener el vehículo en buenas condiciones y respetar "
            "los señalamientos carreteros."
        ),
        "fuente": "DigitalMex",
        "fuente_url": (
            "https://www.digitalmex.mx/seguridad/story/70797/"
            "muere-joven-chocar-contra-arbol-toluca-zitacuaro"
        )
    },
    {
        "tipo": "Choque contra una vivienda en San Luis la Manzana",
        "lugar": "San Luis la Manzana, Villa Victoria",
        "fecha": "2026-11-23",
        "descripcion": (
            "Una camioneta Ford Explorer negra chocó contra una vivienda "
            "ubicada junto al camino, en la localidad de San Luis la Manzana."
        ),
        "causas": (
            "La nota indica que las circunstancias serían determinadas "
            "por las autoridades. No presenta una causa definitiva confirmada."
        ),
        "consecuencias": (
            "Un pasajero de 31 años falleció. El conductor y el copiloto "
            "resultaron lesionados y fueron trasladados a hospitales."
        ),
        "prevencion": (
            "Conducir con atención, no conducir bajo los efectos del alcohol, "
            "respetar la velocidad permitida y mantener el control del vehículo."
        ),
        "fuente": "DigitalMex",
        "fuente_url": (
            "https://www.digitalmex.mx/seguridad/story/72795/"
            "muere-hombre-tras-chocar-camioneta-contra-una-vivienda-"
            "en-villa-victoria-dos-mas-resultan-heridos"
        )
    }
]


class SupabaseError(Exception):
    """error controlado al comunicarse con supabase."""


def supabase_configurado():
    return all([
        SUPABASE_URL,
        SUPABASE_PUBLISHABLE_KEY,
        SUPABASE_SECRET_KEY
    ])


def exigir_supabase():
    if not supabase_configurado():
        raise SupabaseError(
            "Falta configurar SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY "
            "y SUPABASE_SECRET_KEY en el archivo .env."
        )


def encabezados_db(prefer=None):
    exigir_supabase()
    headers = {
        "apikey": SUPABASE_SECRET_KEY,
        "Authorization": f"Bearer {SUPABASE_SECRET_KEY}",
        "Content-Type": "application/json"
    }
    if prefer:
        headers["Prefer"] = prefer
    return headers


def db_request(metodo, tabla, params=None, datos=None, prefer=None):
    """ejecutar operaciones postgrest desde el servidor flask."""
    url = f"{SUPABASE_URL}/rest/v1/{tabla}"
    try:
        respuesta = requests.request(
            metodo,
            url,
            headers=encabezados_db(prefer),
            params=params,
            json=datos,
            timeout=20
        )
    except requests.RequestException as error:
        app.logger.exception("no se pudo conectar con supabase")
        raise SupabaseError("No se pudo conectar con Supabase.") from error

    if not respuesta.ok:
        app.logger.error(
            "supabase %s %s: %s",
            metodo, tabla, respuesta.text[:1000]
        )
        try:
            detalle = respuesta.json().get("message") or respuesta.json().get("error")
        except ValueError:
            detalle = respuesta.text
        raise SupabaseError(detalle or "Supabase rechazó la operación.")

    if not respuesta.content:
        return []
    try:
        return respuesta.json()
    except ValueError:
        return []


def auth_request(endpoint, datos=None, token=None, admin=False, metodo="POST"):
    """consumir supabase auth sin exponer claves al navegador."""
    exigir_supabase()
    key = SUPABASE_SECRET_KEY if admin else SUPABASE_PUBLISHABLE_KEY
    headers = {
        "apikey": key,
        "Content-Type": "application/json"
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    elif admin:
        headers["Authorization"] = f"Bearer {SUPABASE_SECRET_KEY}"

    try:
        respuesta = requests.request(
            metodo,
            f"{SUPABASE_URL}/auth/v1/{endpoint}",
            headers=headers,
            json=datos,
            timeout=20
        )
    except requests.RequestException as error:
        app.logger.exception("no se pudo conectar con supabase auth")
        raise SupabaseError("No se pudo conectar con el servicio de autenticación.") from error

    if not respuesta.ok:
        try:
            cuerpo = respuesta.json()
            detalle = (
                cuerpo.get("msg")
                or cuerpo.get("message")
                or cuerpo.get("error_description")
                or cuerpo.get("error")
            )
        except ValueError:
            detalle = respuesta.text
        raise SupabaseError(detalle or "No se pudo completar la autenticación.")

    if not respuesta.content:
        return {}
    return respuesta.json()


def respuesta_error(error, codigo=503):
    return jsonify({"error": str(error)}), codigo


def requiere_login(funcion):
    @wraps(funcion)
    def comprobar(*args, **kwargs):
        if not session.get("usuario_id"):
            return jsonify({"error": "Debes iniciar sesión."}), 401
        return funcion(*args, **kwargs)
    return comprobar


def requiere_admin(funcion):
    @wraps(funcion)
    def comprobar(*args, **kwargs):
        if session.get("rol") != "admin":
            return jsonify({"error": "No tienes permisos de administrador."}), 403
        return funcion(*args, **kwargs)
    return comprobar


def pagina_acceso(titulo, texto_boton, registro=False):
    campo_nombre = (
        '<input name="nombre" placeholder="Nombre completo" required>'
        if registro else ""
    )
    return f"""
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>{titulo} | CECYTO VIAL</title>
        <link rel="stylesheet" href="/static/css/style.css">
        <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600;700&family=Great+Vibes&display=swap" rel="stylesheet">
    </head>
    <body class="acceso-body">
        <div class="acceso-card">
            <div class="acceso-flor">✿</div>
            <h1>{titulo}</h1>
            <form method="POST">
                {campo_nombre}
                <input type="email" name="correo" placeholder="Correo electrónico" required>
                <input type="password" name="password" placeholder="Contraseña" required minlength="6">
                <button class="boton-principal" type="submit">{texto_boton}</button>
            </form>
            <a href="/">Volver a CECYTO VIAL</a>
            <p><a href="/login">Iniciar sesión</a></p>
            <p><a href="/registro">Crear cuenta</a></p>
            <p><a href="/admin/login">Acceso de administrador</a></p>
        </div>
    </body>
    </html>
    """


@app.errorhandler(SupabaseError)
def manejar_error_supabase(error):
    app.logger.error("error de supabase: %s", error)
    return respuesta_error(error)


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/media/<path:nombre>")
def archivos_media(nombre):
    nombre_seguro = os.path.basename(nombre)
    extension = os.path.splitext(nombre_seguro)[1].lower()

    if extension in EXTENSIONES_IMAGEN:
        carpeta = CARPETA_IMAGENES
    elif extension in EXTENSIONES_AUDIO:
        carpeta = CARPETA_AUDIO
    else:
        return "archivo no permitido.", 403

    if not os.path.isfile(os.path.join(carpeta, nombre_seguro)):
        return "archivo no encontrado.", 404
    return send_from_directory(carpeta, nombre_seguro, conditional=True)


@app.route("/api/archivos")
def api_archivos():
    archivos = []
    for nombre in os.listdir(CARPETA_IMAGENES):
        ruta = os.path.join(CARPETA_IMAGENES, nombre)
        extension = os.path.splitext(nombre)[1].lower()
        if os.path.isfile(ruta) and extension in EXTENSIONES_IMAGEN:
            nombre_base = os.path.splitext(nombre)[0].lower()
            archivos.append({
                "nombre": nombre,
                "url": "/media/" + quote(nombre, safe=""),
                "mascota": nombre_base.startswith("mascota") or "leopardo" in nombre_base
            })
    archivos.sort(key=lambda archivo: archivo["nombre"].lower())
    return jsonify({
        "imagenes": archivos,
        "audio": os.path.isfile(os.path.join(CARPETA_AUDIO, "PM.mpeg"))
    })


@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        correo = request.form.get("correo", "").strip().lower()
        password = request.form.get("password", "")

        if not nombre or not correo or len(password) < 6:
            return "Completa los campos. La contraseña debe tener al menos 6 caracteres.", 400

        try:
            resultado = auth_request("signup", {
                "email": correo,
                "password": password,
                "data": {"nombre": nombre}
            })
            usuario = resultado.get("user") or {}
            if not usuario.get("id"):
                return "No se pudo crear la cuenta. Intenta nuevamente.", 400

            # el trigger de supabase crea el perfil; si la confirmacion de correo esta activa, debe verificarse
            if not resultado.get("session"):
                return redirect("/login?registro=confirma_correo")
            return redirect("/login?registro=correcto")
        except SupabaseError as error:
            return str(error), 400

    return pagina_acceso("Crear cuenta", "Registrarme", True)


def iniciar_sesion(correo, password, solo_admin=False):
    resultado = auth_request("token?grant_type=password", {
        "email": correo,
        "password": password
    })
    usuario = resultado.get("user") or {}
    usuario_id = usuario.get("id")
    if not usuario_id:
        raise SupabaseError("Supabase no devolvió el usuario autenticado.")

    perfiles = db_request(
        "GET", "perfiles",
        params={
            "select": "id,nombre,correo,rol",
            "id": f"eq.{usuario_id}",
            "limit": "1"
        }
    )
    if not perfiles:
        raise SupabaseError(
            "La cuenta inició sesión, pero no tiene perfil. Revisa el trigger crear_perfil_usuario en Supabase."
        )
    perfil = perfiles[0]
    if solo_admin and perfil.get("rol") != "admin":
        raise SupabaseError("Esta cuenta no tiene permisos de administrador.")

    session.clear()
    session["usuario_id"] = str(usuario_id)
    session["nombre"] = perfil.get("nombre") or usuario.get("email", "")
    session["correo"] = perfil.get("correo") or usuario.get("email", "")
    session["rol"] = perfil.get("rol", "usuario")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        correo = request.form.get("correo", "").strip().lower()
        password = request.form.get("password", "")
        try:
            iniciar_sesion(correo, password)
            return redirect("/?skipWelcome=1")
        except SupabaseError as error:
            return str(error), 401
    return pagina_acceso("Iniciar sesión", "Entrar")


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        correo = request.form.get("correo", "").strip().lower()
        password = request.form.get("password", "")
        try:
            iniciar_sesion(correo, password, solo_admin=True)
            return redirect("/?skipWelcome=1")
        except SupabaseError as error:
            return str(error), 401
    return pagina_acceso("Acceso de administrador", "Entrar al panel")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.route("/api/sesion")
def api_sesion():
    return jsonify({
        "logueado": bool(session.get("usuario_id")),
        "nombre": session.get("nombre", ""),
        "rol": session.get("rol", "visitante")
    })


@app.route("/api/accidentes")
def api_accidentes():
    filas = db_request(
        "GET", "accidentes",
        params={
            "select": "id,tipo,lugar,fecha,descripcion,causas,consecuencias,prevencion,fuente,fuente_url",
            "es_ejemplo": "eq.false",
            "order": "fecha.desc,id.desc"
        }
    )
    return jsonify(filas)


@app.route("/api/estadisticas")
def api_estadisticas():
    accidentes = db_request(
        "GET", "accidentes",
        params={"select": "tipo", "es_ejemplo": "eq.false"}
    )
    usuarios = db_request(
        "GET", "perfiles",
        params={"select": "id", "rol": "eq.usuario"}
    )
    reportes = db_request(
        "GET", "reportes",
        params={"select": "id"}
    )
    tipos = {}
    for fila in accidentes:
        tipo = fila.get("tipo", "Sin categoría")
        tipos[tipo] = tipos.get(tipo, 0) + 1
    return jsonify({
        "total": len(accidentes),
        "usuarios": len(usuarios),
        "reportes": len(reportes),
        "tipos": tipos
    })


@app.route("/api/reportar", methods=["POST"])
@requiere_login
def reportar():
    datos = request.get_json(silent=True) or {}
    lugar = str(datos.get("lugar", "")).strip()
    descripcion = str(datos.get("descripcion", "")).strip()
    if not lugar or not descripcion:
        return jsonify({"error": "Completa el lugar y la descripción."}), 400

    db_request("POST", "reportes", datos={
        "usuario_id": session["usuario_id"],
        "lugar": lugar,
        "descripcion": descripcion,
        "estado": "Pendiente"
    }, prefer="return=minimal")
    return jsonify({"mensaje": "¡Tu reporte se registró correctamente!"})


@app.route("/api/reportes")
@requiere_admin
def api_reportes():
    filas = db_request(
        "GET", "reportes",
        params={
            "select": "id,usuario_id,lugar,descripcion,fecha,estado,perfiles(nombre)",
            "order": "id.desc"
        }
    )
    for fila in filas:
        perfil = fila.pop("perfiles", None) or {}
        fila["nombre"] = perfil.get("nombre", "Usuario")
    return jsonify(filas)


@app.route("/api/admin/reporte/<int:id>/estado", methods=["POST"])
@requiere_admin
def cambiar_estado_reporte(id):
    estado = (request.get_json(silent=True) or {}).get("estado")
    if estado not in ["Pendiente", "En revisión", "Atendido"]:
        return jsonify({"error": "Estado no válido."}), 400
    filas = db_request(
        "PATCH", "reportes",
        params={"id": f"eq.{id}"},
        datos={"estado": estado},
        prefer="return=representation"
    )
    if not filas:
        return jsonify({"error": "Reporte no encontrado."}), 404
    return jsonify({"mensaje": "Estado actualizado."})


@app.route("/api/admin/reporte/<int:id>", methods=["DELETE"])
@requiere_admin
def eliminar_reporte(id):
    filas = db_request(
        "DELETE", "reportes",
        params={"id": f"eq.{id}"},
        prefer="return=representation"
    )
    if not filas:
        return jsonify({"error": "Reporte no encontrado."}), 404
    return jsonify({"mensaje": "Reporte eliminado."})


@app.route("/api/admin/accidentes", methods=["POST"])
@requiere_admin
def agregar_accidente():
    datos = request.get_json(silent=True) or {}
    campos = [
        "tipo", "lugar", "fecha", "descripcion",
        "causas", "consecuencias", "prevencion"
    ]
    valores = {campo: str(datos.get(campo, "")).strip() for campo in campos}
    if not all(valores.values()):
        return jsonify({"error": "Completa todos los campos."}), 400
    valores.update({"fuente": "", "fuente_url": "", "es_ejemplo": False})
    db_request("POST", "accidentes", datos=valores, prefer="return=minimal")
    return jsonify({"mensaje": "Accidente agregado correctamente."})


@app.route("/api/admin/accidentes/<int:id>", methods=["PUT"])
@requiere_admin
def editar_accidente(id):
    datos = request.get_json(silent=True) or {}
    campos = [
        "tipo", "lugar", "fecha", "descripcion",
        "causas", "consecuencias", "prevencion"
    ]
    valores = {campo: str(datos.get(campo, "")).strip() for campo in campos}
    if not all(valores.values()):
        return jsonify({"error": "Completa todos los campos."}), 400
    filas = db_request(
        "PATCH", "accidentes",
        params={"id": f"eq.{id}"},
        datos=valores,
        prefer="return=representation"
    )
    if not filas:
        return jsonify({"error": "Accidente no encontrado."}), 404
    return jsonify({"mensaje": "Accidente actualizado."})


@app.route("/api/admin/accidentes/<int:id>", methods=["DELETE"])
@requiere_admin
def eliminar_accidente(id):
    filas = db_request(
        "DELETE", "accidentes",
        params={"id": f"eq.{id}"},
        prefer="return=representation"
    )
    if not filas:
        return jsonify({"error": "Accidente no encontrado."}), 404
    return jsonify({"mensaje": "Accidente eliminado."})


@app.route("/api/admin/usuarios")
@requiere_admin
def api_usuarios():
    filas = db_request(
        "GET", "perfiles",
        params={"select": "id,nombre,correo,rol", "order": "created_at.desc"}
    )
    return jsonify(filas)


@app.route("/api/admin/usuario/<uuid:id>/rol", methods=["POST"])
@requiere_admin
def cambiar_rol(id):
    rol = (request.get_json(silent=True) or {}).get("rol")
    if rol not in ["admin", "usuario"]:
        return jsonify({"error": "Rol no válido."}), 400
    if str(id) == session.get("usuario_id") and rol != "admin":
        return jsonify({"error": "No puedes quitarte tu propio rol."}), 400
    filas = db_request(
        "PATCH", "perfiles",
        params={"id": f"eq.{id}"},
        datos={"rol": rol},
        prefer="return=representation"
    )
    if not filas:
        return jsonify({"error": "Usuario no encontrado."}), 404
    return jsonify({"mensaje": "Rol actualizado."})


@app.route("/api/admin/usuario/<uuid:id>", methods=["DELETE"])
@requiere_admin
def eliminar_usuario(id):
    if str(id) == session.get("usuario_id"):
        return jsonify({"error": "No puedes eliminar tu propia cuenta."}), 400
    # eliminar desde auth provoca el borrado en cascada del perfil y sus reportes
    auth_request(f"admin/users/{id}", admin=True, metodo="DELETE")
    return jsonify({"mensaje": "Usuario eliminado."})


@app.route("/api/avisos")
def api_avisos():
    filas = db_request(
        "GET", "avisos",
        params={"select": "*", "order": "id.desc"}
    )
    return jsonify(filas)


@app.route("/api/admin/avisos", methods=["POST"])
@requiere_admin
def agregar_aviso():
    datos = request.get_json(silent=True) or {}
    titulo = str(datos.get("titulo", "")).strip()
    contenido = str(datos.get("contenido", "")).strip()
    if not titulo or not contenido:
        return jsonify({"error": "Completa título y contenido."}), 400
    db_request(
        "POST", "avisos",
        datos={"titulo": titulo, "contenido": contenido},
        prefer="return=minimal"
    )
    return jsonify({"mensaje": "Aviso publicado correctamente."})


@app.route("/api/admin/avisos/<int:id>", methods=["DELETE"])
@requiere_admin
def eliminar_aviso(id):
    filas = db_request(
        "DELETE", "avisos",
        params={"id": f"eq.{id}"},
        prefer="return=representation"
    )
    if not filas:
        return jsonify({"error": "Aviso no encontrado."}), 404
    return jsonify({"mensaje": "Aviso eliminado."})


def sembrar_accidentes():
    """copiar a supabase los accidentes documentados del proyecto, sin duplicarlos."""
    if not supabase_configurado():
        app.logger.warning("supabase no esta configurado; se omite la carga inicial.")
        return
    for accidente in ACCIDENTES_REALES:
        existentes = db_request(
            "GET", "accidentes",
            params={
                "select": "id",
                "fuente_url": f"eq.{accidente['fuente_url']}",
                "limit": "1"
            }
        )
        if not existentes:
            registro = dict(accidente)
            registro["es_ejemplo"] = False
            db_request(
                "POST", "accidentes",
                datos=registro,
                prefer="return=minimal"
            )


# cargar los casos iniciales solo cuando ya hay credenciales configuradas
try:
    sembrar_accidentes()
except SupabaseError:
    app.logger.exception("no se pudieron cargar los accidentes iniciales")


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "false").lower() == "true")
