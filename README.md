# RG Beauty — Sistema de gestión de inventario

## 1. Descripción del proyecto

RG Beauty es un sistema web desarrollado con Django y MySQL para apoyar la gestión de productos, existencias y movimientos de inventario de una microempresa dedicada a la comercialización de productos y a la prestación de servicios de belleza.

El proyecto forma parte de una solución de gestión más amplia, cuyo propósito es digitalizar y centralizar procesos que actualmente requieren administrar información de manera coordinada entre distintas áreas del negocio.

El repositorio contiene la base del sistema web y el trabajo correspondiente al módulo de inventario. La solución contempla su futura integración con otros módulos, como ventas, reservas, administración de usuarios y gestión de productos y servicios.

Este repositorio está destinado al desarrollo colaborativo. Cada integrante debe poder obtener el código, configurar su propio entorno local, conectarse a una base de datos MySQL y desarrollar su parte sin depender de las credenciales o los archivos locales de otro integrante.

### 1.1. Objetivo general

Desarrollar una aplicación web que permita centralizar y mejorar la administración de productos, existencias y movimientos de inventario de RG Beauty, manteniendo una estructura preparada para su integración con los demás componentes del sistema.

### 1.2. Objetivos específicos

- Organizar la información de los productos y sus categorías.
- Disponer de una estructura de datos para registrar y consultar existencias.
- Representar las entradas, salidas y ajustes mediante movimientos de inventario.
- Mantener un modelo de datos compartido para facilitar la integración entre los integrantes.
- Establecer una base técnica para incorporar validaciones, control de acceso y reglas de negocio.
- Facilitar la colaboración mediante Git y GitHub.

### 1.3. Alcance

El alcance principal de este repositorio corresponde al sistema web y a la estructura del módulo de inventario. El modelo de datos también contempla entidades relacionadas con ventas, reservas, usuarios, clientes, productos y servicios.

La existencia de una tabla, una ruta o una pantalla no implica necesariamente que toda la funcionalidad asociada esté implementada. Las operaciones de negocio, las validaciones y las integraciones deben evaluarse según su estado real de desarrollo.

---

## 2. Tecnologías utilizadas

| Tecnología | Propósito |
|---|---|
| Python 3.14 | Lenguaje de programación utilizado en el entorno de desarrollo actual. |
| Django 5.2 | Framework web para la estructura y lógica de la aplicación. |
| MySQL | Sistema gestor de bases de datos relacional. |
| Django ORM | Mapeo y gestión de las entidades de la base de datos mediante modelos Python. |
| Django Axes | Protección del inicio de sesión mediante limitación de intentos fallidos. |
| HTML | Estructura de las páginas web. |
| CSS | Presentación y estilos de la interfaz. |
| python-dotenv | Lectura de variables de configuración desde el archivo `.env`. |
| WhiteNoise | Gestión y entrega de archivos estáticos. |
| Git | Control de versiones del código fuente. |
| GitHub | Alojamiento del repositorio y colaboración entre integrantes. |
| MySQL Workbench | Herramienta gráfica para administrar la base de datos y consultar información. |

Las versiones instaladas en el entorno local deben contrastarse con `requirements.txt`, que contiene las dependencias Python del proyecto.

---

## 3. Requisitos previos

Antes de instalar el proyecto, cada integrante debe disponer de:

- Python instalado y accesible desde la terminal.
- Git instalado.
- MySQL Server en ejecución.
- Visual Studio Code u otro editor de código.
- Acceso al repositorio de GitHub.
- Un navegador web actualizado.

MySQL Workbench u otro cliente compatible es opcional, pero puede facilitar la creación y administración de la base de datos.

Los comandos de esta documentación están escritos para Símbolo del sistema de Windows (CMD).

### 3.1. Información importante

Cada integrante debe configurar sus propias credenciales locales de MySQL. No se deben compartir contraseñas mediante el repositorio ni copiar el archivo `.env` de otro integrante.

Para trabajar en paralelo, cada integrante puede utilizar una base de datos local independiente con la misma estructura. Si el equipo necesita compartir una única base de datos, debe coordinar el acceso, los permisos y la gestión de cambios antes de conectarse a ella.

---

## 4. Obtener el proyecto

### 4.1. Clonar el repositorio

Desde CMD, ejecutar:

```cmd
git clone https://github.com/skyiwii/Sistema-RG-Beauty.git
cd Sistema-RG-Beauty
```

El repositorio remoto es:

https://github.com/skyiwii/Sistema-RG-Beauty

### 4.2. Crear el entorno virtual

Dentro de la carpeta del proyecto:

```cmd
python -m venv .venv
```

El entorno virtual permite instalar las dependencias del proyecto de manera aislada de las demás instalaciones de Python del equipo.

### 4.3. Activar el entorno virtual

En CMD:

```cmd
.venv\Scripts\activate.bat
```

Una vez activado, la terminal normalmente mostrará `(.venv)` al comienzo de la línea. Si el entorno ya existe, no es necesario volver a crearlo.

