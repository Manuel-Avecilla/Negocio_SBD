# Comandos y configuración: MariaDB en AWS RDS

Esta página reúne los requisitos, variables de entorno y comandos del flujo de **MariaDB en Amazon RDS**. La arquitectura de la instancia está descrita en [`rds-mariadb.md`](rds-mariadb.md).

---

## 1. Requisitos de AWS

- Cuenta de AWS con permisos para crear, describir, arrancar y detener instancias RDS.
- Credenciales válidas: access key, secret key y, si son temporales, session token.
- Región de AWS configurada en `AWS_REGION`.
- Security group asociado a la instancia que permita conexiones TCP al puerto `3306` desde tu equipo.
- Docker disponible para levantar DbGate y descargar el certificado de RDS.

---

## 2. Variables de entorno

Toda la configuración se lee desde `Docker/.env`.

| Variable                  | Descripción                                                                                   |
|---------------------------|-----------------------------------------------------------------------------------------------|
| `AWS_ACCESS_KEY`          | Access key de AWS                                                                             |
| `AWS_SECRET_KEY`          | Secret key de AWS                                                                             |
| `AWS_SESSION_TOKEN`       | Token de sesión para credenciales temporales; puede quedar vacío                              |
| `AWS_REGION`              | Región de AWS, por ejemplo `us-east-1`                                                        |
| `AWS_RDS_DB_INSTANCE_ID`  | Identificador de la instancia RDS                                                             |
| `AWS_RDS_DB_NAME`         | Base de datos que se crea y utiliza dentro de la instancia RDS                                |
| `AWS_RDS_DB_ENDPOINT`     | Endpoint de la instancia RDS; `init_RDS.py` lo actualiza automáticamente                      |
| `SHARED_DB_USER`          | Usuario maestro de RDS                                                                        |
| `SHARED_DB_PASSWORD`      | Contraseña maestra de RDS                                                                     |

> [!IMPORTANT]
> `init_RDS.py` utiliza `SHARED_DB_USER` y `SHARED_DB_PASSWORD` como credenciales maestras de RDS. Si la instancia ya existe, estos valores deben coincidir con los definidos en el momento de su creación.

---

## 3. Inicialización de la instancia y de las tablas

Desde el directorio `python/`, con el entorno virtual activado:

```bash
python aws/RDS/init_RDS.py
```

El script realiza las siguientes operaciones:

1. Comprueba si la instancia RDS existe.
2. Si no existe, la crea con MariaDB, clase `db.t4g.micro`, 20 GB y acceso público.
3. Si existe pero está detenida, la arranca.
4. Espera a que el estado sea `available`.
5. Crea la base de datos `AWS_RDS_DB_NAME` si no existe.
6. Crea las 11 tablas del esquema con `CREATE TABLE IF NOT EXISTS`.
7. Guarda el endpoint en `Docker/.env` como `AWS_RDS_DB_ENDPOINT`.
8. Ejecuta el servicio `rds-cert` para descargar el bundle de certificados CA de RDS.

> [!NOTE]
> La creación y el arranque de una instancia RDS pueden tardar varios minutos. El script espera hasta 30 minutos mediante polling.

> [!IMPORTANT]
> `init_RDS.py` no crea VPC, subnet group ni security group: utiliza la configuración por defecto de la cuenta de AWS. Debes asegurarte de que la instancia queda accesible por el puerto `3306` desde tu equipo. Además, Docker debe estar disponible porque el script ejecuta `docker compose run` para descargar el certificado de RDS.

### 3.1. Comprobar las instancias RDS

```bash
python aws/RDS/conexion.py
```

Muestra la respuesta de `describe_db_instances()` con las instancias RDS de la cuenta y región configuradas.

---

## 4. Poblado de MariaDB en RDS

```bash
python aws/RDS/seed.py
```

Inserta en MariaDB RDS los mismos volúmenes de datos sintéticos que el poblado local (50 direcciones, 100 usuarios, 40 vehículos, 60 rutas, 80 reservas, 200 registros GPS, 120 desplazamientos, 30 incidencias, 5 encuestas, 50 respuestas y 40 registros meteorológicos), pero utilizando una única conexión y un único `commit` final. Debe ejecutarse después de `init_RDS.py`.

> [!WARNING]
> Al igual que el seed local, este script no limpia las tablas. Repetirlo sobre una base ya poblada puede provocar duplicados o errores de integridad referencial.

---

