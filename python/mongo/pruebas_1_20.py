"""
=============================================================================
SMARTRUTA & MOVILIDAD SOSTENIBLE - PRUEBAS MONGODB (pruebas_1_20.py)
=============================================================================

Permite ejecutar las 20 pruebas de forma individual o conjunta mediante CLI:
  python mongo/pruebas_1_20.py --1      -> Insertar un registro en una colección
  python mongo/pruebas_1_20.py --2      -> Insertar varios registros en una colección
  python mongo/pruebas_1_20.py --3      -> Actualizar un registro de una colección
  python mongo/pruebas_1_20.py --4      -> Actualizar varios registros de una colección
  python mongo/pruebas_1_20.py --5      -> Filtro por un atributo
  python mongo/pruebas_1_20.py --6      -> Filtro por varios atributos
  python mongo/pruebas_1_20.py --7      -> Registros sin valores nulos en un atributo
  python mongo/pruebas_1_20.py --8      -> Registros que no tengan un atributo en concreto
  python mongo/pruebas_1_20.py --9      -> Valor que coincida con una lista de valores
  python mongo/pruebas_1_20.py --10     -> Atributo numérico superior al especificado
  python mongo/pruebas_1_20.py --11     -> Registros que cumplan una condición u otra
  python mongo/pruebas_1_20.py --12     -> Registros que no cumplan una condición
  python mongo/pruebas_1_20.py --13     -> Eliminar un registro de una colección
  python mongo/pruebas_1_20.py --14     -> Eliminar varios registros de una colección
  python mongo/pruebas_1_20.py --15     -> Búsqueda ordenada ascendente
  python mongo/pruebas_1_20.py --16     -> Búsqueda ordenada descendente
  python mongo/pruebas_1_20.py --17     -> Búsqueda limitada a 10 registros
  python mongo/pruebas_1_20.py --18     -> Filtro por expresión regular
  python mongo/pruebas_1_20.py --19     -> Filtro con operador de tipo Array
  python mongo/pruebas_1_20.py --20     -> Filtro con operador de tipo Evaluation (no regex)
  python mongo/pruebas_1_20.py --todas  -> Ejecuta todas las pruebas (1 a 20)

Notas:
- Las pruebas de lectura, actualización y borrado usan los datos creados por las
  pruebas 1 y 2. Si ejecutas --todas, se lanzan en orden.
- La colección de trabajo es 'estaciones_movilidad'.
- Los datos son deterministas para facilitar la comprobación manual.
=============================================================================
"""

import argparse
import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

# Cargar .env desde la carpeta Docker/
BASE_DIR = Path(__file__).resolve().parents[2]
DOCKER_DIR = BASE_DIR / "Docker"
ENV_PATH = DOCKER_DIR / ".env"

load_dotenv(ENV_PATH)

# Variables de conexión
MONGO_HOST = "localhost"
MONGO_PORT = 27017
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME")
MONGO_USER = os.getenv("SHARED_DB_USER")
MONGO_PASSWORD = os.getenv("SHARED_DB_PASSWORD")

# Colección usada en todas las pruebas
NOMBRE_COLECCION = "estaciones_movilidad"


def get_database():
    """Crea la conexión y devuelve (cliente, base_de_datos)."""
    client = MongoClient(
        host=MONGO_HOST,
        port=MONGO_PORT,
        username=MONGO_USER,
        password=MONGO_PASSWORD,
        authSource="admin",
    )
    return client, client[MONGO_DB_NAME]


def get_coleccion():
    """Devuelve (cliente, coleccion) para operar en las pruebas."""
    client, db = get_database()
    return client, db[NOMBRE_COLECCION]


def mostrar_documentos(documentos, titulo="Resultados"):
    """Imprime una lista de documentos de forma legible."""
    lista = list(documentos)
    print(f"{titulo}: {len(lista)} documento(s)")
    for doc in lista:
        print(f"  - {doc}")
    return lista


# -------------------------------
# DATOS DE PRUEBA (DETERMINISTAS)
# -------------------------------

