# Autenticación con sesiones de Django

Proyecto de práctica: inicio de sesión, ruta protegida, cierre de sesión, cookie segura, expiración y rotación del identificador.

## Requisitos

- Python 3.10 o superior.
- Navegador actualizado.
- Conexión local HTTPS para verificar la cookie `Secure`.

## Instalación en Windows (CMD)

```bat
cd sesiones_seguras
py -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
```

Crear dos cuentas de prueba (ejecuta el comando dos veces y usa nombres distintos):

```bat
python manage.py createsuperuser
```

También puedes crear usuarios sin privilegios desde el shell:

```bat
python manage.py shell
```

```python
from django.contrib.auth.models import User
User.objects.create_user(username="prueba1", password="Prueba12345!")
User.objects.create_user(username="prueba2", password="Prueba12345!")
exit()
```

Si ya existen, no repitas esas líneas; usa `createsuperuser` o crea otras cuentas.

## Ejecutar mediante HTTPS

```bat
python manage.py runsslserver 127.0.0.1:8000
```

Abre `https://127.0.0.1:8000/login/`. El servidor local utiliza un certificado de desarrollo autofirmado; el navegador mostrará una advertencia. Para esta práctica local, continúa únicamente en tu propio equipo. No uses este servidor de desarrollo en producción.

## Rutas y comportamiento esperado

| URL | Función | Resultado |
|---|---|---|
| `/login/` | Formulario de acceso | Acepta credenciales válidas; muestra error con credenciales incorrectas |
| `/privado/` | Página protegida | Requiere autenticación y muestra el usuario conectado |
| `/logout/` | Cierre de sesión (POST) | Elimina la sesión y redirige al login |

Si abres `/privado/` sin autenticarte, Django redirige a `/login/?next=/privado/`.

## Configuración de sesión

- **Almacenamiento:** `django.contrib.sessions.backends.db`. Los datos de sesión se almacenan en la base de datos del servidor (tabla `django_session`). El navegador recibe una cookie con el identificador de sesión, no los datos de sesión.
- **Cookie:** nombre `sesion_segura`; `SESSION_COOKIE_SECURE=True` hace que el navegador solo la envíe por HTTPS; `SESSION_COOKIE_HTTPONLY=True` impide que JavaScript la lea; `SESSION_COOKIE_SAMESITE="Lax"` reduce el envío en solicitudes cross-site y es apropiado para una aplicación tradicional del mismo sitio.
- **Expiración:** `SESSION_COOKIE_AGE=180` segundos (3 minutos). `SESSION_SAVE_EVERY_REQUEST=True` renueva la actividad de la sesión en cada solicitud que guarda la sesión. Para una prueba reproducible, inicia sesión, deja de navegar y cuenta 180 segundos desde la última actividad/guardado; después solicita `/privado/`.
- **Firma y cifrado:** Django firma los datos de sesión para detectar modificaciones, pero la firma no equivale a cifrado. Con el backend de base de datos, los datos permanecen en el servidor. HTTPS cifra los datos que viajan entre navegador y servidor; `Secure` exige HTTPS para enviar la cookie. `HttpOnly` y `SameSite` son atributos de control de la cookie, no cifrado.
- **Rotación:** al iniciar sesión, `django.contrib.auth.login()` rota el identificador de una sesión anónima existente para ayudar a prevenir la fijación de sesión. La vista `/login/` crea primero una sesión anónima para que puedas comparar el valor antes y después.

> Para producción: usa HTTPS real, `DEBUG=False`, una `SECRET_KEY` privada desde variables de entorno, hosts permitidos y un servidor WSGI/ASGI de producción. El certificado autofirmado y `runsslserver` son solo para pruebas locales.

## Pruebas y evidencias

Usa dos perfiles independientes del navegador (por ejemplo, Chrome normal y una ventana de invitado, o dos navegadores). En cada uno inicia sesión con una cuenta distinta.

1. **01-acceso-sin-sesion:** abre directamente `/privado/`; debe redirigir al login.
2. **02-credenciales-incorrectas:** envía una contraseña incorrecta; debe aparecer el mensaje de error y no entrar al área privada.
3. **03-cookie-segura:** inicia sesión por HTTPS. En DevTools > Application/Storage > Cookies, inspecciona `sesion_segura`: `Secure`, `HttpOnly` y `SameSite=Lax`. No muestres el valor completo.
4. **04-regeneracion:** antes de iniciar sesión, visita `/login/` y anota solo los primeros 6 caracteres del valor de cookie. Inicia sesión y compara; el identificador debe cambiar. Cierra sesión, vuelve a visitar `/login/` y repite el proceso. No captures ni compartas valores completos.
5. **05-dos-sesiones:** en perfil A entra como `prueba1`; en perfil B entra como `prueba2`. `/privado/` debe mostrar el usuario correspondiente en cada perfil.
6. **06-cierre-sesion:** cierra sesión en A y vuelve a abrir `/privado/` en A; debe solicitar autenticación. B debe conservar su acceso.
7. **07-expiracion:** inicia sesión y deja de hacer solicitudes durante 180 segundos; después abre `/privado/`. Debe pedir autenticación.

Guarda las capturas reales en `evidencias/`, usando los nombres anteriores. Oculta contraseñas, `SECRET_KEY` y valores completos de cookies. La carpeta se entrega vacía intencionalmente: las evidencias deben corresponder a pruebas ejecutadas en tu navegador, no a capturas simuladas.

## Dependencias y migraciones

Las dependencias están en `requirements.txt`. Las migraciones de Django crean las tablas de autenticación y sesiones con `python manage.py migrate`.
