"""
app/database.py – Instancia única de SQLAlchemy y Migrate.

Se importa desde cualquier módulo que necesite `db` o `migrate`.
No importa `create_app` para evitar importaciones circulares.
"""
from flask_sqlalchemy import SQLAlchemy
from flask_migrate    import Migrate

db      = SQLAlchemy()
migrate = Migrate()
