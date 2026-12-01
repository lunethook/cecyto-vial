# CECyTO Vial

Aplicación web de seguridad vial con Flask, HTML, CSS, JavaScript y Supabase.

## estructura

- `app.py`: servidor Flask, autenticación y operaciones con Supabase.
- `templates/`: página HTML.
- `static/css/`: estilos.
- `static/js/`: JavaScript.
- `static/img/`: imágenes y logotipo.
- `static/audio/`: audio de fondo.
- `instance/`: contiene la antigua base SQLite como respaldo local; la aplicación conectada ya no la utiliza.
- `.env.example`: plantilla de configuración. Copiar como `.env` y completar los valores.

## configuración local

1. Instala Python 3.10 o superior.
2. En la carpeta del proyecto crea el archivo `.env` copiando `.env.example`.
3. Completa `SUPABASE_PUBLISHABLE_KEY` con la Publishable key del proyecto y `SUPABASE_SECRET_KEY` con una Secret key nueva/rotada. No compartas la Secret key ni la subas a GitHub.
4. Cambia `CECYTO_SECRET_KEY` por una cadena aleatoria larga. Puedes generarla con:

   ```powershell
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```

5. Instala dependencias:

   ```powershell
   pip install -r requirements.txt
   ```

6. Ejecuta:

   ```powershell
   python app.py
   ```

7. Abre `http://127.0.0.1:5000`.

## supabase

El proyecto necesita estas tablas: `perfiles`, `accidentes`, `reportes` y `avisos`. El esquema completo está en `database/schema.sql`; ejecútalo en el SQL Editor de Supabase antes de usar el registro.

Al iniciar Flask, los seis accidentes documentados incluidos en el proyecto se insertan en `accidentes` si todavía no existen. No se duplican por su `fuente_url`.

### crear el primer administrador

1. Registra una cuenta normal desde `/registro`.
2. En Supabase abre Table Editor > `perfiles` y copia el UUID de esa cuenta.
3. En SQL Editor ejecuta, sustituyendo el UUID por el de tu cuenta:

   ```sql
   update public.perfiles
   set rol = 'admin'
   where id = 'PEGA_AQUI_EL_UUID_DE_TU_CUENTA';
   ```

4. Cierra sesión y vuelve a entrar por `/admin/login`.

No existe una contraseña de administrador predeterminada. El rol se asigna desde Supabase.

## autenticación y seguridad

- El registro y el inicio de sesión se validan con Supabase Auth.
- Los datos de perfil se crean mediante el trigger `crear_perfil_usuario`.
- El servidor Flask usa la Secret key de Supabase para consultar las tablas; esa clave solo debe estar en `.env` o en las variables privadas del servicio de despliegue.
- No habilites acceso público a la Secret key ni la incluyas en JavaScript.
- El archivo `.env` está excluido por `.gitignore`.

## publicar

La aplicación usa Flask y debe desplegarse en un servicio que ejecute Python. GitHub Pages no ejecuta Flask. Configura las mismas variables del `.env` como variables privadas en el proveedor de despliegue.
