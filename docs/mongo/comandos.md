# Comandos y configuración: MongoDB

Esta página reúne los comandos, variables de entorno y accesos que afectan a **MongoDB** dentro del proyecto. La descripción del despliegue y del modelo de datos está en [`mongo.md`](mongo.md).

---

## 1. Servicio local

| Servicio | Contenedor                    | Imagen        | Puerto host → contenedor | Uso                         |
|----------|-------------------------------|---------------|--------------------------|-----------------------------|
| `mongo`  | `contenedor-smartruta-mongo`  | `mongo:latest`| `27017 → 27017`          | Pruebas con documentos/colecciones |

- Red Docker: `app-net`.
- Volumen persistente: `mongo_data`, montado en `/data/db`.
- Puerto que debe estar libre en el host: `27017`.

---

## 2. Variables de entorno

MongoDB usa las variables compartidas y su nombre de base de datos en `Docker/.env`:

| Variable | Valor por defecto (plantilla) | Descripción |
|---|---|---|
| `SHARED_DB_USER` | `smartruta_user` | Usuario root de MongoDB |
| `SHARED_DB_PASSWORD` | `smartruta_user_pass_123` | Contraseña root de MongoDB |
| `MONGO_DB_NAME` | `smartruta_db_mongo` | Base de datos inicial / de trabajo |

Los scripts Python cargan estas variables desde `Docker/.env`.

---

## 3. Despliegue con Docker Compose

Desde el directorio `Docker/`:

```bash
# Levantar solo MongoDB
docker compose up -d --build mongo

# Comprobar el estado
docker compose ps

# Ver logs
docker compose logs -f mongo
```

Para detener los contenedores conservando los datos:

```bash
docker compose down
```

> [!WARNING]
> `docker compose down -v` elimina también los volúmenes y, por tanto, todos los datos.

---

## 4. Scripts

Se ejecutan desde `python/` con el entorno virtual activado y el servicio MongoDB levantado.

### 4.1. Comprobar la conexión

```bash
python mongo/conexion.py
```

Comprueba la conexión con `ping`, muestra la base de datos configurada y lista las colecciones existentes.

### 4.2. Pruebas 1-20

El script `pruebas_1_20.py` sigue el mismo formato que las pruebas de DynamoDB: permite ejecutar una prueba concreta o todas en orden.

```bash
# Ejecutar una prueba concreta
python mongo/pruebas_1_20.py --1
python mongo/pruebas_1_20.py --10
python mongo/pruebas_1_20.py --20

# Ejecutar todas las pruebas (1 a 20)
python mongo/pruebas_1_20.py --todas
```

Resumen de pruebas:

| Comando | Descripción |
|---|---|
| `--1` | Insertar un registro en una colección |
| `--2` | Insertar varios registros en una colección |
| `--3` | Actualizar un registro de una colección |
| `--4` | Actualizar varios registros en una colección |
| `--5` | Obtener varios registros por un filtro de un atributo |
| `--6` | Obtener varios registros por un filtro de varios atributos |
| `--7` | Obtener registros sin valores nulos en un atributo |
| `--8` | Obtener registros que no tengan un atributo en concreto |
| `--9` | Obtener registros cuyo valor coincida con una lista |
| `--10` | Obtener registros con atributo numérico superior al especificado |
| `--11` | Obtener registros que cumplan una condición u otra |
| `--12` | Obtener registros que no cumplan una condición |
| `--13` | Eliminar un registro de una colección |
| `--14` | Eliminar varios registros de una colección |
| `--15` | Búsqueda ordenada ascendente |
| `--16` | Búsqueda ordenada descendente |
| `--17` | Búsqueda limitada a 10 registros |
| `--18` | Filtro por expresión regular |
| `--19` | Filtro con operador de tipo Array |
| `--20` | Filtro con operador de tipo Evaluation (no regex) |
| `--todas` | Ejecuta todas las pruebas en orden |

> [!IMPORTANT]
> Las pruebas de consulta, actualización y borrado usan los datos creados por las pruebas 1 y 2. Si lanzas `--todas`, se ejecutan en el orden correcto. Si ejecutas pruebas sueltas, conviene haber ejecutado antes `--1` y `--2`.

> [!NOTE]
> La colección de trabajo es `estaciones_movilidad`. Las pruebas 1 y 2 limpian los documentos de prueba con esos códigos antes de insertarlos para evitar duplicados en ejecuciones repetidas.

### 4.3. Vaciar la colección de pruebas

```bash
python mongo/flushdb.py
```

Elimina los documentos de la colección `estaciones_movilidad` usada por las pruebas.

> [!WARNING]
> Este comando borra los documentos de la colección de pruebas en la base de datos MongoDB configurada. Úsalo solo cuando quieras reiniciar el estado de las pruebas.

---

## 5. Acceso desde DbGate

**URL:** [http://localhost:8080](http://localhost:8080)

| Conexión | Servidor       | Usuario | Contraseña | Observaciones |
|----------|----------------|---------|------------|---------------|
| MongoDB  | `mongo:27017`  | `${SHARED_DB_USER}` | `${SHARED_DB_PASSWORD}` | Conexión preconfigurada en `docker-compose.yml` |

La conexión `mongo` se crea automáticamente a partir de las variables de entorno del servicio `dbgate`.

> [!NOTE]
> Las conexiones se definen por variables de entorno en `docker-compose.yml`, por lo que no se pueden editar desde la interfaz. Para modificarlas, cambia el compose y reinicia el servicio.

---

## 6. Orden recomendado del flujo MongoDB

```bash
# 1. Levantar MongoDB
cd Docker
docker compose up -d --build mongo

# 2. Preparar entorno Python (si no existe)
cd ../python
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Comprobar conexión
python mongo/conexion.py

# 4. Ejecutar las pruebas (una a una o todas)
python mongo/pruebas_1_20.py --todas

# 5. Vaciar la colección de pruebas (opcional)
python mongo/flushdb.py
```
