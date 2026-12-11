"""
config.py – Configuración por entorno.

Variables leídas desde .env (desarrollo) o variables de entorno reales
(producción). Nunca commitear .env con secretos.

USO_BD controla si el sistema usa SQLite/PostgreSQL real
o el repositorio en memoria (para demo sin instalación).
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # ── Seguridad ────────────────────────────────────────────────
    SECRET_KEY    = os.getenv("SECRET_KEY",  "cambia-esto-en-produccion")
    JWT_SECRET    = os.getenv("JWT_SECRET",  "cambia-esto-en-produccion-jwt")
    JWT_EXP_HOURS = int(os.getenv("JWT_EXP_HOURS", "8"))

    # ── Base de datos ────────────────────────────────────────────
    # SQLite por defecto; cambiar a postgresql://... en producción
    SQLALCHEMY_DATABASE_URI     = os.getenv("DATABASE_URL", "sqlite:///sigirt.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO             = False   # True → imprime SQL en consola (debug)

    # ── Modo de almacenamiento ───────────────────────────────────
    # True  → usa repositorios en memoria (sin BD, útil para demo)
    # False → usa SQLAlchemy con la BD configurada en DATABASE_URL
    USO_BD = os.getenv("USO_BD", "true").lower() == "true"


class DevelopmentConfig(Config):
    DEBUG       = True
    SQLALCHEMY_ECHO = False   # cambiar a True para ver queries durante debug


class ProductionConfig(Config):
    DEBUG = False


config_map = {
    "development": DevelopmentConfig,
    "production":  ProductionConfig,
}


def get_config():
    env = os.getenv("FLASK_ENV", "development")
    return config_map.get(env, DevelopmentConfig)
