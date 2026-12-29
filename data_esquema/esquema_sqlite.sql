-- ========================================================
-- ESQUEMA SQLITE LOCAL (versión 2) - Leer Juntos
-- Fuente de verdad: app/src/persistencia/sqlite/migraciones/001_esquema_inicial.sql y 002_notas_sesion.sql
-- Este archivo es solo documentación; si cambia una migración, actualízalo.
-- El esquema de Supabase (Postgres) vive aparte: esquema_supabase.sql
-- ========================================================
 
-- Migración 001: esquema inicial (usuarios, libros, sesiones_lectura).
-- Convenciones: ids = UUID generado por el cliente (TEXT); fechas = texto ISO 8601 en UTC;
-- deleted_at NULL = registro activo (borrado lógico). No incluir BEGIN/COMMIT.
 
CREATE TABLE usuarios (
    id_usuario     TEXT PRIMARY KEY,
    email          TEXT NOT NULL,
    apodo          TEXT NOT NULL,
    apodo_clave    TEXT NOT NULL,
    clave_hash     TEXT NOT NULL,
    rol            TEXT NOT NULL DEFAULT 'Lector',
    fecha_registro TEXT NOT NULL,
    updated_at     TEXT NOT NULL,
    deleted_at     TEXT
);
 
-- Un apodo no puede repetirse
-- apodo normalizado por el dominio (calcular_apodo_clave)
CREATE UNIQUE INDEX ux_usuarios_apodo_clave ON usuarios (apodo_clave);
 
CREATE TABLE libros (
    id_libro       TEXT PRIMARY KEY,
    usuario_id     TEXT NOT NULL REFERENCES usuarios (id_usuario),
    titulo         TEXT NOT NULL,
    autor          TEXT NOT NULL,
    genero         TEXT NOT NULL DEFAULT '',
    total_paginas  INTEGER NOT NULL CHECK (total_paginas > 0),
    portada_url    TEXT NOT NULL DEFAULT '',
    updated_at     TEXT NOT NULL,
    deleted_at     TEXT
);
 
CREATE INDEX idx_libros_usuario ON libros (usuario_id);
 
CREATE TABLE sesiones_lectura (
    id_sesion      TEXT PRIMARY KEY,
    libro_id       TEXT NOT NULL REFERENCES libros (id_libro),
    usuario_id     TEXT NOT NULL REFERENCES usuarios (id_usuario),
    pagina_inicio  INTEGER NOT NULL CHECK (pagina_inicio >= 0),
    pagina_fin     INTEGER CHECK (pagina_fin IS NULL OR pagina_fin >= pagina_inicio),
    inicio_utc     TEXT,
    fin_utc        TEXT,
    minutos_pausa  REAL NOT NULL DEFAULT 0 CHECK (minutos_pausa >= 0),
    estado         TEXT NOT NULL
                   CHECK (estado IN ('INACTIVA', 'LEYENDO', 'PAUSADA', 'FINALIZADA', 'GUARDADA')),
    updated_at     TEXT NOT NULL,
    deleted_at     TEXT
);
 
CREATE INDEX idx_sesiones_libro ON sesiones_lectura (libro_id);
CREATE INDEX idx_sesiones_usuario ON sesiones_lectura (usuario_id);

-- Migración 002: notas de sesión (privadas).

CREATE TABLE notas_sesion (
    id_nota        TEXT PRIMARY KEY,
    sesion_id      TEXT NOT NULL REFERENCES sesiones_lectura (id_sesion),
    usuario_id     TEXT NOT NULL REFERENCES usuarios (id_usuario),
    texto          TEXT NOT NULL
                   CHECK (length(trim(texto, ' ' || char(9, 10, 13))) > 0),
    updated_at     TEXT NOT NULL,
    deleted_at     TEXT
);

-- Una sola nota activa por sesión (las borradas no cuentan)
CREATE UNIQUE INDEX ux_notas_sesion_activa ON notas_sesion (sesion_id)
    WHERE deleted_at IS NULL;
CREATE INDEX idx_notas_usuario ON notas_sesion (usuario_id);