### 4.4. Instalar las dependencias

Actualizar pip e instalar las dependencias:

```cmd
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Entre las dependencias se encuentra Django Axes, utilizado para limitar los intentos fallidos de autenticación.

Si la instalación falla, se debe revisar el mensaje de error, la versión de Python y las dependencias especificadas en `requirements.txt`.

---

## 5. Configurar las variables de entorno

### 5.1. Crear el archivo `.env`

El repositorio incluye `.env.example` como plantilla de configuración.

Crear el archivo local ejecutando:

```cmd
copy .env.example .env
notepad .env
```

Si ya existe un `.env`, no es necesario sobrescribirlo. Se deben conservar las credenciales locales existentes y comprobar que sus variables estén correctamente configuradas.

### 5.2. Configurar la conexión a MySQL

Abrir `.env` y adaptar los valores al servidor MySQL local:

```dotenv
DB_NAME=rg_beauty
DB_USER=tu_usuario_mysql
DB_PASSWORD=tu_contrasena_mysql
DB_HOST=127.0.0.1
DB_PORT=3306
```

### 5.3. Variables de configuración

| Variable | Descripción |
|---|---|
| `SECRET_KEY` | Clave secreta utilizada por Django. Debe ser privada y distinta en cada entorno. |
| `DEBUG` | Activa o desactiva el modo de depuración. Para desarrollo local puede utilizarse `True`. |
| `ALLOWED_HOSTS` | Lista de hosts permitidos para atender solicitudes. En desarrollo local se utilizan `127.0.0.1` y `localhost`. |
| `DB_NAME` | Nombre de la base de datos utilizada por Django. |
| `DB_USER` | Usuario de MySQL con permisos sobre la base de datos. |
| `DB_PASSWORD` | Contraseña de ese usuario. |
| `DB_HOST` | Dirección del servidor MySQL. |
| `DB_PORT` | Puerto de conexión de MySQL; habitualmente es `3306`. |
| `INVENTORY_API_TOKEN` | Token opcional para la autenticación de servicios externos que consulten la API de inventario. |
| `LOW_STOCK_NOTIFICATION_EMAIL` | Opcional. Dirección que recibe avisos cuando el stock cruza desde más de 5 unidades a 5 o menos. Si queda vacía, los avisos por correo están desactivados. |
| `EMAIL_HOST` | Opcional. Servidor SMTP; Gmail (`smtp.gmail.com`) es el predeterminado. |
| `EMAIL_PORT` | Opcional. Puerto SMTP; `587` es el predeterminado. |
| `EMAIL_HOST_USER` | Opcional. Cuenta autenticada en el servidor SMTP. |
| `EMAIL_HOST_PASSWORD` | Opcional. Contraseña o clave de aplicación SMTP. |
| `EMAIL_USE_TLS` | Opcional. Usar TLS en la conexión SMTP (`True` por defecto). |
| `EMAIL_TIMEOUT` | Opcional. Tiempo máximo de espera de conexión SMTP, en segundos. |
| `DEFAULT_FROM_EMAIL` | Opcional. Dirección remitente mostrada en la alerta; por defecto usa `EMAIL_HOST_USER`. |

Los valores del ejemplo son orientativos. Cada integrante debe reemplazarlos por sus credenciales reales.

Las alertas por correo son opcionales: si `LOW_STOCK_NOTIFICATION_EMAIL` queda vacío en `.env`, la función se desactiva y no es necesario completar los demás campos de correo.

Para activarlas con Gmail, indicar el destinatario, la cuenta emisora en `EMAIL_HOST_USER`, su clave de aplicación en `EMAIL_HOST_PASSWORD` y, opcionalmente, `DEFAULT_FROM_EMAIL`. El servidor `smtp.gmail.com`, puerto `587` y TLS ya son los valores predeterminados.

Google exige tener activada la verificación en dos pasos para generar una clave de aplicación; no se debe utilizar la contraseña normal de Gmail ni subir estas credenciales al repositorio.

El aviso se genera al bajar el stock de más de 5 unidades a 5 o menos, y no se repite por cada movimiento posterior mientras siga bajo. Si el correo falla, el movimiento de inventario se conserva y la aplicación muestra una advertencia.

**Seguridad:** `.env` contiene información local y sensible. No debe subirse a GitHub. El archivo `.gitignore` debe continuar excluyéndolo, junto con `.venv/`.

Si se modifican las variables de entorno mientras el servidor está en ejecución, se recomienda reiniciar el proceso para que la aplicación vuelva a cargar la configuración.

---

## 6. Base de datos y modelo de datos

### 6.1. Archivos SQL disponibles

El directorio `database/` contiene archivos relacionados con la estructura de la base de datos y etapas anteriores del desarrollo.

| Archivo | Propósito | Uso |
|---|---|---|
| `database/esquema_negocio_rg_beauty.sql` | Esquema de las tablas de negocio de RG Beauty. | Referencia de la estructura de datos utilizada durante etapas iniciales. |
| `database/Base_De_Datos_RG_Beauty.sql` | Volcado SQL original de la base de datos. | Archivo histórico de referencia; no forma parte del procedimiento normal de instalación. |

**Importante:** los archivos SQL no son necesarios para instalar una copia nueva del sistema. La estructura de la base de datos se genera mediante las migraciones de Django.

No se deben importar estos archivos SQL durante una instalación normal, ya que pueden contener definiciones de tablas anteriores o instrucciones que no corresponden al estado actual del proyecto.

### 6.2. Entidades del modelo de negocio

El esquema de negocio utilizado durante las etapas iniciales contiene 31 tablas y contempla las siguientes áreas:

**Productos y catálogo**

- `producto`
- `categoria_producto`
- `marca`
- `producto_imagen`
- `producto_precio`
- `favorito`

**Inventario y movimientos**

- `inventario`
- `stock`
- `movimiento_inventario`
- `detalle_movimiento`
- `tipo_movimiento`

**Ventas y pagos**

- `venta`
- `detalle_venta`
- `estado_venta`
- `metodo_pago`

**Clientes y datos personales**

- `cliente`
- `persona`
- `direccion`
- `comuna`
- `region`

**Servicios y reservas**

- `servicio`
- `categoria_servicio`
- `reserva`
- `estado_reserva`
- `horario`
- `horario_usuario`

**Autenticación y autorización**

- Usuarios: modelo de autenticación de Django.
- Roles: grupos de Django.
- Permisos: permisos estándar y personalizados de Django.
- Nombre, apellidos y correo del equipo se guardan directamente en la cuenta Django.
- `persona` se conserva como tabla de datos de clientes y direcciones; ya no se usa como perfil de las cuentas del equipo.

El modelo SQL histórico contiene referencias a estructuras heredadas de usuarios y roles. Las migraciones `0007_use_django_accounts` y `0008_account_access_history` corresponden a la transición hacia el sistema de cuentas de Django y la conservación de los datos de personas utilizados por clientes y direcciones.

Los nombres anteriores describen las entidades del modelo SQL histórico. No implican que todos los formularios, operaciones CRUD, servicios o procesos asociados estén terminados en Django.

### 6.3. Crear la base de datos

Para preparar una instalación nueva:

1. Comprobar que MySQL Server esté iniciado.
2. Abrir MySQL Workbench o conectarse a MySQL desde una terminal.
3. Crear una base de datos vacía llamada `rg_beauty`.
4. Comprobar que la base de datos se haya creado correctamente.
5. Verificar que las credenciales configuradas en `.env` correspondan a esa base de datos.

También se puede crear desde una terminal de MySQL:

```sql
CREATE DATABASE rg_beauty
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

