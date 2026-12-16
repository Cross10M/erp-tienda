-- ============================================================
-- Migración v1.1 — Módulos activables y etiquetas de pantalla
-- Idea: las tablas NO se borran ni se deshabilitan en la base.
-- Lo que se apaga es el MÓDULO: su menú, sus pantallas y su captura.
-- La tabla sigue existiendo (vacía o con historia) para cuando se active.
-- ============================================================
PRAGMA foreign_keys = ON;

-- Catálogo de módulos del sistema
CREATE TABLE IF NOT EXISTS modulos (
  clave TEXT PRIMARY KEY,              -- ventas, inventario, fiado...
  nombre_menu TEXT NOT NULL,           -- lo que ve el cliente: "Vender"
  descripcion TEXT,
  fase INTEGER NOT NULL DEFAULT 1,
  orden_menu INTEGER NOT NULL DEFAULT 99,
  tablas TEXT                          -- tablas que usa (documentación)
);

-- Qué módulos tiene encendidos cada negocio
CREATE TABLE IF NOT EXISTS negocio_modulos (
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  modulo_clave TEXT NOT NULL REFERENCES modulos(clave),
  activo INTEGER NOT NULL DEFAULT 0,   -- 1 = se ve en el menú y se captura
  activado_en TEXT,
  PRIMARY KEY (negocio_id, modulo_clave)
);

-- Etiquetas de pantalla: el nombre interno queda en minúsculas
-- (estándar SQL, no se rompen consultas) y la pantalla muestra
-- el encabezado como el cliente lo entiende, en MAYÚSCULAS si se quiere.
CREATE TABLE IF NOT EXISTS etiquetas_campos (
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  tabla TEXT NOT NULL,
  campo TEXT NOT NULL,                 -- nombre interno: precio_centavos
  etiqueta TEXT NOT NULL,              -- pantalla: PRECIO
  visible INTEGER NOT NULL DEFAULT 1,  -- 0 = campo oculto en captura
  obligatorio INTEGER NOT NULL DEFAULT 0,
  orden INTEGER NOT NULL DEFAULT 99,
  PRIMARY KEY (negocio_id, tabla, campo)
);

INSERT OR IGNORE INTO modulos (clave,nombre_menu,descripcion,fase,orden_menu,tablas) VALUES
 ('ventas','Vender','Punto de venta, tickets, cobro',1,1,'ventas, venta_detalle, pagos'),
 ('inventario','Inventario','Existencias, conteos, mermas, alertas de reorden',1,2,'productos, inventario, movimientos_inventario'),
 ('compras','Compras','Pedidos y recepción de proveedores',1,3,'proveedores, compras, compra_detalle'),
 ('fiado','Fiado','Clientes y cuentas por cobrar',2,4,'clientes, cuentas_por_cobrar, abonos'),
 ('cuentas_pagar','Lo que debo','Cuentas por pagar a proveedores',2,5,'cuentas_por_pagar, abonos'),
 ('planeacion','Planeación','ROP, EOQ, pronóstico, MPS/MRP',3,6,'parametros_producto'),
 ('produccion','Producción','Recetas/BOM y órdenes de producción',3,7,'bom_encabezado, bom_detalle, ordenes_produccion, estaciones'),
 ('calidad','Calidad','Defectos, mediciones, Pareto, Cp/Cpk',3,8,'defectos, mediciones'),
 ('reportes','Reportes','Ventas, margen, rotación, ABC',1,9,'vistas v_*');

-- Tienda de ejemplo: arranca solo con lo esencial (fase 1 + fiado,
-- porque en abarrotes el fiado existe desde el día uno).
INSERT OR IGNORE INTO negocio_modulos (negocio_id,modulo_clave,activo,activado_en)
SELECT 1, clave,
  CASE WHEN clave IN ('ventas','inventario','compras','fiado','reportes') THEN 1 ELSE 0 END,
  CASE WHEN clave IN ('ventas','inventario','compras','fiado','reportes') THEN datetime('now') END
FROM modulos;

-- Etiquetas de ejemplo para la pantalla de productos:
-- solo 5 campos visibles y obligatorios; el resto se captura después
-- o lo llena el sistema solo.
INSERT OR IGNORE INTO etiquetas_campos (negocio_id,tabla,campo,etiqueta,visible,obligatorio,orden) VALUES
 (1,'productos','codigo_barras','CÓDIGO DE BARRAS',1,0,1),
 (1,'productos','nombre','NOMBRE',1,1,2),
 (1,'productos','precio_centavos','PRECIO',1,1,3),
 (1,'productos','costo_centavos','COSTO',1,0,4),
 (1,'productos','categoria_id','CATEGORÍA',1,0,5),
 (1,'productos','sku','CLAVE INTERNA',0,0,6),
 (1,'productos','maneja_lote','MANEJA LOTE',0,0,7),
 (1,'productos','maneja_caducidad','MANEJA CADUCIDAD',0,0,8);

-- El menú que ve cada negocio = módulos activos, en orden
CREATE VIEW IF NOT EXISTS v_menu_negocio AS
SELECT nm.negocio_id, m.clave, m.nombre_menu, m.fase, m.orden_menu
FROM negocio_modulos nm JOIN modulos m ON m.clave = nm.modulo_clave
WHERE nm.activo = 1
ORDER BY m.orden_menu;

-- Productos como los ve la pantalla: encabezados en MAYÚSCULAS
-- y precio ya convertido de centavos a pesos.
CREATE VIEW IF NOT EXISTS v_productos_pantalla AS
SELECT sku AS "CLAVE", codigo_barras AS "CÓDIGO DE BARRAS", nombre AS "NOMBRE",
       costo_centavos/100.0 AS "COSTO $", precio_centavos/100.0 AS "PRECIO $"
FROM productos WHERE activo = 1;
