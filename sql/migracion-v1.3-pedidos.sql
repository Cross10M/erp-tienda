-- Migración v1.3 — Pedidos de venta (documento previo a la venta, patrón SAP: pedido -> entrega/venta -> pago)
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS pedidos (
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  folio INTEGER NOT NULL,
  cliente_id INTEGER REFERENCES clientes(id),
  estado TEXT NOT NULL DEFAULT 'pendiente' CHECK (estado IN ('pendiente','convertido','cancelado')),
  fecha_promesa TEXT, notas TEXT,
  total_centavos INTEGER NOT NULL DEFAULT 0,
  venta_id INTEGER REFERENCES ventas(id),
  creado_en TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (negocio_id, folio)
);
CREATE TABLE IF NOT EXISTS pedido_detalle (
  id INTEGER PRIMARY KEY,
  pedido_id INTEGER NOT NULL REFERENCES pedidos(id),
  producto_id INTEGER NOT NULL REFERENCES productos(id),
  cantidad REAL NOT NULL CHECK (cantidad > 0),
  precio_unitario_centavos INTEGER NOT NULL
);
