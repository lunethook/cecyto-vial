
from flask import Flask, request, jsonify, session, redirect, send_from_directory, render_template
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from urllib.parse import quote
import sqlite3
import os

CARPETA = os.path.dirname(os.path.abspath(__file__))
app = Flask(
    __name__,
    template_folder=os.path.join(CARPETA, "templates"),
    static_folder=os.path.join(CARPETA, "static"),
    static_url_path="/static"
)
app.secret_key = os.environ.get(
    "CECYTO_SECRET_KEY",
    "clave-local-cecyto-vial-cambiar-en-produccion"
)

CARPETA_IMAGENES = os.path.join(CARPETA, "static", "img")
CARPETA_AUDIO = os.path.join(CARPETA, "static", "audio")
CARPETA_INSTANCE = os.path.join(CARPETA, "instance")
os.makedirs(CARPETA_INSTANCE, exist_ok=True)
BASE_DATOS = os.path.join(CARPETA_INSTANCE, "accidentes.db")

EXTENSIONES_IMAGEN = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
EXTENSIONES_AUDIO = {".mpeg", ".mp3", ".wav", ".ogg"}


# accidentes documentados por medios de comunicación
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


def conectar():
    conexion = sqlite3.connect(BASE_DATOS)
    conexion.row_factory = sqlite3.Row
    return conexion


def agregar_columna_si_falta(cursor, tabla, columna, definicion):
    columnas = [
        fila["name"]
        for fila in cursor.execute(
            f"PRAGMA table_info({tabla})"
        ).fetchall()
    ]

    if columna not in columnas:
        cursor.execute(
            f"ALTER TABLE {tabla} ADD COLUMN {columna} {definicion}"
        )


def iniciar_bd():
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            correo TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            rol TEXT NOT NULL DEFAULT 'usuario'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS accidentes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo TEXT NOT NULL DEFAULT 'Accidente',
            lugar TEXT NOT NULL DEFAULT 'No especificado',
            fecha TEXT NOT NULL DEFAULT '',
            descripcion TEXT NOT NULL DEFAULT '',
            causas TEXT NOT NULL DEFAULT '',
            consecuencias TEXT NOT NULL DEFAULT '',
            prevencion TEXT NOT NULL DEFAULT ''
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reportes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER,
            lugar TEXT NOT NULL,
            descripcion TEXT NOT NULL,
            fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            estado TEXT NOT NULL DEFAULT 'Pendiente'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS avisos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            contenido TEXT NOT NULL,
            fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)

    agregar_columna_si_falta(
        cursor, "usuarios", "rol", "TEXT NOT NULL DEFAULT 'usuario'"
    )

    for columna, definicion in [
        ("tipo", "TEXT NOT NULL DEFAULT 'Accidente'"),
        ("lugar", "TEXT NOT NULL DEFAULT 'No especificado'"),
        ("fecha", "TEXT NOT NULL DEFAULT ''"),
        ("descripcion", "TEXT NOT NULL DEFAULT ''"),
        ("causas", "TEXT NOT NULL DEFAULT ''"),
        ("consecuencias", "TEXT NOT NULL DEFAULT ''"),
        ("prevencion", "TEXT NOT NULL DEFAULT ''"),
        ("fuente", "TEXT NOT NULL DEFAULT ''"),
        ("fuente_url", "TEXT NOT NULL DEFAULT ''"),
        ("es_ejemplo", "INTEGER NOT NULL DEFAULT 0")
    ]:
        agregar_columna_si_falta(
            cursor, "accidentes", columna, definicion
        )

    for columna, definicion in [
        ("usuario_id", "INTEGER"),
        ("fecha", "TEXT NOT NULL DEFAULT ''"),
        ("estado", "TEXT NOT NULL DEFAULT 'Pendiente'")
    ]:
        agregar_columna_si_falta(
            cursor, "reportes", columna, definicion
        )

    # identificar los antiguos registros ficticios de muestra.
    fechas_ejemplo = (
        "2024-11-10",
        "2024-11-15",
        "2024-11-20",
        "2024-11-25",
        "2024-12-01"
    )

    cursor.execute("""
        UPDATE accidentes
        SET es_ejemplo = 1
        WHERE fecha IN (?, ?, ?, ?, ?)
          AND (fuente_url IS NULL OR fuente_url = '')
    """, fechas_ejemplo)

    # administrador inicial.
    administrador = cursor.execute(
        "SELECT id FROM usuarios WHERE correo = ?",
        ("admin@cecytovial.mx",)
    ).fetchone()

    if not administrador:
        cursor.execute("""
            INSERT INTO usuarios (nombre, correo, password, rol)
            VALUES (?, ?, ?, 'admin')
        """, (
            "Administrador",
            "admin@cecytovial.mx",
            generate_password_hash("Admin12345")
        ))

    # incorporar los casos documentados una sola vez.
    for accidente in ACCIDENTES_REALES:
        existe = cursor.execute(
            "SELECT id FROM accidentes WHERE fuente_url = ?",
            (accidente["fuente_url"],)
        ).fetchone()

        if not existe:
            cursor.execute("""
                INSERT INTO accidentes (
                    tipo, lugar, fecha, descripcion, causas,
                    consecuencias, prevencion, fuente, fuente_url, es_ejemplo
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
            """, (
                accidente["tipo"],
                accidente["lugar"],
                accidente["fecha"],
                accidente["descripcion"],
                accidente["causas"],
                accidente["consecuencias"],
                accidente["prevencion"],
                accidente["fuente"],
                accidente["fuente_url"]
            ))

    conexion.commit()
    conexion.close()


