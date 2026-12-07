# Comandos y configuración: Amazon DynamoDB

Esta página reúne los requisitos, variables de entorno y comandos del flujo de **Amazon DynamoDB**. El modelo de tablas, claves e índices está descrito en [`dynamodb.md`](dynamodb.md).

---

## 1. Requisitos de AWS

- Permisos sobre DynamoDB para crear y describir tablas, activar TTL, listar tablas y operar con ítems (`BatchWriteItem`, `GetItem`, `UpdateItem`, `DeleteItem`, `Scan`, `Query` y `ExecuteStatement` para PartiQL).
- Credenciales de AWS válidas: access key, secret key y, si son temporales, session token.
- Región de AWS configurada en `AWS_REGION`.
- Docker disponible para levantar el visor `dynamodb-admin`.

No es necesaria una instancia local de DynamoDB: se usa el servicio administrado de AWS.

---

## 2. Variables de entorno

Toda la configuración se lee desde `Docker/.env`.

| Variable                 | Descripción                                                                        |
|--------------------------|------------------------------------------------------------------------------------|
| `AWS_ACCESS_KEY`         | Access key de AWS                                                                  |
| `AWS_SECRET_KEY`         | Secret key de AWS                                                                  |
| `AWS_SESSION_TOKEN`      | Token de sesión para credenciales temporales; puede quedar vacío                   |
| `AWS_REGION`             | Región de AWS, por ejemplo `us-east-1`                                             |
| `AWS_DYNAMODB_ENDPOINT`  | Endpoint del servicio DynamoDB; `init_DynamoDB.py` lo actualiza y lo usa el visor  |

> [!NOTE]
> `AWS_DYNAMODB_ENDPOINT` puede estar vacío o ser un marcador de posición en `.env`: `init_DynamoDB.py` lo sustituye por el endpoint real de la región configurada.

---

## 3. Inicialización de las tablas

Desde el directorio `python/`, con el entorno virtual activado:

```bash
python aws/DynamoDB/init_DynamoDB.py
```

El script realiza las siguientes operaciones:

1. Crea una sesión de `boto3` con las credenciales y la región de `.env`.
2. Crea las tres tablas si no existen, en modo `PAY_PER_REQUEST` (sin capacidad aprovisionada).
3. Define `MENSAJES_RUTA` sin índices secundarios, `NOTIFICACIONES_USUARIO` con el LSI `LSI_usuario_tipo` y `POSICIONES_TIEMPO_REAL` con el GSI `GSI_usuario_tiempo`.
4. Espera a que cada tabla esté activa mediante el *waiter* `table_exists`.
5. Activa el TTL sobre `expira_en` en las dos tablas que lo usan, si no estaba activado.
6. Guarda el endpoint del cliente en `Docker/.env` como `AWS_DYNAMODB_ENDPOINT`.
7. Recrea el contenedor `dynamodb-admin` con `docker compose up -d --force-recreate --no-deps` para que coja el endpoint y las credenciales actualizados.

> [!NOTE]
> La definición de cada tabla está en `TABLAS_DYNAMODB`. Solo se declaran en `AttributeDefinitions` los atributos que son clave de la tabla, del LSI o del GSI; el resto de atributos son libres.

> [!IMPORTANT]
> El script necesita Docker disponible porque ejecuta un comando `docker compose` desde el directorio `Docker/`. Requiere permisos de AWS para crear tablas, describirlas y modificar su configuración de TTL.

---

## 4. Poblado con datos sintéticos

```bash
python aws/DynamoDB/seed.py
```

Genera 50 ítems por tabla con `Faker` en español (`es_ES`):

| Tabla                    | Registros                    | Detalle                                                             |
|--------------------------|------------------------------|---------------------------------------------------------------------|
| `MENSAJES_RUTA`          | 50                           | Mensajes de chat con texto, emisor y estado `leido`                 |
| `NOTIFICACIONES_USUARIO` | 50                           | Cinco tipos de notificación con TTL de 7 a 30 días                  |
| `POSICIONES_TIEMPO_REAL` | 50 (5 rutas × 10 posiciones) | Latitud, longitud y velocidad, una posición cada 30 s, TTL de 24 h  |

Los ids de ruta (`1`-`60`) y usuario (`1`-`100`) coinciden con los rangos del seed de RDS. Las escrituras se agrupan con `batch_writer` y `overwrite_by_pkeys`, los decimales se guardan como `Decimal` (DynamoDB no admite `float`) y las marcas de tiempo como ISO 8601 UTC. Debe ejecutarse después de `init_DynamoDB.py`.

> [!WARNING]
> El script no vacía las tablas antes de insertar: como las marcas de tiempo son aleatorias, repetirlo crea ítems nuevos. Ejecuta `flushdb.py` antes si quieres partir de cero.

---

