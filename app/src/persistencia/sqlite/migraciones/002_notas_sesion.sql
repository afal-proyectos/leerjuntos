-- Migración 002: notas de sesión (privadas). No incluir BEGIN/COMMIT.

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