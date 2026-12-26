#!/usr/bin/env python3
"""
ERP Tienda v1.0 explorador.1 — MVP local-first
- Solo biblioteca estándar de Python: no hay que instalar nada más.
- Escucha SOLO en 127.0.0.1 (esta computadora), no en internet.
- La base es erp-tienda.db (SQLite) junto a este archivo.
- Consultas parametrizadas siempre. Dinero en centavos.
"""
import json, os, sqlite3, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "erp-tienda.db")
NEGOCIO = 1

def db():
    con = sqlite3.connect(DB, timeout=10)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON"); con.execute("PRAGMA journal_mode=WAL"); con.execute("PRAGMA busy_timeout=10000")
    return con

ESQUEMA_EMBEBIDO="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"

def asegurar_base():
    _con=db()
    for _t in ("productos","clientes","proveedores","catalogo_codigos"):
        try:
            _cols=[r[1] for r in _con.execute(f"PRAGMA table_info({_t})")]
            if _cols and "activo" not in _cols:
                _con.execute(f"ALTER TABLE {_t} ADD COLUMN activo INTEGER NOT NULL DEFAULT 1")
            if _t=="catalogo_codigos" and _cols:
                _con.execute("UPDATE catalogo_codigos SET activo=0 WHERE activo IS NULL")
        except Exception: pass
    _con.commit();_con.close()  # estatus_catalogo
    """Crea/completa la base si falta o es de una versión anterior.
    Así nunca queda la pantalla en blanco por una tabla faltante."""
    con = db()
    tablas = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if "negocios" not in tablas:
        import gzip, base64
        con.executescript(gzip.decompress(base64.b64decode(ESQUEMA_EMBEBIDO)).decode())
        con.commit()

    # Catálogo de códigos precargado: se crea y fusiona sin pisar la base existente
    con.execute("""CREATE TABLE IF NOT EXISTS catalogo_codigos(
     codigo TEXT PRIMARY KEY, nombre TEXT, marca TEXT, presentacion TEXT, categoria TEXT,
     fuente TEXT DEFAULT 'Open Food Facts (ODbL)')""")
    if con.execute("SELECT COUNT(*) FROM catalogo_codigos").fetchone()[0]==0:
        ruta_cat=os.path.join(BASE,"catalogo-mexico.csv")
        if os.path.exists(ruta_cat):
            import csv as _csv
            with open(ruta_cat,encoding="utf-8") as _f:
                con.executemany("INSERT OR IGNORE INTO catalogo_codigos VALUES (?,?,?,?,?,'Open Food Facts (ODbL)')",
                    [(r["codigo"],r["nombre"][:200],r["marca"][:120],r["presentacion"][:60],r["categoria"][:200])
                     for r in _csv.DictReader(_f)])
    con.commit()
    # migraciones idempotentes para bases de versiones anteriores
    for f in ("migracion-v1.1-modulos.sql", "migracion-v1.2-skins.sql", "migracion-v1.3-pedidos.sql", "migracion-v1.4-folios.sql", "datos-prueba-abarrotes.sql", "migracion-v1.5-procesos.sql", "migracion-v1.6-clientes.sql", "migracion-v1.7-proveedores-departamentos.sql", "migracion-v1.8-caja-config.sql"):
        ruta = os.path.join(BASE, "sql", f)
        if os.path.exists(ruta):
            try: con.executescript(open(ruta, encoding="utf-8").read())
            except sqlite3.Error: pass
    # Rebanada 1 v1.1: columnas/tablas validadas en simulacion v7 (idempotente)
    def _col(tabla, col, tipo):
        if col not in [r[1] for r in con.execute(f"PRAGMA table_info({tabla})")]:
            con.execute(f"ALTER TABLE {tabla} ADD COLUMN {col} {tipo}")
    _col("proveedores","dias_surte","TEXT"); _col("proveedores","frecuencia_surtido","TEXT"); _col("proveedores","tipo","TEXT")
    _col("productos","categoria","TEXT"); _col("productos","marca","TEXT"); _col("productos","presentacion","TEXT")
    _col("productos","unidad_medida","TEXT"); _col("productos","vigencia_dias","INTEGER")
    _col("producto_proveedores","vigencia_dias","INTEGER")
    _col("venta_detalle","descuento_pct","REAL DEFAULT 0")
    _col("venta_detalle","descuento_motivo","TEXT")
    _col("venta_detalle","precio_lista_centavos","INTEGER")
    _col("pagos","recibido_centavos","INTEGER DEFAULT 0")
    _col("pagos","cambio_centavos","INTEGER DEFAULT 0")
    con.execute('''CREATE TABLE IF NOT EXISTS promociones(
      id INTEGER PRIMARY KEY, uuid TEXT, negocio_id INTEGER, nombre TEXT,
      descuento_pct REAL, fecha_inicio TEXT, fecha_fin TEXT, activo INTEGER DEFAULT 1)''')
    con.execute('''CREATE TABLE IF NOT EXISTS actividades(
      id INTEGER PRIMARY KEY, uuid TEXT, negocio_id INTEGER, folio TEXT,
      descripcion TEXT NOT NULL, frecuencia_dias INTEGER NOT NULL,
      frecuencia_etiqueta TEXT, ultima_vez TEXT, proxima_vez TEXT,
      activo INTEGER DEFAULT 1, creado_en TEXT DEFAULT (datetime('now','localtime')))''')
    con.execute('''CREATE TABLE IF NOT EXISTS actividades_registro(
      id INTEGER PRIMARY KEY, uuid TEXT, negocio_id INTEGER, actividad_id INTEGER,
      fecha TEXT, creado_en TEXT DEFAULT (datetime('now','localtime')))''')
    con.execute('''CREATE TABLE IF NOT EXISTS caja_movimientos(
      id INTEGER PRIMARY KEY, uuid TEXT, negocio_id INTEGER, tipo TEXT,
      entrada_centavos INTEGER DEFAULT 0, salida_centavos INTEGER DEFAULT 0,
      referencia_tipo TEXT, referencia_id INTEGER, creado_en TEXT DEFAULT (datetime('now','localtime')))''')
    con.commit(); con.close()
    # Simulacion inicial de actividades (Miguel, 2026-12-25): solo si la
    # tabla esta vacia, para que el checklist diario se vea funcionando.
    _c=db()
    _vacia=_c.execute("SELECT COUNT(*) FROM actividades WHERE negocio_id=?",(NEGOCIO,)).fetchone()[0]==0
    _c.close()
    if _vacia:
        try: cargar_actividades_ejemplo()
        except Exception: pass


def _consultar(con, q):
    inv=[]
    for r in q('''SELECT p.id,p.sku,p.nombre,p.precio_centavos,
        COALESCE(SUM(i.cantidad),0) existencia,
        (SELECT COALESCE(SUM(d.cantidad),0)/30.0 FROM venta_detalle d JOIN ventas v ON v.id=d.venta_id
          WHERE d.producto_id=p.id AND v.estado='completada' AND v.creado_en>=date('now','-30 days')) demanda_diaria,
        (SELECT pr.nombre FROM producto_proveedores pp JOIN proveedores pr ON pr.id=pp.proveedor_id
          WHERE pp.producto_id=p.id AND pp.activo=1 ORDER BY pp.es_principal DESC LIMIT 1) proveedor,
        (SELECT pr.dias_surte FROM producto_proveedores pp JOIN proveedores pr ON pr.id=pp.proveedor_id
          WHERE pp.producto_id=p.id AND pp.activo=1 ORDER BY pp.es_principal DESC LIMIT 1) dias_surte,
        (SELECT pp.lead_time_dias FROM producto_proveedores pp
          WHERE pp.producto_id=p.id AND pp.activo=1 ORDER BY pp.es_principal DESC LIMIT 1) lead_time_dias
        FROM productos p LEFT JOIN inventario i ON i.producto_id=p.id
        WHERE p.negocio_id=? AND p.activo=1 GROUP BY p.id ORDER BY p.nombre''',(NEGOCIO,)):
        dem=r["demanda_diaria"] or 0; lead=r["lead_time_dias"] or 3
        punto=round(dem*lead,2) if dem>0 else None
        estado="SIN DATOS" if punto is None else ("PEDIR" if r["existencia"]<=punto else "OK")
        r.update(punto_reorden=punto, estado_reorden=estado,
                 cantidad_sugerida=(max(int(punto+dem*7-r["existencia"]+0.999),0) if estado=="PEDIR" else 0))
        inv.append(r)
    pagos=[]
    for r in q('''SELECT cp.saldo_centavos,cp.fecha_vencimiento,pr.nombre proveedor,pr.dias_credito,
        c.folio AS oc_folio, CAST(julianday(cp.fecha_vencimiento)-julianday(date('now','localtime')) AS INTEGER) dias_para_vencer
        FROM cuentas_por_pagar cp JOIN proveedores pr ON pr.id=cp.proveedor_id
        LEFT JOIN compras c ON c.id=cp.compra_id
        WHERE cp.negocio_id=? AND cp.saldo_centavos>0 ORDER BY cp.fecha_vencimiento''',(NEGOCIO,)):
        d=r["dias_para_vencer"]
        r["estatus"]="VENCIDO" if d is not None and d<0 else ("POR VENCER" if d is not None and d<=3 else "PENDIENTE")
        pagos.append(r)
    est=q('''SELECT
      (SELECT COUNT(*) FROM ventas WHERE negocio_id=? AND estado='completada' AND date(creado_en,'localtime')=date('now','localtime')) tickets_hoy,
      (SELECT COALESCE(SUM(total_centavos),0) FROM ventas WHERE negocio_id=? AND estado='completada' AND date(creado_en,'localtime')=date('now','localtime')) venta_hoy_centavos,
      (SELECT COALESCE(SUM(descuento_centavos),0) FROM ventas WHERE negocio_id=? AND estado='completada' AND date(creado_en,'localtime')=date('now','localtime')) descuentos_hoy_centavos,
      (SELECT COALESCE(SUM(total_centavos),0) FROM ventas WHERE negocio_id=? AND estado='completada' AND creado_en>=date('now','-7 days')) venta_semana_centavos,
      (SELECT COUNT(*) FROM ventas WHERE negocio_id=? AND estado='completada') tickets_total,
      (SELECT COUNT(*) FROM ventas WHERE negocio_id=? AND estado='completada' AND cliente_id IS NULL) tickets_generico
      ''',(NEGOCIO,)*6)[0]
    est["ticket_promedio_centavos"]=int(est["venta_hoy_centavos"]/est["tickets_hoy"]) if est["tickets_hoy"] else 0
    est["pct_cliente_generico"]=round(100.0*est["tickets_generico"]/est["tickets_total"],1) if est["tickets_total"] else None
    est["top_margen"]=q("SELECT nombre,unidades_vendidas,margen_pesos FROM v_margen_producto ORDER BY margen_pesos DESC LIMIT 10")
    cad=[]
    for r in q('''SELECT p.sku,p.nombre,i.lote,i.caducidad,i.cantidad,
        CAST(julianday(i.caducidad)-julianday(date('now','localtime')) AS INTEGER) dias_restantes
        FROM inventario i JOIN productos p ON p.id=i.producto_id
        WHERE i.caducidad IS NOT NULL AND i.cantidad>0 ORDER BY i.caducidad'''):
        d=r["dias_restantes"]
        r["descuento_pct"]=30 if d==1 else 20 if d==2 else 10 if d==3 else 0
        r["estatus"]="CADUCADO - BAJA/MERMA" if d is not None and d<0 else ("POR CADUCAR" if d is not None and d<=3 else "VIGENTE")
        cad.append(r)
    caja=q('''SELECT COALESCE(SUM(entrada_centavos),0) entradas_centavos,
        COALESCE(SUM(salida_centavos),0) salidas_centavos,
        COALESCE(SUM(entrada_centavos-salida_centavos),0) saldo_movimientos_centavos
        FROM caja_movimientos WHERE negocio_id=?''',(NEGOCIO,))[0]
    return {"inventario":inv,"pagos":pagos,"estadisticas":est,"caducidad":cad,"caja":caja}



