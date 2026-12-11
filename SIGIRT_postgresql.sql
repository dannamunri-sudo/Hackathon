-- ================================================================
-- SIGIRT – Script PostgreSQL
-- Sistema de Gestión de Inventarios y Recursos de Formación · SENA
-- Versión 1.0 · Diciembre 2026
--
-- USO:
--   1. Crear la base de datos:
--        CREATE DATABASE sigirt;
--   2. Conectarse:
--        \c sigirt
--   3. Ejecutar este archivo:
--        \i SIGIRT_postgresql.sql
--
-- Para conectar con el backend cambiar en .env:
--   DATABASE_URL=postgresql://usuario:contraseña@localhost:5432/sigirt
--   USO_BD=false
-- ================================================================


-- ----------------------------------------------------------------
-- 0. LIMPIEZA (útil para re-ejecución en desarrollo)
-- ----------------------------------------------------------------
DROP TABLE IF EXISTS prestamos   CASCADE;
DROP TABLE IF EXISTS movimientos CASCADE;
DROP TABLE IF EXISTS elementos   CASCADE;
DROP TABLE IF EXISTS usuarios    CASCADE;

DROP TYPE IF EXISTS rol_usuario       CASCADE;
DROP TYPE IF EXISTS categoria_elemento CASCADE;
DROP TYPE IF EXISTS estado_elemento   CASCADE;
DROP TYPE IF EXISTS tipo_movimiento   CASCADE;
DROP TYPE IF EXISTS estado_prestamo   CASCADE;
DROP TYPE IF EXISTS estado_devolucion CASCADE;


-- ----------------------------------------------------------------
-- 1. TIPOS ENUMERADOS
-- ----------------------------------------------------------------

CREATE TYPE rol_usuario AS ENUM (
    'Administrador',
    'Encargado Inventario',
    'Encargado Acopio',
    'Instructor'
);

CREATE TYPE categoria_elemento AS ENUM (
    'Equipo',
    'Herramienta',
    'Kit',
    'Material',
    'Consumible'
);

CREATE TYPE estado_elemento AS ENUM (
    'Disponible',
    'Prestado',
    'Mantenimiento',
    'Dado de baja'
);

CREATE TYPE tipo_movimiento AS ENUM (
    'Ingreso',
    'Salida',
    'Préstamo',
    'Devolución'
);

CREATE TYPE estado_prestamo AS ENUM (
    'Pendiente',
    'Devuelto'
);

CREATE TYPE estado_devolucion AS ENUM (
    'Disponible',
    'Dañado',
    'Pérdida'
);


-- ----------------------------------------------------------------
-- 2. TABLA: usuarios
-- ----------------------------------------------------------------

CREATE TABLE usuarios (
    id            SERIAL          PRIMARY KEY,
    nombre        VARCHAR(120)    NOT NULL,
    usuario       VARCHAR(60)     NOT NULL UNIQUE,
    rol           rol_usuario     NOT NULL,
    activo        BOOLEAN         NOT NULL DEFAULT TRUE,
    password_hash VARCHAR(256)    NOT NULL,

    CONSTRAINT chk_usuarios_nombre  CHECK (TRIM(nombre)  <> ''),
    CONSTRAINT chk_usuarios_usuario CHECK (TRIM(usuario) <> '')
);

CREATE INDEX idx_usuarios_usuario ON usuarios (usuario);
CREATE INDEX idx_usuarios_rol     ON usuarios (rol);

COMMENT ON TABLE  usuarios              IS 'Usuarios del sistema con autenticación JWT.';
COMMENT ON COLUMN usuarios.password_hash IS 'Hash bcrypt generado por werkzeug.security. Nunca texto plano.';
COMMENT ON COLUMN usuarios.rol          IS 'Rol que determina los permisos del usuario.';


-- ----------------------------------------------------------------
-- 3. TABLA: elementos
--    Modelo: 1 fila = 1 unidad física. Sin campo "cantidad".
-- ----------------------------------------------------------------

