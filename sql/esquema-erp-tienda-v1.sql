-- ============================================================
-- ERP TIENDA v1 — Esquema base (SQLite, portable a PostgreSQL)
-- Principios:
--  1) negocio_id en todas las tablas operativas (multi-negocio futuro)
--  2) uuid en cada fila (sincronización futura sin choques de IDs)
--  3) movimientos_inventario es la VERDAD; inventario es el saldo rápido
--  4) Dinero en CENTAVOS (INTEGER), nunca flotante
--  5) Precio/costo se guardan como "foto" en el detalle de venta/compra
--  6) Nada se borra: activo=0 / estado='cancelada' (auditoría)
--  7) configuracion guarda las variables g_* del Excel de fórmulas
-- ============================================================
PRAGMA foreign_keys = ON;

-- ---------- NÚCLEO: negocio, configuración, usuarios ----------
CREATE TABLE negocios (
  id INTEGER PRIMARY KEY,
  uuid TEXT NOT NULL UNIQUE,
  nombre TEXT NOT NULL,
  giro TEXT NOT NULL DEFAULT 'tienda',        -- tienda, farmacia, restaurante...
  rfc TEXT,
  creado_en TEXT NOT NULL DEFAULT (datetime('now')),
  activo INTEGER NOT NULL DEFAULT 1
);

-- Variables globales del Excel: g_demanda_dia, g_lead_time_dias, etc.
CREATE TABLE configuracion (
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  clave TEXT NOT NULL,                        -- ej. 'g_nivel_servicio'
  valor TEXT NOT NULL,
  descripcion TEXT,
  PRIMARY KEY (negocio_id, clave)
);

-- Alias por giro: producto -> platillo / medicamento / artículo
CREATE TABLE alias_entidades (
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  entidad TEXT NOT NULL,                      -- producto, cliente, proveedor...
  nombre_visible TEXT NOT NULL,
  PRIMARY KEY (negocio_id, entidad)
);

CREATE TABLE usuarios (
  id INTEGER PRIMARY KEY,
  uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  nombre TEXT NOT NULL,
  rol TEXT NOT NULL CHECK (rol IN ('dueno','cajero','almacenista','contador')),
  pin_hash TEXT,                              -- NUNCA el PIN en texto plano
  activo INTEGER NOT NULL DEFAULT 1,
  creado_en TEXT NOT NULL DEFAULT (datetime('now'))
);

-- ---------- CATÁLOGOS ----------
CREATE TABLE categorias (
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  nombre TEXT NOT NULL, activo INTEGER NOT NULL DEFAULT 1,
  UNIQUE (negocio_id, nombre)
);

CREATE TABLE unidades_medida (
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  clave TEXT NOT NULL,                        -- pza, kg, lt, caja
  nombre TEXT NOT NULL,
  UNIQUE (negocio_id, clave)
);

