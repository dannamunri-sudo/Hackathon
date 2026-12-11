"""
app/__init__.py – Fábrica de la aplicación (Application Factory).

Patrón: Application Factory + Blueprints + SQLAlchemy + Flask-Migrate.
"""
import os
from flask import Flask, send_from_directory
from config import get_config


def create_app():
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config.from_object(get_config())

    # ── Base de datos ─────────────────────────────────────────────
    from app.database import db, migrate
    db.init_app(app)
    migrate.init_app(app, db)

    # Importar modelos ORM para que Migrate los detecte
    with app.app_context():
        from app.models import db_models   # noqa: F401 — registro de tablas

        # Crear tablas si no existen (útil en desarrollo / primera ejecución)
        db.create_all()

        # Sembrar usuarios iniciales si la BD está vacía y USO_BD = False→real
        if not app.config.get("USO_BD", True):
            _sembrar_datos_iniciales()

    # ── Blueprints (capa de presentación) ─────────────────────────
    from app.api.auth_routes       import auth_bp
    from app.api.elemento_routes   import elemento_bp
    from app.api.movimiento_routes import movimiento_bp

    app.register_blueprint(auth_bp,        url_prefix="/api/auth")
    app.register_blueprint(elemento_bp,    url_prefix="/api")
    app.register_blueprint(movimiento_bp,  url_prefix="/api")

    # ── Archivos estáticos con CORS permisivo (SPA) ───────────────
    @app.route("/static/<path:filename>")
    def static_files(filename):
        return send_from_directory(
            os.path.join(app.root_path, "static"), filename
        )

    # ── Ruta SPA: sirve dashboard.html para cualquier ruta HTML ───
    @app.route("/")
    @app.route("/<path:filename>")
    def frontend(filename="dashboard.html"):
        tpl_dir = os.path.join(app.root_path, "templates")
        if filename and os.path.isfile(os.path.join(tpl_dir, filename)):
            return send_from_directory(tpl_dir, filename)
        return send_from_directory(tpl_dir, "dashboard.html")

    # ── Manejadores de error globales ─────────────────────────────
    from flask import jsonify

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"ok": False, "error": "Recurso no encontrado."}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"ok": False, "error": "Método no permitido."}), 405

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({"ok": False, "error": "Error interno del servidor."}), 500

    return app


# ── Semilla de BD (solo cuando USO_BD = false → BD real activada) ─