DOCUMENTO_PRINCIPAL = {
    "codigo": "EST-001",
    "nombre": "Estación Centro Norte",
    "barrio": "Centro",
    "tipo": "bicicleta",
    "capacidad": 20,
    "activa": True,
    "servicios": ["aparcamiento", "carga_electrica", "iluminacion"],
    "valoracion": 4.5,
    "observaciones": "Punto con alta demanda en hora punta",
    "ultimo_mantenimiento": "2026-01-15",
}

DOCUMENTOS_LOTE = [
    {
        "codigo": "EST-002",
        "nombre": "Estación Parque Sur",
        "barrio": "Sur",
        "tipo": "bicicleta",
        "capacidad": 15,
        "activa": True,
        "servicios": ["aparcamiento", "iluminacion"],
        "valoracion": 4.0,
        "observaciones": None,  # Valor nulo a propósito (prueba 7)
        "ultimo_mantenimiento": "2026-02-10",
    },
    {
        "codigo": "EST-003",
        "nombre": "Parada Bus Alameda",
        "barrio": "Alameda",
        "tipo": "autobus",
        "capacidad": 40,
        "activa": True,
        "servicios": ["marquesina", "iluminacion", "panel_informativo"],
        "valoracion": 3.8,
        "observaciones": "Renovada recientemente",
        # Sin campo 'ultimo_mantenimiento' a propósito (prueba 8)
    },
    {
        "codigo": "EST-004",
        "nombre": "Estación Metro Universidad",
        "barrio": "Campus",
        "tipo": "metro",
        "capacidad": 120,
        "activa": False,
        "servicios": ["ascensor", "iluminacion", "panel_informativo"],
        "valoracion": 4.7,
        "observaciones": None,  # Valor nulo a propósito (prueba 7)
        "ultimo_mantenimiento": "2025-12-01",
    },
    {
        "codigo": "EST-005",
        "nombre": "Punto Carpooling Norte",
        "barrio": "Norte",
        "tipo": "carpooling",
        "capacidad": 10,
        "activa": True,
        "servicios": ["aparcamiento", "vigilancia"],
        "valoracion": 4.2,
        "observaciones": "Zona compartida con parking municipal",
        # Sin campo 'ultimo_mantenimiento' a propósito (prueba 8)
    },
    {
        "codigo": "EST-006",
        "nombre": "Estación Bici Rio",
        "barrio": "Ribera",
        "tipo": "bicicleta",
        "capacidad": 25,
        "activa": True,
        "servicios": ["aparcamiento", "carga_electrica"],
        "valoracion": 3.5,
        "observaciones": "Cerca del carril bici",
        "ultimo_mantenimiento": "2026-03-05",
    },
    {
        "codigo": "EST-007",
        "nombre": "Parada Bus Estación Central",
        "barrio": "Centro",
        "tipo": "autobus",
        "capacidad": 35,
        "activa": True,
        "servicios": ["marquesina", "panel_informativo"],
        "valoracion": 4.1,
        "observaciones": "Conexión con líneas interurbanas",
        "ultimo_mantenimiento": "2026-04-01",
    },
    {
        "codigo": "EST-008",
        "nombre": "Punto Carpooling Sur",
        "barrio": "Sur",
        "tipo": "carpooling",
        "capacidad": 8,
        "activa": False,
        "servicios": ["aparcamiento"],
        "valoracion": 3.0,
        "observaciones": None,  # Valor nulo a propósito (prueba 7)
        "ultimo_mantenimiento": "2025-11-20",
    },
    {
        "codigo": "EST-009",
        "nombre": "Estación Metro Puerto",
        "barrio": "Puerto",
        "tipo": "metro",
        "capacidad": 90,
        "activa": True,
        "servicios": ["ascensor", "iluminacion", "vigilancia"],
        "valoracion": 4.6,
        "observaciones": "Acceso adaptado",
        # Sin campo 'ultimo_mantenimiento' a propósito (prueba 8)
    },
    {
        "codigo": "EST-010",
        "nombre": "Estación Bici Campus",
        "barrio": "Campus",
        "tipo": "bicicleta",
        "capacidad": 30,
        "activa": True,
        "servicios": ["aparcamiento", "carga_electrica", "iluminacion"],
        "valoracion": 4.8,
        "observaciones": "Muy usada por estudiantes",
        "ultimo_mantenimiento": "2026-05-12",
    },
    {
        "codigo": "EST-011",
        "nombre": "Parada Bus Hospital",
        "barrio": "Norte",
        "tipo": "autobus",
        "capacidad": 50,
        "activa": True,
        "servicios": ["marquesina", "iluminacion"],
        "valoracion": 3.9,
        "observaciones": "Parada accesible",
        "ultimo_mantenimiento": "2026-06-01",
    },
    {
        "codigo": "EST-012",
        "nombre": "Estación Bici Mercado",
        "barrio": "Centro",
        "tipo": "bicicleta",
        "capacidad": 12,
        "activa": False,
        "servicios": ["aparcamiento"],
        "valoracion": 2.9,
        "observaciones": "Pendiente de reforma",
        "ultimo_mantenimiento": "2025-09-10",
    },
]


