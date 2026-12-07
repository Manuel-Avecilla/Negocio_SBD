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

# Colecciones usadas por las pruebas de Mongo
COLECCIONES_PRUEBAS = ["estaciones_movilidad"]


def get_database():
    """Devuelve la base de datos de SmartRuta en MongoDB."""
    client = MongoClient(
        host=MONGO_HOST,
        port=MONGO_PORT,
        username=MONGO_USER,
        password=MONGO_PASSWORD,
        authSource="admin",
    )
    return client, client[MONGO_DB_NAME]


def limpiar_base_de_datos():
    """Elimina los documentos de las colecciones usadas en las pruebas."""
    client, db = get_database()

    try:
        print(f"Limpiando la base de datos MongoDB '{MONGO_DB_NAME}'...")

        for nombre_coleccion in COLECCIONES_PRUEBAS:
            coleccion = db[nombre_coleccion]
            resultado = coleccion.delete_many({})
            print(
                f"Colección '{nombre_coleccion}': {resultado.deleted_count} documentos eliminados."
            )

        print("Limpieza completada con éxito en MongoDB.")
    except Exception as e:
        print(f"Error durante la limpieza de MongoDB: {e}")
        raise
    finally:
        client.close()


if __name__ == "__main__":
    limpiar_base_de_datos()
