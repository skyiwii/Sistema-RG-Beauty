# Auditoría técnica de seguridad — RG Beauty

**Repositorio:** `skyiwii/Sistema-RG-Beauty`
**Fecha:** 12 de diciembre de 2026
**Alcance:** revisión estática de archivos del módulo Inventario y configuración Django, complementada con verificaciones funcionales concretas realizadas durante el desarrollo. No es una prueba de penetración ni una certificación.

## 1. Resumen

El sistema incorpora controles de seguridad mediante Django y componentes complementarios. Entre ellos se encuentran la autenticación, los grupos y permisos, el middleware CSRF, la validación de formularios, el ORM, el hash de contraseñas, las transacciones y los controles de acceso de la API.

Durante el desarrollo también se incorporó Django Axes para limitar los intentos fallidos de inicio de sesión. Se realizaron pruebas funcionales de bloqueo temporal de cuentas, permisos por rol, protección CSRF y autenticación y autorización de la API.

Se corrigieron inconsistencias detectadas en la configuración del middleware y en la visibilidad del enlace al historial de accesos.

La configuración continúa orientada principalmente al entorno local. Por ello, antes de producción se deben completar medidas relacionadas con HTTPS, cookies seguras, HSTS, límites de solicitudes, rate limiting de la API y otras cabeceras de seguridad.

Esta auditoría diferencia los controles implementados y comprobados de las mejoras que todavía requieren implementación o validación.

## 2. Controles identificados

- **Autenticación y contraseñas:** se utiliza `LoginView` de Django. `CuentaEquipoForm` establece contraseñas mediante `set_password()` y se encuentran configurados validadores de similitud, longitud mínima, contraseñas comunes y numéricas. El cambio de contraseña utiliza `PasswordChangeForm`. Las contraseñas se almacenan mediante hash, no como texto plano.

- **Protección contra intentos fallidos:** se incorporó Django Axes 9.1.0. La configuración establece un máximo de 5 intentos fallidos y un período de bloqueo de 15 minutos. El bloqueo se aplica por nombre de usuario mediante `AXES_LOCKOUT_PARAMETERS = ["username"]`. También se habilitó el restablecimiento del contador después de una autenticación correcta. Se comprobó funcionalmente el bloqueo, la respuesta HTTP 429 y la recuperación del acceso una vez transcurrido el período configurado.

- **Autorización:** las vistas revisadas utilizan `login_required`, `has_perm()` y comprobaciones como `_verificar_permiso()`. Las operaciones sensibles de modificación utilizan POST y, cuando corresponde, `require_POST`. Se comprobaron restricciones de acceso para la cuenta Asistenta y el acceso autorizado de la cuenta administradora.

- **CSRF:** `CsrfViewMiddleware` está habilitado. Se observaron etiquetas `{% csrf_token %}` en los formularios revisados de login, logout, producto, movimiento y cuenta de equipo. Se comprobó el rechazo de una solicitud POST sin token CSRF. También se verificó que una operación restringida alcanzara la comprobación de permisos después de superar la validación CSRF. Falta comprobar todos los formularios POST del proyecto.

- **SQL injection:** las consultas revisadas en `views.py`, `api.py` y `services.py` utilizan Django ORM. Esto reduce el riesgo de inyección SQL en las consultas ORM habituales, aunque no representa una garantía absoluta frente a SQL manual inseguro.

- **XSS:** el motor de plantillas Django tiene autoescape habilitado por defecto. Se debe evitar el uso de `safe`, `mark_safe` o la inserción de contenido no confiable en contextos JavaScript o HTML sin codificación adecuada.

- **Integridad del stock:** `services.py` valida cantidades y tipos. `transaction.atomic` agrupa el movimiento, detalle y actualización, mientras que `select_for_update()` solicita bloqueos de fila, sujeto al motor transaccional utilizado.

- **Carga de imágenes:** el formulario limita las imágenes a 5 MB y 6000 píxeles por lado. Pillow verifica formatos JPEG, PNG y WebP y procesa la imagen en el servidor. Se recomienda ampliar las pruebas con archivos manipulados y cargas excesivas.

- **API:** los endpoints versionados son de solo lectura y utilizan sesión con permisos o token Bearer. El token se compara mediante `secrets.compare_digest()`. Las respuestas incorporan `Cache-Control: no-store` y la paginación limita `page_size` a 100. Se comprobaron respuestas de autenticación, autorización, validación de parámetros y consulta de recursos.

- **Sesiones:** se guarda un hash SHA-256 del identificador de sesión en el historial, no la clave de sesión original. Las sesiones se administran mediante el sistema de autenticación de Django.

