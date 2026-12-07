# MariaDB en AWS RDS

La instancia de **MariaDB en Amazon RDS** es el entorno relacional del proyecto en AWS. No se define en `docker-compose.yml`: se crea y gestiona desde `python/aws/RDS/init_RDS.py` mediante la API de AWS.

Esta página describe la arquitectura de la instancia. Los comandos y variables necesarios para crearla, poblarla y generar informes están en [`comandos.md`](comandos.md).

---

## 1. Rol dentro del proyecto

RDS mantiene el mismo modelo relacional que las bases locales (usuarios, vehículos, rutas, reservas, desplazamientos, incidencias, encuestas y meteorología) y actúa como origen de datos para el informe unificado de AWS.

DynamoDB complementa a esta instancia guardando mensajes, notificaciones y posiciones en tiempo real. Consulta [`../dynamodb/dynamodb.md`](../dynamodb/dynamodb.md).

---

## 2. Recursos de la instancia

| Recurso                       | Valor / comportamiento                                                     |
|-------------------------------|----------------------------------------------------------------------------|
| Motor                         | MariaDB                                                                    |
| Clase de instancia            | `db.t4g.micro`                                                             |
| Almacenamiento                | 20 GB                                                                      |
| Acceso público                | `PubliclyAccessible=True`                                                  |
| Usuario maestro               | `SHARED_DB_USER`                                                           |
| Contraseña maestra            | `SHARED_DB_PASSWORD`                                                       |
| Base de datos                 | `AWS_RDS_DB_NAME`                                                          |
| Endpoint                      | Se guarda automáticamente en `Docker/.env` como `AWS_RDS_DB_ENDPOINT`      |
| Certificado TLS para DbGate   | Se descarga en el volumen `rds_certs` mediante el servicio `rds-cert`      |

---

## 3. Esquema

`init_RDS.py` crea las 11 tablas del esquema con `CREATE TABLE IF NOT EXISTS`, las mismas que se crean en el entorno local:

`DIRECCIONES`, `USUARIOS`, `VEHICULOS`, `RUTAS_CARPOOLING`, `RESERVAS_CARPOOLING`, `REGISTROS_GPS`, `HISTORIAL_DESPLAZAMIENTOS`, `INCIDENCIAS_TRAFICO`, `ENCUESTAS_HABITOS`, `RESPUESTAS_ENCUESTA` y `REGISTRO_METEOROLOGICO`.

---

## 4. Certificado TLS

El servicio `rds-cert` de Docker Compose descarga el bundle de certificados CA de AWS RDS en el volumen `rds_certs`:

```yaml
rds-cert:
  image: curlimages/curl:latest
  command:
    - curl -fsSL -o /certs/rds-ca.pem https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem
  volumes:
    - rds_certs:/certs
```

DbGate monta ese volumen y usa el certificado para conectarse a RDS por TLS. `init_RDS.py` ejecuta este servicio automáticamente.

---

## 5. Consideraciones

- `init_RDS.py` no crea VPC, subnet group ni security group: utiliza la configuración por defecto de la cuenta de AWS.
- La instancia debe quedar accesible por el puerto `3306` desde tu equipo.
- La creación y el arranque de una instancia RDS pueden tardar varios minutos; el script espera hasta 30 minutos mediante polling.
- Si la instancia ya existe, `SHARED_DB_USER` y `SHARED_DB_PASSWORD` deben coincidir con los valores usados en su creación.