def cargar_simulacion():
    """Carga UNA sola vez la base simulada de 30 dias (validada en Excel v7)
    sobre los productos/proveedores/clientes de prueba ya existentes, para que
    Consultar se pueda gestionar con datos: ventas con descuento, caja
    entrada/salida, reorden, ordenes de compra, pagos por vencer/vencidos y
    caducidad 10/20/30. No se ejecuta sola: solo con el boton en Consultar.
    Todo registro lleva uuid con prefijo sim- y la bandera en configuracion
    impide cargarla dos veces. Las ventas historicas NO descuentan el
    inventario actual (es la foto de hoy); algunos productos quedan bajos
    a proposito para que el reorden marque PEDIR."""
    import random
    from datetime import datetime, timedelta, timezone
    con = db()
    try:
        if con.execute("SELECT 1 FROM configuracion WHERE negocio_id=? AND clave='simulacion_30_dias'", (NEGOCIO,)).fetchone():
            return {"ya_cargada": True, "mensaje": "La simulación de 30 días ya estaba cargada; no se duplicó nada."}
        productos = [dict(r) for r in con.execute(
            "SELECT id,sku,nombre,costo_centavos,precio_centavos FROM productos WHERE negocio_id=? AND activo=1 ORDER BY id", (NEGOCIO,))]
        proveedores = [dict(r) for r in con.execute(
            "SELECT id,nombre,dias_credito FROM proveedores WHERE negocio_id=? AND activo=1 ORDER BY id", (NEGOCIO,))]
        clientes = [r[0] for r in con.execute(
            "SELECT id FROM clientes WHERE negocio_id=? AND activo=1 ORDER BY id", (NEGOCIO,))]
        if len(productos) < 10 or not proveedores:
            raise ValueError("Primero deben existir productos y proveedores de prueba para cargar la simulación")
        rng = random.Random(20261219)
        con.execute("BEGIN")
        # Proveedores: dias que surte / frecuencia / tipo (sin pisar lo capturado)
        patrones = [("LUN,MIE,VIE", "semanal", "Distribuidor"), ("JUE", "catorcenal", "Ruta fabricante"),
                    ("LUN A SAB", "semanal", "Mayorista"), ("MAR,VIE", "semanal", "Distribuidor"),
                    ("LUN", "catorcenal", "Productor local")]
        for i, pr in enumerate(proveedores):
            dias, frec, tipo = patrones[i % len(patrones)]
            con.execute("UPDATE proveedores SET dias_surte=COALESCE(dias_surte,?),"
                        "frecuencia_surtido=COALESCE(frecuencia_surtido,?),tipo=COALESCE(tipo,?) WHERE id=?",
                        (dias, frec, tipo, pr["id"]))
        # Producto-proveedor principal con lead time y vigencia
        vigencias = [7, 14, 30, 90, 180]
        for i, prod in enumerate(productos):
            prov = proveedores[(i * 7) % len(proveedores)]
            con.execute("INSERT OR IGNORE INTO producto_proveedores"
                        "(producto_id,proveedor_id,precio_compra_centavos,lead_time_dias,es_principal,activo,vigencia_dias)"
                        " VALUES (?,?,?,?,1,1,?)",
                        (prod["id"], prov["id"], prod["costo_centavos"], 1 + (i % 5), vigencias[i % len(vigencias)]))
            con.execute("UPDATE productos SET vigencia_dias=COALESCE(vigencia_dias,?) WHERE id=?",
                        (vigencias[i % len(vigencias)], prod["id"]))
        # Ventas de 30 dias: demanda concentrada en los primeros productos
        pesos = [max(1.0, 30.0 - i * 0.35) for i in range(len(productos))]
        ahora = datetime.now(timezone.utc).replace(tzinfo=None)
        folio = con.execute("SELECT COALESCE(MAX(folio),0) FROM ventas WHERE negocio_id=?", (NEGOCIO,)).fetchone()[0]
        tickets = 0
        for dia in range(29, -1, -1):
            for _ in range(rng.randint(14, 24)):
                folio += 1; tickets += 1
                fecha = ahora - timedelta(days=dia, hours=rng.randint(0, 9), minutes=rng.randint(0, 59))
                cliente = rng.choice(clientes) if clientes and rng.random() < 0.10 else None
                items = {}
                for _ in range(rng.randint(1, 4)):
                    prod = rng.choices(productos, weights=pesos)[0]
                    items[prod["id"]] = items.get(prod["id"], 0) + rng.randint(1, 2)
                subtotal = descuento = total = 0; detalle = []
                for pid, cant in items.items():
                    prod = next(x for x in productos if x["id"] == pid)
                    pct = rng.choice([0, 0, 0, 0, 0, 10, 20, 30])
                    motivo = {10: "Por caducar 3 días", 20: "Por caducar 2 días", 30: "Por caducar 1 día"}.get(pct)
                    lista = prod["precio_centavos"]
                    final = int(round(lista * (100 - pct) / 100))
                    subtotal += lista * cant; descuento += (lista - final) * cant; total += final * cant
                    detalle.append((pid, cant, final, prod["costo_centavos"], pct, motivo, lista))
                cur = con.execute("INSERT INTO ventas(uuid,negocio_id,folio,cliente_id,usuario_id,estado,"
                                  "subtotal_centavos,descuento_centavos,total_centavos,creado_en)"
                                  " VALUES (?,?,?,?,2,'completada',?,?,?,?)",
                                  (f"sim-venta-{folio}", NEGOCIO, folio, cliente, subtotal, descuento, total,
                                   fecha.strftime("%Y-%m-%d %H:%M:%S")))
                vid = cur.lastrowid
                con.executemany("INSERT INTO venta_detalle(venta_id,producto_id,cantidad,precio_unitario_centavos,"
                                "costo_unitario_centavos,descuento_pct,descuento_motivo,precio_lista_centavos)"
                                " VALUES (?,?,?,?,?,?,?,?)",
                                [(vid, *d) for d in detalle])
                recibido = ((total + 4999) // 5000) * 5000  # billete siguiente de $50
                con.execute("INSERT INTO pagos(uuid,negocio_id,venta_id,forma,monto_centavos,creado_en,"
                            "recibido_centavos,cambio_centavos) VALUES (?,?,?,'efectivo',?,?,?,?)",
                            (f"sim-pago-{folio}", NEGOCIO, vid, total, fecha.strftime("%Y-%m-%d %H:%M:%S"),
                             recibido, recibido - total))
                con.execute("INSERT INTO caja_movimientos(uuid,negocio_id,tipo,entrada_centavos,salida_centavos,"
                            "referencia_tipo,referencia_id,creado_en) VALUES (?,?, 'venta',?,?, 'venta',?,?)",
                            (f"sim-caja-{folio}", NEGOCIO, recibido, recibido - total, vid,
                             fecha.strftime("%Y-%m-%d %H:%M:%S")))
        # Ordenes de compra + pagos pendientes: vencido / por vencer / pendiente
        vencimientos = [-6, -2, 1, 3, 7, 14, 21, 30]
        for i, dias_vence in enumerate(vencimientos):
            prov = proveedores[(i * 3) % len(proveedores)]
            lineas = [productos[(i * 11 + j * 7) % len(productos)] for j in range(4)]
            total_oc = sum(int(round(p["costo_centavos"] * rng.randint(12, 48))) for p in lineas)
            fecha_orden = (ahora - timedelta(days=max(0, (prov["dias_credito"] or 7) - dias_vence))).date()
            cur = con.execute("INSERT INTO compras(uuid,negocio_id,proveedor_id,estado,fecha_orden,fecha_recepcion,"
                              "total_centavos,folio) VALUES (?,?,?,'recibida',?,?,?,?)",
                              (f"sim-oc-{i+1}", NEGOCIO, prov["id"], fecha_orden.isoformat(),
                               fecha_orden.isoformat(), total_oc, str(9001 + i)))
            cid = cur.lastrowid
            for p_ in lineas:
                con.execute("INSERT INTO compra_detalle(compra_id,producto_id,cantidad,costo_unitario_centavos)"
                            " VALUES (?,?,?,?)", (cid, p_["id"], rng.randint(12, 48), p_["costo_centavos"]))
            vence = (ahora.date() + timedelta(days=dias_vence)).isoformat()
            con.execute("INSERT INTO cuentas_por_pagar(uuid,negocio_id,proveedor_id,compra_id,monto_centavos,"
                        "saldo_centavos,fecha_vencimiento,estado) VALUES (?,?,?,?,?,?,?,'abierta')",
                        (f"sim-cxp-{i+1}", NEGOCIO, prov["id"], cid, total_oc, total_oc, vence))
        # Caducidad: lotes a 1/2/3/10 dias y uno caducado para baja/merma
        hoy = ahora.date()
        for i, dias in enumerate([1, 2, 3, 10, -1]):
            prod = productos[i * 3]
            con.execute("INSERT INTO inventario(producto_id,almacen_id,lote,caducidad,cantidad) VALUES (?,1,?,?,?)"
                        " ON CONFLICT(producto_id,almacen_id,lote) DO UPDATE SET caducidad=excluded.caducidad,"
                        "cantidad=excluded.cantidad",
                        (prod["id"], f"SIM-LOTE-{i+1}", (hoy + timedelta(days=dias)).isoformat(), 6 + i * 2))
        # Existencias bajas en productos de alta demanda -> reorden PEDIR
        for i in range(min(30, len(productos))):
            con.execute("INSERT INTO inventario(producto_id,almacen_id,lote,cantidad) VALUES (?,1,'',?)"
                        " ON CONFLICT(producto_id,almacen_id,lote) DO UPDATE SET cantidad=excluded.cantidad",
                        (productos[i]["id"], 1 + (i % 3)))
        con.execute("INSERT INTO configuracion(negocio_id,clave,valor,descripcion) VALUES (?,?,?,?)",
                    (NEGOCIO, "simulacion_30_dias", ahora.strftime("%Y-%m-%d %H:%M:%S"),
                     "Base simulada de 30 días cargada para Consultar"))
        con.commit()
        return {"ya_cargada": False, "tickets": tickets, "ordenes_compra": len(vencimientos),
                "mensaje": f"Simulación cargada: {tickets} tickets de 30 días, {len(vencimientos)} órdenes de compra "
                           "con pagos vencidos/por vencer/pendientes y lotes por caducar."}
    except Exception:
        con.rollback(); raise
    finally:
        con.close()

def _productos_con_precio_final(q):
    """Productos activos con el descuento por caducidad que aplicara la venta
    (regla Miguel: 3 dias 10%, 2 dias 20%, 1 dia 30%), para que la Cuenta
    muestre el total real que se va a cobrar y el candado de efectivo no
    bloquee un pago que si alcanza el total con descuento."""
    rows = q("""SELECT p.id, p.sku, p.codigo_barras, p.nombre, p.precio_centavos, p.costo_centavos,
                       COALESCE(SUM(i.cantidad),0) AS existencia,
                       (SELECT CAST(julianday(i2.caducidad)-julianday(date('now','localtime')) AS INTEGER)
                        FROM inventario i2 WHERE i2.producto_id=p.id AND i2.cantidad>0
                          AND i2.caducidad IS NOT NULL ORDER BY i2.caducidad LIMIT 1) AS dias_caducidad
                FROM productos p LEFT JOIN inventario i ON i.producto_id=p.id
                WHERE p.negocio_id=? AND p.activo=1 GROUP BY p.id ORDER BY p.nombre""", (NEGOCIO,))
    for r in rows:
        d = r.get("dias_caducidad")
        pct = {3:10, 2:20, 1:30}.get(d, 0) if d is not None else 0
        r["descuento_pct"] = pct
        r["precio_final_centavos"] = int(round(r["precio_centavos"] * (100-pct)/100))
    return rows


def estado():
    con = db()
    q = lambda sql, p=(): [dict(r) for r in con.execute(sql, p)]
    data = {
        "negocio": q("SELECT nombre, giro FROM negocios WHERE id=?", (NEGOCIO,))[0],
        "menu": q("SELECT clave, nombre_menu FROM v_menu_negocio WHERE negocio_id=?", (NEGOCIO,)),
        "skin": os.environ.get("ERP_SKIN") or (q("SELECT valor FROM configuracion WHERE negocio_id=? AND clave='g_skin'", (NEGOCIO,)) or [{"valor": "valle_olmeca"}])[0]["valor"],
        "skins": q("SELECT clave, nombre FROM skins"),
        "productos": _productos_con_precio_final(q),
        "alertas": q("SELECT sku, nombre, existencia, punto_reorden FROM v_alertas_reorden"),
        "fiado": q("""SELECT c.id, cl.nombre AS cliente, c.saldo_centavos, c.fecha_vencimiento
                      FROM cuentas_por_cobrar c JOIN clientes cl ON cl.id=c.cliente_id
                      WHERE c.negocio_id=? AND c.estado='abierta' AND c.saldo_centavos>0""", (NEGOCIO,)),
        "ventas_hoy": q("""SELECT COUNT(*) AS tickets, COALESCE(SUM(total_centavos),0) AS total_centavos
                           FROM ventas WHERE negocio_id=? AND estado='completada'
                           AND date(creado_en,'localtime')=date('now','localtime')""", (NEGOCIO,))[0],
        "margen": q("SELECT nombre, unidades_vendidas, margen_pesos, margen_pct FROM v_margen_producto ORDER BY margen_pesos DESC"),
        "clientes": q("SELECT id, folio, nombre, telefono, email, rfc, limite_credito_centavos, activo FROM clientes WHERE negocio_id=? AND activo=1", (NEGOCIO,)),
        "pedidos": q("""SELECT pe.id, pe.folio, pe.estado, pe.total_centavos, pe.fecha_promesa,
                                 COALESCE(cl.nombre,'Público general') AS cliente
                          FROM pedidos pe LEFT JOIN clientes cl ON cl.id=pe.cliente_id
                          WHERE pe.negocio_id=? ORDER BY pe.id DESC LIMIT 20""", (NEGOCIO,)),
        "compras": q("""SELECT c.id, c.estado, c.total_centavos, pr.nombre AS proveedor
                        FROM compras c JOIN proveedores pr ON pr.id=c.proveedor_id
                        WHERE c.negocio_id=? ORDER BY c.id DESC LIMIT 20""", (NEGOCIO,)),
        "ventas_recientes": q("SELECT folio,total_centavos,estado,creado_en FROM ventas WHERE negocio_id=? ORDER BY id DESC LIMIT 10",(NEGOCIO,)),
        "almacenes": q("SELECT id,folio,nombre FROM almacenes WHERE negocio_id=? AND activo=1",(NEGOCIO,)),
        "cuentas_pagar": q("""SELECT cp.id,cp.saldo_centavos,cp.fecha_vencimiento,pr.nombre AS proveedor
                              FROM cuentas_por_pagar cp JOIN proveedores pr ON pr.id=cp.proveedor_id
                              WHERE cp.negocio_id=? AND cp.saldo_centavos>0 ORDER BY cp.fecha_vencimiento""",(NEGOCIO,)),
        "metricas": q("""SELECT
          (SELECT COALESCE(SUM(total_centavos),0) FROM ventas WHERE negocio_id=? AND date(creado_en)=date('now')) AS ventas_hoy,
          (SELECT COALESCE(SUM(total_centavos),0) FROM ventas WHERE negocio_id=? AND creado_en>=date('now','-7 days')) AS ventas_semana,
          (SELECT COALESCE(SUM(saldo_centavos),0) FROM cuentas_por_cobrar WHERE negocio_id=? AND saldo_centavos>0) AS por_cobrar,
          (SELECT COALESCE(SUM(saldo_centavos),0) FROM cuentas_por_pagar WHERE negocio_id=? AND saldo_centavos>0) AS por_pagar,
          (SELECT COUNT(*) FROM productos WHERE negocio_id=? AND activo=1) AS productos,
          (SELECT COUNT(*) FROM pedidos WHERE negocio_id=? AND estado='pendiente') AS pedidos_pendientes""",
          (NEGOCIO,)*6)[0],
        "siguiente_sku": "NP-%06d" % (q("SELECT COALESCE(MAX(CAST(substr(sku,4) AS INTEGER)),0)+1 AS n FROM productos WHERE negocio_id=? AND sku LIKE 'NP-%'",(NEGOCIO,))[0]["n"]),
        "producto_proveedores": q("""SELECT pp.producto_id, pr.folio, pr.nombre, pp.precio_compra_centavos, pp.lead_time_dias, pp.es_principal
                                     FROM producto_proveedores pp JOIN proveedores pr ON pr.id=pp.proveedor_id WHERE pp.activo=1"""),
        "tablas_depto":TABLAS_DEPTO,"departamentos": q("SELECT id,nombre FROM departamentos WHERE negocio_id=? AND activo=1",(NEGOCIO,)),
        "usuarios": q("""SELECT u.id,u.nombre,u.rol,u.activo,COALESCE(d.nombre,'Sin departamento') AS departamento
                             FROM usuarios u LEFT JOIN departamentos d ON d.id=u.departamento_id WHERE u.negocio_id=?""",(NEGOCIO,)),
        "modulos_config": q("SELECT m.clave,m.nombre_menu,nm.activo FROM modulos m JOIN negocio_modulos nm ON nm.modulo_clave=m.clave WHERE nm.negocio_id=? ORDER BY m.orden_menu",(NEGOCIO,)),
        "campos_config": q("SELECT id,pantalla,campo,etiqueta,activo,obligatorio FROM campos_config WHERE negocio_id=? ORDER BY pantalla,id",(NEGOCIO,)),
        "corte_abierto": (q("SELECT * FROM cortes_caja WHERE negocio_id=? AND estado='abierto' ORDER BY id DESC LIMIT 1",(NEGOCIO,)) or [None])[0],
        "metadata_tablas": metadata_tablas(),
        "tablas": q("""SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"""),
        "proveedores": q("SELECT id, folio, nombre, telefono, tipo, dias_surte, frecuencia_surtido, dias_credito FROM proveedores WHERE negocio_id=? AND activo=1", (NEGOCIO,)),
        "consultar": _consultar(con, q),
        "actividades": q("""SELECT id,folio,descripcion,frecuencia_dias,frecuencia_etiqueta,
            ultima_vez,proxima_vez,activo,
            CASE WHEN activo=1 AND (proxima_vez IS NULL OR proxima_vez<=date('now','localtime'))
                 THEN 1 ELSE 0 END pendiente,
            CAST(julianday(date('now','localtime'))-julianday(proxima_vez) AS INTEGER) dias_atraso
            FROM actividades WHERE negocio_id=? ORDER BY activo DESC, proxima_vez, id""",(NEGOCIO,)),
    }
    con.close()
    return data


FRECUENCIAS_ACTIVIDAD={1:"Diario",2:"Cada 2 días",3:"Cada 3 días",7:"Semanal",
 14:"Cada 2 semanas",15:"Quincenal",30:"Mensual",60:"Bimestral",90:"Trimestral",
 180:"Semestral",365:"Anual"}

def alta_actividad(d):
    descripcion=str(d.get("descripcion") or "").strip()
    if not descripcion: raise ValueError("Escribe la descripción de la actividad")
    try: dias=int(d.get("frecuencia_dias") or 0)
    except Exception: dias=0
    if dias<1 or dias>3650: raise ValueError("La frecuencia debe ser de 1 a 3650 días")
    etiqueta=FRECUENCIAS_ACTIVIDAD.get(dias, f"Cada {dias} días")
    con=db()
    if con.execute("SELECT 1 FROM actividades WHERE negocio_id=? AND activo=1 AND lower(descripcion)=lower(?)",
                   (NEGOCIO,descripcion)).fetchone():
        con.close(); raise ValueError("Ya existe una actividad activa con esa descripción")
    n=con.execute("SELECT COALESCE(MAX(CAST(substr(folio,5) AS INTEGER)),0)+1 FROM actividades WHERE negocio_id=? AND folio LIKE 'ACT-%'",(NEGOCIO,)).fetchone()[0]
    folio="ACT-%04d"%n
    cur=con.execute("""INSERT INTO actividades(uuid,negocio_id,folio,descripcion,frecuencia_dias,
        frecuencia_etiqueta,proxima_vez) VALUES (?,?,?,?,?,?,date('now','localtime'))""",
        (str(uuid.uuid4()),NEGOCIO,folio,descripcion,dias,etiqueta))
    con.commit(); con.close()
    return {"id":cur.lastrowid,"folio":folio,"frecuencia_etiqueta":etiqueta}

def completar_actividad(d):
    con=db()
    a=con.execute("SELECT * FROM actividades WHERE id=? AND negocio_id=? AND activo=1",
                  (int(d.get("id") or 0),NEGOCIO)).fetchone()
    if not a: con.close(); raise ValueError("Actividad no encontrada o inactiva")
    con.execute("INSERT INTO actividades_registro(uuid,negocio_id,actividad_id,fecha) VALUES (?,?,?,date('now','localtime'))",
                (str(uuid.uuid4()),NEGOCIO,a["id"]))
    con.execute("""UPDATE actividades SET ultima_vez=date('now','localtime'),
        proxima_vez=date('now','localtime','+'||frecuencia_dias||' days') WHERE id=?""",(a["id"],))
    proxima=con.execute("SELECT proxima_vez FROM actividades WHERE id=?",(a["id"],)).fetchone()[0]
    con.commit(); con.close()
    return {"ok":True,"folio":a["folio"],"proxima_vez":proxima}

def toggle_actividad(d):
    con=db()
    cur=con.execute("UPDATE actividades SET activo=1-activo WHERE id=? AND negocio_id=?",
                    (int(d.get("id") or 0),NEGOCIO))
    if not cur.rowcount: con.close(); raise ValueError("Actividad no encontrada")
    activo=con.execute("SELECT activo FROM actividades WHERE id=?",(int(d["id"]),)).fetchone()[0]
    con.commit(); con.close(); return {"ok":True,"activo":activo}


ACTIVIDADES_EJEMPLO=[("Contar fondo y abrir caja",1),
 ("Revisar productos por caducar",1),
 ("Limpiar refrigerador y revisar temperaturas",3),
 ("Revisar inventario y preparar pedidos a proveedores",7),
 ("Inventario general de la tienda",30)]

def cargar_actividades_ejemplo():
    creadas=[]
    for descripcion,dias in ACTIVIDADES_EJEMPLO:
        try: creadas.append(alta_actividad({"descripcion":descripcion,"frecuencia_dias":dias})["folio"])
        except ValueError: pass  # ya existia, no duplicar
    return {"ok":True,"creadas":creadas,
            "mensaje":f"Simulación lista: {len(creadas)} actividades de ejemplo cargadas." if creadas
                      else "Las actividades de ejemplo ya estaban cargadas; no se duplicó nada."}

def registrar_venta(items, forma, pin_gerente=None, recibido_centavos=0):
    if not items:
        raise ValueError("La cuenta está vacía")
    if forma == "credito":
        import hashlib
        con0=db(); h=con0.execute("SELECT valor FROM configuracion WHERE negocio_id=? AND clave='g_pin_gerente_hash'",(NEGOCIO,)).fetchone(); con0.close()
        if not h or hashlib.sha256(str(pin_gerente or "").encode()).hexdigest()!=h[0]:
            raise ValueError("El fiado necesita autorización: PIN de gerente incorrecto o vacío")
    con = db()
    try:
        con.execute("BEGIN")
        folio = con.execute("SELECT COALESCE(MAX(folio),0)+1 FROM ventas WHERE negocio_id=?", (NEGOCIO,)).fetchone()[0]
        total = 0; subtotal_lista = 0; descuento_total = 0
        lineas = []
        for it in items:
            p = con.execute("SELECT id,nombre,precio_centavos,costo_centavos FROM productos WHERE id=? AND negocio_id=? AND activo=1",
                            (it["producto_id"], NEGOCIO)).fetchone()
            if not p:
                raise ValueError("Producto no encontrado")
            cant = float(it["cantidad"])
            if cant <= 0:
                raise ValueError("Cantidad inválida")
            exist = con.execute("SELECT COALESCE(SUM(cantidad),0) FROM inventario WHERE producto_id=?", (p["id"],)).fetchone()[0]
            if exist < cant:
                raise ValueError(f"No hay suficiente {p['nombre']}: quedan {exist:g}")
            # Descuento por caducidad (regla Miguel): 3 dias 10%, 2 dias 20%, 1 dia 30%
            lote = con.execute('''SELECT caducidad, CAST(julianday(caducidad)-julianday(date('now','localtime')) AS INTEGER)
                FROM inventario WHERE producto_id=? AND cantidad>0 AND caducidad IS NOT NULL
                ORDER BY caducidad LIMIT 1''', (p["id"],)).fetchone()
            pct = 0; motivo = None
            if lote and lote[1] is not None and 1 <= lote[1] <= 3:
                pct = {3:10, 2:20, 1:30}[lote[1]]; motivo = f"Por caducar en {lote[1]} dia(s)"
            precio_final = int(round(p["precio_centavos"] * (100-pct)/100))
            subtotal_lista += int(round(cant * p["precio_centavos"]))
            total += int(round(cant * precio_final))
            descuento_total += int(round(cant * (p["precio_centavos"]-precio_final)))
            lineas.append((p, cant, precio_final, pct, motivo))
        if forma == "efectivo" and int(recibido_centavos or 0) < total:
            raise ValueError(f"Candado de cobro: falta ingresar el efectivo recibido (total ${total/100:.2f})")
        cliente_id = None
        if forma == "credito":
            row = con.execute("SELECT id FROM clientes WHERE negocio_id=? AND activo=1 ORDER BY id LIMIT 1", (NEGOCIO,)).fetchone()
            cliente_id = row[0] if row else None
        cur = con.execute("""INSERT INTO ventas (uuid,negocio_id,folio,cliente_id,usuario_id,subtotal_centavos,descuento_centavos,total_centavos)
                             VALUES (?,?,?,?,?,?,?,?)""",
                          (str(uuid.uuid4()), NEGOCIO, folio, cliente_id, 2, subtotal_lista, descuento_total, total))
        venta_id = cur.lastrowid
        for p, cant, precio_final, pct, motivo in lineas:
            con.execute("INSERT INTO venta_detalle (venta_id,producto_id,cantidad,precio_unitario_centavos,costo_unitario_centavos,descuento_pct,descuento_motivo,precio_lista_centavos) VALUES (?,?,?,?,?,?,?,?)",
                        (venta_id, p["id"], cant, precio_final, p["costo_centavos"], pct, motivo, p["precio_centavos"]))
            # FEFO: sale primero el lote que caduca antes
            restante = cant
            for inv in con.execute("SELECT rowid,cantidad FROM inventario WHERE producto_id=? AND cantidad>0 ORDER BY (caducidad IS NULL), caducidad", (p["id"],)).fetchall():
                if restante <= 0: break
                baja = min(restante, inv[1])
                con.execute("UPDATE inventario SET cantidad=cantidad-? WHERE rowid=?", (baja, inv[0]))
                restante -= baja
            con.execute("""INSERT INTO movimientos_inventario
                           (uuid,negocio_id,producto_id,almacen_id,tipo,cantidad,costo_unitario_centavos,referencia_tipo,referencia_id,usuario_id,motivo)
                           VALUES (?,?,?,?, 'venta', ?, ?, 'venta', ?, 2, 'Venta en mostrador')""",
                        (str(uuid.uuid4()), NEGOCIO, p["id"], 1, -cant, p["costo_centavos"], venta_id))
        cols=[r[1] for r in con.execute("PRAGMA table_info(pagos)")]
        if "recibido_centavos" not in cols:
            con.execute("ALTER TABLE pagos ADD COLUMN recibido_centavos INTEGER DEFAULT 0")
            con.execute("ALTER TABLE pagos ADD COLUMN cambio_centavos INTEGER DEFAULT 0")
        recibido = int(recibido_centavos or 0); cambio = max(recibido-total,0)
        con.execute("INSERT INTO pagos (uuid,negocio_id,venta_id,forma,monto_centavos,recibido_centavos,cambio_centavos) VALUES (?,?,?,?,?,?,?)",
                    (str(uuid.uuid4()), NEGOCIO, venta_id, forma, total, recibido, cambio))
        if forma == "efectivo":
            con.execute('''INSERT INTO caja_movimientos (uuid,negocio_id,tipo,entrada_centavos,salida_centavos,referencia_tipo,referencia_id)
                           VALUES (?,?, 'venta_efectivo', ?, ?, 'venta', ?)''',
                        (str(uuid.uuid4()), NEGOCIO, recibido if recibido>0 else total, cambio, venta_id))
        if forma == "credito" and cliente_id:
            con.execute("""INSERT INTO cuentas_por_cobrar (uuid,negocio_id,cliente_id,venta_id,monto_centavos,saldo_centavos,fecha_vencimiento)
                           VALUES (?,?,?,?,?,?,date('now','+7 days'))""",
                        (str(uuid.uuid4()), NEGOCIO, cliente_id, venta_id, total, total))
        con.commit()
        return {"folio": folio, "total_centavos": total, "descuento_centavos": descuento_total}
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()

def buscar_codigo_barras(codigo):
    """Busca primero en el catálogo local; si no está y hay internet,
    consulta Open Food Facts (datos abiertos ODbL, con atribución)."""
    con=db()
    row=con.execute("SELECT sku,nombre,precio_centavos FROM productos WHERE codigo_barras=? AND negocio_id=?",(codigo,NEGOCIO)).fetchone()
    if row: con.close(); return {"encontrado":True,"fuente":"local","sku":row[0],"nombre":row[1]}
    try:
        cat=con.execute("SELECT nombre,marca,presentacion,categoria FROM catalogo_codigos WHERE codigo=?",(codigo,)).fetchone()
    except Exception: cat=None
    con.close()
    if cat: return {"encontrado":True,"fuente":"Catálogo precargado Open Food Facts (ODbL)","codigo":codigo,
                    "nombre":cat[0],"marca":cat[1],"presentacion":cat[2],"categoria":cat[3]}
    try:
        import urllib.request,json as _json
        req=urllib.request.Request(f"https://world.openfoodfacts.org/api/v2/product/{codigo}.json?fields=product_name,brands,quantity,categories",
            headers={"User-Agent":"ERP-Tienda-Miguel/1.1 (uso local abarrotes)"})
        with urllib.request.urlopen(req,timeout=6) as r: data=_json.load(r)
        if data.get("status")==1:
            pr=data["product"]
            return {"encontrado":True,"fuente":"Open Food Facts (ODbL)","codigo":codigo,
                    "nombre":pr.get("product_name"),"marca":pr.get("brands"),
                    "presentacion":pr.get("quantity"),"categoria":pr.get("categories")}
    except Exception:
        pass
    return {"encontrado":False,"codigo":codigo,"mensaje":"No está en catálogo local ni en Open Food Facts: alta manual una sola vez"}


def buscar_sugerencias(q):
    q=(q or "").strip()
    if len(q)<2: return []
    con=db(); out=[]
    for r in con.execute("""SELECT id,sku,nombre,precio_centavos,codigo_barras FROM productos
        WHERE negocio_id=? AND activo=1 AND (nombre LIKE ? OR sku LIKE ? OR codigo_barras LIKE ?) LIMIT 8""",
        (NEGOCIO,f"%{q}%",f"%{q}%",f"%{q}%")):
        out.append({"tipo":"tienda","id":r[0],"sku":r[1],"nombre":r[2],"precio_centavos":r[3],"codigo":r[4]})
    # Catalogo precargado NO se muestra en Ventas: solo productos activos dados de alta en la tienda
    con.close(); return out[:12]


TABLAS_DEPTO={"Ventas":["ventas","venta_detalle","pagos","pedidos","pedido_detalle","clientes"],
 "Almacén":["productos","inventario","movimientos_inventario","localidades"],
 "Compras":["compras","compra_detalle","proveedores","cuentas_por_pagar"],
 "Caja":["cortes_caja","cuentas_por_cobrar","abonos"],
 "Sistema":["negocios","usuarios","departamentos","modulos","configuracion","auditoria"]}
def consultar_tabla(nombre):
    permitidas={t for v in TABLAS_DEPTO.values() for t in v}
    if nombre not in permitidas: return {"error":"Tabla no permitida"}
    con=db(); cur=con.execute(f"SELECT * FROM {nombre} LIMIT 500")
    cols=[d[0] for d in cur.description]; filas=[list(r) for r in cur.fetchall()]; con.close()
    return {"tabla":nombre,"columnas":cols,"filas":filas}

def cancelar_venta(d):
    import hashlib
    con=db()
    h=con.execute("SELECT valor FROM configuracion WHERE negocio_id=? AND clave='g_pin_gerente_hash'",(NEGOCIO,)).fetchone()
    if not h or hashlib.sha256(str(d.get("pin_gerente") or "").encode()).hexdigest()!=h[0]:
        con.close(); raise ValueError("Cancelar una venta necesita PIN de gerente")
    folio=int(d.get("folio") or 0)
    v=con.execute("SELECT id,estado FROM ventas WHERE negocio_id=? AND folio=?",(NEGOCIO,folio)).fetchone()
    if not v: con.close(); raise ValueError("No existe venta con ese folio")
    if v[1]=="cancelada": con.close(); raise ValueError("Esa venta ya está cancelada")
    for det in con.execute("SELECT producto_id,cantidad,costo_unitario_centavos FROM venta_detalle WHERE venta_id=?",(v[0],)):
        con.execute("UPDATE inventario SET cantidad=cantidad+? WHERE producto_id=? AND almacen_id=1 AND lote=''",(det[1],det[0]))
        con.execute("""INSERT INTO movimientos_inventario (uuid,negocio_id,producto_id,almacen_id,tipo,cantidad,costo_unitario_centavos,referencia_tipo,referencia_id,usuario_id,motivo)
                       VALUES (?,?,?,1,'devolucion',?,?,'venta',?,2,'Corrección: venta cancelada')""",
                    (str(uuid.uuid4()),NEGOCIO,det[0],det[1],det[2],v[0]))
    con.execute("UPDATE ventas SET estado='cancelada' WHERE id=?",(v[0],))
    con.execute("UPDATE cuentas_por_cobrar SET estado='cancelada',saldo_centavos=0 WHERE venta_id=?",(v[0],))
    _audit(con,"ventas",v[0],"cancelada","corrección de captura")
    con.commit(); con.close(); return {"folio":folio,"estado":"cancelada"}


def registrar_abono(cuenta_id, monto_centavos):
    con = db()
    try:
        con.execute("BEGIN")
        c = con.execute("SELECT saldo_centavos FROM cuentas_por_cobrar WHERE id=? AND negocio_id=? AND estado='abierta'",
                        (cuenta_id, NEGOCIO)).fetchone()
        if not c:
            raise ValueError("Cuenta no encontrada")
        monto = min(int(monto_centavos), c[0])
        if monto <= 0:
            raise ValueError("Monto inválido")
        con.execute("INSERT INTO abonos (uuid,negocio_id,cuenta_cobrar_id,monto_centavos,forma) VALUES (?,?,?,?, 'efectivo')",
                    (str(uuid.uuid4()), NEGOCIO, cuenta_id, monto))
        nuevo = c[0] - monto
        con.execute("UPDATE cuentas_por_cobrar SET saldo_centavos=?, estado=? WHERE id=?",
                    (nuevo, "pagada" if nuevo == 0 else "abierta", cuenta_id))
        con.commit()
        return {"saldo_centavos": nuevo}
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()

def cambiar_skin(clave):
    con = db()
    if not con.execute("SELECT 1 FROM skins WHERE clave=?", (clave,)).fetchone():
        con.close(); raise ValueError("Skin no existe")
    con.execute("INSERT INTO configuracion (negocio_id,clave,valor,descripcion) VALUES (?,'g_skin',?,'Skin visual') "
                "ON CONFLICT(negocio_id,clave) DO UPDATE SET valor=excluded.valor", (NEGOCIO, clave))
    con.commit(); con.close()
    return {"skin": clave}

def _audit(con, tabla, rid, accion, detalle):
    con.execute("INSERT INTO auditoria_log (negocio_id,usuario_id,tabla,registro_id,accion,detalle) VALUES (?,?,?,?,?,?)",
                (NEGOCIO, 1, tabla, rid, accion, detalle))

def alta_producto(d):
    nombre=(d.get("nombre") or "").strip()
    if not nombre: raise ValueError("Escribe el nombre del producto")
    precio=int(round(float(d.get("precio") or 0)*100)); costo=int(round(float(d.get("costo") or 0)*100))
    if precio<=0: raise ValueError("El precio de venta es obligatorio y debe ser mayor a cero")
    if costo<=0: raise ValueError("El costo de compra es obligatorio para calcular el margen")
    existencia=float(d.get("existencia") or 0)
    con=db()
    cod=(d.get("codigo_barras") or "").strip()
    if cod and con.execute("SELECT 1 FROM productos WHERE negocio_id=? AND codigo_barras=? AND activo=1",(NEGOCIO,cod)).fetchone():
        con.close(); raise ValueError("Candado anti-duplicado: ese código de barras ya está dado de alta")
    if con.execute("SELECT 1 FROM productos WHERE negocio_id=? AND lower(nombre)=lower(?) AND activo=1",(NEGOCIO,nombre)).fetchone():
        con.close(); raise ValueError("Candado anti-duplicado: ya existe un producto con ese nombre")
    try:
        con.execute("BEGIN")
        n=con.execute("SELECT COALESCE(MAX(CAST(substr(sku,4) AS INTEGER)),0)+1 FROM productos WHERE negocio_id=? AND sku LIKE 'NP-%'",(NEGOCIO,)).fetchone()[0]; sku=f"NP-{n:06d}"
        cur=con.execute("""INSERT INTO productos (uuid,negocio_id,sku,codigo_barras,nombre,unidad_id,costo_centavos,precio_centavos)
                           VALUES (?,?,?,?,?,1,?,?)""",(str(uuid.uuid4()),NEGOCIO,sku,(d.get("codigo_barras") or None),nombre,costo,precio))
        pid=cur.lastrowid
        con.execute("INSERT INTO inventario (producto_id,almacen_id,lote,cantidad) VALUES (?,1,'',?)",(pid,existencia))
        if existencia:
            con.execute("""INSERT INTO movimientos_inventario (uuid,negocio_id,producto_id,almacen_id,tipo,cantidad,costo_unitario_centavos,referencia_tipo,usuario_id,motivo)
                           VALUES (?,?,?,?, 'apertura', ?, ?, 'alta_producto', 1, 'Existencia inicial capturada')""",
                        (str(uuid.uuid4()),NEGOCIO,pid,1,existencia,costo))
        if d.get("concepto"): con.execute("UPDATE productos SET concepto=? WHERE id=?",(d["concepto"],pid))
        for _c,_k in (("categoria","categoria"),("marca","marca"),("presentacion","presentacion"),("unidad_medida","unidad_medida")):
            if d.get(_k): con.execute(f"UPDATE productos SET {_c}=? WHERE id=?",(str(d[_k]).strip(),pid))
        if d.get("vigencia_dias") not in (None,""):
            con.execute("UPDATE productos SET vigencia_dias=? WHERE id=?",(int(float(d["vigencia_dias"])),pid))
        if d.get("proveedor_id"):
            con.execute("""INSERT OR IGNORE INTO producto_proveedores (producto_id,proveedor_id,precio_compra_centavos,lead_time_dias,es_principal,vigencia_dias)
                           VALUES (?,?,?,?,1,?)""",(pid,int(d["proveedor_id"]),costo,float(d.get("lead_time_dias") or 3),
                           int(float(d["vigencia_dias"])) if d.get("vigencia_dias") not in (None,"") else None))
        con.execute("""INSERT OR REPLACE INTO parametros_producto (producto_id,lead_time_dias) VALUES (?,?)""",
                    (pid,float(d.get("lead_time_dias") or 3)))
        _audit(con,"productos",pid,"alta",nombre); con.commit(); return {"id":pid,"sku":sku,"folio":sku}
    except Exception: con.rollback(); raise
    finally: con.close()

def ajuste_inventario(d):
    import hashlib
    con0=db(); h=con0.execute("SELECT valor FROM configuracion WHERE negocio_id=? AND clave='g_pin_gerente_hash'",(NEGOCIO,)).fetchone(); con0.close()
    pin=str(d.get("pin_gerente") or "")
    if not h or hashlib.sha256(pin.encode()).hexdigest()!=h[0]:
        raise ValueError("Se requiere PIN de gerente para corregir existencias")
    pid=int(d["producto_id"]); nueva=float(d["existencia_real"])
    if nueva<0: raise ValueError("La existencia no puede ser negativa")
    con=db()
    try:
        con.execute("BEGIN")
        actual=con.execute("SELECT COALESCE(SUM(cantidad),0) FROM inventario WHERE producto_id=?",(pid,)).fetchone()[0]
        dif=nueva-actual
        con.execute("INSERT INTO inventario (producto_id,almacen_id,lote,cantidad) VALUES (?,1,'',?) ON CONFLICT(producto_id,almacen_id,lote) DO UPDATE SET cantidad=excluded.cantidad",(pid,nueva))
        con.execute("""INSERT INTO movimientos_inventario (uuid,negocio_id,producto_id,almacen_id,tipo,cantidad,referencia_tipo,usuario_id,motivo)
                       VALUES (?,?,?,?, 'ajuste', ?, 'conteo', 1, ?)""",
                    (str(uuid.uuid4()),NEGOCIO,pid,1,dif,(d.get("motivo") or "Conteo físico")))
        _audit(con,"inventario",pid,"ajuste",f"{actual} -> {nueva}"); con.commit(); return {"diferencia":dif}
    except Exception: con.rollback(); raise
    finally: con.close()

def alta_proveedor(d):
    nombre=(d.get("nombre") or "").strip()
    if not nombre: raise ValueError("Escribe el nombre del proveedor")
    con=db()
    cur=con.execute("INSERT INTO proveedores (uuid,negocio_id,nombre,razon_comercial,contacto,telefono,email,rfc,domicilio_fiscal,domicilio_fisico,vendedor,pdf_fiscal_anexado,dias_credito,dias_surte,frecuencia_surtido,tipo) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (str(uuid.uuid4()),NEGOCIO,nombre,d.get("razon_comercial"),d.get("contacto") or d.get("vendedor"),d.get("telefono"),d.get("email"),d.get("rfc"),d.get("domicilio_fiscal"),d.get("domicilio_fisico") or d.get("domicilio_fiscal"),d.get("vendedor"),1 if d.get("pdf_fiscal_anexado") else 0,int(d.get("dias_credito") or 0),d.get("dias_surte"),d.get("frecuencia_surtido"),d.get("tipo")))
    folio=f"PROV-{1000+cur.lastrowid}"; con.execute("UPDATE proveedores SET folio=? WHERE id=?",(folio,cur.lastrowid))
    _audit(con,"proveedores",cur.lastrowid,"alta",nombre); con.commit(); con.close(); return {"id":cur.lastrowid,"folio":folio}

def registrar_compra(d):
    pid=int(d["producto_id"]); prov=int(d["proveedor_id"]); cant=float(d["cantidad"])
    costo=int(round(float(d["costo"])*100))
    if cant<=0 or costo<0: raise ValueError("Cantidad o costo inválido")
    con=db()
    try:
        con.execute("BEGIN")
        cur=con.execute("""INSERT INTO compras (uuid,negocio_id,proveedor_id,estado,fecha_orden,fecha_recepcion,total_centavos)
                           VALUES (?,?,?,'recibida',date('now'),date('now'),?)""",
                        (str(uuid.uuid4()),NEGOCIO,prov,int(round(cant*costo))))
        cid=cur.lastrowid
        con.execute("INSERT INTO compra_detalle (compra_id,producto_id,cantidad,costo_unitario_centavos) VALUES (?,?,?,?)",(cid,pid,cant,costo))
        con.execute("INSERT INTO inventario (producto_id,almacen_id,lote,cantidad) VALUES (?,1,'',?) ON CONFLICT(producto_id,almacen_id,lote) DO UPDATE SET cantidad=cantidad+excluded.cantidad",(pid,cant))
        con.execute("UPDATE productos SET costo_centavos=? WHERE id=?",(costo,pid))
        con.execute("""INSERT INTO movimientos_inventario (uuid,negocio_id,producto_id,almacen_id,tipo,cantidad,costo_unitario_centavos,referencia_tipo,referencia_id,usuario_id,motivo)
                       VALUES (?,?,?,?, 'compra', ?, ?, 'compra', ?, 1, 'Recepción de compra')""",
                    (str(uuid.uuid4()),NEGOCIO,pid,1,cant,costo,cid))
        dias=con.execute("SELECT dias_credito FROM proveedores WHERE id=?",(prov,)).fetchone()[0]
        if dias and dias>0:
            con.execute("""INSERT INTO cuentas_por_pagar (uuid,negocio_id,proveedor_id,compra_id,monto_centavos,saldo_centavos,fecha_vencimiento)
                           VALUES (?,?,?,?,?,?,date('now',?))""",
                        (str(uuid.uuid4()),NEGOCIO,prov,cid,int(round(cant*costo)),int(round(cant*costo)),f"+{int(dias)} days"))
        _audit(con,"compras",cid,"recepcion",f"producto {pid} x{cant}"); con.commit(); return {"compra_id":cid}
    except Exception: con.rollback(); raise
    finally: con.close()

def alta_cliente(d):
    nombre=(d.get("nombre") or "").strip()
    if not nombre: raise ValueError("Escribe el nombre del cliente")
    con=db()
    tel=(d.get("telefono") or "").strip()
    if tel and con.execute("SELECT 1 FROM clientes WHERE negocio_id=? AND telefono=? AND activo=1",(NEGOCIO,tel)).fetchone():
        con.close(); raise ValueError("Ya existe un cliente con ese teléfono; búscalo en Consulta de clientes")
    cur=con.execute("INSERT INTO clientes (uuid,negocio_id,nombre,telefono,email,rfc,direccion,notas,limite_credito_centavos) VALUES (?,?,?,?,?,?,?,?,?)",
        (str(uuid.uuid4()),NEGOCIO,nombre,tel or None,d.get("email"),d.get("rfc"),d.get("direccion"),d.get("notas"),int(round(float(d.get("limite_credito") or 0)*100))))
    folio=f"CLI-{1000+cur.lastrowid}"; con.execute("UPDATE clientes SET folio=? WHERE id=?",(folio,cur.lastrowid))
    _audit(con,"clientes",cur.lastrowid,"alta",nombre); con.commit(); con.close(); return {"id":cur.lastrowid,"folio":folio}


def crear_pedido(d):
    items=d.get("items") or []
    if not items: raise ValueError("El pedido está vacío")
    con=db()
    try:
        con.execute("BEGIN")
        folio=con.execute("SELECT COALESCE(MAX(folio),0)+1 FROM pedidos WHERE negocio_id=?",(NEGOCIO,)).fetchone()[0]
        total=0; lineas=[]
        for it in items:
            pr=con.execute("SELECT id,precio_centavos FROM productos WHERE id=? AND negocio_id=? AND activo=1",(it["producto_id"],NEGOCIO)).fetchone()
            if not pr: raise ValueError("Producto no encontrado")
            cant=float(it["cantidad"])
            if cant<=0: raise ValueError("Cantidad inválida")
            total+=int(round(cant*pr["precio_centavos"])); lineas.append((pr,cant))
        cur=con.execute("""INSERT INTO pedidos (uuid,negocio_id,folio,cliente_id,fecha_promesa,notas,total_centavos)
                           VALUES (?,?,?,?,?,?,?)""",
                        (str(uuid.uuid4()),NEGOCIO,folio,d.get("cliente_id") or None,d.get("fecha_promesa") or None,d.get("notas"),total))
        pid=cur.lastrowid
        for pr,cant in lineas:
            con.execute("INSERT INTO pedido_detalle (pedido_id,producto_id,cantidad,precio_unitario_centavos) VALUES (?,?,?,?)",
                        (pid,pr["id"],cant,pr["precio_centavos"]))
        _audit(con,"pedidos",pid,"alta",f"folio {folio}"); con.commit()
        return {"pedido_id":pid,"folio":folio,"total_centavos":total}
    except Exception: con.rollback(); raise
    finally: con.close()

def convertir_pedido(d):
    con=db()
    pe=con.execute("SELECT * FROM pedidos WHERE id=? AND negocio_id=? AND estado='pendiente'",(d["pedido_id"],NEGOCIO)).fetchone()
    if not pe: con.close(); raise ValueError("Pedido no pendiente")
    items=[{"producto_id":r[0],"cantidad":r[1]} for r in con.execute("SELECT producto_id,cantidad FROM pedido_detalle WHERE pedido_id=?",(pe["id"],))]
    con.close()
    venta=registrar_venta(items,"efectivo")
    con=db(); con.execute("UPDATE pedidos SET estado='convertido' WHERE id=?",(pe["id"],))
    _audit(con,"pedidos",pe["id"],"convertido",f"venta folio {venta['folio']}"); con.commit(); con.close()
    return venta

def crear_orden_compra(d):
    pid=int(d["producto_id"]); prov=int(d["proveedor_id"]); cant=float(d["cantidad"]); costo=int(round(float(d["costo"])*100))
    if cant<=0: raise ValueError("Cantidad inválida")
    con=db()
    cur=con.execute("""INSERT INTO compras (uuid,negocio_id,proveedor_id,estado,fecha_orden,fecha_promesa,total_centavos)
                       VALUES (?,?,?,'ordenada',date('now'),?,?)""",
                    (str(uuid.uuid4()),NEGOCIO,prov,d.get("fecha_promesa") or None,int(round(cant*costo))))
    cid=cur.lastrowid
    con.execute("INSERT INTO compra_detalle (compra_id,producto_id,cantidad,costo_unitario_centavos) VALUES (?,?,?,?)",(cid,pid,cant,costo))
    _audit(con,"compras",cid,"orden","orden de compra creada"); con.commit(); con.close()
    return {"compra_id":cid}

def recibir_compra(d):
    con=db()
    try:
        con.execute("BEGIN")
        c=con.execute("SELECT * FROM compras WHERE id=? AND negocio_id=? AND estado='ordenada'",(d["compra_id"],NEGOCIO)).fetchone()
        if not c: raise ValueError("Orden no está pendiente de recibir")
        for det in con.execute("SELECT * FROM compra_detalle WHERE compra_id=?",(c["id"],)).fetchall():
            con.execute("INSERT INTO inventario (producto_id,almacen_id,lote,cantidad) VALUES (?,1,'',?) ON CONFLICT(producto_id,almacen_id,lote) DO UPDATE SET cantidad=cantidad+excluded.cantidad",
                        (det["producto_id"],det["cantidad"]))
            con.execute("""INSERT INTO movimientos_inventario (uuid,negocio_id,producto_id,almacen_id,tipo,cantidad,costo_unitario_centavos,referencia_tipo,referencia_id,usuario_id,motivo)
                           VALUES (?,?,?,?, 'compra', ?, ?, 'compra', ?, 1, 'Recepción de orden')""",
                        (str(uuid.uuid4()),NEGOCIO,det["producto_id"],1,det["cantidad"],det["costo_unitario_centavos"],c["id"]))
        con.execute("UPDATE compras SET estado='recibida',fecha_recepcion=date('now') WHERE id=?",(c["id"],))
        dias=con.execute("SELECT dias_credito FROM proveedores WHERE id=?",(c["proveedor_id"],)).fetchone()[0]
        if dias and dias>0:
            con.execute("""INSERT INTO cuentas_por_pagar (uuid,negocio_id,proveedor_id,compra_id,monto_centavos,saldo_centavos,fecha_vencimiento)
                           VALUES (?,?,?,?,?,?,date('now',?))""",
                        (str(uuid.uuid4()),NEGOCIO,c["proveedor_id"],c["id"],c["total_centavos"],c["total_centavos"],f"+{int(dias)} days"))
        _audit(con,"compras",c["id"],"recepcion","orden recibida"); con.commit(); return {"compra_id":c["id"]}
    except Exception: con.rollback(); raise
    finally: con.close()


def alta_almacen(d):
    nombre=(d.get("nombre") or "").strip()
    if not nombre: raise ValueError("Escribe el nombre de la localidad")
    con=db()
    cur=con.execute("INSERT INTO almacenes (uuid,negocio_id,nombre) VALUES (?,?,?)",(str(uuid.uuid4()),NEGOCIO,nombre))
    folio=f"LOC-{cur.lastrowid:02d}"; con.execute("UPDATE almacenes SET folio=? WHERE id=?",(folio,cur.lastrowid))
    _audit(con,"almacenes",cur.lastrowid,"alta",nombre); con.commit(); con.close()
    return {"id":cur.lastrowid,"folio":folio}


def toggle_activo(d):
    tabla=d.get("tabla")
    if tabla not in ("clientes","proveedores","productos"): raise ValueError("Tabla no permitida")
    con=db(); con.execute(f"UPDATE {tabla} SET activo=CASE activo WHEN 1 THEN 0 ELSE 1 END WHERE id=? AND negocio_id=?",(int(d["id"]),NEGOCIO))
    _audit(con,tabla,int(d["id"]),"activo/inactivo","cambio de estado"); con.commit(); con.close(); return {"ok":True}

def venta_con_factura(d):
    if not (d.get("rfc") and d.get("razon_social")): raise ValueError("RFC y razón social obligatorios para factura")
    venta=registrar_venta(d.get("items") or [], d.get("forma","efectivo"))
    con=db()
    folio=f"FAC-{venta['folio']:04d}"
    con.execute("""INSERT INTO facturas_solicitadas (uuid,negocio_id,venta_id,folio,rfc,razon_social,direccion_fiscal,email)
                   VALUES (?,?,?,?,?,?,?,?)""",
                (str(uuid.uuid4()),NEGOCIO,None,folio,d["rfc"],d["razon_social"],d.get("direccion_fiscal"),d.get("email")))
    _audit(con,"facturas_solicitadas",venta["folio"],"solicitud",folio); con.commit(); con.close()
    return {**venta,"factura_folio":folio,"estado_factura":"pendiente_timbrar"}

def subir_documento_proveedor(d):
    import base64
    nombre=os.path.basename(d.get("nombre_archivo") or "respaldo.pdf")
    if not nombre.lower().endswith(".pdf"): raise ValueError("Solo se aceptan archivos PDF de respaldo")
    datos=base64.b64decode(d.get("contenido_base64") or "")
    if len(datos)>5_000_000: raise ValueError("El PDF supera 5 MB")
    carpeta=os.path.join(BASE,"documentos","proveedores"); os.makedirs(carpeta,exist_ok=True)
    ruta=os.path.join(carpeta,f"prov-{int(d['proveedor_id'])}-{nombre}")
    open(ruta,"wb").write(datos)
    con=db(); con.execute("INSERT INTO documentos_proveedor (proveedor_id,nombre_archivo,ruta) VALUES (?,?,?)",
                          (int(d["proveedor_id"]),nombre,ruta))
    _audit(con,"documentos_proveedor",int(d["proveedor_id"]),"alta",nombre); con.commit(); con.close()
    return {"ok":True,"archivo":nombre}

def proveedor_alterno(d):
    con=db()
    con.execute("""INSERT INTO producto_proveedores (producto_id,proveedor_id,codigo_proveedor,precio_compra_centavos,lead_time_dias)
                   VALUES (?,?,?,?,?) ON CONFLICT(producto_id,proveedor_id) DO UPDATE SET
                   precio_compra_centavos=excluded.precio_compra_centavos, lead_time_dias=excluded.lead_time_dias, activo=1""",
                (int(d["producto_id"]),int(d["proveedor_id"]),d.get("codigo_proveedor"),
                 int(round(float(d.get("precio_compra") or 0)*100)),float(d.get("lead_time_dias") or 3)))
    con.commit(); con.close(); return {"ok":True}


def abrir_caja(d):
    con=db()
    if con.execute("SELECT 1 FROM cortes_caja WHERE negocio_id=? AND estado='abierto'",(NEGOCIO,)).fetchone():
        con.close(); raise ValueError("Ya hay un turno de caja abierto; ciérralo antes de abrir otro")
    cur=con.execute("""INSERT INTO cortes_caja (uuid,negocio_id,usuario_id,fondo_apertura_centavos)
                       VALUES (?,?,?,?)""",(str(uuid.uuid4()),NEGOCIO,1,int(round(float(d.get("fondo") or 0)*100))))
    _audit(con,"cortes_caja",cur.lastrowid,"apertura","fondo de apertura"); con.commit(); con.close()
    return {"corte_id":cur.lastrowid,"estado":"abierto"}

def cerrar_caja(d):
    con=db()
    c=con.execute("SELECT * FROM cortes_caja WHERE negocio_id=? AND estado='abierto' ORDER BY id DESC LIMIT 1",(NEGOCIO,)).fetchone()
    if not c: con.close(); raise ValueError("No hay turno abierto")
    ventas=con.execute("""SELECT forma,COALESCE(SUM(monto_centavos),0) t FROM pagos
                          WHERE negocio_id=? AND creado_en>=? GROUP BY forma""",(NEGOCIO,c["abierto_en"])).fetchall()
    tot={r[0]:r[1] for r in ventas}
    con.execute("""UPDATE cortes_caja SET estado='cerrado',cerrado_en=datetime('now'),
                   ventas_efectivo_centavos=?,ventas_tarjeta_centavos=? WHERE id=?""",
                (tot.get("efectivo",0),tot.get("tarjeta",0),c["id"]))
    _audit(con,"cortes_caja",c["id"],"cierre","corte por turno"); con.commit(); con.close()
    return {"corte_id":c["id"],"fondo_centavos":c["fondo_apertura_centavos"],
            "efectivo_centavos":tot.get("efectivo",0),"tarjeta_centavos":tot.get("tarjeta",0),
            "esperado_en_caja_centavos":c["fondo_apertura_centavos"]+tot.get("efectivo",0)}

def alta_usuario(d):
    import hashlib
    nombre=(d.get("nombre") or "").strip(); pin=str(d.get("pin") or "")
    if not nombre: raise ValueError("Escribe el nombre del usuario")
    if len(pin)<4: raise ValueError("El PIN debe tener al menos 4 dígitos")
    if not d.get("departamento_id"): raise ValueError("Define el departamento del usuario desde su alta")
    con=db()
    cur=con.execute("""INSERT INTO usuarios (uuid,negocio_id,nombre,rol,pin_hash,departamento_id)
                       VALUES (?,?,?,?,?,?)""",
                    (str(uuid.uuid4()),NEGOCIO,nombre,d.get("rol") or "cajero",
                     hashlib.sha256(pin.encode()).hexdigest(),int(d["departamento_id"])))
    _audit(con,"usuarios",cur.lastrowid,"alta",nombre); con.commit(); con.close()
    return {"id":cur.lastrowid}

def toggle_modulo(d):
    con=db()
    con.execute("""UPDATE negocio_modulos SET activo=CASE activo WHEN 1 THEN 0 ELSE 1 END
                   WHERE negocio_id=? AND modulo_clave=?""",(NEGOCIO,d["clave"]))
    con.commit(); con.close(); return {"ok":True}

def toggle_campo(d):
    con=db(); con.execute("UPDATE campos_config SET activo=CASE activo WHEN 1 THEN 0 ELSE 1 END WHERE id=? AND negocio_id=?",
                          (int(d["id"]),NEGOCIO)); con.commit(); con.close(); return {"ok":True}

def ticket_pdf(folio):
    con=db()
    v=con.execute("SELECT * FROM ventas WHERE negocio_id=? AND folio=?",(NEGOCIO,folio)).fetchone()
    if not v: con.close(); raise ValueError("Venta no encontrada")
    lineas=[f"TICKET DE VENTA  Folio VTA-{folio}",""]
    for d in con.execute("""SELECT p.nombre,vd.cantidad,vd.precio_unitario_centavos FROM venta_detalle vd
                            JOIN productos p ON p.id=vd.producto_id WHERE vd.venta_id=?""",(v["id"],)):
        lineas.append(f"{d[0]} x{d[1]}  ${d[1]*d[2]/100:.2f}")
    lineas += ["",f"TOTAL  ${v['total_centavos']/100:.2f}","Gracias por su compra"]
    con.close()
    texto="\n".join(lineas).replace("(","").replace(")","")
    stream=f"BT /F1 14 Tf 40 760 Td 18 TL ({texto.replace(chr(10),') Tj T* (')}) Tj ET"
    objs=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
          b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
          ("<< /Length %d >>\nstream\n%s\nendstream" % (len(stream),stream)).encode(),
          b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    pdf=b"%PDF-1.4\n"; offsets=[]
    for i,o in enumerate(objs,1):
        offsets.append(len(pdf)); pdf+=f"{i} 0 obj\n".encode()+o+b"\nendobj\n"
    xref=len(pdf); pdf+=f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n".encode()
    for off in offsets: pdf+=f"{off:010d} 00000 n \n".encode()
    pdf+=f"trailer << /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode()
    return pdf


TABLAS_MODULO = {
 "ventas": ["ventas","venta_detalle","pagos","pedidos","pedido_detalle","facturas_solicitadas","clientes"],
 "proveedores": ["proveedores","compras","compra_detalle","cuentas_por_pagar","documentos_proveedor"],
 "productos": ["productos","categorias","unidades_medida","producto_proveedores","parametros_producto"],
 "almacen": ["almacenes","inventario","movimientos_inventario"],
 "cuentas": ["cuentas_por_cobrar","cuentas_por_pagar","abonos","cortes_caja"],
 "configuracion": ["negocios","configuracion","usuarios","departamentos","modulos","negocio_modulos","skins","campos_config","auditoria_log"],
}

def metadata_tablas():
    con=db(); out={}
    for modulo,tablas in TABLAS_MODULO.items():
        out[modulo]=[]
        for t in tablas:
            cols=[]
            for r in con.execute(f"PRAGMA table_info({t})"):
                cols.append({"campo":r[1],"tipo":r[2],"obligatorio":bool(r[3]),"default":r[4],"pk":bool(r[5])})
            fks={r[3]:f"{r[2]}.{r[4]}" for r in con.execute(f"PRAGMA foreign_key_list({t})")}
            for c in cols: c["referencia"]=fks.get(c["campo"])
            n=con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            out[modulo].append({"tabla":t,"registros":n,"columnas":cols})
    con.close(); return out

def filas_tabla(tabla):
    permitidas={t for ts in TABLAS_MODULO.values() for t in ts}
    if tabla not in permitidas: raise ValueError("Tabla no permitida")
    con=db(); rows=[dict(r) for r in con.execute(f"SELECT * FROM {tabla} ORDER BY 1 DESC LIMIT 200")]
    con.close(); return rows

def insertar_en_tabla(d):
    import hashlib
    con=db()
    h=con.execute("SELECT valor FROM configuracion WHERE negocio_id=? AND clave='g_pin_gerente_hash'",(NEGOCIO,)).fetchone()
    if not h or hashlib.sha256(str(d.get("pin_gerente") or "").encode()).hexdigest()!=h[0]:
        con.close(); raise ValueError("Se requiere PIN de gerente para captura directa en tablas")
    tabla=d.get("tabla"); permitidas={t for ts in TABLAS_MODULO.values() for t in ts}
    if tabla not in permitidas: con.close(); raise ValueError("Tabla no permitida")
    cols={r[1]:r for r in con.execute(f"PRAGMA table_info({tabla})")}
    datos={}
    for k,v in (d.get("datos") or {}).items():
        if k in cols and v not in ("",None) and k not in ("id","creado_en"):
            datos[k]=v
    if "uuid" in cols and "uuid" not in datos: datos["uuid"]=str(uuid.uuid4())
    if "negocio_id" in cols and "negocio_id" not in datos: datos["negocio_id"]=NEGOCIO
    if not datos: con.close(); raise ValueError("No capturaste ningún campo")
    campos=",".join(datos); marcas=",".join("?"*len(datos))
    cur=con.execute(f"INSERT INTO {tabla} ({campos}) VALUES ({marcas})",tuple(datos.values()))
    _audit(con,tabla,cur.lastrowid,"alta directa","explorador de tablas")
    con.commit(); con.close(); return {"id":cur.lastrowid,"tabla":tabla}


# Escena pixel art del menu (tiendita, cabeza olmeca y piramide), WebP 480x270
# incrustada para que viaje en el mismo app.py al dar Pull.
ESCENA_VALLE_WEBP_B64 = """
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
"""

HTML = r"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ERP Tienda</title>
<style>
:root{--panel:#fff3d6;--borde:#7a4a21;--texto:#3b2410;--acento:#2e7d32;--acento2:#f2b705}
body[data-skin="clasico_claro"]{--panel:#ffffff;--borde:#9db2c8;--texto:#1c2b3a;--acento:#2563eb;--acento2:#f59e0b}
body[data-skin="mercado"]{--panel:#fff7e0;--borde:#b91c1c;--texto:#431407;--acento:#dc2626;--acento2:#16a34a}
*{box-sizing:border-box}body{margin:0;font-family:'Segoe UI',system-ui,sans-serif;color:var(--texto);min-height:100vh;overflow-x:hidden}
#cielo{position:fixed;inset:0;z-index:-2;transition:background 2s}
#escena{position:fixed;left:0;right:0;bottom:0;height:34vh;z-index:-1;pointer-events:none}
.nube{position:fixed;z-index:-1;pointer-events:none;background:#fff;border-radius:999px;opacity:.9;animation:deriva linear infinite}
@keyframes deriva{from{transform:translateX(-15vw)}to{transform:translateX(115vw)}}
header{display:flex;justify-content:space-between;align-items:center;padding:14px 20px}
h1{margin:0;font-size:clamp(24px,4vw,40px);background:linear-gradient(#a9743f,#7a4a21);color:#fff8e7;
 padding:10px 22px;border:4px solid #5b3413;border-radius:14px;box-shadow:0 4px 0 #5b3413}
#reloj{background:var(--panel);border:3px solid var(--borde);border-radius:12px;padding:8px 16px;font-weight:700;font-size:18px}
main{max-width:980px;margin:0 auto;padding:10px 16px 40vh}
.menu{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:16px;margin-top:18px}
.tile{background:var(--panel);border:4px solid var(--borde);border-radius:18px;padding:26px 10px;font-size:26px;
 font-weight:800;cursor:pointer;box-shadow:0 6px 0 var(--borde);transition:transform .12s}
.tile:hover,.tile:focus{transform:translateY(-4px) scale(1.02);outline:4px solid var(--acento2)}
.panel{background:var(--panel);border:4px solid var(--borde);border-radius:18px;padding:20px;margin-top:18px;box-shadow:0 6px 0 var(--borde)}
.oculto{display:none}.pos{display:grid;grid-template-columns:1.2fr .8fr;gap:16px;align-items:start} @media(max-width:800px){.pos{grid-template-columns:1fr}} .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}
.prod{background:#fffdf4;border:3px solid var(--borde);border-radius:14px;padding:16px;font-size:19px;font-weight:700;cursor:pointer;text-align:left}
.prod:active{transform:scale(.97)}.precio{color:var(--acento);font-size:22px}
button.grande{margin:6px 6px 6px 0;background:var(--acento);color:#fff;border:0;border-radius:14px;padding:16px 24px;font-size:21px;font-weight:800;cursor:pointer;box-shadow:0 5px 0 rgba(0,0,0,.35);min-height:56px;width:auto;justify-self:start} button.chico{padding:10px 16px;font-size:17px;min-height:44px} button:disabled{opacity:.45;cursor:not-allowed} .acciones{display:flex;gap:16px;flex-wrap:wrap;margin-top:14px} input,select{max-width:100%;width:100%}
button.sec{background:var(--acento2);color:#3b2410}
.volver{background:#fff;color:#14532d;border:3px solid #14532d;outline:3px solid #facc15;outline-offset:2px;border-radius:12px;padding:12px 22px;font-size:20px;font-weight:800;cursor:pointer;margin-bottom:14px;box-shadow:0 4px 10px rgba(0,0,0,.35)}
table{width:100%;border-collapse:collapse;font-size:19px}td,th{padding:10px;border-bottom:2px dashed var(--borde);text-align:left}
.alerta{color:#b91c1c;font-weight:800}.total{font-size:40px;font-weight:900}
#toast{position:fixed;left:50%;bottom:28px;transform:translateX(-50%) translateY(120px);background:#2e7d32;color:#fff;
 font-size:24px;font-weight:800;padding:16px 30px;border-radius:16px;transition:transform .35s cubic-bezier(.2,1.6,.4,1);z-index:9}
#toast.ver{transform:translateX(-50%) translateY(0)}
input,select{background:#fff;color:#1f2937;font-size:18px;padding:12px;border-radius:10px;border:3px solid var(--borde);margin:4px} label{font-weight:700} input[readonly]{background:#e5e7eb;color:#374151} .form{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;align-items:end} select{font-size:18px;padding:10px;border-radius:10px;border:3px solid var(--borde)}

/* Formato pixelado Valle Olmeca (Miguel, 2026-12-25): bloques, bordes
   cuadrados y sombras duras tipo consola; la captura sigue legible. */
#escena{shape-rendering:crispEdges}
#escena-valle{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;
 image-rendering:pixelated;border:4px solid var(--borde);
 box-shadow:8px 8px 0 rgba(59,36,16,.55);margin-top:18px;background:#f7b267}
h1,.tile,.panel,#reloj,button.grande,.volver,input,select,#toast{border-radius:0}
h1{font-family:'Courier New',monospace;letter-spacing:1px;text-shadow:3px 3px 0 #5b3413;
 box-shadow:6px 6px 0 #5b3413}
.tile{font-family:'Courier New',monospace;box-shadow:6px 6px 0 var(--borde)}
.tile:hover,.tile:focus{transform:translate(-2px,-2px);box-shadow:8px 8px 0 var(--borde)}
.panel{box-shadow:6px 6px 0 var(--borde)}
button.grande{box-shadow:5px 5px 0 rgba(0,0,0,.45)}
button.grande:active{transform:translate(3px,3px);box-shadow:2px 2px 0 rgba(0,0,0,.45)}
.volver{box-shadow:5px 5px 0 rgba(0,0,0,.35)}
.nube{border-radius:0;clip-path:polygon(0 40%,12% 40%,12% 15%,38% 15%,38% 0,68% 0,68% 18%,90% 18%,90% 42%,100% 42%,100% 78%,82% 78%,82% 100%,18% 100%,18% 78%,0 78%)}

/* Correccion 2026-12-25: fuera la escena dibujada anterior; la escena
   pixelada es el fondo completo y el contenido va centrado. */
#fondo-valle{position:fixed;inset:0;width:100%;height:100%;object-fit:cover;
 object-position:center 38%;image-rendering:pixelated;z-index:-2}
#cielo{background:linear-gradient(rgba(20,32,48,.10),rgba(20,32,48,.28))!important}
header,main{width:min(980px,100%);margin-inline:auto}
main{padding-bottom:36px}
.tile{background:rgba(255,243,214,.96)}
.panel{background:rgba(255,243,214,.96)}

.check-actividad{display:flex;align-items:center;gap:12px;background:#fffdf4;
 border:3px solid var(--borde);padding:12px 14px;margin:8px 0;font-size:19px;font-weight:700}
.check-actividad input[type=checkbox]{width:30px;height:30px;flex:0 0 auto;accent-color:var(--acento);cursor:pointer}
.check-actividad .folio{font-family:'Courier New',monospace;font-size:15px;opacity:.75}
.check-actividad .atraso{color:#b91c1c;font-size:15px}

/* Colorimetria retro ochentas hippie (Miguel, 2026-12-25, ref. Chico Che):
   naranja quemado, mostaza, aguacate, mezclilla, cafe y crema.
   La imagen de fondo no cambia, solo los colores de la interfaz. */
:root{--panel:#f6e7c8;--borde:#5b3a22;--texto:#3d2812;--acento:#7a8b3d;--acento2:#e0a526}
.tile{background:rgba(246,231,200,.97)}
.menu .tile:nth-child(1){background:#d96c2c;color:#fff6e3}
.menu .tile:nth-child(2){background:#7a8b3d;color:#fff6e3}
.menu .tile:nth-child(3){background:#2f4a5e;color:#fff6e3}
.panel{background:rgba(246,231,200,.97)}
h1{background:linear-gradient(180deg,#e0a526 0 34%,#d96c2c 34% 67%,#b3402e 67%);
 color:#fff6e3;border-color:#5b3a22;text-shadow:3px 3px 0 #5b3a22;box-shadow:6px 6px 0 #5b3a22}
#reloj{background:#f6e7c8;border-color:#5b3a22;color:#3d2812}
button.grande{background:#7a8b3d}
button.sec{background:#e0a526;color:#3d2812}
.volver{background:#f6e7c8;color:#2f4a5e;border-color:#2f4a5e;outline-color:#e0a526}
.check-actividad{background:#fff6e3}
.check-actividad input[type=checkbox]{accent-color:#d96c2c}
#toast{background:#2f4a5e;color:#fff6e3}
input,select{background:#fff6e3}
.precio{color:#b3402e}
</style></head><body>
<img id="fondo-valle" src="/escena-valle.webp" alt="" aria-hidden="true"><div id="cielo"></div>
<header><h1 id="titulo">Mi Tienda</h1><div id="reloj"></div></header>
<main><button id="btn-inicio" class="volver" style="position:fixed;right:16px;bottom:16px;z-index:50" onclick="ir('menu')">⌂ Menú principal</button>
 <section id="pantalla-menu"><div class="menu">
   <button class="tile" onclick="ir('ventas')">1 · Vender</button>
   <button class="tile" onclick="ir('consultar')">2 · Consultar</button>
   <button class="tile" onclick="ir('altas')">3 · Altas</button>
  </div>
  <div class="panel"><h2>Hoy en tu tienda</h2><div id="resumen-hoy"></div>
  <h3>Actividades diarias pendientes</h3><div id="actividades-checklist"></div>
  </div></div>
  <div class="panel" id="error" style="display:none;background:#fee2e2;border-color:#b91c1c"></div></section>
 <section id="pantalla-consultar" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2>Consultar</h2>
  <div class="acciones">
   <button class="grande sec" onclick="consultarTab('inventario')">Inventario y qué pedir</button>
   <button class="grande sec" onclick="consultarTab('pagos')">Pagos a proveedores</button>
   <button class="grande sec" onclick="consultarTab('estadisticas')">Estadísticas de venta</button>
   <button class="grande sec" onclick="consultarTab('caducidad')">Caducidad</button>
  </div><p><button class="grande sec" onclick="cargarSimulacion()">Cargar datos simulados de 30 días</button>
  <span>Para gestionar Consultar con datos de prueba (ventas, reorden, pagos y caducidad). Se carga una sola vez y no se duplica.</span></p>
  <label>Filtrar en la tabla<input id="consultar-filtro" placeholder="Escribe para filtrar renglones" oninput="filtrarConsultar()"></label>
  <div id="consultar-contenido" style="margin-top:14px;height:55vh;overflow:auto;border:1px solid #d8c9a3;border-radius:10px;padding:10px"></div></div></section>
 <section id="pantalla-ventas" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2 style="display:inline">Entrada de productos — Punto de venta</h2>
  <button class="grande sec" style="margin-left:16px" onclick="abrirCotizar()">Cotizar</button>
  <div class="pos">
   <div style="border:2px dashed #8a6d4b;border-radius:10px;padding:14px;background:#fffdf4;min-height:420px">
    <h3 style="text-align:center;margin:0">Cuenta</h3>
    <p style="text-align:center;margin:2px 0 10px">--------------------------------</p>
    <div id="cuenta" style="font-family:ui-monospace,monospace"></div>
    <p style="text-align:center">--------------------------------</p>
    <p>Suma de productos: <b id="suma-productos">0</b></p>
    <p class="total">Precio total: <span id="total">$0</span></p>
  <div style="display:flex;gap:8px;align-items:end;margin-top:12px;">
    <label style="flex:0 0 auto">Cantidad
     <input id="entrada-cantidad" type="number" min="0.01" step="0.01" value="1" maxlength="6" style="width:7ch;text-align:center"></label>
    <label style="flex:1">Código de barras o NP de la tienda
     <input id="buscar" placeholder="Escanea o escribe el código y presiona Enter" autofocus
      oninput="pintarProductos()" onkeydown="if(event.key==='Enter'){event.preventDefault();escanear()}"></label>
  </div></div>
   </div>
   <div>
    <h3>Sugerencias</h3><div id="productos" style="height:300px;overflow-y:auto;border:1px solid #d8c9a3;border-radius:10px;padding:8px"></div>
    <h3>Tipo de cobro</h3><div class="acciones">
    <label>Efectivo recibido $ (obligatorio para cobrar)<input id="efectivo-recibido" oninput="validarCobro()" type="number" min="0" step="0.5" placeholder="Ej. 100"></label>
    <button class="grande" id="btn-efectivo" disabled onclick="cobrarEfectivo()">Cobrar en efectivo</button>
    <button class="grande sec" disabled title="Pospuesta por ahora">Tarjeta (próximamente)</button></div>
    <div id="gracias" style="display:none;text-align:center;padding:18px">
     <div id="gracias-cambio"></div><h2>¡Gracias por su compra!</h2><p id="gracias-folio"></p>
     <button class="grande" onclick="continuarVenta()">Continuar</button>
     <p><small>Enter o cualquier tecla para continuar</small></p></div>
   </div>
  </div>
  <div id="cotizar-modal" style="display:none;position:fixed;inset:0;background:rgba(0,0,0,.45);z-index:50">
   <div class="panel" style="max-width:420px;margin:10vh auto">
    <h3>Cotizar producto</h3>
    <label>Código de barras o nombre<input id="cotizar-q" placeholder="Escanea o escribe y presiona Enter"
     onkeydown="if(event.key==='Enter'){event.preventDefault();cotizar()}"></label>
    <div id="cotizar-resultado" style="min-height:60px;margin:12px 0"></div>
    <div class="row"><button class="grande" onclick="cotizar()">Cotizar</button>
    <button class="grande sec" onclick="cotizarOtraVez()">Cotizar nuevamente</button>
    <button class="grande sec" onclick="cerrarCotizar()">Continuar</button></div>
   </div></div></section>
 <section id="pantalla-factura" class="oculto"><button class="volver" onclick="ir('ventas')">◀ Volver a Ventas</button>
  <div class="panel"><h2>Venta con factura</h2><p>Usa la cuenta actual del punto de venta y captura los datos fiscales. La factura queda pendiente de timbrar con tu PAC.</p>
  <div class="form">
  <label>Número de cliente (si ya está en sistema)<input id="fac-cliente" type="number" placeholder="Ej. 1001" oninput="jalarClienteFactura()"></label>
  <label>Cliente encontrado<input id="fac-cliente-nombre" readonly placeholder="Se llena solo"></label>
  <label>RFC*<input id="fac-rfc"></label><label>Razón social*<input id="fac-razon"></label>
  <label>Dirección fiscal<input id="fac-direccion"></label><label>Correo para enviarla<input id="fac-email"></label>
  <label>Forma de pago<select id="fac-forma"><option value="efectivo">Efectivo</option><option value="tarjeta">Tarjeta</option></select></label>
  <button class="grande" onclick="cobrarFactura()">Registrar venta y solicitar factura</button></div></div></section>
 <section id="pantalla-inventario" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2>¿Cuánto hay?</h2><div id="inventario"></div>
  <h3>Dar de alta un producto</h3><div class="form">
  <label>Número de parte (automático)<input id="np-sku" readonly></label><label>Nombre*<input id="np-nombre" placeholder="Ej. Leche 1 L"></label><label>Concepto genérico<input id="np-concepto" placeholder="Ej. Leche"></label>
  <label>Precio venta $*<input id="np-precio" type="number" min="0" step="0.50" oninput="calcMargen()"></label>
  <label>Costo compra $*<input id="np-costo" type="number" min="0" step="0.50" oninput="calcMargen()"></label><label>Margen (consulta)<input id="np-margen" readonly></label><label>Proveedor (folio)<select id="np-proveedor"></select></label><label>Lead time días<input id="np-lead" type="number" min="0" value="3"></label>
  <label>Código de barras<input id="np-codigo"></label>
  <label>Existencia inicial<input id="np-existencia" type="number" min="0" value="0"></label>
  <button class="grande" onclick="altaProducto()">Guardar producto</button></div>
  <h3>Corregir existencia (conteo físico)</h3><div class="form">
  <label>Producto<select id="aj-producto" onchange="pintarConteo()"></select></label><label>Existencia en sistema (consulta)<input id="aj-sistema" readonly></label>
  <label>Existencia real contada<input id="aj-existencia" type="number" min="0" oninput="pintarConteo()"></label><label>Discrepancia (automática)<input id="aj-discrepancia" readonly></label><label>PIN de gerente*<input id="aj-pin" type="password" placeholder="Autoriza el conteo"></label>
  <label>Motivo<input id="aj-motivo" placeholder="Conteo físico"></label>
  <button class="grande sec" onclick="ajustar()">Guardar conteo</button></div></div></section>
 <section id="pantalla-compras" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2>Hay que pedir</h2><div id="compras"></div>
  <h3>Registrar compra recibida</h3><div class="form">
  <label>Proveedor<select id="co-proveedor"></select></label>
  <label>Producto<select id="co-producto"></select></label>
  <label>Cantidad<input id="co-cantidad" type="number" min="0"></label>
  <label>Costo unitario $<input id="co-costo" type="number" min="0" step="0.50"></label>
  <button class="grande" onclick="registrarCompra()">Recibir compra</button></div>
  <h3>Dar de alta proveedor</h3><div class="form">
  <label>Nombre*<input id="npr-nombre"></label><label>Teléfono<input id="npr-telefono"></label>
  <label>Días de crédito<input id="npr-credito" type="number" min="0" value="0"></label>
  
  <button class="grande sec" onclick="altaProveedor()">Guardar proveedor</button></div>
  <h3>Recepciones pendientes</h3><div id="compras-lista"></div><div class="acciones"><button class="grande sec chico" onclick="ir('ordenes')">Consultar órdenes de compra</button></div>
  <div class="acciones"><button class="grande sec" onclick="crearOrden()">Crear orden de compra (con los datos de arriba)</button></div>
  <h3>Proveedores</h3><div id="proveedores"></div></div></section>
 <section id="pantalla-fiado" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2>¿Quién debe?</h2><div id="fiado"></div>
  <h3>Dar de alta cliente de fiado</h3><div class="form">
  <label>Nombre*<input id="nc-nombre"></label><label>Teléfono<input id="nc-telefono"></label>
  <label>Límite de crédito $<input id="nc-limite" type="number" min="0" value="500"></label>
  <button class="grande" onclick="altaCliente()">Guardar cliente</button></div></div></section>
 <section id="pantalla-reportes" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2>Reportes del día</h2><div id="reportes"></div></div></section>
 <section id="pantalla-pedidos" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2>Pedidos</h2><div class="acciones">
  <button class="grande sec chico" onclick="ir('clientes-alta')">Dar de alta cliente</button>
  <button class="grande chico" onclick="ir('ventas')">Hacer pedido / venta</button>
  <button class="grande sec chico" onclick="ir('consultas')">Consultar tablas de ventas</button></div><div id="pedidos"></div>
  <h3>Nuevo pedido</h3><div class="form">
  <label>Cliente<select id="pe-cliente"></select></label>
  <label>Producto<select id="pe-producto"></select></label>
  <label>Cantidad<input id="pe-cantidad" type="number" min="1" value="1"></label>
  <label>Fecha promesa<input id="pe-fecha" type="date"></label>
  <label>Notas<input id="pe-notas" placeholder="Ej. pasa el sábado"></label>
  <button class="grande" onclick="crearPedido()">Guardar pedido</button></div></div></section>
 <section id="pantalla-clientes" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2>Clientes</h2><div class="menu">
   <button class="tile" onclick="ir('clientes-consulta')">Consulta: revisar y filtrar</button>
   <button class="tile" onclick="ir('clientes-alta')">Dar de alta cliente</button>
   <button class="tile" onclick="ir('pedidos')">Pedidos abiertos</button>
  </div></div></section>
 <section id="pantalla-clientes-consulta" class="oculto"><button class="volver" onclick="ir('clientes')">◀ Volver a Clientes</button>
  <div class="panel"><h2>Consulta de clientes</h2><div id="clientes-tabla"></div></div></section>
 <section id="pantalla-clientes-alta" class="oculto"><button class="volver" onclick="ir('clientes')">◀ Volver a Clientes</button>
  <div class="panel"><h2>Dar de alta cliente</h2><p>El folio CLI se genera solo. El teléfono no puede repetirse.</p>
  <div class="form">
  <label>Nombre completo*<input id="nc2-nombre"></label><label>Teléfono / celular*<input id="nc2-telefono"></label>
  <label>Correo<input id="nc2-email"></label><label>RFC<input id="nc2-rfc"></label>
  <label>Dirección<input id="nc2-direccion"></label><label>Notas<input id="nc2-notas" placeholder="Ej. pasa los sábados"></label>
  <label>Límite de crédito $<input id="nc2-limite" type="number" min="0" value="500"></label>
  <button class="grande" onclick="altaCliente2()">Guardar cliente</button></div></div></section>
 <section id="pantalla-proveedores" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2>Proveedores</h2><div id="proveedores-lista"></div>
  <h3>Opinión y respaldo de proveedor</h3><div class="form">
  <label>Proveedor<select id="doc-proveedor"></select></label>
  <label>PDF de respaldo<input id="doc-pdf" type="file" accept="application/pdf"></label>
  <button class="grande sec" onclick="subirPdf()">Subir PDF</button></div>
  <h3>Dar de alta proveedor</h3><div class="form">
  <label>Razón social*<input id="npr2-nombre"></label><label>Razón comercial<input id="npr2-comercial"></label>
  <label>RFC<input id="npr2-rfc"></label><label>Domicilio fiscal<input id="npr2-domfiscal"></label>
  <label>Domicilio físico<input id="npr2-domfisico"></label>
  <label><input type="checkbox" id="npr2-mismo" style="width:auto" onchange="if(this.checked)document.getElementById('npr2-domfisico').value=document.getElementById('npr2-domfiscal').value"> El domicilio físico es el mismo que el fiscal</label>
  <label>Nombre del vendedor<input id="npr2-vendedor"></label><label>Teléfono<input id="npr2-telefono"></label>
  <label>Correo<input id="npr2-email"></label>
  <label><input type="checkbox" id="npr2-pdf" style="width:auto"> Ya anexé la información fiscal en PDF</label>
  <label>Días de crédito<input id="npr2-credito" type="number" min="0" value="0"></label>
  
  <button class="grande" onclick="altaProveedor2()">Guardar proveedor</button></div></div></section>
 <section id="pantalla-datos" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2>Datos y tablas</h2><p>Vista de auditoría: qué tablas existen y para qué grupo son. La captura diaria se hace en las pantallas de proceso, no tabla por tabla.</p><div id="datos"></div></div></section>
 <section id="pantalla-almacen" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2>Almacén / Inventario</h2><div id="almacenes"></div>
  <h3>Alta de localidad</h3><div class="form"><label>Nombre de la localidad*<input id="al-nombre" placeholder="Ej. Bodega trasera"></label>
  <button class="grande" onclick="altaAlmacen()">Guardar localidad</button></div>
  <div class="acciones"><button class="grande sec" onclick="ir('inventario')">Existencias y conteos</button>
  <button class="grande sec" onclick="ir('compras')">Recepciones de compra</button></div></div></section>
 <section id="pantalla-cuentas" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2>Cuentas por pagar y cobrar</h2><div id="cuentas-resumen"></div>
  <h3>Por pagar a proveedores</h3><div id="cuentas-pagar"></div>
  <div class="acciones"><button class="grande" onclick="ir('fiado')">Cobrar fiado</button>
  <button class="grande sec" onclick="ir('metricas')">Métricas</button></div></div></section>
 <section id="pantalla-altas" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2>Altas</h2><p>Elige qué dar de alta. El folio se genera solo: CLI, PROV, NP, LOC y ACT consecutivos.</p>
  <div class="row"><button class="grande" onclick="verAlta('cliente')">Cliente</button>
  <button class="grande" onclick="verAlta('proveedor')">Proveedor</button>
  <button class="grande" onclick="verAlta('producto')">Producto</button>
  <button class="grande" onclick="verAlta('localidad')">Localidad de almacén</button>
  <button class="grande" onclick="verAlta('actividad')">Actividad</button></div>
  <div id="alta-aviso"></div>
  <div class="alta-panel oculto" id="alta-cliente"><h3>Cliente</h3><div class="form">
  <label>Nombre*<input id="a-cli-nombre"></label><label>Teléfono<input id="a-cli-tel"></label>
  <label>Correo<input id="a-cli-email"></label><label>RFC<input id="a-cli-rfc"></label>
  <label>Límite crédito $<input id="a-cli-limite" type="number" value="500"></label>
  <button class="grande" onclick="altaClienteTodo()">Alta cliente</button></div></div>
  <div class="alta-panel oculto" id="alta-proveedor"><h3>Proveedor</h3><div class="form">
  <label>Nombre / razón social*<input id="a-prov-nombre"></label>
  <label>Tipo<select id="a-prov-tipo"><option>Distribuidor</option><option>Mayorista</option><option>Ruta fabricante</option><option>Productor local</option></select></label>
  <label>Contacto<input id="a-prov-contacto"></label>
  <label>Teléfono<input id="a-prov-tel"></label><label>Correo<input id="a-prov-email"></label>
  <label>RFC<input id="a-prov-rfc"></label><label>Días crédito<input id="a-prov-credito" type="number" value="0"></label>
  <label>Días que surte (ej. LUN,MIE,VIE o JUE)<input id="a-prov-dias-surte" placeholder="LUN,MIE,VIE"></label>
  <label>Frecuencia de surtido<select id="a-prov-frecuencia"><option value="semanal">Semanal</option><option value="catorcenal">Catorcenal</option></select></label>
  
  <button class="grande" onclick="altaProveedorTodo()">Alta proveedor</button></div></div>
  <div class="alta-panel oculto" id="alta-producto"><h3>Producto</h3><div class="form">
  <label>Nombre*<input id="a-prod-nombre"></label><label>Precio $*<input id="a-prod-precio" type="number" step="0.5"></label>
  <label>Costo $<input id="a-prod-costo" type="number" step="0.5"></label><label>Código de barras / NP<input id="a-prod-codigo"></label>
  <label>Categoría<select id="a-prod-categoria"><option>DESPENSA</option><option>BEBIDAS</option><option>BOTANAS</option><option>PAN Y GALLETAS</option><option>LACTEOS</option><option>DULCES Y CHOCOLATE</option><option>LIMPIEZA</option><option>CUIDADO PERSONAL</option><option>HOGAR Y PAPEL</option><option>CARNES FRIAS</option></select></label>
  <label>Marca<input id="a-prod-marca"></label>
  <label>Unidad de medida<select id="a-prod-unidad"><option>PZA</option><option>KG</option><option>G</option><option>L</option><option>ML</option><option>PAQUETE</option><option>SOBRE</option><option>ROLLO</option></select></label>
  <label>Presentación homologada (ej. 1.5 L, 500 G)<input id="a-prod-presentacion"></label>
  <label>Vigencia días para vender<input id="a-prod-vigencia" type="number"></label>
  <label>Proveedor principal<select id="a-prod-proveedor"></select></label>
  <label>Existencia inicial<input id="a-prod-existencia" type="number" value="0"></label>
  <button class="grande" onclick="altaProductoTodo()">Alta producto</button></div></div>
  <div class="alta-panel oculto" id="alta-actividad"><h3>Actividad</h3>
  <div class="form">
   <label>Descripción de actividad<input id="act-descripcion" placeholder="Ej. Revisar caducidades"></label>
   <label>Frecuencia<select id="act-frecuencia">
    <option value="1">Diario</option><option value="2">Cada 2 días</option>
    <option value="3">Cada 3 días</option><option value="7" selected>Semanal</option>
    <option value="14">Cada 2 semanas</option><option value="15">Quincenal</option>
    <option value="30">Mensual</option><option value="60">Bimestral</option>
    <option value="90">Trimestral</option><option value="180">Semestral</option>
    <option value="365">Anual</option>
   </select></label>
   <label>Otra frecuencia (días)<input id="act-dias" type="number" min="1" max="3650" placeholder="Opcional"></label>
   <button class="grande" onclick="altaActividad()">Alta actividad</button>
   <button class="grande sec" onclick="cargarActividadesEjemplo()">Cargar actividades de ejemplo</button>
  </div>
  <h3>Lista de actividades</h3>
  <div id="actividades-tabla" style="overflow-x:auto;margin-top:12px"></div></div>
  <div class="alta-panel oculto" id="alta-localidad"><h3>Localidad de almacén</h3><div class="form">
  <label>Nombre*<input id="a-loc-nombre"></label>
  <button class="grande" onclick="altaAlmacenTodo()">Alta localidad</button></div></div></div></section>
 <section id="pantalla-metricas" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2>Métricas de tu tienda</h2><div id="metricas"></div>
  <p>Estas son las métricas base. Dime cuáles quieres ver tú y las dejamos fijas aquí.</p></div></section>
 <section id="pantalla-ordenes" class="oculto"><button class="volver" onclick="ir('compras')">◀ Volver a Compras</button>
  <div class="panel"><h2>Consulta de órdenes de compra</h2><div id="ordenes-lista"></div></div></section>
 <section id="pantalla-consultas" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2>Consulta de tablas</h2><p>Aquí ves los folios consecutivos y filtras/ordenas como en Excel.</p>
  <div class="acciones">
   <button class="grande sec chico" onclick="consultaTabla('ventas')">Ventas</button>
   <button class="grande sec chico" onclick="consultaTabla('pedidos')">Pedidos</button>
   <button class="grande sec chico" onclick="consultaTabla('compras')">Compras</button>
   <button class="grande sec chico" onclick="consultaTabla('productos')">Productos</button>
   <button class="grande sec chico" onclick="consultaTabla('proveedores')">Proveedores</button>
   <button class="grande sec chico" onclick="consultaTabla('clientes')">Clientes</button>
  </div><div id="consulta-tabla"></div></div></section>
 <section id="pantalla-caja" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2>Caja — corte por turno</h2><div id="caja-estado"></div>
  <div class="form"><label>Fondo de apertura $<input id="caja-fondo" type="number" min="0" value="500"></label>
  <button class="grande" onclick="abrirCaja()">Abrir turno</button>
  <button class="grande sec" onclick="cerrarCaja()">Cerrar turno y cortar</button></div>
  <p>En Consulta de tablas puedes observar las ventas por día; el corte es por turno.</p></div></section>
 <section id="pantalla-configuraciones" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2>Configuraciones</h2>
  <h3>Usuarios (PIN por usuario, departamento desde el alta)</h3><div id="usuarios"></div>
  <div class="form"><label>Nombre*<input id="us-nombre"></label>
  <label>Departamento*<select id="us-departamento"></select></label>
  <label>Rol<select id="us-rol"><option value="cajero">Cajero</option><option value="gerente">Gerente</option><option value="dueno">Dueño</option></select></label>
  <label>PIN*<input id="us-pin" type="password" maxlength="8"></label>
  <button class="grande" onclick="altaUsuario()">Dar de alta usuario</button></div>
  <h3>Panel de administrador — módulos</h3><div id="modulos-config"></div>
  <h3>Panel de administrador — textbox de captura</h3>
  <p>Habilita o deshabilita campos de captura por pantalla. Lo obligatorio no se apaga a la ligera.</p>
  <div id="campos-config"></div></div></section>
 <section id="pantalla-explorador-viejo" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2>Explorador de tablas por módulo</h2>
  <p>Una pantalla por tabla: campos en blanco para capturar, con su tipo, si es obligatorio, llave o referencia. Lo automático (id, uuid, fecha) lo llena el sistema. Captura directa protegida con PIN de gerente.</p>
  <div id="explorador-modulos"></div><div id="explorador-tabla"></div></div></section>
 <section id="pantalla-catalogo" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2>Catálogo de códigos de barras</h2>
  <p>Escanea o escribe un código para consultar qué producto es, sin darlo de alta. Datos de Open Food Facts (licencia ODbL).</p>
  <div class="form"><label>Código de barras<input id="cat-codigo" placeholder="Ej. 7501000000000"
   onkeydown="if(event.key==='Enter'){event.preventDefault();consultarCodigo()}"></label>
  <button class="grande" onclick="consultarCodigo()">Consultar código</button></div>
  <div id="cat-resultado"></div></div></section>
<section id="pantalla-explorador" class="oculto"><button class="volver" onclick="ir('menu')">◀ Volver</button>
 <div class="panel"><h2>Explorador de tablas por departamento</h2>
 <div id="exp-deptos"></div><div id="exp-tablas"></div>
 <label>Filtrar filas <input id="exp-filtro" placeholder="Escribe para filtrar" oninput="pintarTablaExp()"></label>
 <div id="exp-columnas"></div><div id="exp-resultado" style="overflow:auto"></div></div></section>
</main><div id="toast"></div>
<script>
let E=null,cuenta={};
const $=id=>document.getElementById(id), pesos=c=>'$'+(c/100).toLocaleString('es-MX',{minimumFractionDigits:2});
function toast(m){const t=$('toast');t.textContent=m;t.classList.add('ver');setTimeout(()=>t.classList.remove('ver'),2600)}
function ir(p){document.querySelectorAll('main>section').forEach(s=>s.classList.add('oculto'));$('pantalla-'+p).classList.remove('oculto');window.scrollTo(0,0)}
async function cargar(){try{const r=await fetch('/api/estado');if(!r.ok)throw new Error('El servidor respondió '+r.status);
 E=await r.json()}catch(e){const d=$('error');d.style.display='block';
 d.innerHTML='<h2>Algo no cargó</h2><p>'+e.message+'</p><p>Revisa que la terminal siga abierta con <b>py app.py</b> y recarga la página.</p>';return}document.body.dataset.skin=E.skin;
 pintarActividades();
 $('titulo').textContent=E.negocio.nombre;
 if($('buscar'))$('buscar').value=''; pintarProductos();
 const opts=E.productos.map(p=>`<option value="${p.id}">${p.nombre}</option>`).join('');
 $('aj-producto').innerHTML=opts; $('co-producto').innerHTML=opts;
 $('co-proveedor').innerHTML=E.proveedores.map(p=>`<option value="${p.id}">${p.nombre}</option>`).join('');
 $('inventario').innerHTML='<table><tr><th>Producto</th><th>Hay</th><th>Precio</th></tr>'+E.productos.map(p=>{
   const a=E.alertas.find(x=>x.sku===p.sku);return `<tr><td>${p.nombre}</td><td class="${a?'alerta':''}">${p.existencia}${a?' — se está acabando':''}</td><td>${pesos(p.precio_centavos)}</td></tr>`}).join('')+'</table>';
 $('compras').innerHTML=E.alertas.length?E.alertas.map(a=>`<p class="alerta">${a.nombre}: quedan ${a.existencia}, pedir al bajar de ${Math.ceil(a.punto_reorden)}</p>`).join(''):'<p>Todo en orden.</p>';
 $('proveedores').innerHTML=E.proveedores.map(p=>`<p>${p.folio||''} ${p.nombre} — crédito ${p.dias_credito} días <button class="grande chico" onclick="toggleActivo('proveedores',${p.id})">Activo/Inactivo</button></p>`).join('');
 $('fiado').innerHTML=E.fiado.length?E.fiado.map(f=>`<p><b>${f.cliente}</b> debe <b>${pesos(f.saldo_centavos)}</b>
   <input id="abono-${f.id}" type="number" min="0" step="1" placeholder="Monto $">
   <button class="grande sec chico" onclick="abonar(${f.id})">Registrar abono</button></p>`).join(''):'<p>Nadie debe. </p>';
 $('reportes').innerHTML=`<p class="total">Hoy: ${pesos(E.ventas_hoy.total_centavos)}</p><p>${E.ventas_hoy.tickets} ventas</p>`+
   E.margen.map(m=>`<p>${m.nombre}: ${m.unidades_vendidas} vendidos, margen $${m.margen_pesos.toFixed(2)}</p>`).join('');
 if($('np-sku'))$('np-sku').value=E.siguiente_sku;
 if($('np-proveedor'))$('np-proveedor').innerHTML=E.proveedores.map(p=>`<option value="${p.id}">${p.folio||''} ${p.nombre}</option>`).join('');
 if($('doc-proveedor'))$('doc-proveedor').innerHTML=E.proveedores.map(p=>`<option value="${p.id}">${p.folio||''} ${p.nombre}</option>`).join('');
 pintarConteo();
 $('caja-estado').innerHTML=E.corte_abierto?`<p>Turno ABIERTO desde ${E.corte_abierto.abierto_en} · fondo ${pesos(E.corte_abierto.fondo_apertura_centavos)}</p>`:'<p>Sin turno abierto.</p>';
 $('usuarios').innerHTML=E.usuarios.map(u=>`<p>${u.nombre} · ${u.rol} · ${u.departamento} · ${u.activo?'Activo':'Inactivo'}</p>`).join('');
 $('us-departamento').innerHTML=E.departamentos.map(d=>`<option value="${d.id}">${d.nombre}</option>`).join('');
 $('modulos-config').innerHTML=E.modulos_config.map(m=>`<p>${m.nombre_menu} (${m.clave}) · ${m.activo?'Habilitado':'Deshabilitado'}
  <button class="grande chico" onclick="toggleModulo('${m.clave}')">Cambiar</button></p>`).join('');
 $('campos-config').innerHTML=E.campos_config.map(c=>`<p>${c.pantalla} · ${c.etiqueta} · ${c.activo?'Visible':'Oculto'}${c.obligatorio?' · obligatorio':''}
  <button class="grande chico" onclick="toggleCampo(${c.id})">Cambiar</button></p>`).join('');
 $('explorador-modulos').innerHTML=Object.entries(E.metadata_tablas).map(([mod,tablas])=>
  `<h3>${mod}</h3><div class="acciones">${tablas.map(t=>`<button class="grande sec chico" onclick="abrirTabla('${t.tabla}')">${t.tabla} (${t.registros})</button>`).join('')}</div>`).join('');
 $('pe-cliente').innerHTML=E.clientes.map(c=>`<option value="${c.id}">${c.nombre}</option>`).join('');
 $('pe-producto').innerHTML=E.productos.map(p=>`<option value="${p.id}">${p.nombre}</option>`).join('');
 $('pedidos').innerHTML=E.pedidos.length?E.pedidos.map(pe=>`<p>Pedido #${pe.folio} · ${pe.cliente} · ${pesos(pe.total_centavos)} · ${pe.estado==='pendiente'?'ABIERTO / pendiente':pe.estado==='convertido'?'CERRADO':'CANCELADO'}
   ${pe.estado==='pendiente'?`<button class="grande chico" onclick="convertirPedido(${pe.id})">Convertir a venta</button>`:''}</p>`).join(''):'<p>Sin pedidos todavía.</p>';
 tablaExcel('clientes-tabla',E.clientes.map(c=>({folio:c.folio||'',nombre:c.nombre,telefono:c.telefono||'',email:c.email||'',rfc:c.rfc||'',limite:pesos(c.limite_credito_centavos||0),estado:c.activo?'Activo':'Inactivo'})),
  [['folio','Folio'],['nombre','Nombre'],['telefono','Teléfono'],['email','Correo'],['rfc','RFC'],['limite','Límite crédito'],['estado','Estado']]);
 if($('clientes'))$('clientes').innerHTML='<table><tr><th>Nombre</th><th>Teléfono</th></tr>'+E.clientes.map(c=>`<tr><td>${c.folio||''} ${c.nombre}</td><td>${c.telefono||''}</td></tr>`).join('')+'</table>';
 $('proveedores-lista').innerHTML=E.proveedores.map(p=>`<p>${p.folio||''} ${p.nombre} — crédito ${p.dias_credito} días <button class="grande chico" onclick="toggleActivo('proveedores',${p.id})">Activo/Inactivo</button></p>`).join('');
 $('compras-lista').innerHTML=E.compras.length?E.compras.map(c=>`<p>Compra #${c.id} · ${c.proveedor} · ${pesos(c.total_centavos)} · ${c.estado}
   ${c.estado==='ordenada'?`<button class="grande chico" onclick="recibirCompra(${c.id})">Recibir mercancía</button>`:''}</p>`).join(''):'<p>Sin compras todavía.</p>';
 const m=E.metricas;
 $('resumen-hoy').innerHTML=`<p>Ventas hoy <b>${pesos(m.ventas_hoy)}</b> · Semana <b>${pesos(m.ventas_semana)}</b> · Pedidos pendientes <b>${m.pedidos_pendientes}</b></p>`;
 $('metricas').innerHTML=`<table><tr><th>Métrica</th><th>Valor</th></tr>
 <tr><td>Ventas de hoy</td><td>${pesos(m.ventas_hoy)}</td></tr><tr><td>Ventas 7 días</td><td>${pesos(m.ventas_semana)}</td></tr>
 <tr><td>Por cobrar (fiado)</td><td>${pesos(m.por_cobrar)}</td></tr><tr><td>Por pagar a proveedores</td><td>${pesos(m.por_pagar)}</td></tr>
 <tr><td>Productos activos</td><td>${m.productos}</td></tr><tr><td>Pedidos pendientes</td><td>${m.pedidos_pendientes}</td></tr></table>`;
 $('almacenes').innerHTML=E.almacenes.map(a=>`<p>${a.folio||''} · ${a.nombre}</p>`).join('');
 $('cuentas-resumen').innerHTML=`<p>Por cobrar <b>${pesos(m.por_cobrar)}</b> · Por pagar <b>${pesos(m.por_pagar)}</b></p>`;
 $('cuentas-pagar').innerHTML=E.cuentas_pagar.length?E.cuentas_pagar.map(c=>`<p>${c.proveedor} · ${pesos(c.saldo_centavos)} · vence ${c.fecha_vencimiento||''}</p>`).join(''):'<p>Sin cuentas por pagar.</p>';
 $('ordenes-lista').innerHTML=E.compras.length?E.compras.map(c=>`<p>OC-${String(c.id).padStart(4,'0')} · ${c.proveedor} · ${pesos(c.total_centavos)} · ${c.estado}</p>`).join(''):'<p>Sin órdenes todavía.</p>';
 if($('datos'))$('datos').innerHTML='<p><b>'+E.tablas.length+' tablas</b></p>'+E.tablas.map(t=>`<p>${t.name}</p>`).join('');
 pintarExplorador();pintarCuenta();}

function pintarActividades(){
 const acts=E.actividades||[];const pend=acts.filter(a=>a.pendiente&&Number(a.frecuencia_dias)===1);
 $('actividades-checklist').innerHTML=pend.length?pend.map(a=>
  `<label class="check-actividad"><input type="checkbox" onchange="completarActividad(${a.id},this)">
   <span>${esc(a.descripcion)} <span class="folio">${esc(a.folio)} · ${esc(a.frecuencia_etiqueta||('Cada '+a.frecuencia_dias+' días'))}</span>
   ${a.dias_atraso>0?`<span class="atraso">(${a.dias_atraso} día(s) de atraso)</span>`:''}</span></label>`).join('')
  :'<p>Sin actividades diarias pendientes. Todo hecho por hoy.</p>';
 $('actividades-tabla').innerHTML=acts.length?
  '<table><tr><th>Folio</th><th>Descripción de actividad</th><th>Frecuencia</th><th>Última vez</th><th>Próxima vez</th><th>Estado</th><th></th></tr>'+
  acts.map(a=>`<tr><td>${esc(a.folio)}</td><td>${esc(a.descripcion)}</td>
   <td>${esc(a.frecuencia_etiqueta||('Cada '+a.frecuencia_dias+' días'))} (${a.frecuencia_dias} d)</td>
   <td>${esc(a.ultima_vez||'—')}</td><td>${esc(a.proxima_vez||'—')}</td>
   <td>${!a.activo?'Inactiva':a.pendiente?'<b class="alerta">Pendiente</b>':'Al día'}</td>
   <td><button class="grande chico" onclick="toggleActividad(${a.id})">${a.activo?'Dar de baja':'Reactivar'}</button></td></tr>`).join('')+'</table>'
  :'<p>Todavía no hay actividades. Agrega la primera arriba.</p>'}
async function altaActividad(){
 const dias=parseInt(val('act-dias'))||parseInt(val('act-frecuencia'));
 const r=await fetch('/api/actividad',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({descripcion:val('act-descripcion'),frecuencia_dias:dias})});
 const d=await r.json();if(!r.ok){toast(d.error);return}
 $('act-descripcion').value='';$('act-dias').value='';
 toast('Actividad registrada con folio '+d.folio+(dias===1?'. Ya aparece en el checklist diario del inicio.':''));await cargar()}
async function completarActividad(id,cb){
 const r=await fetch('/api/actividad/completar',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({id})});
 const d=await r.json();if(!r.ok){cb.checked=false;toast(d.error);return}
 toast('Hecha '+d.folio+'. Próxima vez: '+d.proxima_vez);await cargar()}
async function toggleActividad(id){
 const r=await fetch('/api/actividad/toggle',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({id})});
 const d=await r.json();if(!r.ok){toast(d.error);return}
 toast(d.activo?'Actividad reactivada':'Actividad dada de baja');await cargar()}

async function cargarActividadesEjemplo(){
 const r=await fetch('/api/actividad/ejemplo',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});
 const d=await r.json();if(!r.ok){toast(d.error);return}
 toast(d.mensaje);await cargar()}
function pintarCuenta(){let t=0,n=0,html='';for(const[id,c]of Object.entries(cuenta)){const p=E.productos.find(x=>x.id==id);
 const pf=(p.precio_final_centavos??p.precio_centavos);
 t+=c*pf;n+=c;html+=`<p style="display:flex;align-items:center;gap:6px;margin:6px 0;white-space:nowrap;overflow:hidden">
 <button style="width:26px;height:26px;padding:0;font-size:15px" onclick="cambiarCant(${id},-1)">−</button><b style="min-width:22px;text-align:center">${c}</b><button style="width:26px;height:26px;padding:0;font-size:15px" onclick="cambiarCant(${id},1)">+</button>
 <span style="flex:1;overflow:hidden;text-overflow:ellipsis">× ${p.nombre} = ${pesos(c*pf)}${p.descuento_pct?` <small>(-${p.descuento_pct}% por caducar, lista ${pesos(c*p.precio_centavos)})</small>`:''}</span>
 <button style="padding:4px 10px;font-size:13px" onclick="quitar(${id})">Quitar</button></p>`}
 $('cuenta').innerHTML=html||'<p>Escanea el primer producto para empezar.</p>';
 $('total').textContent=pesos(t);if($('suma-productos'))$('suma-productos').textContent=n;
 validarCobro()}
function quitar(id){delete cuenta[id];pintarCuenta()}
function cambiarCant(id,d){cuenta[id]=(cuenta[id]||0)+d;if(cuenta[id]<=0)delete cuenta[id];pintarCuenta()}
function validarCobro(){const t=Object.entries(cuenta).reduce((a,[id,c])=>{const p=E.productos.find(x=>x.id==id);return a+(p?c*(p.precio_final_centavos??p.precio_centavos):0)},0)/100;
 const rec=parseFloat(val('efectivo-recibido'))||0;
 if($('btn-efectivo'))$('btn-efectivo').disabled=!Object.keys(cuenta).length}
async function cobrarEfectivo(){const items=Object.entries(cuenta).map(([id,c])=>({producto_id:+id,cantidad:c}));
 if(!items.length){toast('La cuenta está vacía');return}
 const recibido=parseFloat(val('efectivo-recibido'))||0;
 const totalCuenta=items.reduce((a,it)=>{const p=E.productos.find(x=>x.id==it.producto_id);return a+(p?it.cantidad*(p.precio_final_centavos??p.precio_centavos):0)},0)/100;
 if(!recibido||recibido<totalCuenta){toast('Candado: ingresa cuánto dinero recibiste del cliente (mínimo '+pesos(Math.round(totalCuenta*100))+')');return}
 const r=await fetch('/api/venta',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({items,forma:'efectivo',recibido_centavos:Math.round(recibido*100)})});
 const d=await r.json();if(!r.ok){toast(d.error);return}
 cuenta={};pintarCuenta();
 const cambio=recibido-(d.total_centavos/100);
 $('gracias').style.display='block';
 $('gracias-folio').textContent='Folio '+d.folio+' · Total '+pesos(d.total_centavos);
 $('gracias-cambio').innerHTML=recibido?('<h2>Cambio a devolver: '+pesos(Math.round(Math.max(cambio,0)*100))+'</h2>'):'';
 $('efectivo-recibido').value='';$('buscar').value='';$('entrada-cantidad').value=1;pintarProductos();$('buscar').focus();
 clearTimeout(window._graciasTimer);window._graciasTimer=setTimeout(continuarVenta,10000)}
function agregar(id){cuenta[id]=(cuenta[id]||0)+1;pintarCuenta()}
async function cobrar(forma){const items=Object.entries(cuenta).map(([id,c])=>({producto_id:+id,cantidad:c}));
 const r=await fetch('/api/venta',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({items,forma,pin_gerente:val('pin-fiado')})});
 const d=await r.json();if(!r.ok){toast(d.error);return}cuenta={};toast('¡Venta registrada! Folio '+d.folio);await cargar();ir('menu')}
async function abonar(id){const r=await fetch('/api/abono',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({cuenta_id:id,monto_centavos:Math.round((parseFloat(document.getElementById('abono-'+id).value)||0)*100)})});const d=await r.json();
 toast(r.ok?'Abono registrado. Quedan '+pesos(d.saldo_centavos):d.error);await cargar();ir('fiado')}
let _sugTimer=null;
function pintarProductos(){const q=$('buscar').value.trim();
 if(q.length<2){$('productos').innerHTML='<p>Escanea un código o escribe para ver sugerencias.</p>';return}
 clearTimeout(_sugTimer);_sugTimer=setTimeout(async()=>{
  const r=await(await fetch('/api/buscar?q='+encodeURIComponent(q))).json();
  $('productos').innerHTML=r.length?r.map(x=>x.tipo==='tienda'?
   `<p>${x.sku} · ${x.nombre} · ${pesos(x.precio_centavos)}
    <button class="grande chico" onclick="agregarConCantidad(${x.id})">Agregar</button></p>`:
   `<p>${x.codigo} · ${x.nombre}${x.marca?' · '+x.marca:''}${x.presentacion?' · '+x.presentacion:''}
    <small>(INACTIVO en tu tienda: dar de alta en Altas antes de vender)</small></p>`).join('')
  :'<p>Sin sugerencias. Revisa la captura o da de alta el producto.</p>'},180)}
async function escanear(){const q=$('buscar').value.trim();if(!q)return;
 const cant=cantidadValida();if(cant===null)return;
 const p=E.productos.find(x=>(x.codigo_barras||'')===q||(x.sku||'').toLowerCase()===q.toLowerCase());
 if(p){cuenta[p.id]=(cuenta[p.id]||0)+cant;pintarCuenta();
  $('buscar').value='';$('entrada-cantidad').value=1;pintarProductos();toast(cant+' × '+p.nombre);return}
 const d=await(await fetch('/api/codigo/'+encodeURIComponent(q))).json();
 $('productos').innerHTML=d.encontrado?
  `<p><b>${d.nombre}</b>${d.marca?' · '+d.marca:''}${d.presentacion?' · '+d.presentacion:''}</p>
   <p>Está en el catálogo de códigos pero aún no en tu tienda. Para la prueba piloto dalo de alta en Productos con precio y costo, y vuelve a escanearlo.</p>`
  :'<p>Código no encontrado en tu tienda ni en el catálogo. Revisa la captura o dalo de alta en Productos.</p>'}

function abrirCaja(){post('/api/caja/abrir',{fondo:val('caja-fondo')},'Turno abierto','caja')}
function cerrarCaja(){post('/api/caja/cerrar',{},'Turno cerrado, corte generado','caja')}
function altaUsuario(){post('/api/usuario',{nombre:val('us-nombre'),departamento_id:+val('us-departamento'),rol:val('us-rol'),pin:val('us-pin')},'Usuario guardado','configuraciones')}
function toggleModulo(clave){post('/api/modulo/toggle',{clave},'Módulo actualizado','configuraciones')}
function toggleCampo(id){post('/api/campo/toggle',{id},'Campo actualizado','configuraciones')}

let tablaActual=null;
async function abrirTabla(nombre){
 for(const tablas of Object.values(E.metadata_tablas)){const t=tablas.find(x=>x.tabla===nombre);if(t)tablaActual=t}
 const filas=await(await fetch('/api/tabla/'+nombre)).json();
 const cols=tablaActual.columnas;
 $('explorador-tabla').innerHTML=`<h3>Tabla: ${nombre}</h3>
 <h4>Captura — campos en blanco</h4><div class="form">
 ${cols.map(c=>{const auto=['id','uuid','creado_en'].includes(c.campo);
  return `<label>${c.campo}${c.obligatorio?'*':''} <small>(${c.tipo}${c.pk?', llave':''}${c.referencia?', → '+c.referencia:''}${auto?', automático':''})</small>
  <input id="campo-${c.campo}" ${auto?'readonly placeholder="Automático"':''}></label>`}).join('')}
 <label>PIN de gerente*<input id="campo-pin" type="password"></label>
 <button class="grande" onclick="guardarEnTabla()">Guardar en ${nombre}</button></div>
 <h4>Reporte — información capturada</h4><div id="reporte-tabla"></div>`;
 if(filas.length)tablaExcel('reporte-tabla',filas,cols.map(c=>[c.campo,c.campo]));
 else $('reporte-tabla').innerHTML='<p>Sin registros todavía.</p>';
 $('explorador-tabla').scrollIntoView()}
async function guardarEnTabla(){const datos={};
 tablaActual.columnas.forEach(c=>{const el=document.getElementById('campo-'+c.campo);
  if(el&&el.value!=='')datos[c.campo]=el.value});
 const d=await post('/api/tabla/insertar',{tabla:tablaActual.tabla,datos,pin_gerente:val('campo-pin')},
  'Registro guardado en '+tablaActual.tabla,'explorador');
 if(d.id)abrirTabla(tablaActual.tabla)}

async function cancelarVenta(){const d=await post('/api/venta/cancelar',
 {folio:+val('cancelar-folio'),pin_gerente:val('cancelar-pin')},
 'Venta cancelada, mercancía regresó a inventario','ventas')}
async function consultarCodigo(){const c=val('cat-codigo').trim();if(!c)return;
 const d=await(await fetch('/api/codigo/'+encodeURIComponent(c))).json();
 $('cat-resultado').innerHTML=d.encontrado?
  `<p><b>${d.nombre||''}</b>${d.marca?' · '+d.marca:''}${d.presentacion?' · '+d.presentacion:''}</p>
   <p>Fuente: ${d.fuente}${d.sku?' · SKU local '+d.sku:''}</p>
   <p>Para venderlo solo falta darlo de alta con precio y costo en Productos.</p>`
  :`<p>${d.mensaje}</p>`}
function cantidadValida(){let c=parseFloat(val('entrada-cantidad'))||1;
 if(c>1000){alert('Candado: máximo 1000 piezas por captura.');return null}
 if(c>10&&!confirm('Vas a registrar '+c+' piezas. ¿Es correcto?'))return null;return c}
function agregarConCantidad(id){const cant=cantidadValida();if(cant===null)return;
 cuenta[id]=(cuenta[id]||0)+cant;pintarCuenta();$('entrada-cantidad').value=1;
 $('buscar').value='';pintarProductos();$('buscar').focus()}

function val(id){const e=$(id);return e?e.value:''}
let post=async function(ruta,datos,msg,pantalla){try{const r=await fetch(ruta,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(datos||{})});
 const d=await r.json().catch(()=>({error:'Respuesta no válida del servidor'}));
 if(!r.ok||d.error){toast(d.error||'No se pudo guardar');return d}
 if(msg)toast(msg+(d.folio?' · Folio '+d.folio:''));
 await cargar();if(pantalla)ir(pantalla);return d}catch(e){toast('No se pudo conectar con el ERP. Revisa que siga abierto con py app.py');return{error:String(e)}}};
function altaClienteTodo(){post('/api/cliente',{nombre:val('a-cli-nombre'),telefono:val('a-cli-tel'),email:val('a-cli-email'),rfc:val('a-cli-rfc'),limite_credito:val('a-cli-limite')},'Cliente guardado')}
function altaProveedorTodo(){post('/api/proveedor',{nombre:val('a-prov-nombre'),tipo:val('a-prov-tipo'),contacto:val('a-prov-contacto'),telefono:val('a-prov-tel'),email:val('a-prov-email'),rfc:val('a-prov-rfc'),dias_credito:val('a-prov-credito'),dias_surte:val('a-prov-dias-surte'),frecuencia_surtido:val('a-prov-frecuencia')},'Proveedor guardado')}
function altaProductoTodo(){post('/api/producto',{nombre:val('a-prod-nombre'),precio:val('a-prod-precio'),costo:val('a-prod-costo'),codigo_barras:val('a-prod-codigo'),categoria:val('a-prod-categoria'),marca:val('a-prod-marca'),unidad_medida:val('a-prod-unidad'),presentacion:val('a-prod-presentacion'),vigencia_dias:val('a-prod-vigencia'),proveedor_id:val('a-prod-proveedor')||null,existencia:val('a-prod-existencia')},'Producto guardado')}
function altaAlmacenTodo(){post('/api/almacen',{nombre:val('a-loc-nombre')},'Localidad guardada')}
function altaProducto(){post('/api/producto',{nombre:val('np-nombre'),concepto:val('np-concepto'),precio:val('np-precio'),costo:val('np-costo'),proveedor_id:val('np-proveedor')||null,lead_time_dias:val('np-lead'),codigo_barras:val('np-codigo'),existencia:val('np-existencia')},'Producto guardado','inventario')}
function ajustar(){post('/api/ajuste',{producto_id:+val('aj-producto'),existencia_real:val('aj-existencia'),pin_gerente:val('aj-pin'),motivo:val('aj-motivo')},'Conteo guardado','inventario')}
function registrarCompra(){post('/api/compra',{proveedor_id:+val('co-proveedor'),producto_id:+val('co-producto'),cantidad:val('co-cantidad'),costo:val('co-costo')},'Compra recibida','compras')}
function crearOrden(){post('/api/orden-compra',{proveedor_id:+val('co-proveedor'),producto_id:+val('co-producto'),cantidad:val('co-cantidad'),costo:val('co-costo')},'Orden de compra creada','compras')}
function altaProveedor(){post('/api/proveedor',{nombre:val('npr-nombre'),telefono:val('npr-telefono'),dias_credito:val('npr-credito')},'Proveedor guardado','compras')}
function altaProveedor2(){post('/api/proveedor',{nombre:val('npr2-nombre'),razon_comercial:val('npr2-comercial'),rfc:val('npr2-rfc'),domicilio_fiscal:val('npr2-domfiscal'),domicilio_fisico:val('npr2-domfisico'),vendedor:val('npr2-vendedor'),telefono:val('npr2-telefono'),email:val('npr2-email'),pdf_fiscal_anexado:$('npr2-pdf').checked,dias_credito:val('npr2-credito')},'Proveedor guardado','proveedores')}
function altaCliente(){post('/api/cliente',{nombre:val('nc-nombre'),telefono:val('nc-telefono'),limite_credito:val('nc-limite')},'Cliente guardado','fiado')}
function altaCliente2(){post('/api/cliente',{nombre:val('nc2-nombre'),telefono:val('nc2-telefono'),email:val('nc2-email'),rfc:val('nc2-rfc'),direccion:val('nc2-direccion'),notas:val('nc2-notas'),limite_credito:val('nc2-limite')},'Cliente guardado','clientes')}
function altaAlmacen(){post('/api/almacen',{nombre:val('al-nombre')},'Localidad guardada','almacen')}
function crearPedido(){post('/api/pedido',{cliente_id:val('pe-cliente')?+val('pe-cliente'):null,items:[{producto_id:+val('pe-producto'),cantidad:val('pe-cantidad')}],fecha_promesa:val('pe-fecha'),notas:val('pe-notas')},'Pedido guardado','pedidos')}
function convertirPedido(id){post('/api/pedido/convertir',{pedido_id:id},'Pedido convertido a venta','pedidos')}
function recibirCompra(id){post('/api/compra/recibir',{compra_id:id},'Mercancía recibida','compras')}
function toggleActivo(tabla,id){post('/api/toggle',{tabla,id},'Estado actualizado')}
async function cobrarFactura(){const items=Object.entries(cuenta).map(([id,c])=>({producto_id:+id,cantidad:c}));
 const d=await post('/api/venta-factura',{items,forma:val('fac-forma'),rfc:val('fac-rfc'),razon_social:val('fac-razon'),direccion_fiscal:val('fac-direccion'),email:val('fac-email')},'Venta registrada, factura pendiente de timbrar','ventas');
 if(d&&!d.error){cuenta={};pintarCuenta()}}
async function consultaTabla(t){const d=await(await fetch('/api/tabla/'+t)).json();
 const cols=d.columnas||[],filas=d.filas||[];
 $('consulta-tabla').innerHTML='<h3>'+t+'</h3><div style="overflow:auto"><table border="1" cellspacing="0" cellpadding="4"><tr>'+cols.map(c=>'<th>'+c+'</th>').join('')+'</tr>'+
 filas.slice(0,200).map(r=>'<tr>'+r.map(v=>'<td>'+(v??'')+'</td>').join('')+'</tr>').join('')+'</table></div><p>'+filas.length+' filas</p>'}
function subirPdf(){const f=$('doc-pdf').files[0];if(!f){toast('Elige primero el PDF');return}
 const rd=new FileReader();rd.onload=()=>post('/api/proveedor-documento',{proveedor_id:+val('doc-proveedor'),nombre_archivo:f.name,contenido_base64:String(rd.result).split(',')[1]},'PDF de respaldo guardado','proveedores');
 rd.readAsDataURL(f)}

function verAlta(n){const sel=$('a-prod-proveedor');if(sel&&E.proveedores)sel.innerHTML='<option value="">Sin proveedor por ahora</option>'+E.proveedores.map(p=>`<option value="${p.id}">${p.nombre}</option>`).join('');document.querySelectorAll('.alta-panel').forEach(x=>x.classList.add('oculto'));
 const el=$('alta-'+n);if(el)el.classList.remove('oculto')}
function avisoAlta(msg){const a=$('alta-aviso');if(a)a.innerHTML='<p><b>'+msg+'</b></p>'}
let EXP={cols:[],filas:[],ocultas:new Set()};
function pintarExplorador(){$('exp-deptos').innerHTML=Object.keys(E.tablas_depto||{}).map(d=>
 `<button class="grande chico" onclick="verTablasDepto('${d}')">${d}</button>`).join(' ')}
function verTablasDepto(d){$('exp-tablas').innerHTML=(E.tablas_depto[d]||[]).map(t=>
 `<button class="grande chico" onclick="cargarTabla('${t}')">${t}</button>`).join(' ')}
async function cargarTabla(t){const d=await(await fetch('/api/tabla/'+t)).json();
 EXP={cols:d.columnas||[],filas:d.filas||[],ocultas:new Set()};
 $('exp-columnas').innerHTML='<p><b>Columnas:</b> '+EXP.cols.map(c=>
  `<label style="display:inline"><input type="checkbox" checked onchange="toggleCol('${c}',this.checked)"> ${c}</label>`).join(' ')+'</p>';
 pintarTablaExp()}
function toggleCol(c,on){on?EXP.ocultas.delete(c):EXP.ocultas.add(c);pintarTablaExp()}
function pintarTablaExp(){const f=($('exp-filtro').value||'').toLowerCase();
 const idx=EXP.cols.map((c,i)=>i).filter(i=>!EXP.ocultas.has(EXP.cols[i]));
 const filas=EXP.filas.filter(r=>!f||r.join(' ').toLowerCase().includes(f));
 $('exp-resultado').innerHTML='<table border="1" cellspacing="0" cellpadding="4"><tr>'+
  idx.map(i=>'<th>'+EXP.cols[i]+'</th>').join('')+'</tr>'+
  filas.slice(0,200).map(r=>'<tr>'+idx.map(i=>'<td>'+(r[i]??'')+'</td>').join('')+'</tr>').join('')+
  '</table><p>'+filas.length+' filas</p>'}
const _postOriginal=post;
post=async function(ruta,datos){const r=await _postOriginal(ruta,datos);
 if(r&&!r.error&&ruta.startsWith('/api/')&&['producto','cliente','proveedor','almacen'].some(x=>ruta.includes(x))){
  avisoAlta('Alta registrada en sistema'+(r.folio?' con folio '+r.folio:'')+'.');
  document.querySelectorAll('.alta-panel input').forEach(i=>{if(i.type!=='checkbox')i.value=''});}
 return r};
async function altaRapidaCatalogo(codigo,nombre){
 const precio=prompt('Precio de venta $ para '+nombre);if(!precio)return;
 const costo=prompt('Costo de compra $ para '+nombre);if(!costo)return;
 const d=await post('/api/producto',{nombre,precio:+precio,costo:+costo,codigo_barras:codigo,existencia:0});
 if(d&&!d.error){toast('Alta registrada '+d.folio);await cargar();
  const p=E.productos.find(x=>x.sku===d.folio);if(p)agregarConCantidad(p.id)}}
function continuarVenta(){clearTimeout(window._graciasTimer);$('gracias').style.display='none';$('buscar').focus()}
document.addEventListener('keydown',e=>{if($('gracias')&&$('gracias').style.display==='block')continuarVenta()});
function abrirCotizar(){$('cotizar-modal').style.display='block';$('cotizar-q').value='';
 $('cotizar-resultado').innerHTML='';$('cotizar-q').focus()}
function cerrarCotizar(){$('cotizar-modal').style.display='none';$('buscar').focus()}
function cotizarOtraVez(){$('cotizar-q').value='';$('cotizar-resultado').innerHTML='';$('cotizar-q').focus()}
async function cotizar(){const q=$('cotizar-q').value.trim();if(!q)return;
 const r=await(await fetch('/api/buscar?q='+encodeURIComponent(q))).json();
 $('cotizar-resultado').innerHTML=r.length?r.map(x=>x.tipo==='tienda'?
  '<p><b>'+x.sku+'</b> · '+x.nombre+' · '+pesos(x.precio_centavos)+'</p>':
  '<p><b>'+x.nombre+'</b>'+(x.marca?' · '+x.marca:'')+'<br><small>En catálogo, aún sin precio en tu tienda</small></p>').join('')
 :'<p>Sin resultados para esa búsqueda.</p>'}
function cielo(){const h=new Date().getHours()+new Date().getMinutes()/60;
 const stops=[[0,'#0b1026','#1b2a4a','Madrugada en el valle'],[6,'#f7b267','#f4845f','Amanecer en el valle'],
 [9,'#7ec8f7','#dff5ff','Mañana en el valle'],[16,'#5db9f5','#cdeffd','Tarde en el valle'],
 [19,'#f4845f','#7b4b94','Atardecer en el valle'],[21,'#0b1026','#1b2a4a','Noche en el valle'],[24,'#0b1026','#1b2a4a','Madrugada en el valle']];
 let a=stops[0],b=stops[stops.length-1];for(let i=0;i<stops.length-1;i++)if(h>=stops[i][0]&&h<stops[i+1][0]){a=stops[i];b=stops[i+1]}
 $('cielo').style.background=`linear-gradient(${a[1]},${a[2]})`;
 const d=new Date();$('reloj').textContent=d.toLocaleDateString('es-MX',{weekday:'long'})+' · '+
  d.toLocaleTimeString('es-MX',{hour:'2-digit',minute:'2-digit'})+' · '+a[3];}
for(let i=0;i<5;i++){const n=document.createElement('div');n.className='nube';
 n.style.cssText=`top:${4+i*7}%;width:${90+i*28}px;height:${26+i*6}px;animation-duration:${70+i*22}s;animation-delay:-${i*17}s`;
 document.body.appendChild(n)}
cielo();setInterval(cielo,30000);cargar();

function esc(t){return String(t??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function filtrarConsultar(){const f=($('consultar-filtro').value||'').toLowerCase();
 document.querySelectorAll('#consultar-contenido table tr').forEach((tr,i)=>{
  if(i===0)return;tr.style.display=tr.textContent.toLowerCase().includes(f)?'':'none'})}
async function cargarSimulacion(){
 if(!confirm('Se cargarán ventas, órdenes, pagos y lotes simulados de 30 días en esta base de prueba. ¿Continuar?'))return;
 const r=await fetch('/api/cargar-simulacion',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});
 const d=await r.json();alert(d.mensaje||d.error||'Listo');await cargar();consultarTab('inventario')}
function consultarTab(tab){
 const C=(E&&E.consultar)||{};let h='';
 if(tab==='inventario'){
  const rows=(C.inventario||[]);
  h='<h3>Inventario y qué pedir</h3><p>PEDIR = existencia en o bajo el punto de reorden (demanda diaria de 30 días x lead time del proveedor). SIN DATOS = aún no hay ventas para calcular demanda.</p>'
   +'<table><tr><th>Producto</th><th>Existencia</th><th>Demanda/día</th><th>Punto reorden</th><th>Estado</th><th>Cantidad sugerida</th><th>Proveedor</th><th>Días que surte</th></tr>'
   +rows.map(p=>`<tr><td>${esc(p.nombre)}</td><td>${p.existencia}</td><td>${(p.demanda_diaria||0).toFixed(2)}</td><td>${p.punto_reorden??'—'}</td><td><b>${esc(p.estado_reorden)}</b></td><td>${p.cantidad_sugerida||0}</td><td>${esc(p.proveedor||'Sin proveedor ligado')}</td><td>${esc(p.dias_surte||'—')}</td></tr>`).join('')+'</table>';
 }else if(tab==='pagos'){
  const rows=(C.pagos||[]);
  h='<h3>Pagos a proveedores</h3>'+(rows.length?'<table><tr><th>Prioridad</th><th>Proveedor</th><th>Orden</th><th>Saldo</th><th>Vence</th><th>Días para vencer</th></tr>'
   +rows.map(c=>`<tr><td><b>${esc(c.estatus)}</b></td><td>${esc(c.proveedor)}</td><td>${c.oc_folio?('OC-'+c.oc_folio):'—'}</td><td>${pesos(c.saldo_centavos)}</td><td>${esc(c.fecha_vencimiento||'')}</td><td>${c.dias_para_vencer??'—'}</td></tr>`).join('')+'</table>'
   :'<p>Sin pagos pendientes registrados.</p>');
 }else if(tab==='estadisticas'){
  const e=C.estadisticas||{};
  h='<h3>Estadísticas de venta</h3><table>'
   +`<tr><td>Ventas de hoy</td><td>${pesos(e.venta_hoy_centavos||0)} en ${e.tickets_hoy||0} tickets</td></tr>`
   +`<tr><td>Ticket promedio hoy</td><td>${pesos(e.ticket_promedio_centavos||0)}</td></tr>`
   +`<tr><td>Ventas últimos 7 días</td><td>${pesos(e.venta_semana_centavos||0)}</td></tr>`
   +`<tr><td>Descuentos otorgados hoy</td><td>${pesos(e.descuentos_hoy_centavos||0)}</td></tr>`
   +`<tr><td>Cliente genérico 001</td><td>${e.pct_cliente_generico==null?'Sin ventas todavía':e.pct_cliente_generico+'% de los tickets'}</td></tr></table>`
   +((e.top_margen||[]).length?'<h4>Mayor margen</h4>'+e.top_margen.map(m=>`<p>${esc(m.nombre)}: ${m.unidades_vendidas} vendidos, margen $${Number(m.margen_pesos).toFixed(2)}</p>`).join(''):'<p>Aún no hay ventas para margen por producto.</p>');
 }else{
  const rows=(C.caducidad||[]);
  h='<h3>Caducidad</h3><p>Regla: 3 días 10% · 2 días 20% · 1 día 30% · caducado a baja/merma, no se vende.</p>'
   +(rows.length?'<table><tr><th>Producto</th><th>Lote</th><th>Caduca</th><th>Días restantes</th><th>Cantidad</th><th>Descuento</th><th>Estado</th></tr>'
   +rows.map(r=>`<tr><td>${esc(r.nombre)}</td><td>${esc(r.lote||'—')}</td><td>${esc(r.caducidad)}</td><td>${r.dias_restantes}</td><td>${r.cantidad}</td><td>${r.descuento_pct}%</td><td><b>${esc(r.estatus)}</b></td></tr>`).join('')+'</table>'
   :'<p>Sin lotes con fecha de caducidad registrados. Al recibir mercancía con caducidad aparecerán aquí.</p>');
 }
 document.getElementById('consultar-contenido').innerHTML=h;
}
</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        ruta=urlparse(self.path).path
        if ruta == "/escena-valle.webp":
            import base64 as _b64
            body=_b64.b64decode(ESCENA_VALLE_WEBP_B64)
            self.send_response(200);self.send_header("Content-Type","image/webp")
            self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
        elif ruta == "/api/estado":
            self.send_json(estado())
        elif ruta == "/api/buscar":
            from urllib.parse import parse_qs
            q=parse_qs(urlparse(self.path).query).get("q",[""])[0]
            self.send_json(buscar_sugerencias(q))
        elif ruta.startswith("/api/codigo/"):
            self.send_json(buscar_codigo(ruta.split("/api/codigo/")[1]))
        elif ruta.startswith("/api/tabla/"):
            self.send_json(consultar_tabla(ruta.split("/api/tabla/")[1]))
        elif ruta.startswith("/api/ticket/"):
            pdf=ticket_pdf(ruta.split("/api/ticket/")[1])
            self.send_response(200);self.send_header("Content-Type","application/pdf")
            self.send_header("Content-Length",str(len(pdf)));self.end_headers();self.wfile.write(pdf)
        else:
            body = HTML.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers(); self.wfile.write(body)
    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(n) or b"{}")
            path = urlparse(self.path).path
            if path == "/api/venta":
                self.send_json(registrar_venta(data.get("items", []), data.get("forma", "efectivo"), data.get("pin_gerente"), data.get("recibido_centavos",0)))
            elif path == "/api/abono":
                self.send_json(registrar_abono(data["cuenta_id"], data["monto_centavos"]))
            elif path == "/api/producto":
                self.send_json(alta_producto(data))
            elif path == "/api/ajuste":
                self.send_json(ajuste_inventario(data))
            elif path == "/api/proveedor":
                self.send_json(alta_proveedor(data))
            elif path == "/api/compra":
                self.send_json(registrar_compra(data))
            elif path == "/api/cliente":
                self.send_json(alta_cliente(data))
            elif path == "/api/pedido":
                self.send_json(crear_pedido(data))
            elif path == "/api/pedido/convertir":
                self.send_json(convertir_pedido(data))
            elif path == "/api/orden-compra":
                self.send_json(crear_orden_compra(data))
            elif path == "/api/compra/recibir":
                self.send_json(recibir_compra(data))
            elif path == "/api/almacen":
                self.send_json(alta_almacen(data))
            elif path == "/api/toggle":
                self.send_json(toggle_activo(data))
            elif path == "/api/venta-factura":
                self.send_json(venta_con_factura(data))
            elif path == "/api/proveedor-documento":
                self.send_json(subir_documento_proveedor(data))
            elif path == "/api/producto-proveedor":
                self.send_json(proveedor_alterno(data))
            elif path == "/api/caja/abrir":
                self.send_json(abrir_caja(data))
            elif path == "/api/caja/cerrar":
                self.send_json(cerrar_caja(data))
            elif path == "/api/usuario":
                self.send_json(alta_usuario(data))
            elif path == "/api/modulo/toggle":
                self.send_json(toggle_modulo(data))
            elif path == "/api/campo/toggle":
                self.send_json(toggle_campo(data))
            elif path == "/api/venta/cancelar":
                self.send_json(cancelar_venta(data))
            elif path == "/api/tabla/insertar":
                self.send_json(insertar_en_tabla(data))
            elif path == "/api/cargar-simulacion":
                self.send_json(cargar_simulacion())
            elif path == "/api/actividad":
                self.send_json(alta_actividad(data))
            elif path == "/api/actividad/completar":
                self.send_json(completar_actividad(data))
            elif path == "/api/actividad/toggle":
                self.send_json(toggle_actividad(data))
            elif path == "/api/actividad/ejemplo":
                self.send_json(cargar_actividades_ejemplo())
            elif path == "/api/skin":
                self.send_json(cambiar_skin(data["skin"]))
            else:
                self.send_json({"error": "Ruta no existe"}, 404)
        except Exception as e:
            self.send_json({"error": str(e)}, 400)

if __name__ == "__main__":
    asegurar_base()
    print("ERP Tienda en http://127.0.0.1:8765  (Ctrl+C para detener)")
    ThreadingHTTPServer(("127.0.0.1", 8765), H).serve_forever()