La base de datos debe estar vacía antes de aplicar las migraciones en una instalación nueva.

**No es necesario importar manualmente un archivo SQL.** Django utiliza su sistema de migraciones para crear las tablas necesarias a partir de las aplicaciones y modelos registrados en el proyecto.

Si se utiliza un nombre de base de datos diferente, se debe configurar el mismo nombre en `DB_NAME` dentro del archivo `.env`.

### 6.4. Tablas y migraciones de Django

Django utiliza su sistema de migraciones para administrar la estructura de la base de datos.

Las migraciones permiten registrar y aplicar cambios en los modelos, crear tablas, establecer relaciones y modificar estructuras existentes sin tener que ejecutar manualmente un esquema SQL completo.

El comando:

```cmd
python manage.py migrate
```

aplica las migraciones pendientes de las aplicaciones registradas en el proyecto.

En una instalación nueva, este procedimiento crea las tablas internas de Django y las tablas correspondientes a las aplicaciones del sistema.

Para consultar el estado de las migraciones:

```cmd
python manage.py showmigrations
```

### 6.5. Consideraciones sobre la base de datos

El proyecto utiliza Django ORM para interactuar con los datos mediante modelos Python, en lugar de depender de consultas SQL escritas directamente para cada operación.

Los cambios estructurales realizados en los modelos deben acompañarse de las migraciones correspondientes. De esta manera, las instalaciones nuevas y las bases de datos existentes pueden actualizarse mediante el mismo mecanismo.

Cuando se reciban actualizaciones del repositorio que incorporen nuevas migraciones, ejecutar:

```cmd
python manage.py migrate
```

No se deben eliminar migraciones existentes para solucionar errores de instalación sin revisar previamente su impacto en la base de datos.

Antes de aplicar cambios estructurales sobre una base de datos con información importante, se recomienda realizar una copia de seguridad.

Las imágenes de productos se guardan como archivos bajo `MEDIA_ROOT` (por defecto, la carpeta `media/` del proyecto); la base de datos conserva la ruta en `producto_imagen`. En una instalación desplegada, el responsable técnico debe configurar el servidor para servir y respaldar también esa carpeta.

---

## 7. Verificar la instalación y ejecutar el sistema

Después de configurar `.env`, instalar las dependencias y crear la base de datos vacía, ejecutar las siguientes comprobaciones desde la carpeta que contiene `manage.py`.