# ================================================================================================
# PRUEBA 1: Insertar un registro en una colección
# ================================================================================================
def prueba_1_insertar_un_registro():
    print("\n" + "=" * 80)
    print("PRUEBA 1: Insertar un registro en una colección")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        # Limpiamos la colección para que la prueba sea reproducible
        coleccion.delete_many({"codigo": DOCUMENTO_PRINCIPAL["codigo"]})

        resultado = coleccion.insert_one(DOCUMENTO_PRINCIPAL.copy())
        print(f"Colección: {NOMBRE_COLECCION}")
        print(f"Documento insertado con _id: {resultado.inserted_id}")

        documento_insertado = coleccion.find_one({"_id": resultado.inserted_id})
        print(f"Documento guardado: {documento_insertado}")
    finally:
        client.close()


# ================================================================================================
# PRUEBA 2: Insertar varios registros en una colección
# ================================================================================================
def prueba_2_insertar_varios_registros():
    print("\n" + "=" * 80)
    print("PRUEBA 2: Insertar varios registros en una colección")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        # Eliminamos posibles restos de ejecuciones anteriores para evitar duplicados
        codigos_lote = [doc["codigo"] for doc in DOCUMENTOS_LOTE]
        coleccion.delete_many({"codigo": {"$in": codigos_lote}})

        resultado = coleccion.insert_many([doc.copy() for doc in DOCUMENTOS_LOTE])
        print(f"Colección: {NOMBRE_COLECCION}")
        print(f"Número de documentos insertados: {len(resultado.inserted_ids)}")
        print(f"IDs insertados: {resultado.inserted_ids}")
    finally:
        client.close()


# ================================================================================================
# PRUEBA 3: Actualizar un registro de una colección
# ================================================================================================
def prueba_3_actualizar_un_registro():
    print("\n" + "=" * 80)
    print("PRUEBA 3: Actualizar un registro de una colección")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        filtro = {"codigo": "EST-001"}
        nuevos_valores = {
            "$set": {
                "capacidad": 22,
                "observaciones": "Capacidad ampliada tras reforma",
            }
        }

        antes = coleccion.find_one(filtro)
        print(f"Antes de actualizar: {antes}")

        resultado = coleccion.update_one(filtro, nuevos_valores)
        print(f"Documentos coincidentes: {resultado.matched_count}")
        print(f"Documentos modificados: {resultado.modified_count}")

        despues = coleccion.find_one(filtro)
        print(f"Después de actualizar: {despues}")
    finally:
        client.close()