def requiere_login(funcion):
    @wraps(funcion)
    def comprobar(*args, **kwargs):
        if "usuario_id" not in session:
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

            es_mascota = (
                nombre_base.startswith("mascota")
                or "leopardo" in nombre_base
            )

            archivos.append({
                "nombre": nombre,
                "url": "/media/" + quote(nombre, safe=""),
                "mascota": es_mascota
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

        conexion = conectar()

        try:
            conexion.execute("""
                INSERT INTO usuarios (nombre, correo, password, rol)
                VALUES (?, ?, ?, 'usuario')
            """, (
                nombre,
                correo,
                generate_password_hash(password)
            ))
            conexion.commit()

        except sqlite3.IntegrityError:
            conexion.close()
            return "Ese correo ya está registrado.", 400

        conexion.close()
        return redirect("/login?registro=correcto")

    return pagina_acceso("Crear cuenta", "Registrarme", True)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        correo = request.form.get("correo", "").strip().lower()
        password = request.form.get("password", "")

        conexion = conectar()
        usuario = conexion.execute(
            "SELECT * FROM usuarios WHERE correo = ?",
            (correo,)
        ).fetchone()
        conexion.close()

        if usuario and check_password_hash(usuario["password"], password):
            session.clear()
            session["usuario_id"] = usuario["id"]
            session["nombre"] = usuario["nombre"]
            session["rol"] = usuario["rol"]
            return redirect("/?skipWelcome=1")

        return "Correo o contraseña incorrectos.", 401

    return pagina_acceso("Iniciar sesión", "Entrar")


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        correo = request.form.get("correo", "").strip().lower()
        password = request.form.get("password", "")

        conexion = conectar()
        usuario = conexion.execute(
            "SELECT * FROM usuarios WHERE correo = ? AND rol = 'admin'",
            (correo,)
        ).fetchone()
        conexion.close()

        if usuario and check_password_hash(usuario["password"], password):
            session.clear()
            session["usuario_id"] = usuario["id"]
            session["nombre"] = usuario["nombre"]
            session["rol"] = "admin"
            return redirect("/?skipWelcome=1")

        return "Datos de administrador incorrectos.", 401

    return pagina_acceso("Acceso de administrador", "Entrar al panel")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.route("/api/sesion")
def api_sesion():
    return jsonify({
        "logueado": "usuario_id" in session,
        "nombre": session.get("nombre", ""),
        "rol": session.get("rol", "visitante")
    })


@app.route("/api/accidentes")
def api_accidentes():
    conexion = conectar()
    filas = conexion.execute("""
        SELECT id, tipo, lugar, fecha, descripcion, causas,
               consecuencias, prevencion, fuente, fuente_url
        FROM accidentes
        WHERE es_ejemplo = 0
        ORDER BY fecha DESC, id DESC
    """).fetchall()
    conexion.close()

    return jsonify([dict(fila) for fila in filas])


@app.route("/api/estadisticas")
def api_estadisticas():
    conexion = conectar()

    total = conexion.execute(
        "SELECT COUNT(*) FROM accidentes WHERE es_ejemplo = 0"
    ).fetchone()[0]

    usuarios = conexion.execute(
        "SELECT COUNT(*) FROM usuarios WHERE rol = 'usuario'"
    ).fetchone()[0]

    reportes = conexion.execute(
        "SELECT COUNT(*) FROM reportes"
    ).fetchone()[0]

    tipos = conexion.execute("""
        SELECT tipo, COUNT(*) AS cantidad
        FROM accidentes
        WHERE es_ejemplo = 0
        GROUP BY tipo
    """).fetchall()

    conexion.close()

    return jsonify({
        "total": total,
        "usuarios": usuarios,
        "reportes": reportes,
        "tipos": {fila["tipo"]: fila["cantidad"] for fila in tipos}
    })



@app.route("/api/reportar", methods=["POST"])
@requiere_login
def reportar():
    datos = request.get_json(silent=True) or {}

    lugar = str(datos.get("lugar", "")).strip()
    descripcion = str(datos.get("descripcion", "")).strip()

    if not lugar or not descripcion:
        return jsonify({"error": "Completa el lugar y la descripción."}), 400

    conexion = conectar()

    try:
        columnas = conexion.execute(
            "PRAGMA table_info(reportes)"
        ).fetchall()

        nombres = {columna["name"] for columna in columnas}

        valores = {
            "usuario_id": session["usuario_id"],
            "user_id": session["usuario_id"],
            "nombre": session.get("nombre", ""),
            "usuario": session.get("nombre", ""),
            "correo": "",
            "lugar": lugar,
            "descripcion": descripcion,
            "fecha": __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "fecha_reporte": __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "created_at": __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "estado": "Pendiente"
        }

        campos = []
        datos_insertar = []

        for columna in columnas:
            nombre = columna["name"]

            if nombre == "id":
                continue

            if nombre in valores:
                campos.append(nombre)
                datos_insertar.append(valores[nombre])

            elif columna["notnull"] and columna["dflt_value"] is None:
                campos.append(nombre)
                datos_insertar.append("")

        consulta = (
            f"INSERT INTO reportes ({', '.join(campos)}) "
            f"VALUES ({', '.join(['?'] * len(campos))})"
        )

        conexion.execute(consulta, datos_insertar)
        conexion.commit()

        return jsonify({
            "mensaje": "¡Tu reporte se registró correctamente!"
        })

    except Exception as error:
        conexion.rollback()
        app.logger.exception("Error al guardar reporte")
        return jsonify({
            "error": "No se pudo guardar el reporte: " + str(error)
        }), 500

    finally:
        conexion.close()



@app.route("/api/reportes")
@requiere_admin
def api_reportes():
    conexion = conectar()
    filas = conexion.execute("""
        SELECT reportes.*, usuarios.nombre
        FROM reportes
        LEFT JOIN usuarios ON reportes.usuario_id = usuarios.id
        ORDER BY reportes.id DESC
    """).fetchall()
    conexion.close()

    return jsonify([dict(fila) for fila in filas])


@app.route("/api/admin/reporte/<int:id>/estado", methods=["POST"])
@requiere_admin
def cambiar_estado_reporte(id):
    estado = (request.get_json(silent=True) or {}).get("estado")

    if estado not in ["Pendiente", "En revisión", "Atendido"]:
        return jsonify({"error": "Estado no válido."}), 400

    conexion = conectar()
    cursor = conexion.execute(
        "UPDATE reportes SET estado = ? WHERE id = ?",
        (estado, id)
    )
    conexion.commit()
    conexion.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Reporte no encontrado."}), 404

    return jsonify({"mensaje": "Estado actualizado."})


@app.route("/api/admin/reporte/<int:id>", methods=["DELETE"])
@requiere_admin
def eliminar_reporte(id):
    conexion = conectar()
    cursor = conexion.execute(
        "DELETE FROM reportes WHERE id = ?",
        (id,)
    )
    conexion.commit()
    conexion.close()

    if cursor.rowcount == 0:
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

    valores = [str(datos.get(campo, "")).strip() for campo in campos]

    if not all(valores):
        return jsonify({"error": "Completa todos los campos."}), 400

    conexion = conectar()
    conexion.execute("""
        INSERT INTO accidentes (
            tipo, lugar, fecha, descripcion, causas,
            consecuencias, prevencion, fuente, fuente_url, es_ejemplo
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, '', '', 0)
    """, valores)
    conexion.commit()
    conexion.close()

    return jsonify({"mensaje": "Accidente agregado correctamente."})


@app.route("/api/admin/accidentes/<int:id>", methods=["PUT"])
@requiere_admin
def editar_accidente(id):
    datos = request.get_json(silent=True) or {}
    campos = [
        "tipo", "lugar", "fecha", "descripcion",
        "causas", "consecuencias", "prevencion"
    ]

    valores = [str(datos.get(campo, "")).strip() for campo in campos]

    if not all(valores):
        return jsonify({"error": "Completa todos los campos."}), 400

    conexion = conectar()
    cursor = conexion.execute("""
        UPDATE accidentes SET
            tipo = ?, lugar = ?, fecha = ?, descripcion = ?,
            causas = ?, consecuencias = ?, prevencion = ?
        WHERE id = ?
    """, valores + [id])
    conexion.commit()
    conexion.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Accidente no encontrado."}), 404

    return jsonify({"mensaje": "Accidente actualizado."})


@app.route("/api/admin/accidentes/<int:id>", methods=["DELETE"])
@requiere_admin
def eliminar_accidente(id):
    conexion = conectar()
    cursor = conexion.execute(
        "DELETE FROM accidentes WHERE id = ?",
        (id,)
    )
    conexion.commit()
    conexion.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Accidente no encontrado."}), 404

    return jsonify({"mensaje": "Accidente eliminado."})


@app.route("/api/admin/usuarios")
@requiere_admin
def api_usuarios():
    conexion = conectar()
    filas = conexion.execute("""
        SELECT id, nombre, correo, rol
        FROM usuarios
        ORDER BY id DESC
    """).fetchall()
    conexion.close()

    return jsonify([dict(fila) for fila in filas])


@app.route("/api/admin/usuario/<int:id>/rol", methods=["POST"])
@requiere_admin
def cambiar_rol(id):
    rol = (request.get_json(silent=True) or {}).get("rol")

    if rol not in ["admin", "usuario"]:
        return jsonify({"error": "Rol no válido."}), 400

    if id == session["usuario_id"] and rol != "admin":
        return jsonify({"error": "No puedes quitarte tu propio rol."}), 400

    conexion = conectar()
    cursor = conexion.execute(
        "UPDATE usuarios SET rol = ? WHERE id = ?",
        (rol, id)
    )
    conexion.commit()
    conexion.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Usuario no encontrado."}), 404

    return jsonify({"mensaje": "Rol actualizado."})


@app.route("/api/admin/usuario/<int:id>", methods=["DELETE"])
@requiere_admin
def eliminar_usuario(id):
    if id == session["usuario_id"]:
        return jsonify({"error": "No puedes eliminar tu propia cuenta."}), 400

    conexion = conectar()
    conexion.execute(
        "DELETE FROM reportes WHERE usuario_id = ?",
        (id,)
    )
    cursor = conexion.execute(
        "DELETE FROM usuarios WHERE id = ?",
        (id,)
    )
    conexion.commit()
    conexion.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Usuario no encontrado."}), 404

    return jsonify({"mensaje": "Usuario eliminado."})


@app.route("/api/avisos")
def api_avisos():
    conexion = conectar()
    filas = conexion.execute(
        "SELECT * FROM avisos ORDER BY id DESC"
    ).fetchall()
    conexion.close()

    return jsonify([dict(fila) for fila in filas])


@app.route("/api/admin/avisos", methods=["POST"])
@requiere_admin
def agregar_aviso():
    datos = request.get_json(silent=True) or {}
    titulo = str(datos.get("titulo", "")).strip()
    contenido = str(datos.get("contenido", "")).strip()

    if not titulo or not contenido:
        return jsonify({"error": "Completa título y contenido."}), 400

    conexion = conectar()
    conexion.execute(
        "INSERT INTO avisos (titulo, contenido) VALUES (?, ?)",
        (titulo, contenido)
    )
    conexion.commit()
    conexion.close()

    return jsonify({"mensaje": "Aviso publicado correctamente."})


@app.route("/api/admin/avisos/<int:id>", methods=["DELETE"])
@requiere_admin
def eliminar_aviso(id):
    conexion = conectar()
    cursor = conexion.execute(
        "DELETE FROM avisos WHERE id = ?",
        (id,)
    )
    conexion.commit()
    conexion.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Aviso no encontrado."}), 404

    return jsonify({"mensaje": "Aviso eliminado."})


iniciar_bd()


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "false").lower() == "true")