def _sembrar_datos_iniciales():
    """
    Inserta datos de ejemplo si las tablas están vacías.
    Se ejecuta una sola vez al iniciar la app con BD real vacía.
    """
    from app.database import db
    from app.models.db_models import UsuarioORM, ElementoORM, MovimientoORM, PrestamoORM
    from werkzeug.security import generate_password_hash

    if UsuarioORM.query.count() > 0:
        return  # Ya sembrado

    # Usuarios
    usuarios = [
        UsuarioORM(nombre="Luis Pérez",      usuario="admin",      rol="Administrador",        activo=True, password_hash=generate_password_hash("admin123")),
        UsuarioORM(nombre="Carlos Martínez", usuario="cmartinez",  rol="Encargado Inventario", activo=True, password_hash=generate_password_hash("inv2026")),
        UsuarioORM(nombre="Ana Rodríguez",   usuario="arodriguez", rol="Instructor",            activo=True, password_hash=generate_password_hash("inst2026")),
        UsuarioORM(nombre="Pedro Gómez",     usuario="pgomez",     rol="Encargado Acopio",      activo=True, password_hash=generate_password_hash("acopio2026")),
    ]
    db.session.add_all(usuarios)

    # Elementos
    elementos = [
        ElementoORM(id_equipo="EQ-001", id_serie="SN-HP2024-001",  id_dispositivo="4A7F3B2E-19D0-4C8A-B3E1-0A5D92F7C310", nombre="Portátil HP ProBook",   categoria="Equipo",      estado="Disponible",    ubicacion="608"),
        ElementoORM(id_equipo="EQ-002", id_serie="SN-HP2024-002",  id_dispositivo="9C1D4E6F-3B72-4F1A-A8D0-7E2C50B8F941", nombre="Portátil HP ProBook",   categoria="Equipo",      estado="Prestado",      ubicacion="608"),
        ElementoORM(id_equipo="EQ-003", id_serie="SN-OSC2023-001", id_dispositivo="",                                     nombre="Osciloscopio Digital",  categoria="Equipo",      estado="Disponible",    ubicacion="608"),
        ElementoORM(id_equipo="EQ-004", id_serie="SN-CSC2022-001", id_dispositivo="",                                     nombre="Switch 24p Cisco",      categoria="Equipo",      estado="Mantenimiento", ubicacion="Taller Redes"),
        ElementoORM(id_equipo="HE-001", id_serie="SN-BSH2023-001", id_dispositivo="",                                     nombre="Taladro Bosch",         categoria="Herramienta", estado="Disponible",    ubicacion="609"),
        ElementoORM(id_equipo="HE-002", id_serie="",               id_dispositivo="",                                     nombre="Crimpeadora RJ45",      categoria="Herramienta", estado="Disponible",    ubicacion="Taller Redes"),
        ElementoORM(id_equipo="KT-001", id_serie="",               id_dispositivo="",                                     nombre="Kit de Redes Cat6",     categoria="Kit",         estado="Disponible",    ubicacion="Taller Redes"),
        ElementoORM(id_equipo="KT-002", id_serie="",               id_dispositivo="",                                     nombre="Kit de Redes Cat6",     categoria="Kit",         estado="Prestado",      ubicacion="Taller Redes"),
        ElementoORM(id_equipo="MA-001", id_serie="",               id_dispositivo="",                                     nombre="Cable UTP Cat6 (rollo)",categoria="Material",    estado="Disponible",    ubicacion="Centro Acopio"),
        ElementoORM(id_equipo="CN-001", id_serie="",               id_dispositivo="",                                     nombre="Conector RJ45 (caja)",  categoria="Consumible",  estado="Disponible",    ubicacion="Centro Acopio"),
    ]
    db.session.add_all(elementos)

    # Movimientos
    movimientos = [
        MovimientoORM(tipo="Ingreso",   elemento="Portátil HP ProBook",    id_equipo="EQ-001", fecha="2026-12-05", responsable="Luis Pérez",      ubicacion_origen="",              ubicacion_destino="608",           obs=""),
        MovimientoORM(tipo="Ingreso",   elemento="Portátil HP ProBook",    id_equipo="EQ-002", fecha="2026-12-05", responsable="Luis Pérez",      ubicacion_origen="",              ubicacion_destino="608",           obs=""),
        MovimientoORM(tipo="Salida",    elemento="Cable UTP Cat6 (rollo)", id_equipo="MA-001", fecha="2026-12-06", responsable="Carlos Martínez", ubicacion_origen="Centro Acopio", ubicacion_destino="608",           obs="Ficha 2847901"),
        MovimientoORM(tipo="Préstamo",  elemento="Kit de Redes Cat6",      id_equipo="KT-002", fecha="2026-12-08", responsable="Ana Rodríguez",   ubicacion_origen="Taller Redes",  ubicacion_destino="",              obs=""),
        MovimientoORM(tipo="Ingreso",   elemento="Conector RJ45 (caja)",   id_equipo="CN-001", fecha="2026-12-10", responsable="Luis Pérez",      ubicacion_origen="",              ubicacion_destino="Centro Acopio", obs=""),
    ]
    db.session.add_all(movimientos)

    # Préstamos
    prestamos = [
        PrestamoORM(elemento="Kit de Redes Cat6",   id_equipo="KT-002", id_serie="",             id_dispositivo="",                                     recibe="Ana Rodríguez",  entrega="Luis Pérez",      autoriza="Carlos Martínez", fecha_entrega="2026-12-08", fecha_devolucion="2026-12-15", estado="Pendiente"),
        PrestamoORM(elemento="Portátil HP ProBook", id_equipo="EQ-002", id_serie="SN-HP2024-002", id_dispositivo="9C1D4E6F-3B72-4F1A-A8D0-7E2C50B8F941", recibe="Pedro Gómez",    entrega="Carlos Martínez", autoriza="Luis Pérez",      fecha_entrega="2026-12-09", fecha_devolucion="2026-12-16", estado="Pendiente"),
    ]
    db.session.add_all(prestamos)

    db.session.commit()