# ================================================================================================
# PRUEBA 4: Actualizar varios registros en una colección
# ================================================================================================
def prueba_4_actualizar_varios_registros():
    print("\n" + "=" * 80)
    print("PRUEBA 4: Actualizar varios registros en una colección")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        # Actualizamos todas las estaciones de tipo bicicleta para marcarlas como revisadas
        filtro = {"tipo": "bicicleta"}
        nuevos_valores = {
            "$set": {
                "revisada": True,
                "observaciones_revision": "Revisión general de estaciones de bicicleta",
            }
        }

        antes = list(coleccion.find(filtro, {"_id": 0, "codigo": 1, "tipo": 1, "revisada": 1}))
        print(f"Documentos antes de actualizar ({len(antes)}):")
        for doc in antes:
            print(f"  - {doc}")

        resultado = coleccion.update_many(filtro, nuevos_valores)
        print(f"Documentos coincidentes: {resultado.matched_count}")
        print(f"Documentos modificados: {resultado.modified_count}")

        despues = list(coleccion.find(filtro, {"_id": 0, "codigo": 1, "tipo": 1, "revisada": 1}))
        print(f"Documentos después de actualizar ({len(despues)}):")
        for doc in despues:
            print(f"  - {doc}")
    finally:
        client.close()


# ================================================================================================
# PRUEBA 5: Obtener varios registros por un filtro de un atributo
# ================================================================================================
def prueba_5_filtro_un_atributo():
    print("\n" + "=" * 80)
    print("PRUEBA 5: Obtener varios registros por un filtro de un atributo")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        filtro = {"tipo": "autobus"}
        print(f"Filtro aplicado: {filtro}")

        resultados = coleccion.find(filtro)
        mostrar_documentos(resultados, "Estaciones de tipo autobús")
    finally:
        client.close()


# ================================================================================================
# PRUEBA 6: Obtener varios registros por un filtro de varios atributos
# ================================================================================================
def prueba_6_filtro_varios_atributos():
    print("\n" + "=" * 80)
    print("PRUEBA 6: Obtener varios registros por un filtro de varios atributos")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        # Buscamos estaciones de bicicleta que además estén activas
        filtro = {
            "tipo": "bicicleta",
            "activa": True,
        }
        print(f"Filtro aplicado: {filtro}")

        resultados = coleccion.find(filtro)
        mostrar_documentos(resultados, "Estaciones de bicicleta activas")
    finally:
        client.close()


# ================================================================================================
# PRUEBA 7: Obtener registros que no tengan valores nulos en un atributo
# ================================================================================================
def prueba_7_sin_valores_nulos_en_atributo():
    print("\n" + "=" * 80)
    print("PRUEBA 7: Obtener registros sin valores nulos en un atributo")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        # Se excluyen documentos donde 'observaciones' es null y también los que no lo tengan
        filtro = {
            "observaciones": {
                "$ne": None,
                "$exists": True,
            }
        }
        print("Filtro aplicado: observaciones existe y no es null")
        print(f"Filtro MongoDB: {filtro}")

        resultados = coleccion.find(filtro)
        mostrar_documentos(resultados, "Documentos con 'observaciones' informada")
    finally:
        client.close()


# ================================================================================================
# PRUEBA 8: Obtener registros que no tengan un atributo en concreto
# ================================================================================================
def prueba_8_sin_atributo_concreto():
    print("\n" + "=" * 80)
    print("PRUEBA 8: Obtener registros que no tengan un atributo en concreto")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        # Buscamos documentos que no tengan el campo 'ultimo_mantenimiento'
        filtro = {"ultimo_mantenimiento": {"$exists": False}}
        print("Filtro aplicado: documentos sin el campo 'ultimo_mantenimiento'")
        print(f"Filtro MongoDB: {filtro}")

        resultados = coleccion.find(filtro)
        mostrar_documentos(resultados, "Documentos sin 'ultimo_mantenimiento'")
    finally:
        client.close()


