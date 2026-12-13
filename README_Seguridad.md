# Seguridad: controles verificados y mejoras pendientes

La revisión de seguridad del módulo de Inventario de RG Beauty contempla controles implementados en el código, configuraciones del entorno y pruebas funcionales realizadas durante el desarrollo.

Las medidas descritas buscan proteger las cuentas de usuario, controlar el acceso a las operaciones, mantener la integridad de los datos y reducir los riesgos asociados al manejo de información.

Esta documentación distingue entre controles implementados y comprobados, y medidas que todavía deben completarse antes de un despliegue en producción. No equivale a una prueba de penetración, una auditoría profesional integral ni una certificación de seguridad.

## Controles presentes

- **Autenticación y contraseñas:** se utiliza el sistema de autenticación de Django. `CuentaEquipoForm` establece contraseñas mediante `set_password()` y aplica los validadores configurados en Django. Las contraseñas se almacenan mediante hash, no como texto plano.

- **Protección contra intentos fallidos:** se incorporó Django Axes 9.1.0 para limitar los intentos fallidos de autenticación. La configuración establece un máximo de 5 intentos y un período de bloqueo de 15 minutos. El bloqueo se aplica por nombre de usuario, de manera que los intentos fallidos de una cuenta no bloqueen automáticamente a otras cuentas que utilicen la misma dirección IP. Se habilitó el restablecimiento del contador después de una autenticación correcta. Se comprobó funcionalmente el bloqueo, la respuesta HTTP 429 y la recuperación del acceso una vez transcurrido el período configurado.

- **Autorización:** las vistas comprueban autenticación y permisos en el servidor mediante `login_required`, `has_perm()` y `_verificar_permiso()`. Las restricciones también se aplican al acceder directamente a las rutas, no solamente mediante la visibilidad de los enlaces de la interfaz.

- **CSRF:** `CsrfViewMiddleware` está habilitado y los formularios revisados incluyen `{% csrf_token %}`. Se comprobó el rechazo de una solicitud POST sin token CSRF y se verificó que una operación de eliminación restringida alcanzara la comprobación de permisos después de superar la validación CSRF. Esto no implica que se hayan probado todos los formularios POST del proyecto.

- **SQL injection:** las consultas revisadas utilizan Django ORM, que parametriza las consultas habituales. No se debe concatenar entrada del usuario en SQL manual.

- **XSS:** las plantillas Django utilizan autoescape por defecto. No se debe marcar contenido del usuario como seguro ni insertarlo sin codificación en contextos JavaScript.

- **Integridad:** `inventario/services.py` valida las operaciones de stock y utiliza `transaction.atomic` y `select_for_update()` para proteger las escrituras concurrentes, sujeto al soporte transaccional de MySQL/InnoDB.

- **Archivos:** `ProductoForm` limita las imágenes a 5 MB y 6000 píxeles por lado; el procesamiento del servidor acepta JPEG, PNG y WebP.

- **API:** los endpoints versionados son de solo lectura, verifican permisos o token Bearer, comparan el token con `secrets.compare_digest()`, aplican `Cache-Control: no-store` y limitan `page_size` a 100. Se comprobaron respuestas de autenticación, autorización, validación de parámetros y consulta de recursos.

- **Sesiones:** el historial guarda un hash SHA-256 del identificador de sesión en lugar de la clave original. Las sesiones se administran mediante el sistema de autenticación de Django.

- **Cookies:** se configuraron `SESSION_COOKIE_HTTPONLY = True`, `SESSION_COOKIE_SAMESITE = "Lax"` y `CSRF_COOKIE_SAMESITE = "Lax"`. Las opciones de cookies seguras para HTTPS todavía deben configurarse en producción.

- **Configuración del middleware:** se corrigió la duplicación de `SessionMiddleware` en `config/settings.py`, conservando una única entrada en la lista de middleware.

- **Historial de accesos:** la vista del historial requiere el permiso `inventario.view_access_history`. Además, el enlace de navegación se muestra únicamente a usuarios autorizados, evitando presentar esta sección a cuentas que no disponen del permiso.

- **Secretos y variables de entorno:** las credenciales y configuraciones sensibles se obtienen desde `.env`, que se excluye del repositorio mediante `.gitignore`. El archivo `.env.example` proporciona una plantilla sin credenciales reales.

## Hallazgos y acciones pendientes

