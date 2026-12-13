# GUÍA DE INSTALACIÓN, CONFIGURACIÓN Y EJECUCIÓN LOCAL — RG BEAUTY

## 1. INTRODUCCIÓN

Este documento describe el procedimiento necesario para instalar, configurar y ejecutar localmente el sistema RG Beauty, específicamente su módulo de inventario.

Las instrucciones están orientadas a equipos Windows y utilizan PowerShell o CMD como terminal. Se considera que la instalación se realiza desde una copia del repositorio GitHub del proyecto.

El procedimiento contempla:

- Instalación de Python y dependencias.
- Configuración del entorno virtual.
- Instalación y configuración de MySQL.
- Creación de la base de datos `rg_beauty`.
- Configuración de variables de entorno.
- Aplicación de migraciones de Django.
- Preparación de usuarios, roles y permisos.
- Carga opcional de datos de demostración.
- Configuración opcional del envío de notificaciones por correo.
- Configuración y pruebas de la API de inventario.
- Ejecución local y comprobaciones funcionales.

**Importante:** esta guía corresponde a una instalación local para desarrollo, pruebas y demostraciones. No representa un procedimiento de despliegue en un servidor de producción.

---

## 2. REQUISITOS PREVIOS

Antes de comenzar, se deben instalar y verificar los siguientes componentes:

| Componente | Función |
|---|---|
| Python 3.14 | Ejecución de Django y lógica del sistema. |
| MySQL Server | Administración y almacenamiento de la base de datos. |
| Git | Descarga y actualización del repositorio. |
| PowerShell o CMD | Ejecución de comandos. |
| Navegador web | Acceso a la aplicación. |

Se recomienda disponer de conexión a Internet durante la instalación para descargar las dependencias.

### 2.1. Verificación de instalaciones

Abrir una terminal y ejecutar:

```powershell
python --version
python -m pip --version
git --version
mysql --version
```

Comprobar que Python corresponda a la versión requerida por el proyecto y que MySQL Server se encuentre instalado y disponible.

Si alguno de los comandos no es reconocido, comprobar que el programa correspondiente esté instalado y que su ubicación se encuentre correctamente configurada en las variables de entorno del sistema.

Si el comando `mysql` no es reconocido, verificar la instalación de MySQL y la ubicación de sus herramientas de línea de comandos.

---

## 3. DESCARGA DEL REPOSITORIO

Clonar el repositorio:

```powershell
git clone https://github.com/skyiwii/Sistema-RG-Beauty.git
```

Ingresar a la carpeta:

```powershell
cd Sistema-RG-Beauty
```

La terminal debe encontrarse en el directorio principal del proyecto, donde está ubicado `manage.py`.

---

## 4. CREACIÓN DEL ENTORNO VIRTUAL

Se recomienda utilizar un entorno virtual para mantener aisladas las dependencias del proyecto.

Crear el entorno:

```powershell
python -m venv .venv
```

Activarlo:

```powershell
.\.venv\Scripts\Activate.ps1
```

Si PowerShell bloquea la ejecución del script de activación, se puede utilizar CMD:

```cmd
.venv\Scripts\activate.bat
```

Una vez activado, la terminal debería mostrar `(.venv)` al comienzo de la línea.

Actualizar pip:

```powershell
python -m pip install --upgrade pip
```

El entorno virtual debe permanecer activado durante los siguientes procedimientos de instalación y ejecución.

---

## 5. INSTALACIÓN DE DEPENDENCIAS

Con el entorno virtual activo, instalar las dependencias declaradas en `requirements.txt`:

```powershell
python -m pip install -r requirements.txt
```

Este procedimiento instala los paquetes necesarios para ejecutar el proyecto, incluyendo:

- Django, como framework principal.
- Django Axes, para la protección contra intentos fallidos de autenticación.
- mysqlclient, para la conexión con MySQL.
- Pillow, para el procesamiento de imágenes.
- python-dotenv, para la lectura de variables de entorno.
- WhiteNoise, para la administración de archivos estáticos.

