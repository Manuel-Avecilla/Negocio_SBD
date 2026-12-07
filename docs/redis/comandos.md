# Comandos y configuración: Redis

Esta página reúne los comandos, variables de entorno y accesos que afectan a **Redis** dentro del proyecto. La explicación del despliegue individual con Dockerfile está en [`redis.md`](redis.md).

---

## 1. Servicio local

| Servicio | Contenedor                    | Imagen         | Puerto host → contenedor | Uso                                 |
|----------|-------------------------------|----------------|--------------------------|-------------------------------------|
| `redis`  | `contenedor-smartruta-redis`  | `redis:alpine` | `6379 → 6379`            | Pruebas clave-valor, JSON e índices |

- Red Docker: `app-net`.
- Volumen persistente: `redis_data`, montado en `/data`.
- Puerto que debe estar libre en el host: `6379`.
- Persistencia activada con `--appendonly yes`.

> [!IMPORTANT]
> Las pruebas avanzadas necesitan soporte de **RediSearch** y **RedisJSON** en el servidor Redis.

---

## 2. Variables de entorno

Los scripts `script_21.py` y `script_22.py` permiten sobrescribir la conexión de Redis:

| Variable     | Valor por defecto | Descripción                   |
|--------------|-------------------|-------------------------------|
| `REDIS_HOST` | `localhost`       | Host de Redis                 |
| `REDIS_PORT` | `6379`            | Puerto de Redis               |
| `REDIS_DB`   | `0`               | Base de datos lógica de Redis |

> [!NOTE]
> Redis tiene 16 bases de datos lógicas (`db0` a `db15`). Los scripts de este proyecto usan **`db0`**.

---

## 3. Despliegue con Docker Compose

Desde el directorio `Docker/`:

```bash
# Levantar solo Redis
docker compose up -d --build redis

# Comprobar el estado
docker compose ps

# Ver logs
docker compose logs -f redis
```

Para detener los contenedores conservando los datos:

```bash
docker compose down
```

> [!WARNING]
> `docker compose down -v` elimina también los volúmenes y, por tanto, todos los datos.

---

## 4. Scripts

Se ejecutan desde `python/` con el entorno virtual activado y el servicio Redis levantado.

### 4.1. Comprobar la conexión

```bash
python redis/conexion.py
```

Comprueba que Redis responde en `localhost:6379`.

### 4.2. Pruebas 1-20

Cubren claves-valor, patrones de búsqueda, filtros, estructuras JSON, listas e índices con RediSearch (búsqueda y *group by*).

```bash
python redis/pruebas_1_20.py
```

> [!WARNING]
> El script vacía la base de datos Redis `db0` al comenzar. No lo ejecutes si tienes datos que quieras conservar.

### 4.3. Script 21: MySQL → Redis

Ejecuta en MySQL una consulta SQL con `JOIN` entre `USUARIOS` y `DIRECCIONES` y guarda el resultado en Redis (`db0`):

| Clave                           | Contenido                                                          |
|---------------------------------|--------------------------------------------------------------------|
| `smartruta:mysql:usuario:<id>`  | Un hash por usuario                                                |
| `smartruta:mysql:usuarios:ids`  | Conjunto con los identificadores importados                        |
| `smartruta:mysql:usuarios_json` | Todos los usuarios en un único JSON (RedisJSON si está disponible) |
| `smartruta:mysql:importacion`   | Metadatos de la importación (consulta, total, fecha)               |

Es idempotente: borra la importación anterior antes de escribir. Requiere haber ejecutado antes `init_db.py` y `seed.py`.

```bash
python redis/script_21.py
```

### 4.4. Script 22: Redis → PostgreSQL

Lee de Redis los usuarios que dejó el script 21 (los hashes o, si no existen, el JSON completo) y los inserta o actualiza en la tabla `USUARIOS_DESDE_REDIS` de PostgreSQL, que crea si no existe.

```bash
python redis/script_22.py
```

> [!IMPORTANT]
> Ejecuta el script 21 antes que el 22. Si lanzas las pruebas 1-20 entre ambos, los datos del script 21 se borran de Redis y el 22 no encontrará nada que importar. Consulta también [`../postgres/comandos.md`](../postgres/comandos.md).

### 4.5. Vaciar Redis

Para vaciar manualmente la base de datos `db0`:

```bash
python redis/flushdb.py
```

> [!WARNING]
> Este comando elimina todas las claves de Redis `db0`. Úsalo solo cuando quieras reiniciar las prácticas.

Para comprobar en qué base de datos están las claves tras una ejecución:

```bash
docker exec -it contenedor-smartruta-redis redis-cli INFO keyspace
```

---

## 5. Acceso desde DbGate

**URL:** [http://localhost:8080](http://localhost:8080)

| Conexión | Servidor       | Usuario           | Observaciones      |
|----------|----------------|-------------------|--------------------|
| Redis    | `redis:6379`   | Sin autenticación | Los scripts usan `db0` |

### 5.1. Particularidades de Redis en el visor

- Redis tiene **16 bases de datos lógicas** (`db0` a `db15`) y DbGate las muestra todas, aunque estén vacías. Los scripts de este proyecto usan **`db0`**.
- Haz doble clic en `db0` para abrir el explorador de claves y pulsa **refrescar** tras ejecutar scripts; el visor no se actualiza solo.
- Las claves se agrupan en carpetas según el separador `:` (por ejemplo, `vehiculo:1` aparece dentro de la carpeta `vehiculo`).
- Las claves de tipo RedisJSON (como `smartruta:mysql:usuarios_json`) pueden no mostrarse correctamente en el visor. Compruébalas con `redis-cli`:

```bash
docker exec -it contenedor-smartruta-redis redis-cli JSON.GET smartruta:mysql:usuarios_json
```

> [!NOTE]
> Las conexiones se definen por variables de entorno en `docker-compose.yml`, por lo que no se pueden editar desde la interfaz. Para modificarlas, cambia el compose y reinicia el servicio.
