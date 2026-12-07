# Despliegue y modelo de datos: MongoDB

Guía del despliegue local de **MongoDB** para SmartRuta y descripción del papel que ocupa dentro del proyecto.

> Comandos, variables de entorno, scripts y acceso desde DbGate: [`comandos.md`](comandos.md).

---

## 1. Rol dentro del proyecto

MongoDB se incorpora como base de datos **documental** local para complementar el modelo relacional. Mientras MySQL/PostgreSQL/MariaDB almacenan la información estructurada del sistema, MongoDB permite guardar documentos con una estructura flexible, útil para representar entidades con atributos variables.

En este apartado se trabaja con la colección `estaciones_movilidad`, que encaja con el dominio de SmartRuta (puntos de bici, paradas de bus, estaciones de metro y puntos de carpooling).

---

## 2. Despliegue con Docker Compose

El servicio `mongo` está definido en [`Docker/docker-compose.yml`](../../Docker/docker-compose.yml) y usa la imagen oficial `mongo:latest`.

Configuración relevante:

- Contenedor: `contenedor-smartruta-mongo`
- Puerto host → contenedor: `27017 -> 27017`
- Base de datos inicial: `${MONGO_DB_NAME}`
- Usuario root: `${SHARED_DB_USER}`
- Contraseña root: `${SHARED_DB_PASSWORD}`
- Volumen persistente: `mongo_data` montado en `/data/db`
- Red: `app-net`

Para levantar solo MongoDB desde el directorio `Docker/`:

```bash
docker compose up -d --build mongo
```

---

## 3. Despliegue individual con Docker

Si se quiere arrancar MongoDB de forma aislada (sin Compose), se puede usar la imagen oficial y las mismas variables del proyecto:

```bash
docker volume create mongo_data

docker run -d \
  -p 27017:27017 \
  --name contenedor-smartruta-mongo \
  -e MONGO_INITDB_ROOT_USERNAME=smartruta_user \
  -e MONGO_INITDB_ROOT_PASSWORD=smartruta_user_pass_123 \
  -e MONGO_INITDB_DATABASE=smartruta_db_mongo \
  -v mongo_data:/data/db \
  mongo:latest
```

> [!NOTE]
> En el proyecto se recomienda usar Docker Compose para mantener la misma configuración que el resto de servicios y la conexión preconfigurada de DbGate.

---

## 4. Modelo de datos usado en las pruebas

La colección de trabajo es `estaciones_movilidad`. Cada documento representa una estación o punto de movilidad.

Campos principales utilizados:

| Campo | Tipo | Descripción |
|---|---|---|
| `codigo` | String | Identificador de negocio de la estación (ej. `EST-001`) |
| `nombre` | String | Nombre descriptivo |
| `barrio` | String | Zona o barrio donde se ubica |
| `tipo` | String | Tipo de punto (`bicicleta`, `autobus`, `metro`, `carpooling`) |
| `capacidad` | Number | Capacidad/plazas disponibles |
| `activa` | Boolean | Indica si la estación está operativa |
| `servicios` | Array | Lista de servicios disponibles |
| `valoracion` | Number | Valoración media |
| `observaciones` | String / Null | Comentario opcional; algunos documentos lo tienen a `null` a propósito |
| `ultimo_mantenimiento` | String | Fecha del último mantenimiento; algunos documentos no incluyen este campo a propósito |

Ejemplo de documento:

```json
{
  "codigo": "EST-001",
  "nombre": "Estación Centro Norte",
  "barrio": "Centro",
  "tipo": "bicicleta",
  "capacidad": 20,
  "activa": true,
  "servicios": ["aparcamiento", "carga_electrica", "iluminacion"],
  "valoracion": 4.5,
  "observaciones": "Punto con alta demanda en hora punta",
  "ultimo_mantenimiento": "2026-01-15"
}
```

> [!NOTE]
> La colección incluye documentos con `observaciones: null` y documentos sin el campo `ultimo_mantenimiento` para poder resolver las pruebas que piden filtrar por valores nulos o por ausencia de un atributo.

---

## 5. Scripts Python

Los scripts del apartado Mongo se encuentran en [`python/mongo/`](../../python/mongo/):

- `conexion.py`: comprueba la conexión y muestra la base de datos/colecciones.
- `pruebas_1_20.py`: ejecuta las 20 pruebas del enunciado (una a una o todas).
- `flushdb.py`: elimina los documentos de la colección de pruebas.

La guía de ejecución está en [`comandos.md`](comandos.md).