Para comprobar la instalación:

```powershell
python -m pip list
```

Verificar la versión de Django:

```powershell
python -m django --version
```

No es necesario instalar individualmente los paquetes que ya se encuentran declarados en `requirements.txt`.

**Nota:** si `mysqlclient` presenta errores durante su instalación, comprobar la compatibilidad de Python y del paquete con el sistema operativo. Si no existe una distribución precompilada compatible, puede ser necesario instalar las herramientas de compilación y los componentes requeridos por el controlador de MySQL.

---

## 6. CONFIGURACIÓN DE VARIABLES DE ENTORNO

El proyecto utiliza un archivo `.env` para almacenar las configuraciones locales y las credenciales necesarias para su funcionamiento.

### 6.1. Crear el archivo `.env`

Utilizar `.env.example` como plantilla y crear una copia denominada `.env`.

En PowerShell:

```powershell
Copy-Item .env.example .env
```

Abrir el archivo:

```powershell
notepad .env
```

### 6.2. Configuración general

Completar las variables de acuerdo con la instalación local:

```ini
SECRET_KEY=CLAVE_SECRETA_GENERADA
DEBUG=True

DB_NAME=rg_beauty
DB_USER=USUARIO_MYSQL
DB_PASSWORD=CONTRASENA_MYSQL
DB_HOST=127.0.0.1
DB_PORT=3306

ALLOWED_HOSTS=127.0.0.1,localhost
```

La variable `SECRET_KEY` debe contener una clave generada aleatoriamente. Puede generarse mediante:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Las variables de conexión deben coincidir con las credenciales configuradas en MySQL Server.

La base de datos debe llamarse exactamente `rg_beauty`, ya que ese es el nombre utilizado en el procedimiento de instalación.

### 6.3. Configuración de notificaciones por correo (opcional)

Para habilitar el envío de alertas de inventario mediante Gmail, completar:

```ini
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True

EMAIL_HOST_USER=correo_emisor@gmail.com
EMAIL_HOST_PASSWORD=CLAVE_DE_APLICACION
DEFAULT_FROM_EMAIL=correo_emisor@gmail.com

LOW_STOCK_NOTIFICATION_EMAIL=correo_destinatario@gmail.com
```

Descripción:

- `EMAIL_HOST`: servidor SMTP utilizado para enviar los mensajes.
- `EMAIL_PORT`: puerto de conexión SMTP.
- `EMAIL_USE_TLS`: habilita la conexión mediante TLS.
- `EMAIL_HOST_USER`: cuenta Gmail utilizada para enviar los mensajes.
- `EMAIL_HOST_PASSWORD`: contraseña de aplicación de Google.
- `DEFAULT_FROM_EMAIL`: dirección que aparecerá como remitente.
- `LOW_STOCK_NOTIFICATION_EMAIL`: dirección que recibirá las notificaciones.

La contraseña de aplicación se obtiene desde la configuración de seguridad de la cuenta Google. No corresponde a la contraseña habitual de Gmail.

Si se utilizan dos direcciones diferentes, una puede actuar como remitente y la otra como destinataria.

La configuración de correo es opcional. Si no se necesita utilizar las notificaciones durante la instalación o demostración, se pueden dejar vacías las variables correspondientes.

### 6.4. Configuración del token de la API (opcional)

El sistema permite configurar un token para autenticar consultas externas a la API de inventario.

Generar un token aleatorio:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Copiar el resultado en:

```ini
INVENTORY_API_TOKEN=TOKEN_GENERADO
```

Este token permite autenticar solicitudes que utilicen el mecanismo Bearer Token implementado por la API.

Debe mantenerse privado y no compartirse en repositorios públicos.

Si no se necesita realizar consultas externas mediante token, esta variable puede dejarse vacía. Las consultas que requieran este mecanismo no podrán autenticarse mediante un token no configurado.