### 7.1. Comprobar la configuración de Django

```cmd
python manage.py check
```

Este comando revisa aspectos de la configuración de Django. Un resultado satisfactorio no garantiza por sí solo que todas las funciones de negocio estén implementadas.

### 7.2. Aplicar las migraciones

Ejecutar:

```cmd
python manage.py migrate
```

Este comando crea las tablas necesarias y aplica las migraciones pendientes del proyecto.

Para comprobar su estado:

```cmd
python manage.py showmigrations
```

### 7.3. Comprobar la conexión a MySQL

```cmd
python manage.py shell -c "from django.db import connection; connection.ensure_connection(); print('Conexión a MySQL correcta')"
```

Si aparece un error, revisar:

- Que MySQL Server esté iniciado.
- Que el nombre de la base de datos exista.
- Que las credenciales de `.env` sean correctas.
- Que el usuario tenga permisos suficientes.
- Que el host y el puerto coincidan con la configuración local.

### 7.4. Preparación inicial de cuentas

En una instalación nueva, el personal técnico debe ejecutar una sola vez:

```cmd
python manage.py setup_inventory
```

El comando prepara los roles Administradora y Asistenta, configura los elementos iniciales del inventario y solicita por terminal los datos necesarios para crear la cuenta Administradora inicial cuando todavía no existe una cuenta activa.

Durante el procedimiento se solicitan los datos de acceso correspondientes.

**Guardar las credenciales generadas**, ya que serán necesarias para iniciar sesión en la aplicación.

El comando puede ejecutarse nuevamente sin duplicar la cuenta Administradora activa ni los datos iniciales, de acuerdo con su implementación.

No es necesario ejecutar este procedimiento en el uso diario del sistema una vez completada la instalación inicial.

La cuenta Administradora permite acceder a las funcionalidades correspondientes a su rol y administrar el sistema según los permisos definidos. Esta cuenta es independiente de la cuenta de superusuario técnico de Django Admin.

Para preparar una demostración con datos de catálogo, se puede ejecutar:

```cmd
python manage.py cargar_datos_ejemplo
```

Este comando agrega categorías, marcas y productos de ejemplo para probar las funcionalidades del módulo de inventario. La carga es opcional y puede repetirse sin duplicar los registros preparados por el comando.

La clienta recibe sus credenciales y utiliza la aplicación normalmente; no necesita ejecutar comandos ni acceder a `/admin/`.

Desde **Equipo y permisos** puede crear cuentas, asignar los roles Administradora o Asistenta y desactivarlas.

Las asistentes pueden consultar el catálogo y las existencias y registrar entradas y salidas; no pueden ajustar el inventario, modificar productos ni consultar auditorías. La sección `/admin/` se reserva para mantenimiento técnico autorizado.

### 7.5. Ejecutar el servidor de desarrollo

Como el proyecto utiliza el almacenamiento de manifiesto de WhiteNoise, primero genera o actualiza los archivos estáticos:

```cmd
python manage.py collectstatic --noinput
```

Repite este paso cuando cambien los archivos de `static/`.

Luego ejecuta:

```cmd
python manage.py runserver
```

Si el servidor inicia correctamente, abrir en el navegador:

- Aplicación: http://127.0.0.1:8000/
- Administración técnica de Django: http://127.0.0.1:8000/admin/ (solo para personal técnico autorizado).

La disponibilidad de una ruta depende de las URL y vistas implementadas en la versión actual del proyecto.

Para detener el servidor, presionar `Ctrl + C` en la terminal.

### 7.6. API de consulta de inventario

La API es de solo lectura y usa JSON. Sus endpoints versionados son:

| Método y ruta | Propósito | Parámetros de consulta |
|---|---|---|
| `GET /api/v1/productos/` | Lista productos activos con categoría, marca y precio vigente. | `buscar`, `categoria`, `marca`, `page`, `page_size` |
| `GET /api/v1/productos/<id>/` | Consulta un producto y sus existencias por bodega. | Ninguno |
| `GET /api/v1/inventario/existencias/` | Lista existencias con producto, bodega, cantidad, estado y fecha de actualización. | `estado` (`bajo`, `agotado`, `disponible`), `inventario`, `producto`, `page`, `page_size` |
| `GET /api/v1/inventario/stock-bajo/` | Lista existencias bajo el umbral o agotadas, con detalles de producto. | `page`, `page_size` |

Las listas están paginadas: `page` empieza en 1 y `page_size` acepta valores entre 1 y 100 (predeterminado: 25). Las respuestas incluyen `count`, información de la página y `results`. El endpoint de stock bajo también incluye `threshold`. Los productos e inventarios inactivos no se exponen.

Para consultar se requiere una sesión iniciada y el permiso correspondiente (`inventario.view_producto` o `inventario.view_stock`). Un servicio externo puede autenticarse con un token Bearer compartido.

Para habilitarlo, genera un secreto con:

```cmd
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Guarda el resultado como `INVENTORY_API_TOKEN` en `.env` y envíalo en el encabezado:

```http
Authorization: Bearer <token>
```

Mantén ese token secreto y utiliza HTTPS al exponer el sistema fuera del equipo local. Las respuestas incluyen `Cache-Control: no-store`.

Los errores usan JSON:

- `400`: filtros o paginación inválidos.
- `401`: falta autenticación.
- `403`: la cuenta no tiene permiso.
- `404`: producto o página inexistente.
- `503`: no se puede consultar la base de datos.

Los endpoints no permiten crear, editar ni borrar registros.

Se conserva `GET /api/inventario/stock-bajo/` como ruta de compatibilidad para consumidores existentes. La API y la tabla de alertas de Inicio comparten la misma consulta de existencias; el aviso por correo sigue siendo un envío interno al cruzar el umbral, no una petición HTTP a la propia API.

---

## 8. Estructura del repositorio

La estructura principal del proyecto se organiza de la siguiente manera:

```text
Sistema-RG-Beauty/
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── ...
├── inventario/
│   ├── models.py
│   ├── api.py
│   ├── api_urls.py
│   ├── serializers.py
│   ├── views.py
│   └── ...
├── templates/
│   ├── components/
│   ├── registration/
│   ├── dashboard/
│   └── inventario/
├── static/
│   ├── css/
│   ├── js/
│   └── img/
├── database/
│   ├── Base_De_Datos_RG_Beauty.sql
│   └── esquema_negocio_rg_beauty.sql
├── .env.example
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

Esta representación muestra la organización principal; pueden existir archivos adicionales en las carpetas.

### 8.1. Responsabilidad de las carpetas

| Ruta | Responsabilidad |
|---|---|
| `config/` | Configuración general del proyecto Django, URL principales y otros componentes de configuración. |
| `inventario/` | Aplicación Django correspondiente al módulo de inventario. |
| `inventario/api.py` | Vistas, autenticación y lógica de los endpoints de consulta de la API. |
| `inventario/api_urls.py` | Rutas versionadas de la API de inventario. |
| `inventario/serializers.py` | Conversión de productos y existencias del modelo Django a datos JSON. |
| `templates/` | Plantillas HTML utilizadas para presentar las páginas y componentes de la interfaz. |
| `templates/components/` | Componentes de interfaz reutilizables. |
| `templates/registration/` | Plantillas relacionadas con las vistas de autenticación, según las URL y vistas configuradas. |
| `templates/dashboard/` | Plantillas de la sección principal o panel de la aplicación. |
| `templates/inventario/` | Plantillas correspondientes a las páginas del módulo de inventario. |
| `static/css/` | Hojas de estilo. |
| `static/js/` | Archivos JavaScript estáticos. |
| `static/img/` | Imágenes utilizadas por la interfaz. |
| `database/` | Scripts SQL históricos y documentación relacionada con el modelo de datos. |
| `.env.example` | Plantilla de variables de entorno sin credenciales personales. |
| `requirements.txt` | Dependencias Python necesarias para instalar el proyecto. |
| `manage.py` | Punto de entrada para ejecutar comandos administrativos de Django. |

---

## 9. Funcionalidades y estado del desarrollo

El proyecto está orientado al desarrollo de un sistema de inventario integrado con otras áreas de RG Beauty.

Las funcionalidades contempladas incluyen:

- Panel de inicio con filtros en tiempo real para los gráficos de movimientos y selección de un ranking de productos.
- Gestión y consulta de productos.
- Consulta de existencias y disponibilidad.
- Registro de entradas y salidas.
- Ajustes de inventario.
- Consulta del historial de movimientos.
- Integración de las operaciones de inventario con ventas.
- Administración de usuarios y permisos.
- Integración futura con reservas, servicios y otras áreas del negocio.

Estas funcionalidades representan el alcance previsto, no una certificación de que todas estén terminadas.

El estado de cada funcionalidad debe verificarse en el código, sus vistas, modelos, formularios, servicios y pruebas. Las páginas de referencia o los componentes de interfaz no deben considerarse operaciones completas si todavía no realizan las acciones correspondientes sobre la base de datos.

### 9.1. Criterios para considerar una funcionalidad terminada

Antes de marcar una tarea como completada, comprobar que:

1. La interfaz permite ejecutar la operación requerida.
2. Se aplican las validaciones correspondientes.
3. Los datos se consultan o guardan correctamente en MySQL.
4. Se controlan los errores esperables.
5. Se respetan los permisos definidos para la operación.
6. Se han realizado las pruebas correspondientes.
7. Los cambios están integrados con el resto del proyecto.

---

## 10. Organización del trabajo en equipo

La distribución de tareas debe mantenerse coordinada entre los integrantes para evitar duplicaciones en vistas, modelos, servicios y consultas.

Como propuesta inicial, la división del trabajo puede organizarse de la siguiente manera:

| Área | Responsabilidades propuestas |
|---|---|
| Productos | Listado, registro, edición, consulta y validaciones de productos. |
| Stock | Consulta de existencias, disponibilidad y reglas de actualización del stock. |
| Movimientos | Registro de entradas, salidas y ajustes de inventario. |
| Historial e integración | Consulta de movimientos, pruebas de integración y coordinación con otros módulos. |

Esta distribución es orientativa. Debe adaptarse a los acuerdos del equipo y a las responsabilidades efectivamente asignadas.

### 10.1. Reglas de coordinación

- Revisar los modelos y las migraciones antes de crear o modificar tablas.
- No duplicar entidades que ya existan en el modelo compartido.
- Acordar las relaciones y los nombres de campos antes de implementar funcionalidades dependientes.
- Coordinar cambios que afecten a varias áreas.
- Mantener actualizados los archivos compartidos.
- Documentar las decisiones que puedan afectar la integración.
- Probar las operaciones antes de considerar una tarea terminada.

---

## 11. Flujo de trabajo con Git y GitHub

El repositorio utiliza Git para controlar las versiones y GitHub para compartir los cambios.

Se recomienda que cada integrante trabaje en una rama propia y utilice Pull Requests para integrar modificaciones.

### 11.1. Actualizar la rama principal

Antes de comenzar una tarea:

```cmd
git switch main
git pull origin main
```

Si existen cambios locales sin guardar, resolverlos antes de cambiar de rama o actualizar el repositorio.

### 11.2. Crear una rama de trabajo

Crear una rama descriptiva para la tarea:

```cmd
git switch -c feature/nombre-de-la-tarea
```

Ejemplos:

```cmd
git switch -c feature/gestion-productos
git switch -c feature/consulta-stock
git switch -c feature/movimientos
git switch -c feature/historial
```

Cada ejemplo representa una rama alternativa. No es necesario ejecutarlos todos.

### 11.3. Revisar los cambios

Antes de registrar los archivos:

```cmd
git status
git diff
```

Comprobar que los cambios correspondan a la tarea y que no incluyan archivos locales, credenciales o modificaciones accidentales.

### 11.4. Registrar los cambios

Añadir los archivos necesarios:

```cmd
git add archivo_o_carpeta
```

Crear el commit:

```cmd
git commit -m "Descripción breve del cambio"
```

Los mensajes deben describir el propósito del cambio de forma clara.

### 11.5. Publicar la rama

```cmd
git push -u origin feature/nombre-de-la-tarea
```

Después, crear un Pull Request en GitHub para revisar los cambios antes de incorporarlos a `main`.

### 11.6. Buenas prácticas

- Evitar trabajar directamente sobre `main`.
- Actualizar la rama antes de comenzar tareas nuevas.
- Realizar commits pequeños y relacionados con un propósito concreto.
- No incluir `.env`, `.venv/`, contraseñas ni credenciales.
- No sobrescribir los cambios de otros integrantes sin coordinación.
- Resolver conflictos de Git antes de integrar una rama.
- Revisar el resultado de las pruebas después de integrar cambios.

---

## 12. Seguridad y manejo de información sensible

El proyecto incorpora medidas de seguridad destinadas a proteger las cuentas, controlar el acceso a las funcionalidades y reducir algunos riesgos asociados al uso de la aplicación.

### 12.1. Protección de credenciales

- No subir el archivo `.env`.
- No escribir contraseñas reales en el código fuente ni en el README.
- No compartir credenciales de MySQL mediante commits.
- No publicar tokens de autenticación de la API.
- Utilizar claves de aplicación para los servicios SMTP que lo requieran.
- Limitar los permisos de las cuentas de MySQL según las necesidades de cada entorno.

Django utiliza su sistema de autenticación para gestionar las cuentas y almacenar las contraseñas mediante mecanismos de hash, en lugar de conservarlas como texto plano.

### 12.2. Protección del inicio de sesión

El proyecto utiliza Django Axes para limitar los intentos fallidos de autenticación.

La configuración implementada establece:

| Parámetro | Configuración |
|---|---|
| Límite de intentos fallidos | 5 intentos |
| Tiempo de bloqueo | 15 minutos |
| Identificador de bloqueo | Nombre de usuario |
| Restablecimiento tras autenticación correcta | Activado |
| Respuesta de bloqueo | HTTP 429 |

El bloqueo se aplica a la cuenta asociada al nombre de usuario, evitando que los intentos fallidos de una cuenta provoquen el bloqueo de otras cuentas que utilicen la misma dirección IP.

La funcionalidad fue comprobada mediante intentos de autenticación fallidos, verificación del bloqueo y posterior recuperación del acceso una vez transcurrido el período configurado.

### 12.3. Control de acceso y permisos

El sistema utiliza autenticación y permisos de Django para controlar las operaciones disponibles según el rol de cada cuenta.

Las vistas restringidas verifican los permisos antes de permitir operaciones administrativas o de modificación del inventario.

Las restricciones también se aplican al acceder directamente a las URL, no solamente mediante la visibilidad de los enlaces de navegación.

### 12.4. Protección de formularios y solicitudes

El proyecto utiliza el mecanismo de protección CSRF de Django para los formularios y solicitudes que modifican información.

