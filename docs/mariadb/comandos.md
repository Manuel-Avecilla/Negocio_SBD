# Comandos y configuración: MariaDB

Esta página reúne los comandos, variables de entorno y accesos que afectan a **MariaDB local** dentro del proyecto. La explicación del motor, su despliegue individual con Dockerfile y su informe analítico están en [`mariadb.md`](mariadb.md).

> [!NOTE]
> La instancia de MariaDB en AWS RDS tiene su propia documentación en [`../rds-mariadb/comandos.md`](../rds-mariadb/comandos.md).

---

## 1. Servicio local

| Servicio  | Contenedor                     | Imagen            | Puerto host → contenedor | Uso                                    |
|-----------|--------------------------------|-------------------|--------------------------|----------------------------------------|
| `mariadb` | `contenedor-smartruta-mariadb` | `mariadb:latest`  | `3307 → 3306`            | Tendencias, meteorología e incidencias |

- Red Docker: `app-net`.
- Volumen persistente: `mariadb_data`, montado en `/var/lib/mysql`.
- Puerto que debe estar libre en el host: `3307`.

> [!NOTE]
> MariaDB escucha internamente en el puerto `3306`. El puerto `3307` solo se expone en el host para evitar colisiones con MySQL.

---

## 2. Variables de entorno

Se definen en `Docker/.env`:

| Variable                  | Descripción                                                        |
|---------------------------|--------------------------------------------------------------------|
| `SHARED_DB_USER`          | Usuario común de MySQL, PostgreSQL, MariaDB y usuario maestro RDS  |
| `SHARED_DB_PASSWORD`      | Contraseña del usuario común y contraseña maestra RDS              |
| `SHARED_DB_ROOT`          | Usuario root de referencia para los motores locales                |
| `SHARED_DB_ROOT_PASSWORD` | Contraseña root usada por MySQL y MariaDB en Docker Compose        |
| `MARIADB_DB_NAME`         | Nombre de la base de datos MariaDB local                           |

---

## 3. Despliegue con Docker Compose

Desde el directorio `Docker/`:

```bash
# Levantar solo MariaDB
docker compose up -d --build mariadb

# Comprobar el estado
docker compose ps

# Ver logs
docker compose logs -f mariadb
```

Para detener los contenedores conservando los datos:

```bash
docker compose down
```

> [!WARNING]
> `docker compose down -v` elimina también los volúmenes y, por tanto, todos los datos.

---

## 4. Pipeline local

Los siguientes comandos se ejecutan desde `python/` con el entorno virtual activado y el contenedor de MariaDB en marcha.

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

El informe de MariaDB es `mariadb.json` y contiene las tendencias temporales, las condiciones meteorológicas y las incidencias.

---

## 5. Acceso desde DbGate

**URL:** [http://localhost:8080](http://localhost:8080)

| Conexión | Servidor         | Usuario          | Observaciones                     |
|----------|------------------|------------------|-----------------------------------|
| MariaDB  | `mariadb:3306`   | `SHARED_DB_USER` | Base creada con `MARIADB_DB_NAME` |

Las conexiones locales no fijan una base de datos concreta en el compose; DbGate muestra las bases disponibles en cada servidor.

> [!NOTE]
> Las conexiones se definen por variables de entorno en `docker-compose.yml`, por lo que no se pueden editar desde la interfaz. Para modificarlas, cambia el compose y reinicia el servicio.