### 6.5. Consideraciones sobre el archivo `.env`

- No subir `.env` a GitHub.
- Mantener `.env.example` con valores de ejemplo.
- No compartir contraseñas ni tokens en capturas o documentación pública.
- Verificar que `.env` esté incluido en `.gitignore`.
- Generar una clave `SECRET_KEY` diferente para cada instalación.
- No reutilizar las credenciales de la base de datos de otro equipo.

---

## 7. CREACIÓN Y CONFIGURACIÓN DE LA BASE DE DATOS

Iniciar el servicio MySQL Server.

Ingresar a MySQL utilizando una cuenta con permisos administrativos:

```powershell
mysql -u root -p
```

Crear la base de datos:

```sql
CREATE DATABASE rg_beauty
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

Comprobar su creación:

```sql
SHOW DATABASES;
```

La base de datos `rg_beauty` debe aparecer en los resultados.

### 7.1. Configuración del usuario de la aplicación

Para la instalación se puede utilizar una cuenta MySQL con permisos sobre la base de datos del proyecto.

Como alternativa a utilizar directamente la cuenta `root`, se recomienda crear un usuario específico:

```sql
CREATE USER 'rg_user'@'localhost'
IDENTIFIED BY 'CAMBIAR_POR_UNA_CONTRASENA_SEGURA';

GRANT ALL PRIVILEGES ON rg_beauty.*
TO 'rg_user'@'localhost';

