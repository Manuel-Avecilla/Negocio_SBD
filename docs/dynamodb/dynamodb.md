# Amazon DynamoDB

**DynamoDB** complementa a MariaDB en RDS: el modelo relacional conserva los datos maestros (usuarios, vehículos, rutas, reservas...), mientras que DynamoDB guarda los datos de alto volumen, escritura continua y vida corta que no necesitan `JOIN`.

Esta página describe el modelo de datos. Los comandos para crear, poblar, probar y vaciar las tablas están en [`comandos.md`](comandos.md).

---

## 1. Rol dentro del proyecto

Se utilizan tres tablas:

| Tabla                    | Clave de partición (HASH) | Clave de ordenación (RANGE) | Índice secundario                  | TTL         | Uso                                        |
|--------------------------|---------------------------|-----------------------------|------------------------------------|-------------|--------------------------------------------|
| `MENSAJES_RUTA`          | `id_ruta` (N)             | `marca_tiempo` (S)          | —                                  | —           | Chat conductor-pasajeros de una ruta       |
| `NOTIFICACIONES_USUARIO` | `id_usuario` (N)          | `marca_tiempo` (S)          | LSI `LSI_usuario_tipo` (por `tipo`) | `expira_en` | Notificaciones push/in-app de cada usuario |
| `POSICIONES_TIEMPO_REAL` | `id_ruta` (N)             | `marca_tiempo` (S)          | GSI `GSI_usuario_tiempo`           | `expira_en` | Posiciones GPS en directo durante una ruta |

Los ids de ruta (`1`-`60`) y usuario (`1`-`100`) usan los mismos rangos que el seed de RDS, por lo que los ítems pueden relacionarse lógicamente con esas tablas.

---

## 2. Características del modelo

- Las tres tablas se crean en modo `PAY_PER_REQUEST` (bajo demanda, sin capacidad que configurar).
- Solo se declaran como `AttributeDefinitions` los atributos que forman parte de una clave; el resto son libres.
- Las marcas de tiempo se guardan como ISO 8601 UTC para que sean ordenables como texto.
- `NOTIFICACIONES_USUARIO` usa un LSI para consultar por tipo dentro de un usuario.
- `POSICIONES_TIEMPO_REAL` usa un GSI para consultar las posiciones de un usuario a lo largo del tiempo.
- Las tablas con TTL usan el atributo `expira_en` para eliminar automáticamente los ítems antiguos.

---

## 3. Relación con RDS

DynamoDB no sustituye a MariaDB en RDS: la complementa. Los datos maestros y las relaciones complejas siguen en RDS, mientras que DynamoDB se encarga de los mensajes, las notificaciones y las posiciones en tiempo real.

El informe unificado de AWS combina ambos orígenes. Consulta [`../rds-mariadb/comandos.md`](../rds-mariadb/comandos.md#7-informe-unificado-aws).

---

## 4. Endpoint

`init_DynamoDB.py` guarda el endpoint del servicio en `Docker/.env` como `AWS_DYNAMODB_ENDPOINT`. Ese valor lo usa el visor `dynamodb-admin` y puede estar vacío o ser un marcador de posición antes de ejecutar la inicialización.
