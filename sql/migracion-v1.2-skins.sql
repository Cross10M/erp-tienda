-- Migración v1.2 — SKINs por negocio
-- La skin cambia SOLO la apariencia (colores, ambiente, tipografía).
-- Funcionalidad, módulos y tablas son exactamente los mismos.
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS skins (
  clave TEXT PRIMARY KEY,
  nombre TEXT NOT NULL,
  descripcion TEXT,
  es_estandar INTEGER NOT NULL DEFAULT 0
);

INSERT OR IGNORE INTO skins (clave,nombre,descripcion,es_estandar) VALUES
 ('valle_olmeca','Valle Olmeca','Estándar: menú de consola, granja, pirámide y cabeza olmeca, hora del día real',1),
 ('clasico_claro','Clásico Claro','Paneles claros y sobrios para quien prefiere lo tradicional',0),
 ('mercado','Mercado','Colores vivos de mercado mexicano, letreros grandes',0);

-- La skin elegida vive en configuracion como cualquier variable g_*
INSERT OR IGNORE INTO configuracion (negocio_id,clave,valor,descripcion)
VALUES (1,'g_skin','valle_olmeca','Skin visual del negocio');
