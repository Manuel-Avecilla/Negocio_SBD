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


def get_client():
    """Crea y devuelve un cliente de MongoDB usando la configuración del proyecto."""
    return MongoClient(
        host=MONGO_HOST,
        port=MONGO_PORT,
        username=MONGO_USER,
        password=MONGO_PASSWORD,
        authSource="admin",
    )


def get_database(client=None):
    """Devuelve la base de datos de SmartRuta en MongoDB."""
    mongo_client = client or get_client()
    return mongo_client[MONGO_DB_NAME]


if __name__ == "__main__":
    client = get_client()

    try:
        # Comprobación simple de conexión
        respuesta_ping = client.admin.command("ping")
        db = get_database(client)

        print("Conexión a MongoDB establecida correctamente.")
        print(f"Host: {MONGO_HOST}:{MONGO_PORT}")
        print(f"Base de datos: {db.name}")
        print(f"Ping: {respuesta_ping}")
        print(f"Colecciones existentes: {db.list_collection_names()}")
    finally:
        client.close()