- **Configuración del middleware:** se corrigió la duplicación de `SessionMiddleware` en `MIDDLEWARE`, conservando una única entrada.

- **Historial de accesos:** la vista exige el permiso `inventario.view_access_history`. Además, se corrigió la visibilidad del enlace en `templates/base.html`, que ahora se condiciona a los permisos correspondientes. Se comprobó que la cuenta Asistenta no puede acceder a esta sección.

- **Secretos y variables de entorno:** las credenciales y configuraciones sensibles se obtienen desde `.env`, excluido del repositorio mediante `.gitignore`. El archivo `.env.example` contiene una plantilla de configuración sin credenciales reales.

## 3. Hallazgos y estado actual

| Prioridad | Hallazgo | Estado y acción |
|---|---|---|
| Alta antes de producción | `ALLOWED_HOSTS` está configurado para el entorno local. | **Pendiente:** configurar los dominios exactos mediante variables de entorno. |
| Alta antes de producción | No se configuran explícitamente HTTPS, cookies seguras ni HSTS. | **Pendiente:** configurar HTTPS, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` y HSTS después de validar el proxy y el certificado. |
| Alta antes de producción | No se observa un límite global explícito del tamaño de solicitudes HTTP. | **Pendiente:** definir límites en Django y en el proxy o servidor web. |
| Media | No existía protección específica contra intentos fallidos de inicio de sesión. | **Corregido:** Django Axes implementado y bloqueo temporal comprobado. |
| Media | No se observa rate limiting específico para la API. | **Pendiente:** incorporar limitación de frecuencia y monitoreo para los endpoints. |
| Media | `SessionMiddleware` aparecía duplicado en `MIDDLEWARE`. | **Corregido:** se conservó una sola entrada. |
| Media | `templates/base.html` mostraba el enlace «Historial de accesos» a todos los usuarios autenticados. | **Corregido:** el enlace se condicionó a los permisos correspondientes y se comprobó el rechazo de acceso para Asistenta. |
| Media | La ruta heredada `/api/inventario/stock-bajo/` devuelve todos los resultados sin paginación. | **Pendiente:** migrar consumidores a `/api/v1/inventario/stock-bajo/` o paginar la ruta heredada. |
| Media | El token Bearer es compartido y no tiene expiración o rotación automática propia. | **Pendiente:** definir un procedimiento de rotación, mantenerlo secreto y limitar su exposición. |
| Media | No se configura explícitamente CSP. | **Pendiente:** diseñar una política compatible con los recursos reales de la aplicación. |
| Media | La validación de imágenes necesita pruebas específicas de archivos manipulados y consumo de recursos. | **Pendiente de validación adicional:** probar tamaño, formato, dimensiones y límites del servidor. |

## 4. Configuración de producción por completar

Antes de desplegar la aplicación, evaluar y configurar los siguientes aspectos según el dominio, servidor y proxy reales:

- `DEBUG=False`, `SECRET_KEY` robusta y privada, y `ALLOWED_HOSTS` con dominios exactos.
- HTTPS, `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` y HSTS.
- `CSRF_TRUSTED_ORIGINS` únicamente para orígenes HTTPS legítimos que lo necesiten.
- `DATA_UPLOAD_MAX_MEMORY_SIZE`, `DATA_UPLOAD_MAX_NUMBER_FIELDS` y límites equivalentes en el proxy.
- Rate limiting para los endpoints de la API.
- Content Security Policy (CSP), monitoreo y registros de seguridad.
- Copias de seguridad y procedimientos de restauración probados.
- Procedimiento de generación, almacenamiento, revocación y rotación del token Bearer.

No se deben habilitar HSTS ni `SECURE_PROXY_SSL_HEADER` sin conocer la topología de despliegue y validar previamente la configuración del servidor.

Django Axes ya protege el inicio de sesión, pero no sustituye un mecanismo de limitación de solicitudes para la API.

## 5. Plan de pruebas y verificaciones

### 5.1. Verificaciones realizadas

Durante el desarrollo se realizaron las siguientes comprobaciones funcionales:

1. **Protección de inicio de sesión:** se realizaron intentos fallidos hasta alcanzar el límite configurado en Django Axes. Se comprobó el bloqueo temporal de la cuenta, la respuesta HTTP 429 y la recuperación del acceso después de transcurrido el período configurado.

2. **Permisos por rol:** se comprobó que la cuenta Asistenta puede consultar productos, pero no acceder a operaciones administrativas restringidas, como la creación y edición de productos.

3. **Historial de accesos:** se comprobó que Asistenta recibe una respuesta 403 al intentar acceder directamente al historial de accesos.

4. **Protección CSRF:** se comprobó el rechazo de una solicitud POST sin token CSRF. También se verificó una operación restringida que superó la validación CSRF y fue rechazada posteriormente por falta de permisos.

5. **API sin autenticación:** se comprobó que las solicitudes sin credenciales reciben una respuesta 401.

6. **API con token incorrecto:** se comprobó que un token Bearer inválido recibe una respuesta 401.

7. **API con permisos:** se comprobó el acceso autorizado de las cuentas correspondientes y el rechazo de usuarios sin permisos.

8. **Validación de parámetros:** se comprobaron respuestas 400 ante parámetros inválidos, valores fuera de los límites de paginación y filtros no admitidos.

9. **Consulta de recursos:** se comprobó la respuesta 404 para un recurso inexistente y la respuesta 200 para consultas válidas.

10. **Notificaciones de stock:** se comprobó el envío de una notificación por correo cuando el stock de un producto cruzó el umbral configurado.

Estas comprobaciones corresponden a escenarios específicos y no representan una evaluación exhaustiva de todos los posibles casos de uso.

### 5.2. Pruebas adicionales pendientes

Se recomienda ejecutar en un entorno local o de pruebas con datos ficticios:

1. `python manage.py check --deploy` con configuración de producción de prueba.
2. Comprobar que los mensajes de autenticación no revelen si una cuenta existe.
3. Probar el acceso anónimo a todas las vistas protegidas.
4. Verificar que las operaciones de ajuste de stock sean rechazadas para roles sin permisos.
5. Probar todos los formularios POST sin token CSRF.
6. Intentar una salida de stock superior a la existencia y comprobar que no se modifique el inventario.
7. Probar entradas de búsqueda y filtros para comprobar que se traten como datos.
8. Probar contenido HTML de prueba y comprobar que se muestre escapado.
9. Probar imágenes válidas, archivos que no sean imágenes, formatos no permitidos y archivos mayores de 5 MB.
10. Comprobar los métodos HTTP no permitidos en los endpoints de la API.
11. Probar cookies y encabezados bajo HTTPS.
12. Evaluar solicitudes excesivas y frecuencia elevada en un entorno controlado.
13. Probar los límites globales de tamaño de solicitudes.
14. Verificar la rotación y revocación del token Bearer.

### 5.3. Comandos de comprobación

```cmd
python manage.py check
python manage.py check --deploy
python manage.py test inventario.tests
```

El comando `check --deploy` permite identificar advertencias relacionadas con configuraciones recomendadas para producción. Sus resultados deben interpretarse considerando que el entorno local utiliza HTTP.

La existencia de pruebas en el repositorio no significa que se hayan ejecutado ni que hayan pasado. Los resultados deben registrarse con fecha, entorno, versión del código y resultado real.

## 6. Texto para la defensa

> El sistema incorpora controles de seguridad a nivel de aplicación mediante Django. La autenticación y el hash de contraseñas son gestionados por el framework, mientras que los permisos se comprueban directamente en las vistas. También se utiliza middleware CSRF, validación de formularios y Django ORM para reducir riesgos asociados a consultas inseguras. En el módulo de inventario, las transacciones y bloqueos de filas ayudan a preservar la integridad de las existencias.
>
> Además, se incorporó Django Axes para limitar los intentos fallidos de inicio de sesión, estableciendo un máximo de cinco intentos y un bloqueo temporal de quince minutos. La API utiliza autenticación mediante sesión o token Bearer, controles de permisos y paginación limitada.
>
> Durante el desarrollo se comprobaron escenarios de bloqueo de cuentas, permisos por rol, protección CSRF y respuestas de autenticación y autorización de la API. Sin embargo, estos mecanismos no garantizan la ausencia de vulnerabilidades. El despliegue productivo requiere completar HTTPS, cookies seguras, límites de solicitudes, rate limiting de la API, monitoreo y pruebas adicionales.

## 7. Limitaciones de esta auditoría

Esta revisión se basa en los archivos consultados y en verificaciones funcionales concretas realizadas durante el desarrollo. No se ejecutó una prueba de penetración, un análisis dinámico completo de tráfico ni una certificación OWASP/ISO.

Los controles descritos deben interpretarse según su estado real de implementación y las pruebas realizadas. Las verificaciones funcionales no demuestran la ausencia de vulnerabilidades ni sustituyen una evaluación profesional de seguridad.

Las medidas pendientes deben completarse y verificarse antes de considerar el sistema preparado para un despliegue productivo.