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
    con.execute('''CREATE TABLE IF NOT EXISTS caja_movimientos(
      id INTEGER PRIMARY KEY, uuid TEXT, negocio_id INTEGER, tipo TEXT,
      entrada_centavos INTEGER DEFAULT 0, salida_centavos INTEGER DEFAULT 0,
      referencia_tipo TEXT, referencia_id INTEGER, creado_en TEXT DEFAULT (datetime('now','localtime')))''')
    con.commit(); con.close()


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
    }
    con.close()
    return data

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
</style></head><body>
<div id="cielo"></div>
<svg id="escena" viewBox="0 0 1200 340" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
 <defs>
  <linearGradient id="piedra" x1="0" y1="0" x2="0" y2="1">
   <stop offset="0" stop-color="#9a8a70"/><stop offset="1" stop-color="#6f6049"/></linearGradient>
  <linearGradient id="basalto" x1="0" y1="0" x2="1" y2="1">
   <stop offset="0" stop-color="#7d7264"/><stop offset=".55" stop-color="#5d5346"/><stop offset="1" stop-color="#443c31"/></linearGradient>
  <linearGradient id="pasto" x1="0" y1="0" x2="0" y2="1">
   <stop offset="0" stop-color="#6fbf4a"/><stop offset="1" stop-color="#3f7d2c"/></linearGradient>
 </defs>
 <rect y="248" width="1200" height="92" fill="url(#pasto)"/>
 <!-- Pirámide escalonada grande -->
 <g stroke="#57492f" stroke-width="2">
  <polygon points="20,252 150,150 470,150 600,252" fill="url(#piedra)"/>
  <polygon points="85,252 190,178 430,178 535,252" fill="#857452"/>
  <polygon points="150,252 225,205 395,205 470,252" fill="#77684f"/>
  <polygon points="275,252 300,150 320,150 345,252" fill="#a08a64"/>
  <rect x="262" y="112" width="96" height="42" fill="url(#piedra)"/>
  <rect x="292" y="124" width="36" height="30" fill="#3d3425"/>
  <line x1="150" y1="150" x2="470" y2="150"/><line x1="190" y1="178" x2="430" y2="178"/>
  <line x1="225" y1="205" x2="395" y2="205"/>
 </g>
 <g fill="#5d4f36" opacity=".55">
  <rect x="120" y="196" width="34" height="8"/><rect x="420" y="196" width="34" height="8"/>
  <rect x="180" y="224" width="30" height="8"/><rect x="405" y="224" width="30" height="8"/>
 </g>
 <!-- Cabeza olmeca -->
 <g>
  <ellipse cx="800" cy="185" rx="108" ry="88" fill="url(#basalto)"/>
  <path d="M700 140 Q800 78 900 140 L900 158 Q800 112 700 158 Z" fill="#4c4336"/>
  <rect x="692" y="132" width="216" height="20" rx="9" fill="#3d362c"/>
  <circle cx="800" cy="142" r="10" fill="#2e7d6b"/>
  <ellipse cx="762" cy="188" rx="17" ry="10" fill="#332c22"/>
  <ellipse cx="838" cy="188" rx="17" ry="10" fill="#332c22"/>
  <path d="M800 196 L788 224 Q800 232 812 224 Z" fill="#4c4336"/>
  <path d="M766 242 Q800 228 834 242 Q800 256 766 242Z" fill="#332c22"/>
  <ellipse cx="742" cy="150" rx="34" ry="16" fill="#ffffff" opacity=".14"/>
 </g>
 <g id="flores"></g>
</svg>
<header><h1 id="titulo">Mi Tienda</h1><div id="reloj"></div></header>
<main><button id="btn-inicio" class="volver" style="position:fixed;right:16px;bottom:16px;z-index:50" onclick="ir('menu')">⌂ Menú principal</button>
 <section id="pantalla-menu"><div class="menu">
   <button class="tile" onclick="ir('ventas')">1 · Vender</button>
   <button class="tile" onclick="ir('consultar')">2 · Consultar</button>
   <button class="tile" onclick="ir('altas')">3 · Altas</button>
  </div>
  <div class="panel"><h2>Hoy en tu tienda</h2><div id="resumen-hoy"></div></div>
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
  <div class="panel"><h2>Altas</h2><p>Elige qué dar de alta. El folio se genera solo: CLI, PROV, NP y LOC consecutivos.</p>
  <div class="row"><button class="grande" onclick="verAlta('cliente')">Cliente</button>
  <button class="grande" onclick="verAlta('proveedor')">Proveedor</button>
  <button class="grande" onclick="verAlta('producto')">Producto</button>
  <button class="grande" onclick="verAlta('localidad')">Localidad de almacén</button></div>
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
const fl=$('flores');let fh='';for(let x=30;x<1200;x+=55){const lili=(x/55)%2<1;
 fh+=`<g><rect x="${x}" y="292" width="4" height="34" fill="#2e7d32"/><circle cx="${x+2}" cy="288" r="10" fill="${lili?'#f49ac1':'#ffd93b'}"/><circle cx="${x+2}" cy="288" r="4" fill="${lili?'#fff':'#f59e0b'}"/></g>`}
fl.innerHTML=fh;cielo();setInterval(cielo,30000);cargar();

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
        if ruta == "/api/estado":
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