CREATE TABLE elementos (
    id             SERIAL              PRIMARY KEY,
    id_equipo      VARCHAR(20)         NOT NULL UNIQUE,
    id_serie       VARCHAR(80)         NOT NULL DEFAULT '',
    id_dispositivo VARCHAR(36)         NOT NULL DEFAULT '',
    nombre         VARCHAR(120)        NOT NULL,
    categoria      categoria_elemento  NOT NULL,
    estado         estado_elemento     NOT NULL DEFAULT 'Disponible',
    ubicacion      VARCHAR(60)         NOT NULL,

    CONSTRAINT chk_elementos_nombre    CHECK (TRIM(nombre)    <> ''),
    CONSTRAINT chk_elementos_id_equipo CHECK (TRIM(id_equipo) <> ''),
    CONSTRAINT chk_elementos_uuid
        CHECK (
            id_dispositivo = '' OR
            id_dispositivo ~* '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
        )
);

CREATE INDEX idx_elementos_id_equipo ON elementos (id_equipo);
CREATE INDEX idx_elementos_categoria ON elementos (categoria);
CREATE INDEX idx_elementos_estado    ON elementos (estado);
CREATE INDEX idx_elementos_ubicacion ON elementos (ubicacion);

COMMENT ON TABLE  elementos              IS '1 fila = 1 unidad física. Sin campo cantidad.';
COMMENT ON COLUMN elementos.id_equipo   IS 'Código interno generado automáticamente (ej: EQ-001).';
COMMENT ON COLUMN elementos.id_serie    IS 'Número de serie del fabricante. Opcional.';
COMMENT ON COLUMN elementos.id_dispositivo IS 'UUID de Windows (Configuración → Sistema → Acerca de). Opcional.';


-- ----------------------------------------------------------------
-- 4. TABLA: movimientos
--    Registro histórico inmutable de todos los eventos.
-- ----------------------------------------------------------------

