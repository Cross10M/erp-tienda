CREATE TABLE IF NOT EXISTS cortes_caja (
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  usuario_id INTEGER, departamento_id INTEGER,
  fondo_apertura_centavos INTEGER NOT NULL DEFAULT 0,
  ventas_efectivo_centavos INTEGER NOT NULL DEFAULT 0,
  ventas_tarjeta_centavos INTEGER NOT NULL DEFAULT 0,
  estado TEXT NOT NULL DEFAULT 'abierto' CHECK (estado IN ('abierto','cerrado')),
  abierto_en TEXT NOT NULL DEFAULT (datetime('now')), cerrado_en TEXT
);
CREATE TABLE IF NOT EXISTS campos_config (
  id INTEGER PRIMARY KEY, negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  pantalla TEXT NOT NULL, campo TEXT NOT NULL, etiqueta TEXT NOT NULL,
  activo INTEGER NOT NULL DEFAULT 1, obligatorio INTEGER NOT NULL DEFAULT 0,
  UNIQUE(negocio_id,pantalla,campo)
);
INSERT OR IGNORE INTO campos_config (negocio_id,pantalla,campo,etiqueta,obligatorio) VALUES
 (1,'cliente','telefono','Teléfono',1),(1,'cliente','email','Correo',0),(1,'cliente','rfc','RFC',0),
 (1,'cliente','direccion','Dirección',0),(1,'cliente','notas','Notas',0),
 (1,'proveedor','razon_comercial','Razón comercial',0),(1,'proveedor','rfc','RFC',0),
 (1,'proveedor','domicilio_fiscal','Domicilio fiscal',0),(1,'proveedor','vendedor','Vendedor',0),
 (1,'producto','codigo_barras','Código de barras',0),(1,'producto','concepto','Concepto genérico',0);
UPDATE configuracion SET valor='7a5df5ffa0dec2228d90b8d0a0f1b0767b748b0a41314c123075b8289e4e053f' WHERE clave='g_pin_gerente_hash';