# ================================================================================================
# PRUEBA 9: Obtener registros que tengan un valor que coincida con una lista
# ================================================================================================
def prueba_9_valor_en_lista():
    print("\n" + "=" * 80)
    print("PRUEBA 9: Obtener registros con valor coincidente en una lista")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        lista_tipos = ["metro", "carpooling"]
        filtro = {"tipo": {"$in": lista_tipos}}
        print(f"Lista de valores buscada en 'tipo': {lista_tipos}")
        print(f"Filtro MongoDB: {filtro}")

        resultados = coleccion.find(filtro)
        mostrar_documentos(resultados, "Estaciones de tipo metro o carpooling")
    finally:
        client.close()


# ================================================================================================
# PRUEBA 10: Obtener registros con atributo numérico superior al especificado
# ================================================================================================
def prueba_10_numerico_superior():
    print("\n" + "=" * 80)
    print("PRUEBA 10: Obtener registros con atributo numérico superior al especificado")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        capacidad_minima = 30
        filtro = {"capacidad": {"$gt": capacidad_minima}}
        print(f"Condición: capacidad > {capacidad_minima}")
        print(f"Filtro MongoDB: {filtro}")

        resultados = coleccion.find(filtro)
        mostrar_documentos(resultados, "Estaciones con capacidad superior a 30")
    finally:
        client.close()

# ================================================================================================
# PRUEBA 11: Obtener registros que cumplan una condición u otra
# ================================================================================================
def prueba_11_condicion_u_otra():
    print("\n" + "=" * 80)
    print("PRUEBA 11: Obtener registros que cumplan una condición u otra")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        # Condición A: estaciones del barrio Centro
        # Condición B: estaciones con capacidad mayor que 80
        filtro = {
            "$or": [
                {"barrio": "Centro"},
                {"capacidad": {"$gt": 80}},
            ]
        }
        print("Condición: barrio == 'Centro' OR capacidad > 80")
        print(f"Filtro MongoDB: {filtro}")

        resultados = coleccion.find(filtro)
        mostrar_documentos(resultados, "Estaciones que cumplen una condición u otra")
    finally:
        client.close()


# ================================================================================================
# PRUEBA 12: Obtener registros que no cumplan una condición en concreto
# ================================================================================================
def prueba_12_no_cumplen_condicion():
    print("\n" + "=" * 80)
    print("PRUEBA 12: Obtener registros que no cumplan una condición en concreto")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        # Queremos las estaciones cuyo tipo NO sea 'bicicleta'
        filtro = {"tipo": {"$ne": "bicicleta"}}
        print("Condición: tipo NO es 'bicicleta'")
        print(f"Filtro MongoDB: {filtro}")

        resultados = coleccion.find(filtro)
        mostrar_documentos(resultados, "Estaciones que no son de tipo bicicleta")
    finally:
        client.close()


# ================================================================================================
# PRUEBA 13: Eliminar un registro de una colección
# ================================================================================================
def prueba_13_eliminar_un_registro():
    print("\n" + "=" * 80)
    print("PRUEBA 13: Eliminar un registro de una colección")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        filtro = {"codigo": "EST-012"}
        documento_antes = coleccion.find_one(filtro)
        print(f"Documento a eliminar: {documento_antes}")

        resultado = coleccion.delete_one(filtro)
        print(f"Documentos eliminados: {resultado.deleted_count}")

        documento_despues = coleccion.find_one(filtro)
        print(f"Documento tras eliminar (debe ser None): {documento_despues}")
    finally:
        client.close()


# ================================================================================================
# PRUEBA 14: Eliminar varios registros de una colección
# ================================================================================================
def prueba_14_eliminar_varios_registros():
    print("\n" + "=" * 80)
    print("PRUEBA 14: Eliminar varios registros de una colección")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        # Eliminamos las estaciones que estén inactivas
        filtro = {"activa": False}

        antes = list(coleccion.find(filtro, {"_id": 0, "codigo": 1, "nombre": 1, "activa": 1}))
        print(f"Documentos que se van a eliminar ({len(antes)}):")
        for doc in antes:
            print(f"  - {doc}")

        resultado = coleccion.delete_many(filtro)
        print(f"Documentos eliminados: {resultado.deleted_count}")

        restantes = coleccion.count_documents(filtro)
        print(f"Documentos inactivos restantes (debe ser 0): {restantes}")
    finally:
        client.close()


