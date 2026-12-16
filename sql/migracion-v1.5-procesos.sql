-- v1.5 — procesos: proveedores por producto, documentos, facturas, campos fiscales
PRAGMA foreign_keys=ON;
ALTER TABLE productos ADD COLUMN concepto TEXT;
ALTER TABLE proveedores ADD COLUMN direccion TEXT;
ALTER TABLE proveedores ADD COLUMN opinion TEXT;
ALTER TABLE proveedores ADD COLUMN calificacion INTEGER;
ALTER TABLE clientes ADD COLUMN direccion_fiscal TEXT;
CREATE TABLE IF NOT EXISTS producto_proveedores (
  id INTEGER PRIMARY KEY,
  producto_id INTEGER NOT NULL REFERENCES productos(id),
  proveedor_id INTEGER NOT NULL REFERENCES proveedores(id),
  codigo_proveedor TEXT, precio_compra_centavos INTEGER,
  lead_time_dias REAL, es_principal INTEGER NOT NULL DEFAULT 0,
  activo INTEGER NOT NULL DEFAULT 1,
  UNIQUE(producto_id, proveedor_id)
);
CREATE TABLE IF NOT EXISTS documentos_proveedor (
  id INTEGER PRIMARY KEY, proveedor_id INTEGER NOT NULL REFERENCES proveedores(id),
  nombre_archivo TEXT NOT NULL, ruta TEXT NOT NULL,
  creado_en TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS facturas_solicitadas (
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  venta_id INTEGER REFERENCES ventas(id), folio TEXT,
  rfc TEXT NOT NULL, razon_social TEXT NOT NULL, direccion_fiscal TEXT,
  email TEXT, estado TEXT NOT NULL DEFAULT 'pendiente_timbrar',
  creado_en TEXT NOT NULL DEFAULT (datetime('now'))
);
INSERT OR IGNORE INTO configuracion (negocio_id, clave, valor) VALUES (1,'g_pin_gerente_hash','03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4');
