-- Migración 001: Esquema inicial para usuarios, libros y sesiones de lectura en SQLite

-- 1. Tabla de Usuarios
CREATE TABLE IF NOT EXISTS usuarios (
    id TEXT PRIMARY KEY,
    email TEXT NOT NULL,
    apodo TEXT NOT NULL UNIQUE COLLATE NOCASE,
    rol TEXT DEFAULT 'Lector',
    password_hash TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    deleted_at TEXT DEFAULT NULL,
    fecha_registro TEXT NOT NULL
);

-- 2. Tabla de Libros
CREATE TABLE IF NOT EXISTS libros (
    id TEXT PRIMARY KEY,
    usuario_id TEXT NOT NULL,
    titulo TEXT NOT NULL,
    autor TEXT NOT NULL,
    genero TEXT,
    total_paginas INTEGER NOT NULL CHECK (total_paginas > 0),
    portada_url TEXT,
    updated_at TEXT NOT NULL,
    deleted_at TEXT DEFAULT NULL,
    fecha_creacion TEXT NOT NULL,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
);

-- Índices para libros
CREATE INDEX IF NOT EXISTS idx_libros_usuario_id ON libros(usuario_id);

-- 3. Tabla de Sesiones de Lectura
CREATE TABLE IF NOT EXISTS sesiones_lectura (
    id TEXT PRIMARY KEY,
    libro_id TEXT NOT NULL,
    usuario_id TEXT NOT NULL,
    pagina_inicio INTEGER NOT NULL CHECK (pagina_inicio >= 0),
    pagina_fin INTEGER CHECK (pagina_fin >= pagina_inicio),
    inicio_utc TEXT NOT NULL,
    fin_utc TEXT,
    minutos_pausa REAL DEFAULT 0.0,
    estado TEXT NOT NULL DEFAULT 'INACTIVA',
    updated_at TEXT NOT NULL,
    deleted_at TEXT DEFAULT NULL,
    fecha_registro TEXT NOT NULL,
    FOREIGN KEY (libro_id) REFERENCES libros(id) ON DELETE CASCADE,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
);

-- Índices para sesiones
CREATE INDEX IF NOT EXISTS idx_sesiones_libro_id ON sesiones_lectura(libro_id);
CREATE INDEX IF NOT EXISTS idx_sesiones_usuario_id ON sesiones_lectura(usuario_id);