# ================================================================================================
# PRUEBA 15: Búsqueda ordenada de forma ascendente
# ================================================================================================
def prueba_15_orden_ascendente():
    print("\n" + "=" * 80)
    print("PRUEBA 15: Búsqueda ordenada de forma ascendente")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        # Ordenamos por capacidad de menor a mayor (1 = ascendente)
        filtro = {}
        print("Ordenación: capacidad ascendente (1)")

        resultados = coleccion.find(filtro, {"_id": 0, "codigo": 1, "nombre": 1, "capacidad": 1}).sort(
            "capacidad", 1
        )
        mostrar_documentos(resultados, "Estaciones ordenadas por capacidad ascendente")
    finally:
        client.close()


# ================================================================================================
# PRUEBA 16: Búsqueda ordenada de forma descendente
# ================================================================================================
def prueba_16_orden_descendente():
    print("\n" + "=" * 80)
    print("PRUEBA 16: Búsqueda ordenada de forma descendente")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        # Ordenamos por capacidad de mayor a menor (-1 = descendente)
        filtro = {}
        print("Ordenación: capacidad descendente (-1)")

        resultados = coleccion.find(filtro, {"_id": 0, "codigo": 1, "nombre": 1, "capacidad": 1}).sort(
            "capacidad", -1
        )
        mostrar_documentos(resultados, "Estaciones ordenadas por capacidad descendente")
    finally:
        client.close()


# ================================================================================================
# PRUEBA 17: Búsqueda limitada a 10 registros
# ================================================================================================
def prueba_17_limitada_10_registros():
    print("\n" + "=" * 80)
    print("PRUEBA 17: Búsqueda limitada a 10 registros")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        total_disponibles = coleccion.count_documents({})
        print(f"Total de documentos en la colección antes de limitar: {total_disponibles}")
        print("Límite aplicado: 10 registros")

        resultados = coleccion.find({}, {"_id": 0, "codigo": 1, "nombre": 1}).limit(10)
        documentos = mostrar_documentos(resultados, "Resultados con limit(10)")
        print(f"Cantidad devuelta: {len(documentos)}")
    finally:
        client.close()


# ================================================================================================
# PRUEBA 18: Filtro por expresión regular
# ================================================================================================
def prueba_18_expresion_regular():
    print("\n" + "=" * 80)
    print("PRUEBA 18: Filtro por expresión regular")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        # Buscamos estaciones cuyo nombre contenga la palabra "Bici" (sin distinguir mayúsculas/minúsculas)
        patron = "bici"
        filtro = {"nombre": {"$regex": patron, "$options": "i"}}
        print(f"Expresión regular aplicada al campo 'nombre': '{patron}' (case-insensitive)")
        print(f"Filtro MongoDB: {filtro}")

        resultados = coleccion.find(filtro, {"_id": 0, "codigo": 1, "nombre": 1, "tipo": 1})
        mostrar_documentos(resultados, "Estaciones cuyo nombre contiene 'bici'")
    finally:
        client.close()


# ================================================================================================
# PRUEBA 19: Filtro con operador de tipo Array
# ================================================================================================
def prueba_19_operador_array():
    print("\n" + "=" * 80)
    print("PRUEBA 19: Filtro con operador de tipo Array")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        # Buscamos estaciones que tengan TODOS estos servicios en su array 'servicios'
        servicios_requeridos = ["aparcamiento", "carga_electrica"]
        filtro = {"servicios": {"$all": servicios_requeridos}}
        print(f"Operador de array usado: $all")
        print(f"Servicios requeridos: {servicios_requeridos}")
        print(f"Filtro MongoDB: {filtro}")

        resultados = coleccion.find(
            filtro,
            {"_id": 0, "codigo": 1, "nombre": 1, "servicios": 1},
        )
        mostrar_documentos(resultados, "Estaciones con aparcamiento y carga eléctrica")
    finally:
        client.close()


