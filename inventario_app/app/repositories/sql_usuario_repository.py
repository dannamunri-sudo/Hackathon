"""
repositories/sql_usuario_repository.py – Repositorio de usuarios con SQLAlchemy.

Misma interfaz pública que UsuarioRepository (en memoria).
Los servicios no saben cuál de los dos están usando.
"""
from app.database import db
from app.models.db_models import UsuarioORM
from app.models.usuario   import Usuario


class SqlUsuarioRepository:

    def get_all(self) -> list[Usuario]:
        return [row.to_domain() for row in UsuarioORM.query.all()]

    def get_by_id(self, id_: int) -> Usuario | None:
        row = UsuarioORM.query.get(id_)
        return row.to_domain() if row else None

    def get_by_username(self, username: str) -> Usuario | None:
        row = UsuarioORM.query.filter_by(usuario=username).first()
        return row.to_domain() if row else None

    def username_exists(self, username: str, exclude_id: int = -1) -> bool:
        q = UsuarioORM.query.filter(
            UsuarioORM.usuario == username,
            UsuarioORM.id != exclude_id,
        )
        return q.count() > 0

    def add(self, entity: Usuario) -> Usuario:
        orm = UsuarioORM.from_domain(entity)
        db.session.add(orm)
        db.session.commit()
        entity.id = orm.id
        return entity

    def update(self, entity: Usuario) -> Usuario:
        orm = UsuarioORM.query.get(entity.id)
        if not orm:
            raise LookupError(f"Usuario {entity.id} no encontrado.")
        orm.nombre        = entity.nombre
        orm.usuario       = entity.usuario
        orm.rol           = entity.rol
        orm.activo        = entity.activo
        if entity._password_hash:
            orm.password_hash = entity._password_hash
        db.session.commit()
        return entity

    def delete(self, id_: int) -> bool:
        orm = UsuarioORM.query.get(id_)
        if not orm:
            return False
        db.session.delete(orm)
        db.session.commit()
        return True