Las operaciones que requieren autenticación también se encuentran protegidas mediante los mecanismos de control de acceso correspondientes.

### 12.5. Protección de la API

La API de inventario es de consulta y utiliza autenticación mediante sesión o token Bearer, junto con permisos para las operaciones correspondientes.

También incorpora validación de parámetros, límites de paginación y encabezados `Cache-Control: no-store` para evitar el almacenamiento en caché de sus respuestas.

### 12.6. Medidas pendientes para producción

La configuración local utiliza HTTP para facilitar el desarrollo y las pruebas. Antes de desplegar el sistema en un servidor público, se deben configurar medidas adicionales, entre ellas:

- HTTPS mediante un certificado válido.
- Cookies de sesión y CSRF con atributos `Secure`.
- Configuración de HSTS cuando el entorno HTTPS esté correctamente preparado.
- Revisión de `DEBUG` y `ALLOWED_HOSTS`.
- Protección adicional de los secretos y credenciales del entorno de producción.
- Evaluación de políticas de seguridad de contenido y límites de solicitudes.
- Revisión de los mecanismos de rotación y administración de los tokens de la API.

Las medidas descritas corresponden a la implementación y las comprobaciones realizadas durante el desarrollo. No representan una certificación de seguridad, una auditoría profesional ni una garantía de ausencia de vulnerabilidades.

Si una contraseña o credencial se publica accidentalmente, no basta con eliminarla del último commit: se debe cambiar o revocar la credencial afectada y revisar el historial cuando corresponda.

---

## 13. Solución de problemas frecuentes

### 13.1. No se encuentra Python

Verificar la instalación:

```cmd
python --version
```

Si el comando no funciona, revisar que Python esté instalado y disponible en el `PATH`.

### 13.2. No se puede activar el entorno virtual

Comprobar que exista `.venv` y que el comando se ejecute desde la carpeta raíz del proyecto:

```cmd
.venv\Scripts\activate.bat
```

Si no existe el entorno virtual, crearlo nuevamente con:

```cmd
python -m venv .venv
```

### 13.3. No se puede conectar a MySQL

Comprobar el servicio MySQL, el nombre de la base de datos y las variables del archivo `.env`. También se deben verificar los permisos del usuario y el puerto configurado.

### 13.4. Error al aplicar migraciones

Comprobar qué migraciones están aplicadas y revisar el mensaje de error de Django.

En una instalación nueva, verificar que la base de datos esté vacía y que las credenciales de conexión sean correctas.

No se deben borrar tablas ni marcar migraciones como aplicadas para ocultar un error sin entender primero la diferencia entre el estado de la base de datos y el estado de las migraciones.

Tampoco se deben importar archivos SQL históricos sobre una base que ya contiene información.

### 13.5. Error al enviar notificaciones por correo

Comprobar que las variables SMTP estén configuradas correctamente en `.env`.

Si se utiliza Gmail, verificar que la cuenta tenga habilitada la verificación en dos pasos y que se haya generado una clave de aplicación.

Si `LOW_STOCK_NOTIFICATION_EMAIL` está vacío, las notificaciones por correo se encuentran desactivadas.

### 13.6. Error al iniciar sesión o cuenta bloqueada

Si se alcanza el límite de intentos fallidos, Django Axes bloquea temporalmente el acceso a la cuenta.

Con la configuración actual, el bloqueo dura 15 minutos. Una vez transcurrido ese período, se puede intentar iniciar sesión nuevamente.

Si el problema persiste, revisar la configuración de Axes y los registros de autenticación.

### 13.7. El servidor inicia, pero una función no trabaja

Que `runserver` inicie correctamente no garantiza que todas las operaciones estén implementadas. Revisar las URL, las vistas, las plantillas, los modelos, la conexión a la base de datos y las pruebas correspondientes.

---

## 14. Comandos de referencia

Los siguientes comandos son los más utilizados durante el desarrollo.

**Comprobar la versión de Python:**

```cmd
python --version
```

**Instalar dependencias:**

```cmd
python -m pip install -r requirements.txt
```

**Comprobar la configuración de Django:**

```cmd
python manage.py check
```

**Aplicar migraciones de Django:**

```cmd
python manage.py migrate
```

**Consultar el estado de las migraciones:**

```cmd
python manage.py showmigrations
```

**Comprobar la conexión a MySQL:**

```cmd
python manage.py shell -c "from django.db import connection; connection.ensure_connection(); print('Conexión a MySQL correcta')"
```

**Preparar una instalación nueva (después de las migraciones):**

```cmd
python manage.py setup_inventory
```

El comando configura los roles **Administradora** y **Asistenta**, prepara un inventario activo y los tipos de movimiento necesarios y, si aún no existe una Administradora activa, solicita las credenciales para crear la cuenta de la dueña.

Es idempotente para los datos iniciales: volver a ejecutarlo conserva la cuenta Administradora activa y actualiza la configuración base. Debe ejecutarlo el instalador o personal técnico, no la clienta.