# ================================================================================================
# PRUEBA 20: Filtro con operador de tipo Evaluation (no regex)
# ================================================================================================
def prueba_20_operador_evaluation():
    print("\n" + "=" * 80)
    print("PRUEBA 20: Filtro con operador de tipo Evaluation (no regex)")
    print("=" * 80)

    client, coleccion = get_coleccion()
    try:
        # Usamos $expr (operador de evaluación) para comparar el valor de un campo.
        # En este caso: estaciones cuya capacidad sea mayor o igual que 25.
        # $expr permite evaluar expresiones dentro de la consulta.
        capacidad_minima = 25
        filtro = {
            "$expr": {
                "$gte": ["$capacidad", capacidad_minima]
            }
        }
        print("Operador de evaluation usado: $expr con $gte")
        print(f"Condición: capacidad >= {capacidad_minima}")
        print(f"Filtro MongoDB: {filtro}")

        resultados = coleccion.find(
            filtro,
            {"_id": 0, "codigo": 1, "nombre": 1, "capacidad": 1},
        )
        mostrar_documentos(resultados, "Estaciones con capacidad >= 25 (usando $expr)")
    finally:
        client.close()


# -------------------------------
# SELECTOR CLI DE PRUEBAS
# -------------------------------

PRUEBAS_DISPONIBLES = {
    1: ("Insertar un registro en una colección", prueba_1_insertar_un_registro),
    2: ("Insertar varios registros en una colección", prueba_2_insertar_varios_registros),
    3: ("Actualizar un registro de una colección", prueba_3_actualizar_un_registro),
    4: ("Actualizar varios registros en una colección", prueba_4_actualizar_varios_registros),
    5: ("Filtro por un atributo", prueba_5_filtro_un_atributo),
    6: ("Filtro por varios atributos", prueba_6_filtro_varios_atributos),
    7: ("Registros sin valores nulos en un atributo", prueba_7_sin_valores_nulos_en_atributo),
    8: ("Registros que no tengan un atributo en concreto", prueba_8_sin_atributo_concreto),
    9: ("Valor que coincida con una lista de valores", prueba_9_valor_en_lista),
    10: ("Atributo numérico superior al especificado", prueba_10_numerico_superior),
    11: ("Registros que cumplan una condición u otra", prueba_11_condicion_u_otra),
    12: ("Registros que no cumplan una condición en concreto", prueba_12_no_cumplen_condicion),
    13: ("Eliminar un registro de una colección", prueba_13_eliminar_un_registro),
    14: ("Eliminar varios registros de una colección", prueba_14_eliminar_varios_registros),
    15: ("Búsqueda ordenada de forma ascendente", prueba_15_orden_ascendente),
    16: ("Búsqueda ordenada de forma descendente", prueba_16_orden_descendente),
    17: ("Búsqueda limitada a 10 registros", prueba_17_limitada_10_registros),
    18: ("Filtro por expresión regular", prueba_18_expresion_regular),
    19: ("Filtro con operador de tipo Array", prueba_19_operador_array),
    20: ("Filtro con operador de tipo Evaluation (no regex)", prueba_20_operador_evaluation),
}


def parsear_argumentos():
    parser = argparse.ArgumentParser(
        description="Ejecuta pruebas individuales (--1 .. --20) o completas (--todas) sobre MongoDB."
    )
    for num, (descripcion, _) in PRUEBAS_DISPONIBLES.items():
        parser.add_argument(
            f"--{num}",
            dest="pruebas",
            action="append_const",
            const=num,
            help=f"Prueba {num}: {descripcion}",
        )
    parser.add_argument(
        "--todas",
        action="store_true",
        help="Ejecuta todas las pruebas del 1 al 20 en orden.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parsear_argumentos()

    if args.todas or not args.pruebas:
        seleccion = list(PRUEBAS_DISPONIBLES.keys())
    else:
        seleccion = args.pruebas

    for num_prueba in seleccion:
        _, funcion_prueba = PRUEBAS_DISPONIBLES[num_prueba]
        funcion_prueba()