FLUSH PRIVILEGES;
```

Si se utiliza este usuario, configurar en `.env`:

```ini
DB_USER=rg_user
DB_PASSWORD=CAMBIAR_POR_UNA_CONTRASENA_SEGURA
```

La contraseña del ejemplo debe reemplazarse por una propia.

Salir de MySQL:

```sql
EXIT;
```

**Importante:** la base de datos debe estar creada y vacía antes de aplicar las migraciones en una instalación nueva.

No es necesario importar manualmente un archivo SQL para ejecutar normalmente el módulo de inventario. Las migraciones de Django crean las tablas necesarias para la aplicación, incluyendo las correspondientes a Django Axes.

El archivo `database/esquema_negocio_rg_beauty.sql` no debe importarse indiscriminadamente durante una instalación nueva. El procedimiento habitual de este documento utiliza las migraciones del proyecto.

---

## 8. APLICACIÓN DE MIGRACIONES

Con MySQL iniciado y las variables de entorno correctamente configuradas, ejecutar desde la carpeta principal:

```powershell
python manage.py check
```

Si no existen errores de configuración, aplicar las migraciones:

```powershell
python manage.py migrate
```

Este procedimiento crea las tablas necesarias para Django y las aplicaciones registradas en el proyecto.

También aplica las migraciones correspondientes a Django Axes, que necesita almacenar información relacionada con los intentos de autenticación.

Para consultar el estado de las migraciones:

```powershell
python manage.py showmigrations
```

Las migraciones aplicadas aparecerán marcadas con `[X]`.

Cuando se reciban actualizaciones del repositorio que incorporen nuevas migraciones, ejecutar nuevamente:

```powershell
python manage.py migrate
```

No se deben eliminar migraciones existentes para solucionar errores de instalación sin revisar previamente su impacto en la base de datos.

---

## 9. PREPARACIÓN DEL SISTEMA Y CREACIÓN DE LA CUENTA INICIAL

Ejecutar el comando de configuración inicial:

```powershell
python manage.py setup_inventory
```

Este comando prepara los roles Administradora y Asistenta, configura los elementos iniciales del inventario y solicita por consola los datos necesarios para crear la cuenta Administradora inicial cuando todavía no existe una cuenta activa.

Durante el procedimiento se solicitan:

- Nombre de usuario.
- Correo electrónico.
- Contraseña.
- Confirmación de la contraseña.

La contraseña se introduce mediante la consola y no se muestra mientras se escribe.

**Guardar las credenciales generadas**, ya que serán necesarias para iniciar sesión en la aplicación.

El comando puede ejecutarse nuevamente sin duplicar la cuenta Administradora activa ni los datos iniciales, de acuerdo con su implementación.

No es necesario ejecutar este procedimiento en el uso diario del sistema una vez completada la instalación inicial.

La cuenta Administradora permite acceder a las funcionalidades correspondientes a su rol y administrar el sistema según los permisos definidos.

---

## 10. CARGA DE DATOS DE DEMOSTRACIÓN (OPCIONAL)

Para disponer de registros ficticios durante las pruebas y presentaciones, ejecutar:

```powershell
python manage.py cargar_datos_ejemplo
```

Este comando permite preparar categorías, marcas y productos de ejemplo para probar las funcionalidades del módulo de inventario.

La carga utiliza mecanismos de creación o recuperación de registros para evitar duplicaciones cuando se ejecuta nuevamente.

Los datos de demostración incluyen productos identificados mediante códigos SKU que comienzan con `DEMO-`.

La carga es opcional y no es necesaria para iniciar la aplicación.

Se recomienda utilizarla en instalaciones de demostración cuando se necesite mostrar productos, categorías y marcas sin tener que registrarlos manualmente.

---

## 11. CONFIGURACIÓN DE ARCHIVOS ESTÁTICOS Y MULTIMEDIA

### 11.1. Archivos estáticos

El proyecto utiliza WhiteNoise para servir los recursos estáticos de la aplicación.

Ejecutar:

```powershell
python manage.py collectstatic --noinput
```

Este comando recopila los archivos estáticos necesarios en el directorio configurado para su distribución.

Se recomienda ejecutarlo durante la preparación inicial de la instalación y repetirlo cuando se realicen cambios en los recursos estáticos del proyecto.

### 11.2. Imágenes de productos

Las imágenes de productos se almacenan en la carpeta `media/` del proyecto y no directamente en las tablas de MySQL.

Para conservar las imágenes al trasladar una instalación a otro equipo, se debe copiar también la carpeta `media/`, además de realizar el respaldo correspondiente de la base de datos.

Si se instala el sistema desde cero y no existen imágenes anteriores, la carpeta puede comenzar vacía.

---

## 12. EJECUCIÓN LOCAL DE LA APLICACIÓN

Una vez completados los pasos anteriores, iniciar el servidor:

```powershell
python manage.py runserver
```

Abrir el navegador y acceder a:

```text
http://127.0.0.1:8000/
```

Iniciar sesión utilizando las credenciales de la cuenta Administradora creada durante la configuración inicial.

El servidor se detiene utilizando:

```text
Ctrl + C
```

### 12.1. Inicio habitual del sistema

Después de completar la instalación inicial, para volver a utilizar el sistema basta con:

1. Iniciar MySQL Server.
2. Abrir una terminal en la carpeta del proyecto.
3. Activar el entorno virtual.
4. Ejecutar el servidor Django.

Comandos:

```powershell
.\.venv\Scripts\Activate.ps1
python manage.py runserver
```

No es necesario repetir la instalación de dependencias, las migraciones, la creación de usuarios ni la carga de datos de demostración en cada inicio.

---

## 13. PRUEBAS DE FUNCIONAMIENTO Y DEMOSTRACIÓN

Una vez iniciada la aplicación, se recomienda comprobar las siguientes funcionalidades.

### 13.1. Autenticación y permisos

- Iniciar sesión con la cuenta Administradora.
- Comprobar el acceso al panel principal.
- Verificar las funcionalidades disponibles según el rol.
- Comprobar que las restricciones de permisos impidan acceder a operaciones no autorizadas.
- Verificar el comportamiento del bloqueo temporal después de varios intentos fallidos de autenticación.

### 13.2. Gestión de inventario

- Consultar el listado de productos.
- Registrar un producto nuevo.
- Modificar sus datos.
- Consultar categorías y marcas.
- Registrar entradas de stock.
- Registrar salidas de stock.
- Realizar ajustes de existencias.
- Consultar el historial de movimientos.
- Comprobar el comportamiento de las alertas de stock bajo.

Se recomienda realizar las pruebas utilizando productos ficticios y cantidades controladas.

### 13.3. Pruebas de notificaciones

Con las variables SMTP configuradas:

- Comprobar que la cuenta de correo remitente esté correctamente configurada.
- Realizar una operación que permita generar una condición de stock bajo.
- Comprobar que se active el mecanismo de notificación implementado.
- Revisar la bandeja de entrada del correo destinatario.
- Revisar la carpeta de spam si el mensaje no aparece.

La recepción del correo depende de la conectividad, las credenciales SMTP y las condiciones definidas por el sistema para generar las alertas.

### 13.4. Pruebas de la API de inventario

La API permite realizar consultas externas a los datos de inventario mediante los mecanismos de autenticación implementados.

Para probarla:

1. Revisar `inventario/api.py` y `config/urls.py` para identificar las rutas exactas disponibles.
2. Iniciar el servidor Django.
3. Utilizar Postman, Insomnia o una herramienta equivalente.
4. Configurar una solicitud HTTP GET hacia el endpoint correspondiente.
5. Configurar el encabezado de autenticación cuando se utilice el token:

```http
Authorization: Bearer TOKEN_CONFIGURADO
```

6. Enviar la solicitud.
7. Comprobar el código de respuesta y el contenido JSON.
8. Repetir la prueba sin token o con un token incorrecto para verificar el rechazo de solicitudes no autorizadas.

La API v1 implementa consultas de solo lectura y permite controlar la cantidad de resultados mediante paginación.

No deben utilizarse solicitudes POST, PUT o DELETE para modificar inventario a través de una API que está diseñada como interfaz de consulta.

---

## 14. DEMOSTRACIÓN EN UNA RED LOCAL

Por defecto, el servidor de desarrollo de Django escucha en `127.0.0.1`, por lo que la aplicación solamente es accesible desde el mismo equipo.

Si durante una demostración presencial se necesita acceder desde otro dispositivo conectado a la misma red local, se puede iniciar el servidor mediante:

```powershell
python manage.py runserver 0.0.0.0:8000
```

Después, identificar la dirección IPv4 del equipo:

```powershell
ipconfig
```

Buscar la dirección IPv4 del adaptador de red que se esté utilizando.

### 14.1. Configuración de ALLOWED_HOSTS

Antes de acceder desde otro dispositivo, abrir el archivo `.env` y agregar la dirección IPv4 del equipo a `ALLOWED_HOSTS`.

Por ejemplo, si la dirección IPv4 del computador es `192.168.1.20`:

```ini
ALLOWED_HOSTS=127.0.0.1,localhost,192.168.1.20
```

Guardar el archivo y reiniciar el servidor Django para que cargue la nueva configuración.

Desde otro dispositivo conectado a la misma red, acceder mediante:

```text
http://192.168.1.20:8000/
```

**Consideraciones:**

- El equipo que ejecuta Django y los dispositivos de prueba deben estar conectados a la misma red.
- Puede ser necesario permitir el acceso al puerto 8000 en el Firewall de Windows.
- La configuración `ALLOWED_HOSTS` debe admitir la dirección IP utilizada para acceder.
- Si cambia la dirección IP del computador, será necesario actualizar `.env`.
- Esta modalidad está destinada exclusivamente a demostraciones y pruebas en una red local de confianza.
- No se debe exponer el servidor de desarrollo directamente a Internet.

---

## 15. RESPALDO Y TRASLADO DE LA INSTALACIÓN

Para conservar el estado del sistema y trasladarlo a otro equipo, se recomienda respaldar:

- La base de datos `rg_beauty`.
- La carpeta `media/`, que contiene las imágenes de productos.
- Los archivos de configuración necesarios para reconstruir el entorno.

Un respaldo de la base de datos puede realizarse mediante:

```powershell
mysqldump -u root -p rg_beauty > respaldo_rg_beauty.sql
```

Para restaurarlo en otro equipo, primero crear la base de datos correspondiente y luego importar el respaldo:

```powershell
mysql -u root -p rg_beauty < respaldo_rg_beauty.sql
```

Las credenciales del archivo `.env` deben configurarse nuevamente en el equipo de destino. No se recomienda trasladar archivos de credenciales personales mediante repositorios públicos.

**Importante:** este procedimiento corresponde a trasladar una instalación existente con sus datos. Para una instalación nueva se debe utilizar el procedimiento de creación de base de datos y aplicación de migraciones descrito en las secciones anteriores.

---

## 16. SOLUCIÓN DE PROBLEMAS FRECUENTES

| Problema | Posible solución |
|---|---|
| Python no es reconocido | Comprobar su instalación y la variable PATH. |
| No se puede activar `.venv` | Verificar la ruta o utilizar CMD. |
| Error al instalar dependencias | Comprobar conexión a Internet, versión de Python y compatibilidad de los paquetes. |
| Error al instalar `mysqlclient` | Comprobar la compatibilidad del controlador con Python y los componentes de compilación necesarios. |
| Error de conexión con MySQL | Verificar que MySQL Server esté iniciado y que las credenciales sean correctas. |
| Base de datos inexistente | Crear `rg_beauty` antes de ejecutar las migraciones. |
| Error al ejecutar `migrate` | Comprobar la conexión, las dependencias y las migraciones disponibles. |
| Error de autenticación | Revisar las credenciales y la existencia de la cuenta Administradora. |
| Error al ejecutar `setup_inventory` | Comprobar que las migraciones se hayan aplicado correctamente. |
| Imágenes no disponibles | Comprobar la carpeta `media/` y la configuración de archivos multimedia. |
| Notificaciones no recibidas | Revisar SMTP, contraseña de aplicación, destinatario y registros de errores. |
| API devuelve 401 o 403 | Revisar el método de autenticación, token y permisos. |
| Error de acceso desde otro dispositivo | Comprobar IP, firewall y `ALLOWED_HOSTS`. |
| Archivos estáticos no actualizados | Ejecutar nuevamente `collectstatic`. |
| Cuenta bloqueada por intentos fallidos | Esperar el período de bloqueo configurado por Django Axes antes de volver a intentar el acceso. |

Para obtener información adicional sobre los errores, revisar la salida de la terminal donde se ejecuta Django.

---

## 17. SEGURIDAD Y CONSIDERACIONES FINALES

La instalación local debe mantener las credenciales fuera del repositorio y utilizar valores adecuados para cada equipo.

Se recomienda:

- No publicar el archivo `.env`.
- No compartir tokens ni contraseñas.
- Mantener `DEBUG=True` exclusivamente durante el desarrollo local.
- Utilizar contraseñas seguras para las cuentas del sistema.
- Evitar exponer el servidor de desarrollo fuera de una red de pruebas.
- Realizar respaldos de la base de datos y de las imágenes.
- Verificar las dependencias antes de actualizar el proyecto.
- Mantener MySQL protegido mediante credenciales propias de cada instalación.
- No utilizar credenciales de demostración como contraseñas definitivas.

La instalación se considera preparada cuando:

- Las dependencias se instalan correctamente.
- MySQL está iniciado y la base de datos `rg_beauty` existe.
- Las migraciones se aplican sin errores.
- Se configura correctamente la cuenta Administradora.
- El servidor inicia correctamente.
- La aplicación permite autenticarse y consultar las funcionalidades principales del inventario.

Las pruebas de correo electrónico y API deben verificarse de manera independiente para confirmar que sus respectivos servicios están operativos.