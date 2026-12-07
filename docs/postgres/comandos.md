# Comandos y configuración: PostgreSQL

Esta página reúne los comandos, variables de entorno y accesos que afectan a **PostgreSQL** dentro del proyecto. La explicación del motor, su despliegue individual con Dockerfile y su informe analítico están en [`postgres.md`](postgres.md).

---

## 1. Servicio local

| Servicio   | Contenedor                      | Imagen        | Puerto host → contenedor | Uso                                   |
|------------|---------------------------------|---------------|--------------------------|---------------------------------------|
| `postgres` | `contenedor-smartruta-postgres` | `postgres:15` | `5432 → 5432`            | Carpooling, usuarios y telemetría GPS |

- Red Docker: `app-net`.
- Volumen persistente: `postgres_data`, montado en `/var/lib/postgresql/data`.
- Puerto que debe estar libre en el host: `5432`.

> [!NOTE]
> Los Dockerfiles no ejecutan los archivos `init.sql`: la creación real de tablas se realiza con `python/init_db.py`.

---

## 2. Variables de entorno

Se definen en `Docker/.env`:

| Variable                  | Descripción                                                        |
|---------------------------|--------------------------------------------------------------------|
| `SHARED_DB_USER`          | Usuario común de MySQL, PostgreSQL, MariaDB y usuario maestro RDS  |
| `SHARED_DB_PASSWORD`      | Contraseña del usuario común y contraseña maestra RDS              |
| `POSTGRES_DB_NAME`        | Nombre de la base de datos PostgreSQL local                        |

---

## 3. Despliegue con Docker Compose

Desde el directorio `Docker/`:

```bash
# Levantar solo PostgreSQL
docker compose up -d --build postgres

# Comprobar el estado
docker compose ps

# Ver logs
docker compose logs -f postgres
```

Para detener los contenedores conservando los datos:

```bash
docker compose down
```

> [!WARNING]
> `docker compose down -v` elimina también los volúmenes y, por tanto, todos los datos.

---

## 4. Pipeline local

Los siguientes comandos se ejecutan desde `python/` con el entorno virtual activado y el contenedor de PostgreSQL en marcha.

### 4.1. Crear las tablas

```bash
python init_db.py
```

Crea las tablas en MySQL, PostgreSQL y MariaDB. Usa `CREATE TABLE IF NOT EXISTS`, por lo que puede ejecutarse de nuevo sin recrear las tablas existentes.

### 4.2. Poblar con datos sintéticos

```bash
python seed.py
```

Genera e inserta datos con `Faker` en las tres bases relacionales locales. Los volúmenes son:

| Tabla                        | Registros |
|------------------------------|-----------|
| `DIRECCIONES`                | 50        |
| `USUARIOS`                   | 100       |
| `VEHICULOS`                  | 40        |
| `RUTAS_CARPOOLING`           | 60        |
| `RESERVAS_CARPOOLING`        | 80        |
| `REGISTROS_GPS`              | 200       |
| `HISTORIAL_DESPLAZAMIENTOS`  | 120       |
| `INCIDENCIAS_TRAFICO`        | 30        |
| `ENCUESTAS_HABITOS`          | 5         |
| `RESPUESTAS_ENCUESTA`        | 50        |
| `REGISTRO_METEOROLOGICO`     | 40        |

> [!WARNING]
> El script no vacía las tablas antes de insertar. Si lo ejecutas varias veces sobre una base ya poblada pueden aparecer duplicados o errores de claves únicas y foráneas.

### 4.3. Generar el informe

```bash
python generate_reports.py
```

Genera los informes en:

```text
json_reports/Date_YYYY_MM_DD_Hour_HH-MM-SS/
```

El informe de PostgreSQL es `postgress.json` y contiene la red de carpooling, las dinámicas de usuarios y la telemetría GPS.

---

## 5. Acceso desde DbGate

**URL:** [http://localhost:8080](http://localhost:8080)

| Conexión   | Servidor          | Usuario          | Observaciones                      |
|------------|-------------------|------------------|------------------------------------|
| PostgreSQL | `postgres:5432`   | `SHARED_DB_USER` | Base creada con `POSTGRES_DB_NAME` |

Las conexiones locales no fijan una base de datos concreta en el compose; DbGate muestra las bases disponibles en cada servidor.

> [!NOTE]
> Las conexiones se definen por variables de entorno en `docker-compose.yml`, por lo que no se pueden editar desde la interfaz. Para modificarlas, cambia el compose y reinicia el servicio.

---

## 6. Relación con Redis

El script `python/redis/script_22.py` lee usuarios desde Redis y los inserta o actualiza en la tabla `USUARIOS_DESDE_REDIS` de PostgreSQL. Consulta [`../redis/comandos.md`](../redis/comandos.md) para ver el flujo completo.