## 5. Comprobación de conexión

```bash
python aws/DynamoDB/conexion.py
```

Imprime la respuesta de `list_tables()` con las tablas disponibles en la cuenta y región configuradas.

---

## 6. Suite de pruebas

`pruebas.py` permite lanzar cada prueba por separado o todas en orden. Usa ids deterministas (`999` para ruta y usuario) y tres marcas de tiempo fijas para no colisionar con los datos del seed.

| Comando                                  | Prueba                                                   |
|------------------------------------------|----------------------------------------------------------|
| `python aws/DynamoDB/pruebas.py --1`     | Crea tres registros en cada tabla (`put_item`)           |
| `python aws/DynamoDB/pruebas.py --2`     | Obtiene un registro de cada tabla (`get_item`)           |
| `python aws/DynamoDB/pruebas.py --3`     | Actualiza un registro de cada tabla (`update_item`)      |
| `python aws/DynamoDB/pruebas.py --4`     | Elimina un registro de cada tabla (`delete_item`)        |
| `python aws/DynamoDB/pruebas.py --5`     | Obtiene todos los registros de cada tabla con `scan` paginado |
| `python aws/DynamoDB/pruebas.py --6`     | Filtra con `scan` y usa el GSI en `POSICIONES_TIEMPO_REAL` |
| `python aws/DynamoDB/pruebas.py --7`     | Eliminación condicional; localiza el ítem mediante el GSI |
| `python aws/DynamoDB/pruebas.py --8`     | Combina varios filtros con `Attr` en cada tabla          |
| `python aws/DynamoDB/pruebas.py --9`     | Consultas PartiQL, incluidas las del LSI y el GSI        |
| `python aws/DynamoDB/pruebas.py --todas` | Ejecuta las nueve pruebas del 1 al 9                     |

Ejecútalo desde el directorio `python/`:

```bash
python aws/DynamoDB/pruebas.py --todas
```

> [!IMPORTANT]
> Las pruebas 2 a 7 dependen de los registros que crea la prueba 1; si ejecutas `--todas`, se crean primero. Las pruebas 4 y 7 eliminan registros y la suite no limpia los datos al terminar: usa `flushdb.py` para reiniciar el estado. Sin argumentos, el script ejecuta también todas las pruebas.

---

## 7. Limpieza de datos

```bash
python aws/DynamoDB/flushdb.py
```

Elimina todos los ítems de las tres tablas mediante `scan` y `batch_writer`, pero conserva las tablas, sus índices y la configuración de TTL. Omite las tablas que no existan.

> [!WARNING]
> Esta limpieza es definitiva para los datos. Solo afecta a los ítems: para borrar también las tablas hay que hacerlo desde la consola o la API de AWS.

---

## 8. Orden recomendado del flujo DynamoDB

```bash
# 1. Crear las tablas, los índices y el TTL; actualizar el visor
python aws/DynamoDB/init_DynamoDB.py

# 2. Poblar las tres tablas
python aws/DynamoDB/seed.py

# 3. Comprobar conexión
python aws/DynamoDB/conexion.py

# 4. Ejecutar las pruebas (opcional)
python aws/DynamoDB/pruebas.py --todas

# 5. Generar el informe unificado
python aws/generate_reports.py

# 6. Vaciar los ítems cuando ya no se necesiten (opcional)
python aws/DynamoDB/flushdb.py
```

---

## 9. Acceso desde DynamoDB Admin

**URL:** [http://localhost:8001](http://localhost:8001)

Es el visor web de DynamoDB (`aaronshaf/dynamodb-admin:latest`). Se conecta directamente al servicio de AWS con la región y las credenciales de `Docker/.env`, y usa `DYNAMO_ENDPOINT=${AWS_DYNAMODB_ENDPOINT}`. Muestra las tres tablas, sus índices LSI/GSI y los ítems almacenados.

> [!NOTE]
> No almacena datos localmente: se conecta a la cuenta de AWS usando `AWS_DYNAMODB_ENDPOINT` y las credenciales de `Docker/.env`.

`init_DynamoDB.py` escribe el endpoint real en `.env` y fuerza la recreación de este contenedor, por lo que conviene ejecutarlo antes de abrir el visor. Tras `seed.py`, `pruebas.py` o `flushdb.py`, actualiza la página para ver los cambios.

> [!NOTE]
> A diferencia de DbGate, este visor no necesita un archivo de certificados: la conexión a DynamoDB se realiza con la SDK de AWS sobre HTTPS.

---

## 10. Informe unificado AWS

El informe que combina MariaDB RDS y DynamoDB se genera con `python/aws/generate_reports.py`. Su estructura, filtros y orden de ejecución están documentados en [`../rds-mariadb/comandos.md`](../rds-mariadb/comandos.md#7-informe-unificado-aws).
