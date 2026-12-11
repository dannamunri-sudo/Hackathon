"""
run.py – Punto de entrada de SIGIRT.

Modos de ejecución:
─────────────────────────────────────────────────────────────────
  MODO DEMO (sin BD, datos en memoria):
    En .env → USO_BD=true   (o no definir la variable)
    python run.py

  MODO BD REAL (SQLite / PostgreSQL):
    En .env → USO_BD=false
              DATABASE_URL=sqlite:///sigirt.db
    python run.py
    # Primera vez: las tablas se crean automáticamente
    # con datos de semilla incluidos.

  Con Flask-Migrate (migraciones):
    flask db init      ← solo la primera vez
    flask db migrate -m "descripcion"
    flask db upgrade
─────────────────────────────────────────────────────────────────
"""
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