1. **HTTPS y cookies seguras:** el entorno local utiliza HTTP. No se establecen todavía `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` ni HSTS. Deben configurarse al desplegar el sistema detrás de HTTPS, considerando previamente la configuración del servidor y del proxy.

2. **ALLOWED_HOSTS:** la configuración local utiliza `127.0.0.1` y `localhost`. Antes de producción debe reemplazarse o ampliarse con los dominios exactos autorizados para el despliegue.

3. **Límites de solicitudes HTTP:** no se identificó un límite global explícito de tamaño de solicitud HTTP. Se deben configurar límites en Django y en el proxy o servidor web para reducir riesgos asociados a solicitudes excesivamente grandes.

4. **Rate limiting de la API:** Django Axes protege el inicio de sesión, pero no constituye un mecanismo de limitación de solicitudes para los endpoints de la API. Se debe evaluar e implementar un límite de solicitudes específico para estos endpoints, según las necesidades del sistema.

5. **Ruta heredada de stock bajo:** `/api/inventario/stock-bajo/` devuelve todos los resultados sin paginación. Se recomienda utilizar `/api/v1/inventario/stock-bajo/` o incorporar paginación en la ruta antigua si todavía existen consumidores que dependan de ella.

6. **Token Bearer:** el token de la API es compartido y no dispone de expiración o rotación automática incorporada. Se debe definir un procedimiento de generación, almacenamiento, revocación y rotación, además de protegerlo como secreto.

7. **Content Security Policy (CSP):** no se configura explícitamente una política CSP. Debe diseñarse y probarse antes de activarla, considerando los recursos y scripts utilizados por las plantillas del proyecto.

8. **Configuración de producción:** se debe revisar `DEBUG`, los dominios permitidos, los secretos, las cookies, HTTPS y las cabeceras de seguridad antes de publicar la aplicación en un servidor accesible desde Internet.

9. **Cobertura de pruebas:** las comprobaciones funcionales realizadas durante el desarrollo no reemplazan una evaluación completa de seguridad. Se recomienda ampliar las pruebas automatizadas y registrar los resultados de cada revisión.

## Verificaciones realizadas

Durante el desarrollo se realizaron comprobaciones funcionales de los controles de autenticación, autorización, protección CSRF y API.

Entre las verificaciones realizadas se encuentran:

- Intentos fallidos de autenticación hasta alcanzar el límite configurado en Django Axes.
- Comprobación del bloqueo temporal de la cuenta y de la respuesta HTTP 429.
- Recuperación del acceso después de transcurrido el período de bloqueo.
- Comprobación de acceso a funcionalidades según los permisos de Administradora y Asistenta.
- Verificación de que una cuenta sin permisos no puede acceder directamente a determinadas operaciones administrativas.
- Comprobación del acceso restringido al historial de accesos.
- Rechazo de solicitudes POST sin token CSRF.
- Comprobación de respuestas de autenticación y autorización de la API.
- Validación de parámetros de búsqueda y paginación de la API.
- Comprobación de respuestas 400, 401, 403 y 404 en los escenarios correspondientes.

Estas verificaciones corresponden a escenarios concretos y no demuestran la ausencia de otras vulnerabilidades.

## Verificaciones recomendadas

Para continuar evaluando la seguridad del proyecto, ejecutar en un entorno de pruebas:

```cmd
python manage.py check
python manage.py check --deploy
python manage.py test inventario.tests
```

El comando `check --deploy` permite identificar advertencias relacionadas con configuraciones recomendadas para producción. Los resultados deben interpretarse según el entorno: algunas advertencias pueden ser esperables mientras el proyecto se ejecuta localmente mediante HTTP.

Además, se recomienda probar:

- Permisos por rol y acceso directo a las URL restringidas.
- Protección CSRF en los formularios POST del proyecto.
- Entradas de búsqueda y contenido HTML.
- Archivos inválidos, formatos no admitidos y cargas excesivas.
- Autenticación de la API mediante sesión y token Bearer.
- Métodos HTTP no permitidos en los endpoints de consulta.
- Comportamiento de las cookies bajo HTTPS.
- Límites de solicitudes y tamaño de las peticiones.
- Configuración de cabeceras de seguridad en el entorno de producción.
- Recuperación de cuentas y administración de credenciales.

La presencia de pruebas en `inventario/tests.py` no demuestra por sí sola que se hayan ejecutado ni que hayan pasado. Los resultados deben registrarse con fecha, entorno y versión del código.

No se debe afirmar protección absoluta, cumplimiento OWASP/ISO ni auditoría integral sin evidencia específica.