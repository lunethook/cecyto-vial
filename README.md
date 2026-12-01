# CECyTO Vial

Aplicación web de seguridad vial desarrollada con Flask, HTML, CSS, JavaScript y SQLite.

## estructura

- `app.py`: servidor Flask y rutas de la aplicación.
- `templates/`: páginas HTML.
- `static/css/`: hojas de estilo.
- `static/js/`: JavaScript del sitio.
- `static/img/`: imágenes y logotipo.
- `static/audio/`: audio de fondo.
- `instance/`: base de datos SQLite local.
- `requirements.txt`: dependencias de Python.
- `Procfile`: comando de inicio para un servidor compatible con Flask.

## ejecutar en windows

1. Instala Python 3.10 o superior.
2. Abre una terminal dentro de esta carpeta.
3. Crea un entorno virtual:

   ```bash
   py -m venv .venv
   .venv\\Scripts\\activate
   ```

4. Instala las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

5. Ejecuta la aplicación:

   ```bash
   python app.py
   ```

6. Abre `http://127.0.0.1:5000`.

La aplicación crea y actualiza la base de datos local dentro de `instance/` al iniciar.

## despliegue

Esta aplicación utiliza Flask y no se puede publicar como sitio estático en GitHub Pages. Debe desplegarse en un servicio que ejecute Python/Flask, conectado al repositorio de GitHub. Configura `CECYTO_SECRET_KEY` como variable de entorno segura en el servicio de despliegue.

## supabase

La conexión a Supabase todavía no está activada en esta versión. La base de datos actual sigue siendo SQLite para conservar el funcionamiento original mientras se prepara la migración.
