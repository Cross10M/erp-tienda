-- Migración v1.4 — Folios consecutivos visibles por entidad (la llave interna sigue siendo id/uuid)
PRAGMA foreign_keys = ON;
ALTER TABLE clientes ADD COLUMN folio TEXT;
ALTER TABLE proveedores ADD COLUMN folio TEXT;
ALTER TABLE almacenes ADD COLUMN folio TEXT;
ALTER TABLE compras ADD COLUMN folio TEXT;
UPDATE clientes SET folio='CLI-'||printf('%04d',id) WHERE folio IS NULL;
UPDATE proveedores SET folio='PROV-'||printf('%04d',id) WHERE folio IS NULL;
UPDATE almacenes SET folio='LOC-'||printf('%02d',id) WHERE folio IS NULL;
UPDATE compras SET folio='OC-'||printf('%04d',id) WHERE folio IS NULL;
CREATE UNIQUE INDEX IF NOT EXISTS ux_clientes_folio ON clientes(negocio_id,folio);
CREATE UNIQUE INDEX IF NOT EXISTS ux_proveedores_folio ON proveedores(negocio_id,folio);
CREATE UNIQUE INDEX IF NOT EXISTS ux_almacenes_folio ON almacenes(negocio_id,folio);
CREATE UNIQUE INDEX IF NOT EXISTS ux_compras_folio ON compras(negocio_id,folio);