## 5. Vaciado de la base de datos

```bash
python aws/RDS/flushdb.py
```

Vacía todas las tablas de la base de datos y reinicia los `AUTO_INCREMENT`, conservando el esquema. Desactiva temporalmente las claves foráneas para poder truncar las tablas en cualquier orden.

> [!WARNING]
> Esta limpieza es definitiva para los datos. Úsala si necesitas volver a ejecutar `seed.py` desde cero.

---

## 6. Orden recomendado del flujo RDS

```bash
# 1. Crear/arrancar la instancia, la base de datos y las tablas
python aws/RDS/init_RDS.py

# 2. Poblar MariaDB RDS
python aws/RDS/seed.py

# 3. Generar el informe unificado (RDS + DynamoDB)
python aws/generate_reports.py

# 4. Vaciar si necesitas reiniciar los datos (opcional)
python aws/RDS/flushdb.py
```

---

## 7. Informe unificado AWS

El script `python/aws/generate_reports.py` consulta MariaDB en AWS RDS y las tres tablas de Amazon DynamoDB aplicando filtros en ambos orígenes, y genera **un único archivo JSON**. Sustituye a los antiguos informes independientes de RDS.

### 7.1. Generación

Desde el directorio `python/`, con el entorno virtual activado y ambas bases de datos AWS inicializadas y pobladas:

```bash
python aws/generate_reports.py
```

El resultado se guarda en:

```text
json_reports/Date_YYYY_MM_DD_Hour_HH-MM-SS/AWS_report.json
```

El script es autocontenido: no depende de ningún otro generador de informes y lee toda su configuración desde `Docker/.env`.

### 7.2. Estructura del JSON

| Sección        | Contenido                                                                    |
|----------------|------------------------------------------------------------------------------|
| `metadatos`    | Script generador, fecha de generación, fuentes y nombre del archivo          |
| `aws_rds`      | Tres informes de MariaDB RDS: sostenibilidad, carpooling y desplazamientos   |
| `aws_dynamodb` | Tres informes de DynamoDB: mensajes, notificaciones y posiciones             |
| `errores`      | Lista de secciones que no se pudieron generar                                |

Cada informe incluye su propio bloque `metadatos` con el motor, la tabla o consulta, la fecha, el enfoque analítico y los filtros aplicados.

### 7.3. Filtros aplicados

| Origen   | Consulta / tabla          | Filtro                                                                         |
|----------|---------------------------|--------------------------------------------------------------------------------|
| RDS      | Sostenibilidad            | `modo_transporte IN ('Bicicleta', 'Autobus', 'Carpooling')`                     |
| RDS      | Carpooling                | `estado IN ('Programada', 'En_Curso')`                                          |
| RDS      | Desplazamientos           | `fecha_desplazamiento >= DATE_SUB(CURDATE(), INTERVAL 12 MONTH)`                |
| DynamoDB | `MENSAJES_RUTA`           | `id_ruta` entre 1 y 60 y `leido = False`                                        |
| DynamoDB | `NOTIFICACIONES_USUARIO`  | `leida = False` y `tipo` en `reserva_confirmada` o `recordatorio_salida`        |
| DynamoDB | `POSICIONES_TIEMPO_REAL`  | `velocidad_kmh` entre 20 y 110 e `id_usuario >= 1`                              |

> [!NOTE]
> El flujo de DynamoDB necesario para este informe está documentado en [`../dynamodb/comandos.md`](../dynamodb/comandos.md).

---

## 8. Acceso desde DbGate

**URL:** [http://localhost:8080](http://localhost:8080)

| Conexión | Servidor                   | Usuario          | Observaciones                       |
|----------|----------------------------|------------------|-------------------------------------|
| AWS RDS  | `AWS_RDS_DB_ENDPOINT:3306` | `SHARED_DB_USER` | Base fijada mediante `DATABASE_rds` |

La conexión de AWS RDS utiliza TLS:

- `USE_SSL_rds=1`
- `SSL_CA_FILE_rds=/certs/rds-ca.pem`
- `SSL_REJECT_UNAUTHORIZED_rds=1`

El certificado se obtiene con el servicio `rds-cert` y se monta en DbGate desde el volumen `rds_certs`.

> [!NOTE]
> Las conexiones se definen por variables de entorno en `docker-compose.yml`, por lo que no se pueden editar desde la interfaz. Para modificarlas, cambia el compose y reinicia el servicio.