CREATE TABLE movimientos (
    id                SERIAL           PRIMARY KEY,
    tipo              tipo_movimiento  NOT NULL,
    elemento          VARCHAR(120)     NOT NULL,
    id_equipo         VARCHAR(20)      NOT NULL,
    fecha             DATE             NOT NULL,
    responsable       VARCHAR(120)     NOT NULL,
    ubicacion_origen  VARCHAR(60)      NOT NULL DEFAULT '',
    ubicacion_destino VARCHAR(60)      NOT NULL DEFAULT '',
    obs               TEXT             NOT NULL DEFAULT '',

    CONSTRAINT fk_movimientos_elemento
        FOREIGN KEY (id_equipo) REFERENCES elementos (id_equipo)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE INDEX idx_movimientos_tipo      ON movimientos (tipo);
CREATE INDEX idx_movimientos_id_equipo ON movimientos (id_equipo);
CREATE INDEX idx_movimientos_fecha     ON movimientos (fecha DESC);

COMMENT ON TABLE movimientos IS 'Historial de todos los movimientos. Nunca se borra; es auditoría.';


-- ----------------------------------------------------------------
-- 5. TABLA: prestamos
-- ----------------------------------------------------------------

CREATE TABLE prestamos (
    id                SERIAL            PRIMARY KEY,
    elemento          VARCHAR(120)      NOT NULL,
    id_equipo         VARCHAR(20)       NOT NULL,
    id_serie          VARCHAR(80)       NOT NULL DEFAULT '',
    id_dispositivo    VARCHAR(36)       NOT NULL DEFAULT '',
    recibe            VARCHAR(120)      NOT NULL,
    entrega           VARCHAR(120)      NOT NULL,
    autoriza          VARCHAR(120)      NOT NULL,
    fecha_entrega     DATE              NOT NULL,
    fecha_devolucion  DATE              NOT NULL,
    estado            estado_prestamo   NOT NULL DEFAULT 'Pendiente',
    obs               TEXT              NOT NULL DEFAULT '',
    fecha_real        DATE              NULL,
    estado_devolucion estado_devolucion NULL,

    CONSTRAINT chk_prestamos_fechas
        CHECK (fecha_devolucion >= fecha_entrega),
    CONSTRAINT chk_prestamos_devolucion
        CHECK (
            (estado = 'Pendiente' AND fecha_real IS NULL     AND estado_devolucion IS NULL) OR
            (estado = 'Devuelto'  AND fecha_real IS NOT NULL AND estado_devolucion IS NOT NULL)
        ),

    CONSTRAINT fk_prestamos_elemento
        FOREIGN KEY (id_equipo) REFERENCES elementos (id_equipo)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE INDEX idx_prestamos_id_equipo ON prestamos (id_equipo);
CREATE INDEX idx_prestamos_estado    ON prestamos (estado);

COMMENT ON TABLE  prestamos                 IS 'Préstamos de unidades físicas. 1 préstamo = 1 unidad.';
COMMENT ON COLUMN prestamos.fecha_real      IS 'Fecha efectiva de devolución. NULL mientras esté Pendiente.';
COMMENT ON COLUMN prestamos.estado_devolucion IS 'Estado del elemento al momento de ser devuelto.';


-- ----------------------------------------------------------------
-- 6. DATOS INICIALES – usuarios
--    Hashes generados con werkzeug.security (pbkdf2:sha256).
--    Para regenerarlos: python -c "from werkzeug.security import
--    generate_password_hash; print(generate_password_hash('clave'))"
-- ----------------------------------------------------------------

INSERT INTO usuarios (nombre, usuario, rol, activo, password_hash) VALUES
    ('Luis Pérez',      'admin',      'Administrador',        TRUE, 'pbkdf2:sha256:260000$placeholder$admin123_hash_here'),
    ('Carlos Martínez', 'cmartinez',  'Encargado Inventario', TRUE, 'pbkdf2:sha256:260000$placeholder$cmartinez_hash_here'),
    ('Ana Rodríguez',   'arodriguez', 'Instructor',           TRUE, 'pbkdf2:sha256:260000$placeholder$arodriguez_hash_here'),
    ('Pedro Gómez',     'pgomez',     'Encargado Acopio',     TRUE, 'pbkdf2:sha256:260000$placeholder$pgomez_hash_here');

-- IMPORTANTE: los hashes de arriba son placeholders.
-- Ejecuta este script Python para obtener los hashes reales
-- y reemplázalos antes de usar en producción:
--
--   from werkzeug.security import generate_password_hash
--   print(generate_password_hash("admin123"))
--   print(generate_password_hash("inv2026"))
--   print(generate_password_hash("inst2026"))
--   print(generate_password_hash("acopio2026"))
--
-- O simplemente deja que el backend siembre los datos automáticamente
-- con _sembrar_datos_iniciales() en app/__init__.py (recomendado).


-- ----------------------------------------------------------------
-- 7. DATOS INICIALES – elementos
-- ----------------------------------------------------------------

INSERT INTO elementos (id_equipo, id_serie, id_dispositivo, nombre, categoria, estado, ubicacion) VALUES
    ('EQ-001', 'SN-HP2024-001',  '4A7F3B2E-19D0-4C8A-B3E1-0A5D92F7C310', 'Portátil HP ProBook',    'Equipo',      'Disponible',    '608'),
    ('EQ-002', 'SN-HP2024-002',  '9C1D4E6F-3B72-4F1A-A8D0-7E2C50B8F941', 'Portátil HP ProBook',    'Equipo',      'Prestado',      '608'),
    ('EQ-003', 'SN-OSC2023-001', '',                                       'Osciloscopio Digital',   'Equipo',      'Disponible',    '608'),
    ('EQ-004', 'SN-CSC2022-001', '',                                       'Switch 24p Cisco',       'Equipo',      'Mantenimiento', 'Taller Redes'),
    ('HE-001', 'SN-BSH2023-001', '',                                       'Taladro Bosch',          'Herramienta', 'Disponible',    '609'),
    ('HE-002', '',               '',                                       'Crimpeadora RJ45',       'Herramienta', 'Disponible',    'Taller Redes'),
    ('KT-001', '',               '',                                       'Kit de Redes Cat6',      'Kit',         'Disponible',    'Taller Redes'),
    ('KT-002', '',               '',                                       'Kit de Redes Cat6',      'Kit',         'Prestado',      'Taller Redes'),
    ('MA-001', '',               '',                                       'Cable UTP Cat6 (rollo)', 'Material',    'Disponible',    'Centro Acopio'),
    ('CN-001', '',               '',                                       'Conector RJ45 (caja)',   'Consumible',  'Disponible',    'Centro Acopio');


-- ----------------------------------------------------------------
-- 8. DATOS INICIALES – movimientos
-- ----------------------------------------------------------------

INSERT INTO movimientos (tipo, elemento, id_equipo, fecha, responsable, ubicacion_origen, ubicacion_destino, obs) VALUES
    ('Ingreso',    'Portátil HP ProBook',    'EQ-001', '2026-12-05', 'Luis Pérez',      '',               '608',           ''),
    ('Ingreso',    'Portátil HP ProBook',    'EQ-002', '2026-12-05', 'Luis Pérez',      '',               '608',           ''),
    ('Salida',     'Cable UTP Cat6 (rollo)', 'MA-001', '2026-12-06', 'Carlos Martínez', 'Centro Acopio',  '608',           'Ficha 2847901'),
    ('Préstamo',   'Kit de Redes Cat6',      'KT-002', '2026-12-08', 'Ana Rodríguez',   'Taller Redes',   '',              ''),
    ('Ingreso',    'Conector RJ45 (caja)',   'CN-001', '2026-12-10', 'Luis Pérez',      '',               'Centro Acopio', '');


-- ----------------------------------------------------------------
-- 9. DATOS INICIALES – préstamos
-- ----------------------------------------------------------------

INSERT INTO prestamos (elemento, id_equipo, id_serie, id_dispositivo, recibe, entrega, autoriza, fecha_entrega, fecha_devolucion, estado) VALUES
    ('Kit de Redes Cat6',   'KT-002', '',              '',                                       'Ana Rodríguez', 'Luis Pérez',      'Carlos Martínez', '2026-12-08', '2026-12-15', 'Pendiente'),
    ('Portátil HP ProBook', 'EQ-002', 'SN-HP2024-002', '9C1D4E6F-3B72-4F1A-A8D0-7E2C50B8F941', 'Pedro Gómez',   'Carlos Martínez', 'Luis Pérez',      '2026-12-09', '2026-12-16', 'Pendiente');


-- ----------------------------------------------------------------
-- 10. VISTAS ÚTILES
-- ----------------------------------------------------------------

-- Resumen de inventario por categoría y estado
CREATE OR REPLACE VIEW v_inventario_resumen AS
SELECT
    categoria,
    estado,
    COUNT(*) AS total
FROM elementos
GROUP BY categoria, estado
ORDER BY categoria, estado;

-- Préstamos pendientes con detalle
CREATE OR REPLACE VIEW v_prestamos_pendientes AS
SELECT
    p.id,
    p.elemento,
    p.id_equipo,
    e.ubicacion,
    p.recibe,
    p.entrega,
    p.autoriza,
    p.fecha_entrega,
    p.fecha_devolucion,
    (p.fecha_devolucion - CURRENT_DATE) AS dias_restantes,
    p.obs
FROM prestamos p
JOIN elementos e ON e.id_equipo = p.id_equipo
WHERE p.estado = 'Pendiente'
ORDER BY p.fecha_devolucion;

-- Historial completo de movimientos
CREATE OR REPLACE VIEW v_historial AS
SELECT
    m.id,
    m.fecha,
    m.tipo,
    m.elemento,
    m.id_equipo,
    e.categoria,
    e.ubicacion AS ubicacion_actual,
    m.ubicacion_origen,
    m.ubicacion_destino,
    m.responsable,
    m.obs
FROM movimientos m
LEFT JOIN elementos e ON e.id_equipo = m.id_equipo
ORDER BY m.fecha DESC, m.id DESC;


-- ----------------------------------------------------------------
-- FIN DEL SCRIPT
-- ================================================================
