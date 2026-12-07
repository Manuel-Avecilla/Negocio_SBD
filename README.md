# Negocio_SBD · SmartRuta & Movilidad Sostenible

Sistema integral de bases de datos y analítica para **SmartRuta & Movilidad Sostenible**. El proyecto combina un entorno local con Docker y un entorno AWS, sobre los que se ejecuta un pipeline en Python que crea los esquemas, los puebla con datos sintéticos mediante `Faker` y genera informes analíticos en JSON.

- **Entorno local:** MySQL, PostgreSQL, MariaDB, Redis y MongoDB desplegados con Docker Compose, más un visor web (**DbGate**) con las conexiones preconfiguradas.
- **Entorno AWS:** una instancia **MariaDB en Amazon RDS** y tres tablas en **Amazon DynamoDB**, creadas y gestionadas desde Python con `boto3`, con scripts propios de inicialización, poblado y pruebas.

---

## Bases de datos del proyecto

El proyecto ha ido incorporando motores por etapas. Cada uno tiene su propia carpeta en [`docs/`](docs/) con la documentación del motor y una página de comandos.

| Base de datos              | Entorno | Documentación                                                                                          |
|----------------------------|---------|--------------------------------------------------------------------------------------------------------|
| MariaDB                    | Local   | [Motor](docs/mariadb/mariadb.md) · [Comandos](docs/mariadb/comandos.md)                               |
| MySQL                      | Local   | [Motor](docs/mysql/mysql.md) · [Comandos](docs/mysql/comandos.md)                                     |
| PostgreSQL                 | Local   | [Motor](docs/postgres/postgres.md) · [Comandos](docs/postgres/comandos.md)                             |
| Redis                      | Local   | [Motor](docs/redis/redis.md) · [Comandos](docs/redis/comandos.md)                                     |
| MongoDB                    | Local   | [Motor](docs/mongo/mongo.md) · [Comandos](docs/mongo/comandos.md)                                     |
| MariaDB en AWS RDS         | AWS     | [Arquitectura](docs/rds-mariadb/rds-mariadb.md) · [Comandos](docs/rds-mariadb/comandos.md)             |
| Amazon DynamoDB            | AWS     | [Modelo de datos](docs/dynamodb/dynamodb.md) · [Comandos](docs/dynamodb/comandos.md)                   |

---

## Requisitos previos

- [Docker](https://docs.docker.com/get-docker/) y Docker Compose v2 (`docker compose`).
- Python 3.10 o superior.
- Puertos libres en el host: `3306`, `3307`, `5432`, `6379`, `27017`, `8080` y `8001`.
- Para el flujo AWS:
  - Credenciales válidas de AWS (access key, secret key y, si son temporales, session token).
  - Región configurada en `AWS_REGION`.
  - Permisos sobre RDS y DynamoDB.
  - Security group que permita conexiones TCP al puerto `3306` de la instancia RDS.
- Para las pruebas avanzadas de Redis: soporte de **RediSearch** y **RedisJSON**.

---

## Puesta en marcha rápida

Toda la configuración se centraliza en `Docker/.env`. Los scripts cargan ese archivo automáticamente.

```bash
# 1. Configuración
cd Docker
cp .env.template .env
# Edita .env con tus credenciales y nombres de base de datos

# 2. Servicios locales
docker compose up -d --build

# 3. Entorno Python
cd ../python
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt

# 4. Pipeline local
python init_db.py
python seed.py
python generate_reports.py
```

Dependencias principales de `python/requirements.txt`: `Faker`, `pymysql`, `psycopg2-binary`, `python-dotenv`, `redis`, `boto3`, `mysql-connector-python` y `pymongo`.

Los informes se escriben en:

```text
json_reports/Date_YYYY_MM_DD_Hour_HH-MM-SS/
```

Visores disponibles:

- **DbGate:** [http://localhost:8080](http://localhost:8080). Guarda su configuración en el volumen `dbgate_data`.
- **DynamoDB Admin:** [http://localhost:8001](http://localhost:8001).

> [!IMPORTANT]
> No subas el archivo `Docker/.env` al repositorio. Contiene credenciales.

---

## Estructura del proyecto

```text
Negocio_SBD/
├── Docker/
│   ├── docker-compose.yml
│   ├── .env.template
│   ├── mysql/
│   ├── postgres/
│   ├── mariadb/
│   └── redis/
├── python/
│   ├── init_db.py                 # Creación de tablas en MySQL, PostgreSQL y MariaDB local
│   ├── seed.py                    # Poblado local con Faker
│   ├── generate_reports.py        # Informes locales en JSON
│   ├── requirements.txt
│   ├── redis/
│   │   ├── conexion.py
│   │   ├── flushdb.py
│   │   ├── pruebas_1_20.py
│   │   ├── script_21.py           # MySQL → Redis
│   │   └── script_22.py           # Redis → PostgreSQL
│   ├── mongo/
│   │   ├── conexion.py
│   │   ├── flushdb.py
│   │   └── pruebas_1_20.py
│   └── aws/
│       ├── generate_reports.py    # Informe JSON unificado (RDS + DynamoDB)
│       ├── RDS/
│       │   ├── init_RDS.py
│       │   ├── seed.py
│       │   ├── conexion.py
│       │   └── flushdb.py
│       └── DynamoDB/
│           ├── init_DynamoDB.py
│           ├── seed.py
│           ├── conexion.py
│           ├── pruebas.py
│           └── flushdb.py
├── docs/
│   ├── assets/
│   │   └── diagrama-er.png
│   ├── mariadb/
│   ├── mysql/
│   ├── postgres/
│   ├── redis/
│   ├── mongo/
│   ├── rds-mariadb/
│   └── dynamodb/
├── json_reports/                  # Informes generados (ignorado por Git)
└── README.md
```

---

## Documentación

Cada carpeta de base de datos dentro de `docs/` contiene dos páginas:

- La documentación propia del motor o del modelo de datos.
- `comandos.md`: variables de entorno, comandos de Docker, pipeline, pruebas y acceso desde los visores.

| Base de datos      | Documentación                                                                                          |
|--------------------|--------------------------------------------------------------------------------------------------------|
| MariaDB            | [docs/mariadb/](docs/mariadb/)                                                                         |
| MySQL              | [docs/mysql/](docs/mysql/)                                                                             |
| PostgreSQL         | [docs/postgres/](docs/postgres/)                                                                       |
| Redis              | [docs/redis/](docs/redis/)                                                                             |
| MongoDB            | [docs/mongo/](docs/mongo/)                                                                             |
| MariaDB en AWS RDS | [docs/rds-mariadb/](docs/rds-mariadb/)                                                                 |
| Amazon DynamoDB    | [docs/dynamodb/](docs/dynamodb/)                                                                       |

---

## Diagrama ER

El diagrama cubre únicamente el modelo relacional local.

![Diagrama entidad-relación](docs/assets/diagrama-er.png)