CREATE TABLE proveedores (
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  nombre TEXT NOT NULL, contacto TEXT, telefono TEXT, email TEXT,
  rfc TEXT, dias_credito INTEGER NOT NULL DEFAULT 0,
  lead_time_dias REAL,                        -- días reales que tarda en surtir
  activo INTEGER NOT NULL DEFAULT 1,
  creado_en TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE clientes (
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  nombre TEXT NOT NULL, telefono TEXT, email TEXT, rfc TEXT,
  limite_credito_centavos INTEGER NOT NULL DEFAULT 0,
  activo INTEGER NOT NULL DEFAULT 1,
  creado_en TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE productos (
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  sku TEXT NOT NULL,
  codigo_barras TEXT,
  nombre TEXT NOT NULL,
  categoria_id INTEGER REFERENCES categorias(id),
  unidad_id INTEGER REFERENCES unidades_medida(id),
  costo_centavos INTEGER NOT NULL DEFAULT 0 CHECK (costo_centavos >= 0),
  precio_centavos INTEGER NOT NULL DEFAULT 0 CHECK (precio_centavos >= 0),
  maneja_lote INTEGER NOT NULL DEFAULT 0,     -- farmacia/alimentos: 1
  maneja_caducidad INTEGER NOT NULL DEFAULT 0,
  activo INTEGER NOT NULL DEFAULT 1,
  creado_en TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (negocio_id, sku)
);
CREATE INDEX idx_productos_barras ON productos(negocio_id, codigo_barras);

-- Parámetros de planeación por producto = entradas de EOQ/ROP/kanban del Excel
CREATE TABLE parametros_producto (
  producto_id INTEGER PRIMARY KEY REFERENCES productos(id),
  demanda_diaria REAL,                        -- g_demanda_dia por producto
  sigma_demanda_diaria REAL,                  -- desviación de la demanda
  lead_time_dias REAL,                        -- si NULL, usa el del proveedor/global
  nivel_servicio REAL DEFAULT 0.95,           -- g_nivel_servicio
  costo_orden_centavos INTEGER,               -- g_costo_orden
  costo_mantener_centavos INTEGER,            -- g_costo_mantener (anual por unidad)
  stock_minimo REAL NOT NULL DEFAULT 0,
  capacidad_contenedor REAL                   -- para kanban
);

CREATE TABLE producto_proveedor (
  producto_id INTEGER NOT NULL REFERENCES productos(id),
  proveedor_id INTEGER NOT NULL REFERENCES proveedores(id),
  costo_centavos INTEGER,
  lead_time_dias REAL,
  es_principal INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (producto_id, proveedor_id)
);

CREATE TABLE almacenes (
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  nombre TEXT NOT NULL, activo INTEGER NOT NULL DEFAULT 1,
  UNIQUE (negocio_id, nombre)
);

-- Saldo rápido (se recalcula desde movimientos; nunca es la única verdad)
CREATE TABLE inventario (
  producto_id INTEGER NOT NULL REFERENCES productos(id),
  almacen_id INTEGER NOT NULL REFERENCES almacenes(id),
  lote TEXT NOT NULL DEFAULT '',
  caducidad TEXT,
  cantidad REAL NOT NULL DEFAULT 0,
  PRIMARY KEY (producto_id, almacen_id, lote)
);

-- EL LIBRO MAYOR del inventario: cada entrada/salida queda registrada
CREATE TABLE movimientos_inventario (
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  producto_id INTEGER NOT NULL REFERENCES productos(id),
  almacen_id INTEGER NOT NULL REFERENCES almacenes(id),
  lote TEXT NOT NULL DEFAULT '',
  tipo TEXT NOT NULL CHECK (tipo IN ('apertura','compra','venta','ajuste','merma','devolucion','consumo_produccion','entrada_produccion')),
  cantidad REAL NOT NULL,                     -- con signo: + entra, - sale
  costo_unitario_centavos INTEGER,
  referencia_tipo TEXT,                       -- 'venta', 'compra', 'conteo'...
  referencia_id INTEGER,
  usuario_id INTEGER REFERENCES usuarios(id),
  motivo TEXT,
  creado_en TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX idx_mov_producto_fecha ON movimientos_inventario(producto_id, creado_en);

-- ---------- VENTAS Y COMPRAS ----------
CREATE TABLE ventas (
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  folio INTEGER NOT NULL,
  cliente_id INTEGER REFERENCES clientes(id), -- NULL = público general
  usuario_id INTEGER REFERENCES usuarios(id),
  estado TEXT NOT NULL DEFAULT 'completada' CHECK (estado IN ('completada','cancelada')),
  subtotal_centavos INTEGER NOT NULL DEFAULT 0,
  descuento_centavos INTEGER NOT NULL DEFAULT 0,
  impuestos_centavos INTEGER NOT NULL DEFAULT 0,
  total_centavos INTEGER NOT NULL DEFAULT 0,
  creado_en TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (negocio_id, folio)
);

CREATE TABLE venta_detalle (
  id INTEGER PRIMARY KEY,
  venta_id INTEGER NOT NULL REFERENCES ventas(id),
  producto_id INTEGER NOT NULL REFERENCES productos(id),
  cantidad REAL NOT NULL CHECK (cantidad > 0),
  precio_unitario_centavos INTEGER NOT NULL,  -- foto del precio al vender
  costo_unitario_centavos INTEGER NOT NULL    -- foto del costo (para margen real)
);

CREATE TABLE pagos (
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  venta_id INTEGER REFERENCES ventas(id),
  compra_id INTEGER,                          -- FK lógica a compras (abajo)
  forma TEXT NOT NULL CHECK (forma IN ('efectivo','tarjeta','transferencia','credito')),
  monto_centavos INTEGER NOT NULL CHECK (monto_centavos > 0),
  creado_en TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE compras (
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  proveedor_id INTEGER NOT NULL REFERENCES proveedores(id),
  folio_proveedor TEXT,
  estado TEXT NOT NULL DEFAULT 'recibida' CHECK (estado IN ('ordenada','recibida','cancelada')),
  fecha_orden TEXT, fecha_promesa TEXT, fecha_recepcion TEXT,
  total_centavos INTEGER NOT NULL DEFAULT 0,
  creado_en TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE compra_detalle (
  id INTEGER PRIMARY KEY,
  compra_id INTEGER NOT NULL REFERENCES compras(id),
  producto_id INTEGER NOT NULL REFERENCES productos(id),
  cantidad REAL NOT NULL CHECK (cantidad > 0),
  costo_unitario_centavos INTEGER NOT NULL
);

-- ---------- FASE 2: cuentas por cobrar / pagar ----------
CREATE TABLE cuentas_por_cobrar (
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  cliente_id INTEGER NOT NULL REFERENCES clientes(id),
  venta_id INTEGER REFERENCES ventas(id),
  monto_centavos INTEGER NOT NULL,
  saldo_centavos INTEGER NOT NULL,
  fecha_vencimiento TEXT,
  estado TEXT NOT NULL DEFAULT 'abierta' CHECK (estado IN ('abierta','pagada','vencida','cancelada')),
  creado_en TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE cuentas_por_pagar (
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  proveedor_id INTEGER NOT NULL REFERENCES proveedores(id),
  compra_id INTEGER REFERENCES compras(id),
  monto_centavos INTEGER NOT NULL,
  saldo_centavos INTEGER NOT NULL,
  fecha_vencimiento TEXT,
  estado TEXT NOT NULL DEFAULT 'abierta' CHECK (estado IN ('abierta','pagada','vencida','cancelada')),
  creado_en TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE abonos (
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  cuenta_cobrar_id INTEGER REFERENCES cuentas_por_cobrar(id),
  cuenta_pagar_id INTEGER REFERENCES cuentas_por_pagar(id),
  monto_centavos INTEGER NOT NULL CHECK (monto_centavos > 0),
  forma TEXT NOT NULL DEFAULT 'efectivo',
  creado_en TEXT NOT NULL DEFAULT (datetime('now')),
  CHECK ((cuenta_cobrar_id IS NULL) <> (cuenta_pagar_id IS NULL))
);

-- ---------- FASE 3: planeación, BOM y calidad (Lean Six Sigma) ----------
CREATE TABLE bom_encabezado (                 -- receta / lista de materiales
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  producto_id INTEGER NOT NULL REFERENCES productos(id),  -- producto terminado
  nombre TEXT NOT NULL, version INTEGER NOT NULL DEFAULT 1,
  activo INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE bom_detalle (
  bom_id INTEGER NOT NULL REFERENCES bom_encabezado(id),
  componente_id INTEGER NOT NULL REFERENCES productos(id),
  cantidad_por_unidad REAL NOT NULL CHECK (cantidad_por_unidad > 0),
  merma_esperada_pct REAL NOT NULL DEFAULT 0,
  PRIMARY KEY (bom_id, componente_id)
);

CREATE TABLE estaciones (
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  nombre TEXT NOT NULL, ciclo_seg REAL,       -- para takt / balanceo
  activo INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE ordenes_produccion (
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  bom_id INTEGER REFERENCES bom_encabezado(id),
  estacion_id INTEGER REFERENCES estaciones(id),
  planeado REAL NOT NULL DEFAULT 0,
  producido REAL NOT NULL DEFAULT 0,
  buenos REAL NOT NULL DEFAULT 0,
  paros_min REAL NOT NULL DEFAULT 0,          -- para OEE
  estado TEXT NOT NULL DEFAULT 'planeada' CHECK (estado IN ('planeada','en_proceso','terminada','cancelada')),
  fecha TEXT, creado_en TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE defectos (
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  orden_id INTEGER REFERENCES ordenes_produccion(id),
  tipo_defecto TEXT NOT NULL,                 -- para Pareto
  cantidad INTEGER NOT NULL DEFAULT 1,
  oportunidades INTEGER,                      -- para DPMO
  creado_en TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE mediciones (                     -- para Cp/Cpk, X̄-R, histograma
  id INTEGER PRIMARY KEY, uuid TEXT NOT NULL UNIQUE,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  variable TEXT NOT NULL,                     -- ej. 'peso_g', 'temperatura'
  valor REAL NOT NULL,
  limite_inferior REAL, limite_superior REAL,
  orden_id INTEGER REFERENCES ordenes_produccion(id),
  creado_en TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE auditoria_log (
  id INTEGER PRIMARY KEY,
  negocio_id INTEGER NOT NULL REFERENCES negocios(id),
  usuario_id INTEGER REFERENCES usuarios(id),
  tabla TEXT NOT NULL, registro_id INTEGER,
  accion TEXT NOT NULL, detalle TEXT,
  creado_en TEXT NOT NULL DEFAULT (datetime('now'))
);

-- ---------- VISTAS DE REPORTE (las fórmulas del Excel, en SQL) ----------
-- Inventario actual por producto
CREATE VIEW v_inventario_actual AS
SELECT p.negocio_id, p.id AS producto_id, p.sku, p.nombre,
       COALESCE(SUM(i.cantidad),0) AS existencia,
       p.costo_centavos, p.precio_centavos
FROM productos p LEFT JOIN inventario i ON i.producto_id = p.id
WHERE p.activo = 1
GROUP BY p.id;

-- ROP y EOQ por producto (Z aproximado por nivel de servicio)
CREATE VIEW v_planeacion_producto AS
SELECT p.sku, p.nombre, v.existencia,
  pp.demanda_diaria, pp.lead_time_dias, pp.nivel_servicio,
  CASE WHEN pp.nivel_servicio >= 0.99 THEN 2.33
       WHEN pp.nivel_servicio >= 0.95 THEN 1.65
       WHEN pp.nivel_servicio >= 0.90 THEN 1.28 ELSE 0.84 END AS z,
  (CASE WHEN pp.nivel_servicio >= 0.99 THEN 2.33
        WHEN pp.nivel_servicio >= 0.95 THEN 1.65
        WHEN pp.nivel_servicio >= 0.90 THEN 1.28 ELSE 0.84 END)
    * COALESCE(pp.sigma_demanda_diaria,0) * SQRT(COALESCE(pp.lead_time_dias,0)) AS stock_seguridad,
  pp.demanda_diaria * pp.lead_time_dias +
  (CASE WHEN pp.nivel_servicio >= 0.99 THEN 2.33
        WHEN pp.nivel_servicio >= 0.95 THEN 1.65
        WHEN pp.nivel_servicio >= 0.90 THEN 1.28 ELSE 0.84 END)
    * COALESCE(pp.sigma_demanda_diaria,0) * SQRT(COALESCE(pp.lead_time_dias,0)) AS punto_reorden,
  CASE WHEN pp.costo_mantener_centavos > 0 THEN
    SQRT(2 * pp.demanda_diaria * 365 * pp.costo_orden_centavos / pp.costo_mantener_centavos)
  END AS eoq
FROM productos p
JOIN v_inventario_actual v ON v.producto_id = p.id
LEFT JOIN parametros_producto pp ON pp.producto_id = p.id
WHERE p.activo = 1;

-- Productos que ya hay que pedir
CREATE VIEW v_alertas_reorden AS
SELECT * FROM v_planeacion_producto
WHERE punto_reorden IS NOT NULL AND existencia <= punto_reorden;

-- Ventas por día (para demanda, σ y pronóstico)
CREATE VIEW v_ventas_diarias AS
SELECT negocio_id, date(creado_en) AS fecha,
       COUNT(*) AS tickets, SUM(total_centavos)/100.0 AS venta_pesos
FROM ventas WHERE estado='completada'
GROUP BY negocio_id, date(creado_en);

-- Margen real por producto (con la foto de costo)
CREATE VIEW v_margen_producto AS
SELECT p.sku, p.nombre, SUM(d.cantidad) AS unidades_vendidas,
  SUM(d.cantidad*d.precio_unitario_centavos)/100.0 AS ingreso_pesos,
  SUM(d.cantidad*(d.precio_unitario_centavos-d.costo_unitario_centavos))/100.0 AS margen_pesos,
  CASE WHEN SUM(d.cantidad*d.precio_unitario_centavos)>0 THEN
    1.0*SUM(d.cantidad*(d.precio_unitario_centavos-d.costo_unitario_centavos))
      /SUM(d.cantidad*d.precio_unitario_centavos) END AS margen_pct
FROM venta_detalle d
JOIN ventas v ON v.id=d.venta_id AND v.estado='completada'
JOIN productos p ON p.id=d.producto_id
GROUP BY p.id;

-- Pareto de defectos
CREATE VIEW v_pareto_defectos AS
SELECT tipo_defecto, SUM(cantidad) AS frecuencia
FROM defectos GROUP BY tipo_defecto ORDER BY frecuencia DESC;

-- Cuentas vencidas (fase 2)
CREATE VIEW v_cuentas_vencidas AS
SELECT 'cobrar' AS tipo, id, saldo_centavos/100.0 AS saldo_pesos, fecha_vencimiento
FROM cuentas_por_cobrar WHERE estado='abierta' AND fecha_vencimiento < date('now')
UNION ALL
SELECT 'pagar', id, saldo_centavos/100.0, fecha_vencimiento
FROM cuentas_por_pagar WHERE estado='abierta' AND fecha_vencimiento < date('now');

-- ============================================================
-- DATOS DE EJEMPLO: tienda de abarrotes ficticia
-- ============================================================
INSERT INTO negocios (id,uuid,nombre,giro) VALUES (1,'neg-0001','Abarrotes La Esquina (ejemplo)','tienda');
INSERT INTO configuracion (negocio_id,clave,valor,descripcion) VALUES
 (1,'g_moneda','MXN','Moneda'),(1,'g_unidad','pieza','Unidad base'),
 (1,'g_turno_min','600','Minutos de operación al día'),
 (1,'g_nivel_servicio','0.95','Nivel de servicio'),
 (1,'g_lead_time_dias','3','Lead time general'),
 (1,'g_costo_orden','15000','Costo por orden en centavos ($150)'),
 (1,'g_alpha','0.30','Alpha pronóstico SES'),
 (1,'g_margen_objetivo','0.30','Margen objetivo');
INSERT INTO alias_entidades (negocio_id,entidad,nombre_visible) VALUES
 (1,'producto','Artículo'),(1,'cliente','Cliente'),(1,'proveedor','Proveedor');
INSERT INTO usuarios (id,uuid,negocio_id,nombre,rol) VALUES
 (1,'usr-0001',1,'Dueña (ejemplo)','dueno'),(2,'usr-0002',1,'Cajero (ejemplo)','cajero');
INSERT INTO unidades_medida (id,uuid,negocio_id,clave,nombre) VALUES
 (1,'uni-1',1,'pza','Pieza'),(2,'uni-2',1,'kg','Kilogramo');
INSERT INTO categorias (id,uuid,negocio_id,nombre) VALUES
 (1,'cat-1',1,'Abarrotes'),(2,'cat-2',1,'Bebidas'),(3,'cat-3',1,'Limpieza');
INSERT INTO proveedores (id,uuid,negocio_id,nombre,dias_credito,lead_time_dias) VALUES
 (1,'prov-1',1,'Distribuidora del Centro',15,3),(2,'prov-2',1,'Bebidas del Valle',7,2);
INSERT INTO almacenes (id,uuid,negocio_id,nombre) VALUES (1,'alm-1',1,'Tienda');
INSERT INTO productos (id,uuid,negocio_id,sku,codigo_barras,nombre,categoria_id,unidad_id,costo_centavos,precio_centavos) VALUES
 (1,'prod-1',1,'ARR-001','7501001','Arroz 1 kg',1,1,1800,2500),
 (2,'prod-2',1,'FRI-001','7501002','Frijol 1 kg',1,1,2400,3300),
 (3,'prod-3',1,'ACE-001','7501003','Aceite 1 L',1,1,3200,4300),
 (4,'prod-4',1,'REF-600','7501004','Refresco 600 ml',2,1,1100,1600),
 (5,'prod-5',1,'DET-001','7501005','Detergente 1 kg',3,1,2800,3900);
INSERT INTO parametros_producto (producto_id,demanda_diaria,sigma_demanda_diaria,lead_time_dias,nivel_servicio,costo_orden_centavos,costo_mantener_centavos,stock_minimo) VALUES
 (1,12,4,3,0.95,15000,360,20),(2,9,3,3,0.95,15000,480,15),
 (3,7,2.5,3,0.95,15000,640,12),(4,40,12,2,0.95,15000,220,60),
 (5,5,2,3,0.90,15000,560,8);
INSERT INTO inventario (producto_id,almacen_id,lote,cantidad) VALUES
 (1,1,'',85),(2,1,'',40),(3,1,'',18),(4,1,'',55),(5,1,'',22);
INSERT INTO movimientos_inventario (uuid,negocio_id,producto_id,almacen_id,tipo,cantidad,costo_unitario_centavos,referencia_tipo,usuario_id,motivo) VALUES
 ('mov-1',1,1,1,'apertura',85,1800,'conteo_inicial',1,'Migración de libreta: conteo físico'),
 ('mov-2',1,4,1,'apertura',55,1100,'conteo_inicial',1,'Migración de libreta: conteo físico');
INSERT INTO clientes (id,uuid,negocio_id,nombre,limite_credito_centavos) VALUES
 (1,'cli-1',1,'Vecina (fiado ejemplo)',50000);
INSERT INTO ventas (id,uuid,negocio_id,folio,cliente_id,usuario_id,subtotal_centavos,total_centavos) VALUES
 (1,'ven-1',1,1,NULL,2,5700,5700),(2,'ven-2',1,2,1,2,2500,2500);
INSERT INTO venta_detalle (venta_id,producto_id,cantidad,precio_unitario_centavos,costo_unitario_centavos) VALUES
 (1,4,2,1600,1100),(1,1,1,2500,1800),(2,1,1,2500,1800);
INSERT INTO pagos (uuid,negocio_id,venta_id,forma,monto_centavos) VALUES
 ('pag-1',1,1,'efectivo',5700),('pag-2',1,2,'credito',2500);
INSERT INTO cuentas_por_cobrar (uuid,negocio_id,cliente_id,venta_id,monto_centavos,saldo_centavos,fecha_vencimiento)
VALUES ('cxc-1',1,1,2,2500,2500,date('now','+7 days'));