**Cargar datos de demostración (opcional):**

```cmd
python manage.py cargar_datos_ejemplo
```

**Ejecutar las pruebas del módulo:**

```cmd
python manage.py test inventario.tests
```

**Actualizar los archivos estáticos:**

```cmd
python manage.py collectstatic --noinput
```

**Iniciar el servidor local:**

```cmd
python manage.py runserver
```

**Consultar el estado de Git:**

```cmd
git status
```

**Consultar las ramas locales:**

```cmd
git branch
```

---

## 15. Consideraciones para continuar el desarrollo

Antes de incorporar nuevas funcionalidades, el equipo debe mantener una referencia común del esquema de datos, los modelos y las responsabilidades de cada módulo.

Los cambios que afecten a la estructura de MySQL deben coordinarse y documentarse. Cuando se modifiquen los modelos Django, se deben generar y conservar las migraciones correspondientes para que los demás integrantes puedan aplicar los cambios mediante `python manage.py migrate`.

La implementación de una funcionalidad debe incluir las validaciones y pruebas necesarias, no solamente los elementos visuales de la interfaz.

Las decisiones sobre integración entre inventario, ventas, reservas y usuarios deben documentarse para evitar inconsistencias en el acceso y actualización de los datos.

**Principio de trabajo:** el código, la base de datos y la documentación deben mantenerse alineados. Ninguna funcionalidad debe darse por terminada únicamente porque exista una pantalla, una tabla o una ruta asociada.

---

## 16. Mantenimiento de esta documentación

El README debe actualizarse cuando se produzcan cambios relevantes en:

- Las dependencias y versiones utilizadas.
- La configuración de entorno.
- Los modelos y las migraciones.
- La estructura del proyecto.
- Los procedimientos de instalación.
- Las responsabilidades de los módulos.
- Las funcionalidades implementadas.
- Los procedimientos de pruebas y despliegue.
- Las medidas de seguridad incorporadas.

La documentación debe describir el estado real del repositorio. Si una instrucción deja de ser válida o una funcionalidad cambia, se debe corregir el README en el mismo ciclo de trabajo en que se incorpora el cambio.

Este documento es la referencia inicial para instalar el proyecto y comprender su organización. Las decisiones técnicas específicas que todavía no estén implementadas deben acordarse y registrarse a medida que avance el desarrollo.

---

## Implementación Integrante 2: CRUD de productos

Se agregó la funcionalidad de productos sobre los modelos y las tablas correspondientes del sistema (`producto`, `categoria_producto`, `marca` y `producto_precio`). Los modelos Django se mantienen sincronizados con la estructura de la base de datos mediante el sistema de migraciones del proyecto.

### Archivos implementados/modificados

- `inventario/models.py`: modelos Django mapeados a las tablas de negocio.
- `inventario/forms.py`: formulario con campos obligatorios, precio no negativo y validación de SKU duplicado.
- `inventario/image_processing.py`: recorte de imágenes en proporción 4:3 usando el zoom y posición elegidos.
- `inventario/models.py`: modelo de imagen principal vinculado a la tabla de negocio `producto_imagen`.
- `inventario/views.py`: listado con búsqueda y filtros, registro, edición, actualización de precio, activación/desactivación y retiro definitivo del catálogo conservando historial y existencias.
- `inventario/urls.py`: rutas para listado, nuevo, editar, cambiar estado y retirar productos del catálogo.
- `inventario/admin.py`: modelos disponibles en el administrador de Django.
- `templates/inventario/productos_lista.html`: catálogo conectado a los productos de la base de datos.
- `templates/inventario/producto_form.html`: formulario real para crear y editar.
- `templates/inventario/producto_detalle.html`: detalle con la imagen del producto junto a la información principal.
- `static/css/inventario/productos.css`: estilos del catálogo, filtros, tabla, mensajes y estados.
- `static/css/inventario/producto_form.css`: estilos del formulario.
- `static/js/inventario/product_image_upload.js`: vista previa ajustable con arrastre y rueda del mouse, tanto al subir como al editar una imagen.

Al retirar definitivamente un producto se oculta del catálogo operativo y se impide reactivarlo o usarlo en nuevos movimientos. El registro del producto se conserva internamente para no perder sus vínculos con ventas, precios, existencias y movimientos históricos.

### Cómo probarlo

1. Configurar las variables `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` y `DB_PORT` en `.env` (no subir ese archivo a Git).
2. Instalar dependencias con `python -m pip install -r requirements.txt`.
3. Crear una base de datos MySQL vacía para la instalación nueva.
4. Ejecutar `python manage.py check`.
5. Ejecutar `python manage.py migrate`.
6. Ejecutar `python manage.py setup_inventory` si todavía no se ha preparado la instalación inicial.
7. Ejecutar `python manage.py runserver`.
8. Iniciar sesión y abrir `/productos/`.
9. Verificar que existan categorías activas y marcas activas para poder registrar un producto.

La conexión a la base real depende de las credenciales configuradas en `.env`.