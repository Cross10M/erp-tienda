ALTER TABLE proveedores ADD COLUMN razon_comercial TEXT;
ALTER TABLE proveedores ADD COLUMN domicilio_fiscal TEXT;
ALTER TABLE proveedores ADD COLUMN domicilio_fisico TEXT;
ALTER TABLE proveedores ADD COLUMN vendedor TEXT;
ALTER TABLE proveedores ADD COLUMN pdf_fiscal_anexado INTEGER NOT NULL DEFAULT 0;
CREATE TABLE IF NOT EXISTS departamentos (
  id INTEGER PRIMARY KEY, negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  nombre TEXT NOT NULL, activo INTEGER NOT NULL DEFAULT 1,
  UNIQUE(negocio_id,nombre)
);
INSERT OR IGNORE INTO departamentos (negocio_id,nombre) VALUES (1,'Administración'),(1,'Ventas'),(1,'Almacén'),(1,'Compras');
ALTER TABLE usuarios ADD COLUMN departamento_id INTEGER REFERENCES departamentos(id);
