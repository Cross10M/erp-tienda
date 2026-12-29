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

import bom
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
    con.execute("""CREATE TABLE IF NOT EXISTS repartidores(id INTEGER PRIMARY KEY,uuid TEXT,
      negocio_id INTEGER,folio TEXT,nombre TEXT,direccion TEXT,telefono TEXT,
      dias_trabaja TEXT,horario TEXT,activo INTEGER DEFAULT 1)""")
    if not con.execute("SELECT 1 FROM repartidores WHERE negocio_id=?",(NEGOCIO,)).fetchone():
        for _i,(_n,_d,_h) in enumerate([("Repartidor ejemplo 1","LUN,MAR,MIE,JUE,VIE,SAB","9:00-18:00"),
          ("Repartidor ejemplo 2","LUN,MAR,MIE,JUE,VIE","8:00-16:00"),
          ("Repartidor ejemplo 3","SAB,DOM","10:00-20:00")],1):
            con.execute("INSERT INTO repartidores(uuid,negocio_id,folio,nombre,direccion,dias_trabaja,horario) VALUES(?,?,?,?,?,?,?)",
              (str(uuid.uuid4()),NEGOCIO,f"REP-{1000+_i}",_n,"Dirección por capturar",_d,_h))
    for _c in ("apellido_paterno","apellido_materno","direccion_fiscal","direccion_fisica","codigo_postal"):
        _col("clientes",_c,"TEXT")
    _col("proveedores","dias_surte","TEXT"); _col("proveedores","frecuencia_surtido","TEXT"); _col("proveedores","tipo","TEXT")
    _col("productos","categoria","TEXT"); _col("productos","marca","TEXT"); _col("productos","presentacion","TEXT")
    _col("productos","unidad_medida","TEXT"); _col("productos","vigencia_dias","INTEGER")
    _col("producto_proveedores","vigencia_dias","INTEGER")
    _col("producto_proveedores","moq","INTEGER DEFAULT 1")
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


def simular_bom(con, data):
    import random
    rng=random.Random(20261229)
    padres=hijos=0
    base=con.execute("SELECT COALESCE(MAX(id),0) FROM productos").fetchone()[0]
    ids_hijo=[]
    for i in range(700):
        cur=con.execute("""INSERT OR IGNORE INTO productos (uuid,negocio_id,sku,nombre,precio_centavos,costo_centavos,activo)
            VALUES (?,?,?, ?,?,?,1)""",(str(uuid.uuid4()),NEGOCIO,f"SIM-H-{i+1:04d}",
            f"Material simulado {i+1}",rng.randint(500,5000),rng.randint(200,3000)))
        if cur.lastrowid: ids_hijo.append(cur.lastrowid); hijos+=1
    if not ids_hijo:
        ids_hijo=[r[0] for r in con.execute("SELECT id FROM productos WHERE sku LIKE 'SIM-H-%'")]
    for i in range(200):
        cur=con.execute("""INSERT OR IGNORE INTO productos (uuid,negocio_id,sku,nombre,precio_centavos,costo_centavos,activo)
            VALUES (?,?,?, ?,?,?,1)""",(str(uuid.uuid4()),NEGOCIO,f"SIM-P-{i+1:04d}",
            f"Producto padre simulado {i+1}",rng.randint(3000,20000),rng.randint(1500,10000)))
        if not cur.lastrowid: continue
        pid=cur.lastrowid; padres+=1
        bom=con.execute("INSERT INTO bom_encabezado (uuid,negocio_id,producto_id,nombre) VALUES (?,?,?,?)",
            (str(uuid.uuid4()),NEGOCIO,pid,f"Receta simulada {i+1}")).lastrowid
        for comp in rng.sample(ids_hijo,rng.randint(2,6)):
            con.execute("INSERT INTO bom_detalle (bom_id,componente_id,cantidad_por_unidad) VALUES (?,?,?)",
                (bom,comp,round(rng.uniform(0.5,5),2)))
            con.execute("""INSERT OR IGNORE INTO inventario (producto_id,almacen_id,lote,cantidad)
                VALUES (?,1,'SIM',100)""",(comp,))
    return {"padres":padres,"hijos":hijos}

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
        "margen": q("""SELECT pr.id producto_id, m.sku, m.nombre, m.unidades_vendidas, m.margen_pesos, m.margen_pct FROM v_margen_producto m LEFT JOIN productos pr ON pr.sku=m.sku AND pr.negocio_id=? ORDER BY m.margen_pesos DESC""",(NEGOCIO,)),
        "clientes": q("""SELECT cl.id, cl.folio, cl.nombre, cl.telefono, cl.email, cl.rfc,
          cl.limite_credito_centavos, cl.activo,
          COALESCE(SUM(CASE WHEN v.creado_en>=date('now','-7 days') THEN v.total_centavos END),0) gasto_semana_centavos,
          COALESCE(SUM(CASE WHEN v.creado_en>=date('now','-30 days') THEN v.total_centavos END),0) gasto_mes_centavos,
          COALESCE(SUM(CASE WHEN v.creado_en>=date('now','-365 days') THEN v.total_centavos END),0) gasto_anio_centavos
          FROM clientes cl LEFT JOIN ventas v ON v.cliente_id=cl.id AND v.estado='completada'
          WHERE cl.negocio_id=? AND cl.activo=1 GROUP BY cl.id""", (NEGOCIO,)),
        "ventas_hora": q("""SELECT strftime('%H',creado_en,'localtime') hora, COUNT(*) tickets,
          SUM(total_centavos) total_centavos FROM ventas WHERE negocio_id=? AND estado='completada'
          GROUP BY hora ORDER BY hora""",(NEGOCIO,)),
        "ventas_tendencia": q("""SELECT date(creado_en,'localtime') dia, SUM(total_centavos) total_centavos,
          SUM(total_centavos)-SUM(COALESCE((SELECT SUM(vd.cantidad*vd.costo_unitario_centavos) FROM venta_detalle vd
            WHERE vd.venta_id=ventas.id),0)) utilidad_centavos
          FROM ventas WHERE negocio_id=? AND estado='completada'
          GROUP BY dia ORDER BY dia DESC LIMIT 14""",(NEGOCIO,)),
        "detalle_ventas": q("""SELECT v.estado, date(v.creado_en,'localtime') fecha,
          time(v.creado_en,'localtime') hora, v.creado_en fecha_hora, vd.id fila,
          pr.sku id_sku, pr.nombre descripcion_sku, vd.cantidad,
          vd.precio_unitario_centavos precio_venta_centavos, v.cliente_id id_cliente,
          vd.descuento_pct, COALESCE((SELECT recibido_centavos FROM pagos WHERE venta_id=v.id LIMIT 1),0) efectivo_recibido_centavos,
          vd.costo_unitario_centavos costo_centavos,
          (vd.precio_unitario_centavos-vd.costo_unitario_centavos)*vd.cantidad margen_centavos,
          v.folio FROM venta_detalle vd JOIN ventas v ON v.id=vd.venta_id
          JOIN productos pr ON pr.id=vd.producto_id WHERE v.negocio_id=?
          ORDER BY v.creado_en DESC LIMIT 5000""",(NEGOCIO,)),
        "detalle_producto": q("""SELECT vd.producto_id, pr.nombre, pr.sku, v.folio, v.creado_en,
          vd.cantidad, vd.precio_unitario_centavos precio_centavos, vd.costo_unitario_centavos costo_centavos,
          (vd.precio_unitario_centavos-vd.costo_unitario_centavos)*vd.cantidad margen_centavos
          FROM venta_detalle vd JOIN ventas v ON v.id=vd.venta_id
          JOIN productos pr ON pr.id=vd.producto_id
          WHERE v.negocio_id=? AND v.estado='completada' ORDER BY v.creado_en DESC LIMIT 2000""",(NEGOCIO,)),
        "crm": q("""SELECT cl.id, cl.folio, cl.nombre, cl.telefono,
          COUNT(v.id) tickets, COALESCE(SUM(v.total_centavos),0) comprado_centavos,
          MAX(v.creado_en) ultima_compra,
          COALESCE((SELECT SUM(saldo_centavos) FROM cuentas_por_cobrar
                    WHERE cliente_id=cl.id AND saldo_centavos>0),0) saldo_centavos
          FROM clientes cl LEFT JOIN ventas v ON v.cliente_id=cl.id AND v.estado='completada'
          WHERE cl.negocio_id=? AND cl.activo=1 GROUP BY cl.id
          ORDER BY comprado_centavos DESC""", (NEGOCIO,)),
        "inventario": q("""SELECT p.sku, p.nombre, cat.nombre categoria, um.clave unidad,
          COALESCE(SUM(i.cantidad),0) existencia, p.costo_centavos,
          COALESCE(SUM(i.cantidad),0)*p.costo_centavos valor_centavos,
          MIN(CASE WHEN i.cantidad>0 THEN i.caducidad END) proxima_caducidad,
          COALESCE((SELECT SUM(cantidad) FROM venta_detalle vd JOIN ventas v ON v.id=vd.venta_id
                    WHERE vd.producto_id=p.id AND v.estado='completada'
                    AND v.creado_en>=date('now','-30 days')),0) vendido_30d
          FROM productos p LEFT JOIN inventario i ON i.producto_id=p.id
          LEFT JOIN categorias cat ON cat.id=p.categoria_id
          LEFT JOIN unidades_medida um ON um.id=p.unidad_id
          WHERE p.negocio_id=? AND p.activo=1 GROUP BY p.id
          ORDER BY valor_centavos DESC""", (NEGOCIO,)),
        "pedidos": q("""SELECT pe.id, pe.folio, pe.estado, pe.total_centavos, pe.fecha_promesa, pe.creado_en,
                                 COALESCE(cl.nombre,'Público general') AS cliente
                          FROM pedidos pe LEFT JOIN clientes cl ON cl.id=pe.cliente_id
                          WHERE pe.negocio_id=? ORDER BY pe.id DESC LIMIT 20""", (NEGOCIO,)),
        "compras": q("""SELECT c.id, c.estado, c.total_centavos, pr.nombre AS proveedor
                        FROM compras c JOIN proveedores pr ON pr.id=c.proveedor_id
                        WHERE c.negocio_id=? ORDER BY c.id DESC LIMIT 20""", (NEGOCIO,)),
        "ventas_recientes": q("SELECT folio,total_centavos,estado,creado_en FROM ventas WHERE negocio_id=? ORDER BY id DESC LIMIT 10",(NEGOCIO,)),
        "ventas_todas": q("""SELECT folio,total_centavos,estado,creado_en,cliente_id FROM ventas
          WHERE negocio_id=? AND estado='completada' ORDER BY creado_en""",(NEGOCIO,)),
        "crm_proveedores": q("""SELECT pr.id, pr.folio, pr.nombre, pr.telefono, pr.tipo,
          pr.dias_surte, pr.frecuencia_surtido, pr.dias_credito,
          COUNT(c.id) compras, COALESCE(SUM(c.total_centavos),0) comprado_centavos,
          MAX(c.creado_en) ultima_compra,
          COALESCE((SELECT SUM(saldo_centavos) FROM cuentas_por_pagar
                    WHERE proveedor_id=pr.id AND saldo_centavos>0),0) saldo_centavos
          FROM proveedores pr LEFT JOIN compras c ON c.proveedor_id=pr.id
          WHERE pr.negocio_id=? AND pr.activo=1 GROUP BY pr.id
          ORDER BY comprado_centavos DESC""",(NEGOCIO,)),
        "detalle_compras": q("""SELECT c.estado, date(c.creado_en,'localtime') fecha,
          time(c.creado_en,'localtime') hora, cd.id fila, pr.sku id_sku,
          pr.nombre descripcion_sku, cd.cantidad,
          cd.costo_unitario_centavos costo_centavos, c.proveedor_id id_proveedor,
          pv.nombre proveedor, c.id folio_compra
          FROM compra_detalle cd JOIN compras c ON c.id=cd.compra_id
          JOIN productos pr ON pr.id=cd.producto_id
          JOIN proveedores pv ON pv.id=c.proveedor_id
          WHERE c.negocio_id=? ORDER BY c.creado_en DESC LIMIT 5000""",(NEGOCIO,)),
        "repartidores": q("SELECT id,folio,nombre,direccion,telefono,dias_trabaja,horario FROM repartidores WHERE negocio_id=? AND activo=1",(NEGOCIO,)),
        "movimientos_turno": q("""SELECT CASE WHEN CAST(strftime('%H',creado_en,'localtime') AS INT)<14
            THEN 'Mañana' WHEN CAST(strftime('%H',creado_en,'localtime') AS INT)<20
            THEN 'Tarde' ELSE 'Noche' END turno,
          strftime('%H',creado_en,'localtime') hora, COUNT(*) tickets,
          SUM(total_centavos) ventas_centavos FROM ventas
          WHERE negocio_id=? AND estado='completada' GROUP BY turno,hora ORDER BY hora""",(NEGOCIO,)),
        "almacenes": q("SELECT id,folio,nombre FROM almacenes WHERE negocio_id=? AND activo=1",(NEGOCIO,)),
        "cuentas_pagar": q("""SELECT cp.id,cp.saldo_centavos,cp.fecha_vencimiento,pr.nombre AS proveedor
                              FROM cuentas_por_pagar cp JOIN proveedores pr ON pr.id=cp.proveedor_id
                              WHERE cp.negocio_id=? AND cp.saldo_centavos>0 ORDER BY cp.fecha_vencimiento""",(NEGOCIO,)),
        "metricas": q("""SELECT
          (SELECT COALESCE(SUM(total_centavos),0) FROM ventas WHERE negocio_id=? AND estado='completada' AND date(creado_en,'localtime')=date('now','localtime')) AS ventas_hoy,
          (SELECT COALESCE(SUM(total_centavos),0) FROM ventas WHERE negocio_id=? AND creado_en>=date('now','-7 days')) AS ventas_semana,
          (SELECT COALESCE(SUM(saldo_centavos),0) FROM cuentas_por_cobrar WHERE negocio_id=? AND saldo_centavos>0) AS por_cobrar,
          (SELECT COALESCE(SUM(saldo_centavos),0) FROM cuentas_por_pagar WHERE negocio_id=? AND saldo_centavos>0) AS por_pagar,
          (SELECT COUNT(*) FROM productos WHERE negocio_id=? AND activo=1) AS productos,
          (SELECT COUNT(*) FROM pedidos WHERE negocio_id=? AND estado='pendiente') AS pedidos_pendientes""",
          (NEGOCIO,)*6)[0],
        "siguiente_sku": "NP-%06d" % (q("SELECT COALESCE(MAX(CAST(substr(sku,4) AS INTEGER)),0)+1 AS n FROM productos WHERE negocio_id=? AND sku LIKE 'NP-%'",(NEGOCIO,))[0]["n"]),
        "producto_proveedores": q("""SELECT pp.producto_id, p.sku, p.nombre AS producto, pr.folio, pr.nombre AS proveedor, pp.codigo_proveedor AS sku_proveedor, pp.precio_compra_centavos, pp.lead_time_dias, pp.moq, pp.es_principal
                                     FROM producto_proveedores pp JOIN proveedores pr ON pr.id=pp.proveedor_id JOIN productos p ON p.id=pp.producto_id WHERE pp.activo=1"""),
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
        # Renglones duplicados del mismo producto se suman antes de
        # comparar contra existencias (2+2 con existencia 2 bloquea)
        cantidades = {}
        for it in items:
            cant_it = float(it["cantidad"])
            if cant_it != cant_it or cant_it in (float("inf"), float("-inf")) or cant_it <= 0:
                raise ValueError("Cantidad inválida")
            cantidades[it["producto_id"]] = cantidades.get(it["producto_id"], 0) + cant_it
        items = [{"producto_id": pid, "cantidad": cant} for pid, cant in cantidades.items()]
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
    for r in con.execute("""SELECT p.id,p.sku,p.nombre,p.precio_centavos,p.codigo_barras,
        COALESCE(SUM(i.cantidad),0) existencia
        FROM productos p LEFT JOIN inventario i ON i.producto_id=p.id
        WHERE p.negocio_id=? AND p.activo=1 AND (p.nombre LIKE ? OR p.sku LIKE ? OR p.codigo_barras LIKE ?)
        GROUP BY p.id LIMIT 8""",
        (NEGOCIO,f"%{q}%",f"%{q}%",f"%{q}%")):
        out.append({"tipo":"tienda","id":r[0],"sku":r[1],"nombre":r[2],"precio_centavos":r[3],
                    "codigo":r[4],"existencia":r[5]})
    # Catalogo precargado NO se muestra en Ventas: solo productos activos dados de alta en la tienda
    con.close(); return out[:12]


TABLAS_DEPTO={"Ventas":["ventas","venta_detalle","pagos","pedidos","pedido_detalle","clientes"],
 "Almacén":["productos","inventario","movimientos_inventario","almacenes"],
 "Compras":["compras","compra_detalle","proveedores","cuentas_por_pagar"],
 "Caja":["cortes_caja","cuentas_por_cobrar","abonos"],
 "Sistema":["negocios","usuarios","departamentos","modulos","configuracion","auditoria_log"]}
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


def registrar_abono(cuenta_id, monto_centavos, tipo='cobrar'):
    con = db()
    try:
        con.execute("BEGIN")
        tabla="cuentas_por_pagar" if tipo=="pagar" else "cuentas_por_cobrar"
        c = con.execute(f"SELECT saldo_centavos FROM {tabla} WHERE id=? AND negocio_id=? AND estado='abierta'",
                        (cuenta_id, NEGOCIO)).fetchone()
        if not c:
            raise ValueError("Cuenta no encontrada")
        monto = min(int(monto_centavos), c[0])
        if monto <= 0:
            raise ValueError("Monto inválido")
        col="cuenta_pagar_id" if tipo=="pagar" else "cuenta_cobrar_id"
        con.execute(f"INSERT INTO abonos (uuid,negocio_id,{col},monto_centavos,forma) VALUES (?,?,?,?, 'efectivo')",
                    (str(uuid.uuid4()), NEGOCIO, cuenta_id, monto))
        nuevo = c[0] - monto
        con.execute(f"UPDATE {tabla} SET saldo_centavos=?, estado=? WHERE id=?",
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
        con.execute("INSERT INTO inventario (producto_id,almacen_id,lote,cantidad) VALUES (?,1,'',?) ON CONFLICT(producto_id,almacen_id,lote) DO UPDATE SET cantidad=cantidad+excluded.cantidad",(pid,dif))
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
    completo=" ".join(x for x in [nombre,(d.get("apellido_paterno") or "").strip(),(d.get("apellido_materno") or "").strip()] if x)
    cur=con.execute("""INSERT INTO clientes (uuid,negocio_id,nombre,apellido_paterno,apellido_materno,
        direccion_fiscal,direccion_fisica,codigo_postal,telefono,email,rfc,direccion,notas,limite_credito_centavos)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (str(uuid.uuid4()),NEGOCIO,completo,d.get("apellido_paterno"),d.get("apellido_materno"),
         d.get("direccion_fiscal"),d.get("direccion_fisica"),d.get("codigo_postal"),
         tel or None,d.get("email"),d.get("rfc"),d.get("direccion_fisica") or d.get("direccion"),
         d.get("notas"),int(round(float(d.get("limite_credito") or 0)*100))))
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
    venta=registrar_venta(items,"efectivo",recibido_centavos=int(d.get("recibido_centavos") or pe["total_centavos"]))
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
    venta=registrar_venta(d.get("items") or [], d.get("forma","efectivo"),d.get("pin_gerente"),int(d.get("recibido_centavos") or 0))
    con=db()
    folio=f"FAC-{venta['folio']:04d}"
    con.execute("""INSERT INTO facturas_solicitadas (uuid,negocio_id,venta_id,folio,rfc,razon_social,direccion_fiscal,email)
                   VALUES (?,?,?,?,?,?,?,?)""",
                (str(uuid.uuid4()),NEGOCIO,con.execute("SELECT id FROM ventas WHERE negocio_id=? AND folio=?",(NEGOCIO,venta["folio"])).fetchone()[0],folio,d["rfc"],d["razon_social"],d.get("direccion_fiscal"),d.get("email")))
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
body[data-skin="formal"]{--panel:#ffffff;--borde:#cbd5e1;--texto:#1e293b;--acento:#1d4ed8;--acento2:#0f766e;background:#f1f5f9!important}
body[data-skin="formal"] .panel{background:#ffffff;color:#1e293b;border:1px solid #cbd5e1;box-shadow:0 2px 8px rgba(15,23,42,.08)}
body[data-skin="formal"] .tile{background:#ffffff;color:#1e293b;border:1px solid #cbd5e1;box-shadow:none}
body[data-skin="formal"] #seccion-botones .tile{background:#ffffff;color:#1e293b;border:1px solid #cbd5e1;box-shadow:none}
body[data-skin="formal"] #seccion-botones h3{color:#1d4ed8;text-shadow:none;border-bottom:2px solid #1d4ed8}
body[data-skin="formal"] input,body[data-skin="formal"] select{background:#ffffff;color:#1e293b;border:1px solid #94a3b8}
body[data-skin="formal"] .cuenta-ticket,body[data-skin="formal"] .resultado-cobro{background:#f8fafc;color:#1e293b;border:1px solid #cbd5e1}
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
#seccion-botones{display:block}
#seccion-botones h3{color:#00e5ff;text-shadow:0 0 8px #ff2ea6;margin:18px 0 8px;
 border-bottom:2px solid #ff2ea6;padding-bottom:4px}
#seccion-botones .tile{display:block;width:100%;text-align:left;margin:8px 0;
 background:rgba(20,0,43,.92);color:#e8fbff;border:3px solid #00e5ff;
 box-shadow:0 0 12px rgba(0,229,255,.55),6px 6px 0 #ff2ea6}
.barra-fila{display:flex;align-items:center;gap:8px;margin:4px 0}
.barra-fila span{min-width:150px}.barra{height:18px;background:#00e5ff;
 box-shadow:0 0 8px #ff2ea6}.barra.neg{background:#ff2ea6}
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

/* Prueba cyberpunk neon (Miguel, 2026-12-25): palapa tipo Tabasco de fondo,
   interfaz oscura con bordes neon magenta/cian. Solo prueba de color. */
:root{--panel:#1b1035;--borde:#ff2e9a;--texto:#f5e9ff;--acento:#00e5ff;--acento2:#ffe600}
.panel{background:rgba(27,16,53,.94);color:#f5e9ff;box-shadow:6px 6px 0 #00e5ff}
.menu .tile:nth-child(1){background:#ff2e9a;color:#14002b;box-shadow:6px 6px 0 #00e5ff}
.menu .tile:nth-child(2){background:#00e5ff;color:#14002b;box-shadow:6px 6px 0 #ff2e9a}
.menu .tile:nth-child(3){background:#7b2fff;color:#fff;box-shadow:6px 6px 0 #ffe600}
.tile{border-color:#14002b}
h1{background:linear-gradient(180deg,#00e5ff,#7b2fff 55%,#ff2e9a);color:#fff;
 border-color:#14002b;text-shadow:3px 3px 0 #14002b;box-shadow:6px 6px 0 #ff2e9a}
#reloj{background:#1b1035;border-color:#00e5ff;color:#00e5ff}
button.grande{background:#ff2e9a;color:#14002b}
button.sec{background:#00e5ff;color:#14002b}
.volver{background:#1b1035;color:#00e5ff;border-color:#00e5ff;outline-color:#ff2e9a}
.check-actividad{background:#241447;color:#f5e9ff;border-color:#00e5ff}
.check-actividad input[type=checkbox]{accent-color:#ff2e9a}
input,select{background:#14002b;color:#f5e9ff;border-color:#7b2fff}
#toast{background:#00e5ff;color:#14002b}
.precio{color:#ffe600}
#cielo{background:linear-gradient(rgba(20,0,43,.08),rgba(20,0,43,.30))!important}

/* Contraste groovy en superficies claras (Miguel, 2026-12-25): el fondo
   crema se queda, el texto va en cafe oscuro de la paleta retro, nunca
   rosita claro sobre crema. */
.cuenta-ticket{border:3px dashed #b3402e;padding:14px;background:#fff6e3;
 min-height:420px;color:#3d2812;box-shadow:6px 6px 0 #d96c2c}
.cuenta-ticket h3{color:#b3402e}
.cuenta-ticket .total{color:#5b3a22}
.cuenta-ticket label{color:#2f4a5e}
.cuenta-ticket input{background:#fffdf4;color:#3d2812;border-color:#d96c2c}
.prod{background:#fff6e3;color:#3d2812}
.check-actividad{background:#fff6e3;color:#3d2812}

/* Adaptacion Android / pantalla chica (Miguel, 2026-12-25) */
@media(max-width:700px){
 header{flex-wrap:wrap;gap:8px;padding:10px}
 h1{font-size:24px;padding:8px 14px}
 #reloj{font-size:15px;padding:6px 10px}
 main{padding:8px 10px 28px}
 .menu{grid-template-columns:1fr;gap:12px}
 .tile{font-size:24px;padding:20px 10px;min-height:64px}
 .panel{padding:14px}
 .pos{grid-template-columns:1fr}
 button.grande{width:100%;justify-self:stretch;font-size:20px}
 button.chico{width:auto}
 .acciones{flex-direction:column}
 input,select{font-size:16px;padding:14px}
 table{font-size:15px}
 td,th{padding:8px 6px}
 .total{font-size:32px}
 .check-actividad{font-size:17px}
 .cuenta-ticket{min-height:0}
 #btn-inicio{right:10px;bottom:10px}
}

/* Ventas: sugerencias a mitad de ancho con barra visible y resultado
   de cobro a la derecha de la Cuenta (Miguel, 2026-12-26) */
.sugerencias{width:50%;height:220px;overflow-y:scroll;border:3px solid #e0a526;
 padding:8px;background:rgba(27,16,53,.94);color:#f5e9ff;
 scrollbar-width:auto;scrollbar-color:#d96c2c #241447}
.sugerencias::-webkit-scrollbar{width:18px}
.sugerencias::-webkit-scrollbar-track{background:#241447}
.sugerencias::-webkit-scrollbar-thumb{background:#d96c2c;border:3px solid #241447}
.resultado-cobro{border:3px solid #e0a526;background:#fff6e3;color:#3d2812;
 padding:18px;min-height:420px;text-align:center;box-shadow:6px 6px 0 #7a8b3d}
.resultado-cobro h2{color:#b3402e}
@media(max-width:700px){.sugerencias{width:100%}.resultado-cobro{min-height:0}}

/* Cuadros Cuenta/Resultado en tema cyberpunk con letra legible y
   sugerencias homologadas (Miguel, 2026-12-26) */
.cuenta-ticket{background:rgba(27,16,53,.96);color:#f5e9ff;border:3px dashed #ff2e9a;
 box-shadow:6px 6px 0 #00e5ff}
.cuenta-ticket h3{color:#00e5ff}
.cuenta-ticket .total{color:#ffe600}
.cuenta-ticket label{color:#00e5ff}
.cuenta-ticket input{background:#14002b;color:#f5e9ff;border-color:#ff2e9a}
.resultado-cobro{background:rgba(27,16,53,.96);color:#f5e9ff;border-color:#00e5ff;
 box-shadow:6px 6px 0 #ff2e9a}
.resultado-cobro h2{color:#00e5ff}
.sugerencias{width:min(720px,100%);height:220px;max-height:220px;overflow-y:scroll}
.form-columna{max-width:560px;margin:0 auto;display:flex;flex-direction:column;gap:6px;font-size:15px}
.form-columna label{display:grid;grid-template-columns:190px 1fr;align-items:center;gap:8px}
.form-columna input,.form-columna select{width:100%;padding:6px 8px;font-size:15px}
@media(max-width:700px){.form-columna label{grid-template-columns:1fr}}
.sugerencia{display:flex;align-items:center;gap:12px;padding:10px 6px;
 border-bottom:1px dashed #7b2fff}
.sugerencia-info{flex:1;min-width:0;line-height:1.35}
.btn-agregar{flex:0 0 auto;background:#ff2e9a;color:#14002b;border:0;
 padding:8px 16px;font-size:15px;font-weight:800;cursor:pointer;
 box-shadow:3px 3px 0 #00e5ff;min-height:40px}
.btn-agregar:active{transform:translate(2px,2px);box-shadow:1px 1px 0 #00e5ff}
.existencia-ok{color:#00e5ff}
.existencia-cero{color:#ff2e9a}

/* Skin Formal: neutraliza TODA la tematica cyberpunk, sin excepciones */
body[data-skin="formal"]{background:#f1f5f9!important;background-image:none!important;color:#1e293b!important}
body[data-skin="formal"] *{text-shadow:none!important;box-shadow:none!important}
body[data-skin="formal"] .panel,body[data-skin="formal"] .tile,
body[data-skin="formal"] .cuenta-ticket,body[data-skin="formal"] .resultado-cobro,
body[data-skin="formal"] .sugerencias,body[data-skin="formal"] fieldset{
 background:#ffffff!important;color:#1e293b!important;border:1px solid #cbd5e1!important}
body[data-skin="formal"] h1,body[data-skin="formal"] h2,body[data-skin="formal"] h3,
body[data-skin="formal"] label,body[data-skin="formal"] p,body[data-skin="formal"] span,
body[data-skin="formal"] td,body[data-skin="formal"] th,body[data-skin="formal"] legend{
 color:#1e293b!important}
body[data-skin="formal"] th{background:#e2e8f0!important;border-color:#cbd5e1!important}
body[data-skin="formal"] td{border-color:#e2e8f0!important}
body[data-skin="formal"] button,body[data-skin="formal"] .grande,
body[data-skin="formal"] .volver{background:#1d4ed8!important;color:#ffffff!important;
 border:1px solid #1d4ed8!important}
body[data-skin="formal"] button.sec,body[data-skin="formal"] .grande.sec{
 background:#ffffff!important;color:#1d4ed8!important;border:1px solid #1d4ed8!important}
body[data-skin="formal"] input,body[data-skin="formal"] select,body[data-skin="formal"] textarea{
 background:#ffffff!important;color:#1e293b!important;border:1px solid #94a3b8!important}
body[data-skin="formal"] .total{color:#0f766e!important}
body[data-skin="formal"] #seccion-botones h3{color:#1d4ed8!important;border-bottom:2px solid #1d4ed8!important}
body[data-skin="formal"] #seccion-botones .tile{background:#ffffff!important;color:#1e293b!important;border:1px solid #cbd5e1!important}
body[data-skin="formal"] .barra{background:#1d4ed8!important}
body[data-skin="formal"] .barra.neg{background:#dc2626!important}
body[data-skin="formal"] svg{background:#ffffff!important}
body[data-skin="formal"] svg text{fill:#1e293b!important}
body[data-skin="formal"] header,body[data-skin="formal"] .encabezado{
 background:#ffffff!important;color:#1e293b!important;border-color:#cbd5e1!important}

/* Skin Formal Windows XP verde */
body[data-skin="formal"]{background:linear-gradient(180deg,#3a6ea5 0,#5a8f3e 55%,#7ab648 100%)!important;background-image:linear-gradient(180deg,#3a6ea5 0,#5a8f3e 55%,#7ab648 100%)!important;font-family:Tahoma,'Segoe UI',sans-serif!important}
body[data-skin="formal"] #fondo-valle,body[data-skin="formal"] #cielo,body[data-skin="formal"] #escena{display:none!important}
body[data-skin="formal"] .panel{background:#ece9d8!important;border:2px solid #0054e3!important;border-radius:8px 8px 0 0!important}
body[data-skin="formal"] h2{background:linear-gradient(90deg,#0058e6,#3a93ff)!important;color:#fff!important;padding:6px 10px!important;border-radius:6px 6px 0 0!important;margin:-12px -12px 12px!important}
body[data-skin="formal"] .tile{background:linear-gradient(180deg,#ffffff,#ece9d8)!important;border:2px solid #7f9db9!important;border-radius:6px!important;color:#000!important}
body[data-skin="formal"] button,body[data-skin="formal"] .grande{background:linear-gradient(180deg,#3c9a3c,#2d7a2d)!important;color:#fff!important;border:2px outset #7ab648!important;border-radius:6px!important}
body[data-skin="formal"] button.sec,body[data-skin="formal"] .grande.sec{background:linear-gradient(180deg,#ffffff,#d4d0c8)!important;color:#000!important;border:2px outset #d4d0c8!important}
body[data-skin="formal"] input,body[data-skin="formal"] select{background:#fff!important;border:2px inset #d4d0c8!important;color:#000!important}
body[data-skin="formal"] th{background:#0058e6!important;color:#fff!important}
body[data-skin="formal"] header,body[data-skin="formal"] #titulo{background:linear-gradient(90deg,#0058e6,#3a93ff)!important;color:#fff!important}


/* Skin Age of Empires: piedra oscura, dorado, banners rojos, acento naranja HUD */
body[data-skin="aoe"]{background:radial-gradient(ellipse at center,#3a2c1c 0,#171008 75%)!important;background-image:radial-gradient(ellipse at center,#3a2c1c 0,#171008 75%)!important;font-family:Georgia,'Times New Roman',serif!important;color:#f5e6c4!important}
body[data-skin="aoe"] #fondo-valle,body[data-skin="aoe"] #cielo{display:none!important}
body[data-skin="aoe"] .panel{background:linear-gradient(180deg,rgba(43,32,20,.96),rgba(24,17,10,.96))!important;color:#f5e6c4!important;border:2px solid #c9a227!important;outline:1px solid #5a3f16!important;border-radius:2px!important}
body[data-skin="aoe"] h1,body[data-skin="aoe"] h2,body[data-skin="aoe"] h3{color:#e8c85a!important;text-transform:uppercase!important;letter-spacing:2px!important;text-shadow:2px 2px 0 #000!important}
body[data-skin="aoe"] h2{background:linear-gradient(90deg,#5a0f0f,#8b1a1a,#5a0f0f)!important;border:1px solid #c9a227!important;padding:8px 12px!important;text-align:center!important}
body[data-skin="aoe"] .tile{background:linear-gradient(180deg,#3a2c1c,#241a0e)!important;color:#f5e6c4!important;border:2px solid #c9a227!important;border-radius:2px!important;text-transform:uppercase!important;letter-spacing:1px!important}
body[data-skin="aoe"] .tile:hover{background:linear-gradient(180deg,#8b1a1a,#5a0f0f)!important;color:#fff8dc!important}
body[data-skin="aoe"] button,body[data-skin="aoe"] .grande{background:linear-gradient(180deg,#a31f1f,#6b1010)!important;color:#ffe9a8!important;border:2px solid #c9a227!important;border-radius:2px!important;text-transform:uppercase!important;letter-spacing:1px!important}
body[data-skin="aoe"] button.sec,body[data-skin="aoe"] .grande.sec{background:linear-gradient(180deg,#4a3820,#2b1f10)!important;color:#e8c85a!important}
body[data-skin="aoe"] input,body[data-skin="aoe"] select,body[data-skin="aoe"] textarea{background:#171008!important;color:#ffb347!important;border:1px solid #c9a227!important}
body[data-skin="aoe"] label,body[data-skin="aoe"] p,body[data-skin="aoe"] span,body[data-skin="aoe"] td{color:#f5e6c4!important}
body[data-skin="aoe"] th{background:#5a0f0f!important;color:#ffe9a8!important;border-color:#c9a227!important;text-transform:uppercase!important}
body[data-skin="aoe"] td{border-color:#5a3f16!important}
body[data-skin="aoe"] .cuenta-ticket,body[data-skin="aoe"] .resultado-cobro,body[data-skin="aoe"] .sugerencias{background:rgba(23,16,8,.95)!important;color:#f5e6c4!important;border:2px solid #c9a227!important}
body[data-skin="aoe"] .total{color:#ffb347!important}
body[data-skin="aoe"] #seccion-botones h3{color:#e8c85a!important;border-bottom:2px solid #c9a227!important}
body[data-skin="aoe"] #seccion-botones .tile{background:linear-gradient(180deg,#3a2c1c,#241a0e)!important;color:#f5e6c4!important;border:2px solid #c9a227!important}

body[data-skin="aoe"] *{box-shadow:none!important;text-shadow:none!important}
body[data-skin="aoe"] header,body[data-skin="aoe"] .encabezado,body[data-skin="aoe"] #reloj{
 background:linear-gradient(180deg,#3a2c1c,#241a0e)!important;color:#e8c85a!important;
 border:2px solid #c9a227!important}
body[data-skin="aoe"] header h1{background:none!important;color:#e8c85a!important}
body[data-skin="aoe"] .nube{display:none!important}
body[data-skin="formal"] .nube,body[data-skin="formal"] .coche-nfs{display:none!important}

/* Tablas tipo Excel: fondo blanco, celdas delimitadas */
table{background:#ffffff!important;color:#111827!important;border-collapse:collapse!important}
th{background:#e5e7eb!important;color:#111827!important;border:1px solid #9ca3af!important;padding:6px 8px!important}
td{background:#ffffff!important;color:#111827!important;border:1px solid #d1d5db!important;padding:6px 8px!important}
tr:nth-child(even) td{background:#f9fafb!important}

/* Sugerencias en recuadro fijo: no agrandan la página */
.sugerencias,#productos{height:320px;max-height:320px;overflow-y:auto;overflow-x:hidden;
 border:2px solid #2563eb;border-radius:8px;padding:8px;background:#eff6ff}
.sugerencia{display:flex;justify-content:space-between;align-items:center;gap:8px;
 padding:6px 8px;border-bottom:1px solid #bfdbfe;background:#ffffff}
@media(max-width:700px){.sugerencias,#productos{height:240px;max-height:240px;width:100%}}

/* POS: Cuenta y Sugerencias izquierda, Cobro derecha compacto */
.pos{display:grid;grid-template-columns:1.4fr 1fr;gap:14px;align-items:start}
.pos-sugerencias{grid-column:1}
.resultado-cobro{grid-column:2;grid-row:1/span 2}
@media(max-width:800px){.pos{grid-template-columns:1fr}.resultado-cobro{grid-column:1;grid-row:auto}}

/* Panel Minitab 2x2 compacto */
.minitab{display:grid;grid-template-columns:1fr 1fr;gap:10px;max-height:640px;overflow:auto}
.minitab .panel{padding:8px}
.minitab svg{width:100%;height:220px}
@media(max-width:800px){.minitab{grid-template-columns:1fr}}
</style></head><body>
<img id="fondo-valle" src="/escena-valle.webp" alt="" aria-hidden="true"><div id="cielo"></div>
<header><h1 id="titulo">Mi Tienda</h1><div id="reloj"></div></header>
<main><button id="btn-inicio" class="volver" style="position:fixed;right:16px;bottom:16px;z-index:50" onclick="ir('menu')">⌂ Menú principal</button>
 <section id="pantalla-menu"><div class="menu">
   <button class="tile" onclick="ir('caja')">Login · Abrir caja o turno</button>
   <button class="tile" onclick="ir('configuraciones')">Cambiar de usuario</button>
   <button class="tile" onclick="abrirSeccion('ventas')">1 · Ventas</button>
   <button class="tile" onclick="abrirSeccion('proveedores')">2 · Proveedores</button>
   <button class="tile" onclick="abrirSeccion('inventario')">3 · Inventario</button>
   <button class="tile" onclick="abrirSeccion('contabilidad')">4 · Finanzas</button>
   <button class="tile" onclick="abrirSeccion('reportes')">5 · Administración</button>
   <button class="tile" onclick="alternarSkin()">Skin: Cyberpunk / Formal XP / Age of Empires</button>
  </div>
  <div class="panel"><h2>Hoy en tu tienda</h2><div id="resumen-hoy"></div>
  <h3>Actividades diarias pendientes</h3><div id="actividades-checklist"></div>
  </div></div>
  <div class="panel" id="error" style="display:none;background:#fee2e2;border-color:#b91c1c"></div></section>
 <section id="pantalla-consultar" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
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
 <section id="pantalla-ventas" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2 style="display:inline">Entrada de productos — Punto de venta</h2>
  <button class="grande sec" style="margin-left:16px" onclick="abrirCotizar()">Cotizar</button>
  <div class="pos">
   <div class="cuenta-ticket">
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
   <div class="resultado-cobro" id="gracias">
     <h3>Tipo de cobro</h3>
     <label>Efectivo recibido $ (obligatorio para cobrar)<input id="efectivo-recibido" oninput="validarCobro()" type="number" min="0" step="0.5" placeholder="Ej. 100"></label>
     <button class="grande" id="btn-efectivo" disabled onclick="cobrarEfectivo()">Cobrar en efectivo</button>
     <button class="grande sec" disabled title="Pospuesta por ahora">Tarjeta (próximamente)</button>
     <div id="gracias-cambio"><h3>Resultado del cobro</h3><p>Aquí verás el cambio a devolver y el folio al cobrar.</p></div>
     <h2 id="gracias-titulo" style="display:none">¡Gracias por su compra!</h2><p id="gracias-folio"></p>
     <button class="grande" id="btn-continuar-venta" style="display:none" onclick="continuarVenta()">Continuar</button>
   </div>
   <div class="pos-sugerencias">
    <h3>Sugerencias</h3><div id="productos" class="sugerencias"></div>
   </div>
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
 <section id="pantalla-seccion" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2 id="seccion-titulo"></h2><div class="menu" id="seccion-botones"></div></div></section>
 <section id="pantalla-tabla" class="oculto"><button class="volver" id="tabla-volver" onclick="ir('menu')">◀ Volver</button>
  <div class="panel"><h2 id="tabla-titulo"></h2>
  <label>Filtrar tabla<input id="tabla-filtro" placeholder="Escribe para filtrar, como en Excel" oninput="pintarTablaExcel()"></label>
  <button class="grande" onclick="ir('altas');verAlta('producto',true)">Dar de alta SKU / NP</button>
  <button class="grande sec" onclick="exportarReporteCSV()">Extraer reporte CSV para Excel</button>
  <div id="tabla-excel" style="overflow-x:auto;margin-top:12px"></div></div></section>
 <section id="pantalla-salida-manual" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>Salida manual de inventario</h2>
  <p>Solo con autorización del administrador. Queda folio de movimiento y razón del falso inventario.</p>
  <div class="form-columna">
  <label>Producto / SKU<select id="sm-producto"></select></label>
  <label>Cantidad a dar salida<input id="sm-cantidad" type="number" min="0.01" step="0.01"></label>
  <label>Razón del falso inventario *<input id="sm-razon" placeholder="Ej. merma, caducado, robo, conteo"></label>
  <label>PIN de administrador *<input id="sm-pin" type="password"></label>
  <button class="grande" onclick="salidaManual()">Registrar salida con folio</button>
  </div><div id="sm-resultado"></div></div></section>
 <section id="pantalla-crm" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>CRM · Clientes y su valor para la tienda</h2>
  <div id="crm-kpis"></div>
  <label>Buscar cliente<input id="crm-q" placeholder="Nombre o folio" oninput="pintarCRM()"></label>
  <div id="crm-tabla" style="overflow-x:auto"></div>
  <p><small>El cliente 001 es público general: la mayoría de ventas de mostrador.
  Los afiliados con historial permiten fiado controlado, reactivación y promociones.</small></p>
  </div></section>
 <section id="pantalla-inventarios" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>Inventarios · Existencias, valor y rotación</h2>
  <div id="inv-kpis"></div>
  <label>Buscar producto<input id="inv-q" placeholder="NP, nombre o categoría" oninput="pintarInventarios()"></label>
  <div id="inv-tabla" style="overflow-x:auto"></div>
  <p><small>Semáforo: magenta sin existencias, amarillo por caducar o con rotación
  alta y poco stock, cian sano. El valor es existencia por costo.</small></p>
  </div></section>
 <section id="pantalla-factura" class="oculto"><button class="volver" onclick="ir('ventas')">◀ Volver a Ventas</button>
  <div class="panel"><h2>Venta con factura</h2><p>Usa la cuenta actual del punto de venta y captura los datos fiscales. La factura queda pendiente de timbrar con tu PAC.</p>
  <div class="form">
  <label>Número de cliente (si ya está en sistema)<input id="fac-cliente" type="number" placeholder="Ej. 1001" oninput="jalarClienteFactura()"></label>
  <label>Cliente encontrado<input id="fac-cliente-nombre" readonly placeholder="Se llena solo"></label>
  <label>RFC*<input id="fac-rfc"></label><label>Razón social*<input id="fac-razon"></label>
  <label>Dirección fiscal<input id="fac-direccion"></label><label>Correo para enviarla<input id="fac-email"></label>
  <label>Forma de pago<select id="fac-forma"><option value="efectivo">Efectivo</option><option value="tarjeta">Tarjeta</option></select></label>
  <button class="grande" onclick="cobrarFactura()">Registrar venta y solicitar factura</button></div></div></section>
 <section id="pantalla-inventario" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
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
 <section id="pantalla-compras" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>Orden de Compra</h2>
  <div class="form">
   <label>Orden no.<input value="Automático" readonly></label>
   <label>Estado<select id="oc-estado"><option>Ordenado</option><option>Recibida</option></select></label>
   <label>Proveedor<select id="co-proveedor"></select></label>
   <label>Importe $<input id="oc-total-neto" readonly value="0.00"></label>
   <label>Fecha<input id="oc-fecha" type="date"></label>
   <label>Recepción requerida<input id="oc-recepcion" type="date"></label>
   <label>Ordenado por<input id="oc-ordenado" placeholder="Nombre"></label>
   <label>Almacén<select id="oc-almacen"></select></label>
   <label>Generar cuenta por pagar<select id="oc-cxp"><option>Sí</option><option>No</option></select></label>
  </div>
  <label>Comentarios<input id="oc-notas" placeholder="Comentarios de la orden"></label>
  <div class="row" style="align-items:end">
   <label style="flex:0 0 auto">Cantidad<input id="co-cantidad" type="number" min="1" value="1" style="width:8ch"></label>
   <label style="flex:1">Código de barras o NP<input id="oc-buscar" placeholder="Escanea o escribe y presiona Enter"
    oninput="sugerenciasCaptura('oc')" onkeydown="if(event.key==='Enter'){event.preventDefault();escanearCaptura('oc')}"></label>
   <label style="flex:0 0 auto">Costo unitario $<input id="co-costo" type="number" min="0" step="0.50" style="width:12ch"></label>
  </div>
  <div id="oc-sugerencias" class="sugerencias"></div>
  <div id="oc-detalle" style="overflow-x:auto;margin-top:10px"></div>
  <div class="row" style="justify-content:flex-end">
   <button class="grande" onclick="aceptarOC()">OK</button>
   <button class="grande sec" onclick="aceptarOC()">OK y Nuevo</button>
   <button class="grande sec" onclick="cancelarOC()">Cancela</button></div>
  <h3>Hay que pedir</h3><div id="compras"></div>
  <h3>Dar de alta proveedor</h3><div class="form">
  <label>Nombre*<input id="npr-nombre"></label><label>Teléfono<input id="npr-telefono"></label>
  <label>Días de crédito<input id="npr-credito" type="number" min="0" value="0"></label>
  
  <button class="grande sec" onclick="altaProveedor()">Guardar proveedor</button></div>
  <h3>Recepciones pendientes</h3><div id="compras-lista"></div><div class="acciones"><button class="grande sec chico" onclick="ir('ordenes')">Consultar órdenes de compra</button></div>
  <div class="acciones"><button class="grande sec" onclick="crearOrden()">Crear orden de compra (con los datos de arriba)</button></div>
  <h3>Proveedores</h3><div id="proveedores"></div></div></section>
 <section id="pantalla-fiado" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>¿Quién debe?</h2><div id="fiado"></div></div></section>
 <section id="pantalla-reportes" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>Reportes del día</h2><div id="reportes"></div></div></section>
 <section id="pantalla-pedidos" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>Pedidos abiertos</h2>
  <p>Pedidos por WhatsApp y mostrador: fecha, hora y tiempo sin cerrar.</p>
  <div id="pedidos"></div></div></section>
 <section id="pantalla-pedido-nuevo" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>Capturar pedido</h2>
  <p>Folio: automático · Fecha y hora del pedido: <b id="pe-fecha-hora"></b></p>
  <label style="display:inline"><input type="checkbox" id="pe-cliente-frecuente" style="width:auto"
   onchange="$('pe-cliente-frecuente-box').style.display=this.checked?'block':'none'">
   Añadir datos de cliente frecuente</label>
  <div id="pe-cliente-frecuente-box" style="display:none;max-width:720px;font-size:14px">
   <div class="row"><label style="flex:0 1 220px">Nombre / ID de cliente<input id="pe-cliente-buscar" style="padding:6px"
     placeholder="Busca mientras escribes" oninput="buscarClientePedido()"></label>
   <label style="flex:0 1 260px">Cliente<select id="pe-cliente" style="padding:6px" onchange="infoClientePedido()"></select></label>
   <label style="flex:0 1 220px">Repartidor<input id="pe-repartidor-buscar" style="padding:6px"
     placeholder="ID o nombre" oninput="buscarRepartidor()"></label>
   <label style="flex:0 1 260px">Repartidor seleccionado<select id="pe-repartidor" style="padding:6px" onchange="infoRepartidor()"></select></label></div>
   <div id="pe-cliente-info"></div><div id="pe-repartidor-info"></div>
   <label>Dirección<input id="pe-direccion" placeholder="Dirección de entrega"></label>
  </div>
  <div class="pos"><div class="cuenta-ticket">
   <h3 style="text-align:center;margin:0">Cuenta del pedido</h3>
   <p style="text-align:center;margin:2px 0 10px">QTY · SKU · Descripción · Precio</p>
   <div id="pe-detalle" style="font-family:ui-monospace,monospace"></div>
   <p style="text-align:center">--------------------------------</p>
   <p>Suma de productos: <b id="pe-suma">0</b></p>
   <p class="total">Precio total: <span id="pe-total">$0.00</span></p>
   <div style="display:flex;gap:8px;align-items:end;margin-top:12px">
    <label style="flex:0 0 auto">QTY<input id="pe-cantidad" type="number" min="1" value="1" style="width:7ch;text-align:center"></label>
    <label style="flex:1">SKU / Código de barras<input id="pe-buscar" placeholder="Escanea o escribe y presiona Enter"
     oninput="sugerenciasCaptura('pe')" onkeydown="if(event.key==='Enter'){event.preventDefault();escanearCaptura('pe')}"></label>
   </div></div>
   <div class="resultado-cobro"><h3>Resultado del pedido</h3>
    <label>Efectivo recibido $<input id="pe-pagara" type="number" min="0" oninput="pintarPedido()"></label>
    <p>Cambio devuelto: <b id="pe-cambio">$0.00</b></p>
    <p id="pe-folio-compra">Folio de compra: al aceptar</p>
    <label>Notas<input id="pe-notas" placeholder="Notas del pedido"></label>
    <div class="row" style="align-items:stretch"><button class="grande sec" style="flex:1" onclick="cancelarPedido()">Cancelar</button><button class="grande" style="flex:1" onclick="crearPedido()">Aceptar pedido</button></div></div></div>
  <h3>Sugerencias</h3><div id="pe-sugerencias" class="sugerencias"></div>
  <button class="grande sec" onclick="ir('pedidos')">Consultar tabla de pedidos</button>
  </div></section>
 <section id="pantalla-clientes-consulta" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>Consulta de clientes</h2><div id="clientes-historial-btns"></div><div id="clientes-tabla"></div></div></section>
 <section id="pantalla-clientes-alta" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>Dar de alta cliente</h2>
  <p>Introduce los datos del cliente. Los marcados con * son obligatorios. El folio CLI se genera solo.</p>
  <div class="form-columna">
  <label>Tipo de cliente *<span><label style="display:inline"><input type="radio" name="nc2-tipo" value="Particular" checked style="width:auto"> Particular</label>
   <label style="display:inline;margin-left:16px"><input type="radio" name="nc2-tipo" value="Empresa" style="width:auto"> Empresa</label></span></label>
  <label>Nombre *<input id="nc2-nombre"></label>
  <label>Apellido paterno *<input id="nc2-paterno"></label>
  <label>Apellido materno *<input id="nc2-materno"></label>
  <label>RFC<input id="nc2-rfc"></label>
  <label>Correo *<input id="nc2-email" type="email"></label>
  <label>Teléfono celular *<input id="nc2-telefono"></label>
  <label>Dirección física *<input id="nc2-dirfisica"></label>
  <label>Dirección fiscal<input id="nc2-dirfiscal"></label>
  <label>Código postal *<input id="nc2-cp" maxlength="5"></label>
  <label>Límite de crédito $ *<input id="nc2-limite" type="number" min="0" value="500"></label>
  <label>Notas<input id="nc2-notas" placeholder="Ej. pasa los sábados"></label>
  <button class="grande" onclick="altaCliente2()">Guardar cliente</button>
  </div></div></section>
 <section id="pantalla-proveedores" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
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
 <section id="pantalla-datos" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>Datos y tablas</h2><p>Vista de auditoría: qué tablas existen y para qué grupo son. La captura diaria se hace en las pantallas de proceso, no tabla por tabla.</p><div id="datos"></div></div></section>
 <section id="pantalla-almacen" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>Almacén / Inventario</h2><div id="almacenes"></div>
  <h3>Alta de localidad</h3><div class="form"><label>Nombre de la localidad*<input id="al-nombre" placeholder="Ej. Bodega trasera"></label>
  <button class="grande" onclick="altaAlmacen()">Guardar localidad</button></div>
  <div class="acciones"><button class="grande sec" onclick="ir('inventario')">Existencias y conteos</button>
  <button class="grande sec" onclick="ir('compras')">Recepciones de compra</button></div></div></section>
 <section id="pantalla-cuentas" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>Cuentas por pagar y cobrar</h2><div id="cuentas-resumen"></div>
  <h3>Por pagar a proveedores</h3><div id="cuentas-pagar"></div>
  <div class="acciones"><button class="grande" onclick="ir('fiado')">Cobrar fiado</button>
  <button class="grande sec" onclick="ir('metricas')">Métricas</button></div></div></section>
 <section id="pantalla-altas" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>Altas</h2><p>Elige qué dar de alta. El folio se genera solo: CLI, PROV, NP, LOC y ACT consecutivos.</p>
  <div class="row"><button class="grande" onclick="ir('clientes-alta')">Cliente</button>
  <button class="grande" onclick="verAlta('proveedor')">Proveedor</button>
  <button class="grande" onclick="verAlta('producto')">Producto</button>
  <button class="grande" onclick="verAlta('localidad')">Localidad de almacén</button>
  <button class="grande" onclick="verAlta('actividad')">Actividad</button></div>
  <div id="alta-aviso"></div>
  <div class="alta-panel oculto" id="alta-cliente"><h3>Cliente</h3><div class="form-columna">
  <label>Nombre*<input id="a-cli-nombre"></label><label>Teléfono<input id="a-cli-tel"></label>
  <label>Correo<input id="a-cli-email"></label><label>RFC<input id="a-cli-rfc"></label>
  <label>Límite crédito $<input id="a-cli-limite" type="number" value="500"></label>
  <button class="grande" onclick="altaClienteTodo()">Alta cliente</button></div></div>
  <div class="alta-panel oculto" id="alta-proveedor"><h3>Proveedor</h3><div class="form-columna">
  <label>Nombre / razón social*<input id="a-prov-nombre"></label>
  <label>Tipo<select id="a-prov-tipo"><option>Distribuidor</option><option>Mayorista</option><option>Ruta fabricante</option><option>Productor local</option></select></label>
  <label>Contacto<input id="a-prov-contacto"></label>
  <label>Teléfono<input id="a-prov-tel"></label><label>Correo<input id="a-prov-email"></label>
  <label>RFC<input id="a-prov-rfc"></label><label>Días crédito<input id="a-prov-credito" type="number" value="0"></label>
  <label>Días que surte (ej. LUN,MIE,VIE o JUE)<input id="a-prov-dias-surte" placeholder="LUN,MIE,VIE"></label>
  <label>Frecuencia de surtido<select id="a-prov-frecuencia"><option value="semanal">Semanal</option><option value="catorcenal">Catorcenal</option></select></label>
  
  <button class="grande" onclick="altaProveedorTodo()">Alta proveedor</button></div></div>
  <div class="alta-panel oculto" id="alta-producto"><h3>Producto</h3><div class="form-columna">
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
 <section id="pantalla-metricas" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>Métricas de tu tienda</h2><div id="metricas"></div>
  <p>Estas son las métricas base. Dime cuáles quieres ver tú y las dejamos fijas aquí.</p></div></section>
 <section id="pantalla-ordenes" class="oculto"><button class="volver" onclick="ir('compras')">◀ Volver a Compras</button>
  <div class="panel"><h2>Consulta de órdenes de compra</h2><div id="ordenes-lista"></div></div></section>
 <section id="pantalla-consultas" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>Consulta de tablas</h2><p>Aquí ves los folios consecutivos y filtras/ordenas como en Excel.</p>
  <div class="acciones">
   <button class="grande sec chico" onclick="consultaTabla('ventas')">Ventas</button>
   <button class="grande sec chico" onclick="consultaTabla('pedidos')">Pedidos</button>
   <button class="grande sec chico" onclick="consultaTabla('compras')">Compras</button>
   <button class="grande sec chico" onclick="consultaTabla('productos')">Productos</button>
   <button class="grande sec chico" onclick="consultaTabla('proveedores')">Proveedores</button>
   <button class="grande sec chico" onclick="consultaTabla('clientes')">Clientes</button>
  </div><div id="consulta-tabla"></div></div></section>
 <section id="pantalla-caja" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>Caja — corte por turno</h2><div id="caja-estado"></div>
  <div class="form"><label>Fondo de apertura $<input id="caja-fondo" type="number" min="0" value="500"></label>
  <button class="grande" onclick="abrirCaja()">Abrir turno</button>
  <button class="grande sec" onclick="cerrarCaja()">Cerrar turno y cortar</button></div>
  <p>En Consulta de tablas puedes observar las ventas por día; el corte es por turno.</p></div></section>
 <section id="pantalla-configuraciones" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>Configuraciones</h2>
  <h3>Usuarios (PIN por usuario, departamento desde el alta)</h3><div id="usuarios"></div>
  <div class="form"><label>Nombre*<input id="us-nombre"></label>
  <label>Departamento*<select id="us-departamento"></select></label>
  <label>Rol<select id="us-rol"><option value="cajero">Cajero</option><option value="almacenista">Almacenista</option><option value="contador">Contador</option><option value="dueno">Dueño</option></select></label>
  <label>PIN*<input id="us-pin" type="password" maxlength="8"></label>
  <button class="grande" onclick="altaUsuario()">Dar de alta usuario</button></div>
  <h3>Panel de administrador — módulos</h3><div id="modulos-config"></div>
  <h3>Panel de administrador — textbox de captura</h3>
  <p>Habilita o deshabilita campos de captura por pantalla. Lo obligatorio no se apaga a la ligera.</p>
  <div id="campos-config"></div></div></section>
 <section id="pantalla-explorador-viejo" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>Explorador de tablas por módulo</h2>
  <p>Una pantalla por tabla: campos en blanco para capturar, con su tipo, si es obligatorio, llave o referencia. Lo automático (id, uuid, fecha) lo llena el sistema. Captura directa protegida con PIN de gerente.</p>
  <div id="explorador-modulos"></div><div id="explorador-tabla"></div></div></section>
 <section id="pantalla-catalogo" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
  <div class="panel"><h2>Catálogo de códigos de barras</h2>
  <p>Escanea o escribe un código para consultar qué producto es, sin darlo de alta. Datos de Open Food Facts (licencia ODbL).</p>
  <div class="form"><label>Código de barras<input id="cat-codigo" placeholder="Ej. 7501000000000"
   onkeydown="if(event.key==='Enter'){event.preventDefault();consultarCodigo()}"></label>
  <button class="grande" onclick="consultarCodigo()">Consultar código</button></div>
  <div id="cat-resultado"></div></div></section>
<section id="pantalla-explorador" class="oculto"><button class="volver" onclick="volverAtras()">◀ Volver</button>
 <div class="panel"><h2>Explorador de tablas por departamento</h2>
 <div id="exp-deptos"></div><div id="exp-tablas"></div>
 <label>Filtrar filas <input id="exp-filtro" placeholder="Escribe para filtrar" oninput="pintarTablaExp()"></label>
 <div id="exp-columnas"></div><div id="exp-resultado" style="overflow:auto"></div></div></section>
</main><div id="toast"></div>
<script>
let E=null,cuenta={};
const $=id=>document.getElementById(id), pesos=c=>'$'+(c/100).toLocaleString('es-MX',{minimumFractionDigits:2});
function toast(m){const t=$('toast');t.textContent=m;t.classList.add('ver');setTimeout(()=>t.classList.remove('ver'),2600)}
let _pilaNav=['menu'],_actual='menu';
function reiniciarTextboxes(){document.querySelectorAll('main input').forEach(i=>{
 if(i.type==='checkbox'||i.type==='radio')i.checked=false;
 else if(i.type!=='hidden')i.value=''});
 document.querySelectorAll('.sugerencias').forEach(s=>s.innerHTML='')}
function ir(p){reiniciarTextboxes();if(/estadisticas|ventas-dia|compras/.test(p))cargar();const i=_pilaNav.indexOf(p);if(i<0)_pilaNav.push(p);else _pilaNav.length=i+1;_actual=p;
 document.querySelectorAll('main>section').forEach(s=>s.classList.add('oculto'));
 $('pantalla-'+p).classList.remove('oculto');window.scrollTo(0,0)}
function volverAtras(){_pilaNav.pop();const destino=_pilaNav[_pilaNav.length-1]||'menu';
 _actual=destino;document.querySelectorAll('main>section').forEach(s=>s.classList.add('oculto'));
 $('pantalla-'+destino).classList.remove('oculto');window.scrollTo(0,0)}
async function cargar(){try{const r=await fetch('/api/estado');if(!r.ok)throw new Error('El servidor respondió '+r.status);
 E=await r.json()}catch(e){const d=$('error');d.style.display='block';
 d.innerHTML='<h2>Algo no cargó</h2><p>'+e.message+'</p><p>Revisa que la terminal siga abierta con <b>py app.py</b> y recarga la página.</p>';return}document.body.dataset.skin=localStorage.getItem('erp-skin')||E.skin;
 pintarActividades();pintarCRM();pintarInventarios();
 $('titulo').textContent=E.negocio.nombre;
 if($('buscar'))$('buscar').value=''; pintarProductos();
 const opts=E.productos.map(p=>`<option value="${p.id}">${p.nombre}</option>`).join('');
 for(const id of ['aj-producto','co-producto'])if($(id))$(id).innerHTML=opts;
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
 buscarClientePedido();buscarRepartidor();if($('pe-fecha-hora'))$('pe-fecha-hora').textContent=new Date().toLocaleString('es-MX');
 if($('sm-producto'))$('sm-producto').innerHTML=E.productos.map(p=>`<option value="${p.id}">${p.sku} · ${p.nombre} · Existencia ${p.existencia}</option>`).join('');
 tablaExcel('pedidos',E.pedidos.map(pe=>{const f=pe.creado_en?new Date(pe.creado_en.replace(' ','T')):null;
  const horas=f?Math.max(0,(Date.now()-f)/36e5):0;
  return{folio:pe.folio,cliente:pe.cliente,total:pesos(pe.total_centavos),
   fecha_hora:pe.creado_en||'',tiempo_sin_cerrar:pe.estado==='pendiente'?
    (horas<24?horas.toFixed(1)+' h':(horas/24).toFixed(1)+' días'):'Cerrado',
   estado:pe.estado==='pendiente'?'ABIERTO':pe.estado}}),
  [['folio','Folio'],['cliente','Cliente'],['total','Total $'],['fecha_hora','Fecha y hora del pedido'],
   ['tiempo_sin_cerrar','Tiempo sin cerrar'],['estado','Estado']]);
 if($('clientes-historial-btns'))$('clientes-historial-btns').innerHTML=E.clientes.map(c=>
  '<button class="grande chico sec" onclick="historialCliente('+c.id+')">Historial '+esc(c.nombre)+'</button>').join(' ');
 if($('clientes-tabla')&&!E.clientes.length)$('clientes-tabla').innerHTML='<p>Sin clientes todavía. Da de alta el primero en Ventas.</p>';
 tablaExcel('clientes-tabla',[...E.clientes].sort((a,b)=>b.gasto_mes_centavos-a.gasto_mes_centavos)
  .map(c=>({folio:c.folio||'',nombre:c.nombre,telefono:c.telefono||'',
   gasto_semana:pesos(c.gasto_semana_centavos||0),gasto_mes:pesos(c.gasto_mes_centavos||0),
   gasto_anio:pesos(c.gasto_anio_centavos||0),limite:pesos(c.limite_credito_centavos||0),
   prioridad:(c.gasto_mes_centavos||0)>=(c.limite_credito_centavos||1)?'Alta':'Normal'})),
  [['folio','Folio'],['nombre','Nombre'],['telefono','Teléfono'],
   ['gasto_semana','Gastado semana'],['gasto_mes','Gastado mes'],['gasto_anio','Gastado año'],
   ['limite','Límite crédito'],['prioridad','Prioridad']]);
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

function pintarCRM(){const el=$('crm-tabla');if(!el||!E.crm)return;
 const q=($('crm-q').value||'').toLowerCase();
 const filas=E.crm.filter(c=>!q||c.nombre.toLowerCase().includes(q)||String(c.folio).includes(q));
 const total=E.crm.reduce((a,c)=>a+c.comprado_centavos,0);
 const saldo=E.crm.reduce((a,c)=>a+c.saldo_centavos,0);
 $('crm-kpis').innerHTML='<p><b>Clientes activos:</b> '+E.crm.length+
  ' · <b>Comprado histórico:</b> '+pesos(total)+' · <b>Por cobrar:</b> '+pesos(saldo)+'</p>'+
  graficaBarras('Importancia del cliente','Cliente','Consumo menos saldo $',
   [...E.crm].sort((a,b)=>(b.comprado_centavos-b.saldo_centavos)-(a.comprado_centavos-a.saldo_centavos))
   .slice(0,10).map(c=>({etiqueta:c.nombre,valor:c.comprado_centavos-c.saldo_centavos,
    texto:pesos(c.comprado_centavos)+' comprado · '+pesos(c.saldo_centavos)+' por pagar'})));
 el.innerHTML='<table><tr><th>Folio</th><th>Cliente</th><th>Teléfono</th><th>Tickets</th>'+
  '<th>Comprado</th><th>Ticket prom.</th><th>Última compra</th><th>Saldo fiado</th></tr>'+
  filas.map(c=>'<tr><td>'+esc(c.folio)+'</td><td>'+esc(c.nombre)+'</td><td>'+esc(c.telefono||'')+
   '</td><td>'+c.tickets+'</td><td>'+pesos(c.comprado_centavos)+'</td><td>'+
   (c.tickets?pesos(Math.round(c.comprado_centavos/c.tickets)):'—')+'</td><td>'+
   esc(c.ultima_compra?String(c.ultima_compra).slice(0,10):'—')+'</td><td>'+
   pesos(c.saldo_centavos)+'</td></tr>').join('')+'</table>'}
function pintarInventarios(){const el=$('inv-tabla');if(!el||!E.inventario)return;
 const q=($('inv-q').value||'').toLowerCase();
 const filas=E.inventario.filter(p=>!q||p.nombre.toLowerCase().includes(q)||
  p.sku.toLowerCase().includes(q)||String(p.categoria||'').toLowerCase().includes(q));
 const valor=E.inventario.reduce((a,p)=>a+p.valor_centavos,0);
 const sin=E.inventario.filter(p=>p.existencia<=0).length;
 $('inv-kpis').innerHTML='<p><b>Productos activos:</b> '+E.inventario.length+
  ' · <b>Valor en inventario:</b> '+pesos(valor)+' · <b>Sin existencias:</b> '+sin+'</p>';
 const hoy=new Date();hoy.setHours(0,0,0,0);
 el.innerHTML='<table><tr><th>NP / SKU</th><th>Producto</th><th>Categoría</th><th>Existencia</th>'+
  '<th>Valor</th><th>Vendido 30d</th><th>Cobertura días</th><th>Próxima caducidad</th></tr>'+
  filas.map(p=>{const dias=p.vendido_30d>0?Math.round(p.existencia/(p.vendido_30d/30)):null;
   let color='#00e5ff';
   if(p.existencia<=0)color='#ff2e9a';
   else if(dias!==null&&dias<7)color='#ffe600';
   if(p.proxima_caducidad){const d=(new Date(p.proxima_caducidad)-hoy)/86400000;
    if(d<=3)color='#ffe600'}
   return '<tr><td>'+esc(p.sku)+'</td><td>'+esc(p.nombre)+'</td><td>'+esc(p.categoria||'')+
   '</td><td style="color:'+color+';font-weight:800">'+p.existencia+' '+esc(p.unidad||'')+
   '</td><td>'+pesos(p.valor_centavos)+'</td><td>'+p.vendido_30d+'</td><td>'+
   (dias===null?'—':dias)+'</td><td>'+esc(p.proxima_caducidad||'—')+'</td></tr>'}).join('')+'</table>'}

const SECCIONES={
 ventas:{titulo:'Ventas',grupos:[
  ['Captura',[['Vender',()=>ir('ventas')],['Dar de alta cliente',()=>ir('clientes-alta')],
   ]],
  ['Consulta',[['Ventas del día',()=>estadisticasVentasDia2()],
   ['Pedidos abiertos',()=>ir('pedidos')],['CRM clientes',()=>ir('crm')]]],
  ['Estadísticas',[['Ventas, cotizaciones y márgenes',()=>tablaMargenes()]]]]},
 proveedores:{titulo:'Proveedores',grupos:[
  ['Captura',[['Dar de alta proveedor',()=>ir('proveedores')],
   ['Dar de alta orden de compra',()=>ir('compras')]]],
  ['Consulta',[['Compras',()=>mostrarTabla('Compras','proveedores',E.compras,
    [['id','ID'],['proveedor','Proveedor'],['total_centavos','Total $'],['estado','Estado']])],
   ['Órdenes pendientes',()=>mostrarTabla('Órdenes de compra pendientes','proveedores',
    (E.compras||[]).filter(x=>x.estado==='ordenada'),
    [['id','ID'],['proveedor','Proveedor'],['total_centavos','Total $'],['estado','Estado']])],
   ['Reporte de MRP',()=>mostrarTabla('Reporte de MRP · Qué pedir','proveedores',E.alertas,
    [['sku','NP / SKU'],['nombre','Producto'],['existencia','Existencia'],['punto_reorden','Punto de reorden']])]]],
  ['Estadísticas',[['Compras, gráficas y CRM proveedores',()=>estadisticasCompras()],
   ['Diferencias de precios de compra',()=>mostrarTabla(
    'Precios de compra por proveedor','proveedores',E.producto_proveedores,
    [['nombre','Proveedor'],['precio_compra_centavos','Precio compra $'],
     ['lead_time_dias','Lead time días'],['es_principal','Principal']])]]]]},
 inventario:{titulo:'Inventario',grupos:[
  ['Captura',[['ALTAS · Dar de alta NP y localidad',()=>ir('altas')],
   ['Ingreso',()=>ir('almacen')],['Salida manual autorizada',()=>ir('salida-manual')]]],
  ['Consulta',[['Reporte de inventario',()=>ir('inventarios')],
   ['Caducidades',()=>mostrarTabla('Caducidades próximas','inventario',
    (E.inventario||[]).filter(x=>x.proxima_caducidad),
    [['sku','NP / SKU'],['nombre','Producto'],['existencia','Existencia'],['proxima_caducidad','Caduca']])],
   ['Consignas',()=>mostrarTabla('Consignas y fiado por cobrar','inventario',E.fiado,
    [['cliente','Cliente'],['saldo_centavos','Saldo $'],['fecha_vencimiento','Vence']])]]],
  ['Estadísticas',[['Valor, rotación y cobertura',()=>ir('inventarios')]]]]},
 contabilidad:{titulo:'Finanzas',grupos:[
  ['Captura',[['Caja · registrar movimiento',()=>ir('caja')]]],
  ['Consulta',[['Pagos por pagar',()=>mostrarTabla('Pagos por pagar','contabilidad',E.cuentas_pagar,
    [['proveedor','Proveedor'],['saldo_centavos','Saldo $'],['fecha_vencimiento','Vence']])],
   ['Pagos por cobrar',()=>mostrarTabla('Pagos por cobrar','contabilidad',E.fiado,
    [['cliente','Cliente'],['saldo_centavos','Saldo $'],['fecha_vencimiento','Vence']])]]],
  ['Estadísticas',[['Estadísticas del negocio',()=>ir('metricas')]]]]},
 reportes:{titulo:'Administración',grupos:[
  ['Captura',[['Dar de alta SKU / NP',()=>{ir('altas');verAlta('producto')}]]],
  ['Consulta',[['Almacén',()=>ir('almacen')],['Inventario',()=>ir('inventarios')],
   ['Actividades de caja',()=>mostrarTabla('Actividades','reportes',E.actividades,
    [['folio','Folio'],['descripcion','Actividad'],['frecuencia_etiqueta','Frecuencia'],['proxima_vez','Próxima vez']])],
   ['Ventas del día',()=>mostrarTabla('Ventas del día','reportes',E.ventas_recientes,
    [['folio','Folio'],['total_centavos','Total $'],['estado','Estado'],['creado_en','Fecha']])],
   ['Caducidades',()=>mostrarTabla('Caducidades próximas','reportes',
    (E.inventario||[]).filter(x=>x.proxima_caducidad),
    [['sku','NP / SKU'],['nombre','Producto'],['existencia','Existencia'],['proxima_caducidad','Caduca']])],
   ['Consultar todo',()=>ir('consultar')]]],
  ['Estadísticas',[['NP caducados o con mayor tiempo en inventario',()=>mostrarTabla(
    'NP con mayor tiempo en inventario','reportes',
    [...(E.inventario||[])].sort((a,b)=>a.vendido_30d-b.vendido_30d),
    [['sku','NP / SKU'],['nombre','Producto'],['existencia','Existencia'],['vendido_30d','Vendido 30d'],['proxima_caducidad','Caduca']])]]]]}};
let _tablaActual={filas:[],cols:[]};
function abrirSeccion(clave){const s=SECCIONES[clave];if(!s)return;
 $('seccion-titulo').textContent=s.titulo;
 $('seccion-botones').innerHTML='';
 s.grupos.forEach(([grupo,botones])=>{const h=document.createElement('h3');
  h.textContent=grupo;$('seccion-botones').appendChild(h);
  botones.forEach(([texto,accion])=>{const b=document.createElement('button');
   b.className='tile';b.textContent=texto;b.onclick=accion;
   $('seccion-botones').appendChild(b)})});
 ir('seccion')}
function mostrarTabla(titulo,seccion,filas,cols){
 _tablaActual={filas:filas||[],cols};
 const btnAlta=document.querySelector('#pantalla-tabla .grande');
 if(btnAlta)btnAlta.style.display=(seccion==='ventas'||titulo.includes('Ventas'))?'none':'';
 $('tabla-titulo').textContent=titulo;$('tabla-filtro').value='';
 $('tabla-volver').onclick=()=>abrirSeccion(seccion);
 ir('tabla');pintarTablaExcel()}
function pintarTablaExcel(){const q=($('tabla-filtro').value||'').toLowerCase();
 const filas=_tablaActual.filas.filter(f=>!q||_tablaActual.cols.some(
  c=>String(f[c[0]]??'').toLowerCase().includes(q)));
 tablaExcel('tabla-excel',filas,_tablaActual.cols)}

async function cargarActividadesEjemplo(){
 const r=await fetch('/api/actividad/ejemplo',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});
 const d=await r.json();if(!r.ok){toast(d.error);return}
 toast(d.mensaje);await cargar()}

function pintarConteo(){const sel=$('aj-producto');if(!sel||!E)return;
 const p=E.productos.find(x=>x.id==sel.value);
 if($('aj-sistema'))$('aj-sistema').value=p?p.existencia:'';
 const real=parseFloat(val('aj-existencia'));
 if($('aj-discrepancia'))$('aj-discrepancia').value=(p&&!isNaN(real))?(real-p.existencia):''}
const _tablasExcel={};
function tablaExcel(id,filas,cols){_tablasExcel[id]={filas:filas||[],cols,filtros:{},orden:null};
 pintarTablaExcelId(id)}
function pintarTablaExcelId(id){const el=$(id);if(!el)return;const T=_tablasExcel[id];
 const titulo=c=>c[1].replace(' centavos',' $'),celda=(f,c)=>c[0].endsWith('_centavos')?((f[c[0]]||0)/100).toFixed(2):(f[c[0]]??'');
 el.innerHTML='<p><small>'+T.filas.length+' registros · toca un encabezado para filtrar u ordenar</small></p><table><tr>'+
  T.cols.map(c=>'<th>'+esc(titulo(c))+'</th>').join('')+'</tr>'+
  T.filas.map(f=>'<tr>'+T.cols.map(c=>'<td>'+esc(celda(f,c))+'</td>').join('')+'</tr>').join('')+'</table>'}
function calcMargen(){const precio=parseFloat(val('np-precio')),costo=parseFloat(val('np-costo'));
 if($('np-margen'))$('np-margen').value=(precio>0&&!isNaN(costo))?((precio-costo)/precio*100).toFixed(1)+'%':''}
function jalarClienteFactura(){const n=parseInt(val('fac-cliente'));if(!n||!E)return;
 const c=(E.clientes||[]).find(x=>x.id===n||x.folio===('CLI-'+String(n).padStart(4,'0')));
 if(!c)return;
 if($('fac-cliente-nombre'))$('fac-cliente-nombre').value=c.nombre||'';
 if($('fac-rfc'))$('fac-rfc').value=c.rfc||'';
 if($('fac-razon'))$('fac-razon').value=c.nombre||'';
 if($('fac-email'))$('fac-email').value=c.email||''}
function pintarCuenta(){let t=0,n=0,html='';for(const[id,c]of Object.entries(cuenta)){const p=E.productos.find(x=>x.id==id);
 const pf=(p.precio_final_centavos??p.precio_centavos);
 t+=c*pf;n+=c;html+=`<p style="display:flex;align-items:center;gap:6px;margin:6px 0;white-space:nowrap;overflow:hidden">
 <button style="width:26px;height:26px;padding:0;font-size:15px" onclick="cambiarCant(${id},-1)">−</button><b style="min-width:22px;text-align:center">${c}</b><button style="width:26px;height:26px;padding:0;font-size:15px" onclick="cambiarCant(${id},1)">+</button>
 <span style="flex:1;overflow:hidden;text-overflow:ellipsis">× ${p.nombre} = ${pesos(c*pf)}${p.descuento_pct?` <small>(-${p.descuento_pct}% por caducar, lista ${pesos(c*p.precio_centavos)})</small>`:''}</span>
 <button style="padding:4px 10px;font-size:13px" onclick="quitar(${id})">Quitar</button></p>`}
 $('cuenta').innerHTML=html||'<p>Escanea el primer producto para empezar.</p>';
 $('total').textContent=pesos(t);if($('suma-productos'))$('suma-productos').textContent=n;
 validarCobro()}
function quitar(id){delete cuenta[id];pintarCuenta();pintarProductos()}
function existenciaDe(id){const p=E.productos.find(x=>x.id==id);return p?Number(p.existencia||0):0}
function puedeAgregar(id,cant){const enCuenta=cuenta[id]||0;const exist=existenciaDe(id);
 if(enCuenta+cant>exist){const p=E.productos.find(x=>x.id==id);
  toast('Sin existencias suficientes de '+(p?p.nombre:'ese producto')+': hay '+exist+' y ya llevas '+enCuenta+' en la cuenta');
  return false}
 return true}
function cambiarCant(id,d){if(d>0&&!puedeAgregar(id,d))return;cuenta[id]=(cuenta[id]||0)+d;if(cuenta[id]<=0)delete cuenta[id];pintarCuenta();pintarProductos()}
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
 const cambio=recibido-(d.total_centavos/100);
 $('gracias-cambio').innerHTML='<h2>Cambio a devolver: '+
  pesos(Math.round(Math.max(cambio,0)*100))+'</h2>';
 $('gracias-titulo').style.display='block';$('btn-continuar-venta').style.display='inline-block';
 $('gracias-folio').textContent='Folio '+d.folio+' · Total '+pesos(d.total_centavos);
 cuenta={};pintarCuenta();window._ventaBloqueada=true;
 ['buscar','entrada-cantidad','efectivo-recibido','btn-efectivo'].forEach(id=>{if($(id))$(id).disabled=true});
 $('productos').innerHTML='<p>Venta cerrada. Presiona Continuar para la siguiente captura.</p>';
 $('efectivo-recibido').value='';$('buscar').value='';$('entrada-cantidad').value=1;
 pintarProductos();$('buscar').focus();await cargar();
 }
function agregar(id){if(window._ventaBloqueada){toast('Presiona Continuar para la siguiente venta');return}if(!puedeAgregar(id,1))return;cuenta[id]=(cuenta[id]||0)+1;pintarCuenta()}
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
   `<div class="sugerencia"><div class="sugerencia-info">
     <b>${esc(x.nombre)}</b><br><small>${esc(x.sku)} · ${pesos(x.precio_centavos)} ·
     Existencias: <b class="${(x.existencia-(cuenta[x.id]||0))>0?'existencia-ok':'existencia-cero'}">${x.existencia-(cuenta[x.id]||0)}</b>${cuenta[x.id]?' (en cuenta: '+cuenta[x.id]+')':''}</small></div>
    <button class="btn-agregar" onclick="agregarConCantidad(${x.id})">Agregar</button></div>`:
   `<div class="sugerencia"><div class="sugerencia-info">${esc(x.codigo)} · ${esc(x.nombre)}
    <br><small>(INACTIVO en tu tienda: dar de alta en Altas antes de vender)</small></div></div>`).join('')
  :'<p>Sin sugerencias. Revisa la captura o da de alta el producto.</p>'},180)}
async function escanear(){const q=$('buscar').value.trim();if(!q)return;
 const cant=cantidadValida();if(cant===null)return;
 const p=E.productos.find(x=>(x.codigo_barras||'')===q||(x.sku||'').toLowerCase()===q.toLowerCase());
 if(p){if(!puedeAgregar(p.id,cant))return;cuenta[p.id]=(cuenta[p.id]||0)+cant;pintarCuenta();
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
function cantidadValida(){const txt=val('entrada-cantidad').trim();
 let c=txt===''?1:parseFloat(txt);
 if(!isFinite(c)||c<=0){alert('Candado: la cantidad debe ser mayor que cero.');return null}
 if(c>1000){alert('Candado: máximo 1000 piezas por captura.');return null}
 if(c>10&&!confirm('Vas a registrar '+c+' piezas. ¿Es correcto?'))return null;return c}
function agregarConCantidad(id){const cant=cantidadValida();if(cant===null)return;
 if(!puedeAgregar(id,cant))return;
 cuenta[id]=(cuenta[id]||0)+cant;pintarCuenta();$('entrada-cantidad').value=1;
 $('buscar').value='';pintarProductos();$('buscar').focus()}

function val(id){const e=$(id);return e?e.value:''}
let post=async function(ruta,datos,msg,pantalla){let d;
 try{const r=await fetch(ruta,{method:'POST',headers:{'Content-Type':'application/json'},
   body:JSON.stringify(datos||{})});
  d=await r.json().catch(()=>({error:'Respuesta no válida del servidor'}));
  if(!r.ok||d.error){toast(d.error||'No se pudo guardar');return d}
 }catch(e){toast('No se confirmó si guardó: revisa la tabla antes de repetir la captura para no duplicar. Si el ERP no responde, cierra la terminal anterior, corre py app.py y recarga con Ctrl+F5.');
  return{error:String(e)}}
 if(msg)toast(msg+(d.folio?' · Folio '+d.folio:''));
 try{await cargar();if(pantalla)ir(pantalla)}
 catch(e){toast('Sí guardó'+(d.folio?' · Folio '+d.folio:'')+', pero la pantalla no se refrescó. No repitas la captura; recarga con Ctrl+F5.')}
 return d}
function altaClienteTodo(){post('/api/cliente',{nombre:val('a-cli-nombre'),telefono:val('a-cli-tel'),email:val('a-cli-email'),rfc:val('a-cli-rfc'),limite_credito:val('a-cli-limite')},'Cliente guardado')}
function altaProveedorTodo(){post('/api/proveedor',{nombre:val('a-prov-nombre'),tipo:val('a-prov-tipo'),contacto:val('a-prov-contacto'),telefono:val('a-prov-tel'),email:val('a-prov-email'),rfc:val('a-prov-rfc'),dias_credito:val('a-prov-credito'),dias_surte:val('a-prov-dias-surte'),frecuencia_surtido:val('a-prov-frecuencia')},'Proveedor guardado')}
function altaProductoTodo(){post('/api/producto',{nombre:val('a-prod-nombre'),precio:val('a-prod-precio'),costo:val('a-prod-costo'),codigo_barras:val('a-prod-codigo'),categoria:val('a-prod-categoria'),marca:val('a-prod-marca'),unidad_medida:val('a-prod-unidad'),presentacion:val('a-prod-presentacion'),vigencia_dias:val('a-prod-vigencia'),proveedor_id:val('a-prod-proveedor')||null,existencia:val('a-prod-existencia')},'Producto guardado')}
function altaAlmacenTodo(){post('/api/almacen',{nombre:val('a-loc-nombre')},'Localidad guardada')}
function altaProducto(){post('/api/producto',{nombre:val('np-nombre'),concepto:val('np-concepto'),precio:val('np-precio'),costo:val('np-costo'),proveedor_id:val('np-proveedor')||null,lead_time_dias:val('np-lead'),codigo_barras:val('np-codigo'),existencia:val('np-existencia')},'Producto guardado','inventario')}
function ajustar(){post('/api/ajuste',{producto_id:+val('aj-producto'),existencia_real:val('aj-existencia'),pin_gerente:val('aj-pin'),motivo:val('aj-motivo')},'Conteo guardado','inventario')}
let _lineasOC=[];
function agregarLineaOC(){const id=+val('co-producto'),cant=parseFloat(val('co-cantidad'))||0,
 precio=parseFloat(val('co-costo'))||0,desc=parseFloat(val('oc-desc-linea'))||0;
 const prod=E.productos.find(x=>x.id===id);
 if(!prod||cant<=0){toast('Elige producto y cantidad mayor que cero');return}
 _lineasOC.push({producto_id:id,nombre:prod.nombre,sku:prod.sku,cantidad:cant,precio,desc});
 pintarDetalleOC()}
function quitarLineaOC(i){_lineasOC.splice(i,1);pintarDetalleOC()}
function pintarDetalleOC(){const el=$('oc-detalle');if(!el)return;
 const total=_lineasOC.reduce((a,l)=>a+l.cantidad*l.precio,0);
 if($('oc-total-neto'))$('oc-total-neto').value=total.toFixed(2);
 el.innerHTML='<table><tr><th>Cantidad</th><th>Item Proveedor / NP</th><th>Descripción</th>'+
  '<th>Costo Unit $</th><th>Importe $</th><th></th></tr>'+
  _lineasOC.map((l,i)=>'<tr><td>'+l.cantidad+'</td><td>'+esc(l.sku)+'</td><td>'+
   esc(l.nombre)+'</td><td>'+l.precio.toFixed(2)+'</td><td>'+
   (l.cantidad*l.precio).toFixed(2)+'</td><td><button onclick="quitarLineaOC('+i+
   ')">Quitar</button></td></tr>').join('')+'</table>'}
function cancelarOC(){_lineasOC=[];pintarDetalleOC();volverAtras()}
async function aceptarOC(){if(!_lineasOC.length){toast('Agrega al menos un renglón al detalle');return}
 const recibida=$('oc-estado').value==='Recibida';
 for(const l of _lineasOC){
  await post(recibida?'/api/compra':'/api/orden-compra',
   {proveedor_id:+val('co-proveedor'),producto_id:l.producto_id,
    cantidad:l.cantidad,costo:l.precio*(1-l.desc/100)},
   recibida?'Compra recibida':'Orden de compra creada')}
 _lineasOC=[];pintarDetalleOC();await cargar()}

function registrarCompra(){post('/api/compra',{proveedor_id:+val('co-proveedor'),producto_id:+val('co-producto'),cantidad:val('co-cantidad'),costo:val('co-costo')},'Compra recibida','compras')}
function crearOrden(){post('/api/orden-compra',{proveedor_id:+val('co-proveedor'),producto_id:+val('co-producto'),cantidad:val('co-cantidad'),costo:val('co-costo')},'Orden de compra creada','compras')}
function altaProveedor(){post('/api/proveedor',{nombre:val('npr-nombre'),telefono:val('npr-telefono'),dias_credito:val('npr-credito')},'Proveedor guardado','compras')}
function altaProveedor2(){post('/api/proveedor',{nombre:val('npr2-nombre'),razon_comercial:val('npr2-comercial'),rfc:val('npr2-rfc'),domicilio_fiscal:val('npr2-domfiscal'),domicilio_fisico:val('npr2-domfisico'),vendedor:val('npr2-vendedor'),telefono:val('npr2-telefono'),email:val('npr2-email'),pdf_fiscal_anexado:$('npr2-pdf').checked,dias_credito:val('npr2-credito')},'Proveedor guardado','proveedores')}
function altaCliente2(){const oblig=[['nc2-nombre','Nombre'],['nc2-paterno','Apellido paterno'],
 ['nc2-materno','Apellido materno'],['nc2-dirfisica','Dirección física'],['nc2-cp','Código postal'],
 ['nc2-telefono','Teléfono celular'],['nc2-email','Correo'],['nc2-limite','Límite de crédito']];
 const faltan=oblig.filter(([id])=>!val(id).trim()).map(([,n])=>n);
 if(faltan.length){toast('Faltan campos obligatorios: '+faltan.join(', '));return}
 post('/api/cliente',{nombre:val('nc2-nombre'),apellido_paterno:val('nc2-paterno'),apellido_materno:val('nc2-materno'),direccion_fiscal:val('nc2-dirfiscal'),direccion_fisica:val('nc2-dirfisica'),codigo_postal:val('nc2-cp'),telefono:val('nc2-telefono'),email:val('nc2-email'),rfc:val('nc2-rfc'),notas:val('nc2-notas'),limite_credito:val('nc2-limite')},'Cliente guardado')}
function altaAlmacen(){post('/api/almacen',{nombre:val('al-nombre')},'Localidad guardada','almacen')}
function sugerenciasCaptura(tipo){const q=val(tipo+'-buscar').toLowerCase();
 const el=$(tipo+'-sugerencias');if(!el)return;
 if(!q){el.innerHTML='Escanea un código o escribe para ver sugerencias.';return}
 const filas=E.productos.filter(x=>x.nombre.toLowerCase().includes(q)||
  String(x.sku).toLowerCase().includes(q)).slice(0,8);
 el.innerHTML=filas.length?filas.map(x=>'<div class="sugerencia"><div><b>'+esc(x.nombre)+
  '</b><br><small>'+esc(x.sku)+' · '+pesos(x.precio_centavos)+' · Existencias: '+
  x.existencia+'</small></div><button class="grande chico" onclick="agregarCaptura(\''+
  tipo+'\','+x.id+')">Agregar</button></div>').join(''):'Sin coincidencias.'}
function escanearCaptura(tipo){const q=val(tipo+'-buscar').trim().toLowerCase();
 const x=E.productos.find(p=>String(p.sku).toLowerCase()===q)||
  E.productos.find(p=>p.nombre.toLowerCase().includes(q));
 if(!x){toast('Producto no encontrado');return}agregarCaptura(tipo,x.id);
 $(tipo+'-buscar').value='';sugerenciasCaptura(tipo)}
function agregarCaptura(tipo,id){const prod=E.productos.find(x=>x.id===id);if(!prod)return;
 if(tipo==='pe'){const cant=parseFloat(val('pe-cantidad'))||1;
  const ya=_lineasPedido.filter(l=>l.producto_id===id).reduce((a,l)=>a+l.cantidad,0);
  if(ya+cant>prod.existencia){toast('Solo hay '+prod.existencia+' en existencia');return}
  _lineasPedido.push({producto_id:id,nombre:prod.nombre,sku:prod.sku,cantidad:cant,
   precio:(prod.precio_centavos||0)/100});pintarPedido()}
 else{const cant=parseFloat(val('co-cantidad'))||1;
  const costo=parseFloat(val('co-costo'))||((prod.costo_centavos||0)/100);
  _lineasOC.push({producto_id:id,nombre:prod.nombre,sku:prod.sku,cantidad:cant,
   precio:costo,desc:0});pintarDetalleOC()}}

function buscarClientePedido(){const q=val('pe-cliente-buscar').toLowerCase();
 const filas=E.clientes.filter(c=>!q||c.nombre.toLowerCase().includes(q)||
  String(c.folio).toLowerCase().includes(q)||String(c.id)===q);
 $('pe-cliente').innerHTML=filas.map(c=>'<option value="'+c.id+'">'+esc(c.folio)+' · '+
  esc(c.nombre)+' · '+esc(c.telefono||'')+'</option>').join('');
 infoClientePedido()}
function infoClientePedido(){const c=E.clientes.find(x=>x.id===+val('pe-cliente'));
 $('pe-cliente-info').innerHTML=c?'<p><b>'+esc(c.folio)+' '+esc(c.nombre)+'</b> · '+
  esc(c.telefono||'')+' · '+esc(c.email||'')+' · Límite '+pesos(c.limite_credito_centavos)+
  ' · Gastado mes '+pesos(c.gasto_mes_centavos||0)+'</p>':'<p>Sin cliente seleccionado.</p>'}
function buscarRepartidor(){const q=val('pe-repartidor-buscar').toLowerCase();
 const filas=(E.repartidores||[]).filter(r=>!q||r.nombre.toLowerCase().includes(q)||
  String(r.folio).toLowerCase().includes(q)||String(r.id)===q);
 $('pe-repartidor').innerHTML=filas.map(r=>'<option value="'+r.id+'">'+esc(r.folio)+' · '+
  esc(r.nombre)+'</option>').join('');infoRepartidor()}
function repartidorTrabajaHoy(r){const dias=['DOM','LUN','MAR','MIE','JUE','VIE','SAB'];
 return (r.dias_trabaja||'').split(',').includes(dias[new Date().getDay()])}
function infoRepartidor(){const r=(E.repartidores||[]).find(x=>x.id===+val('pe-repartidor'));
 $('pe-repartidor-info').innerHTML=r?'<p><b>'+esc(r.folio)+' '+esc(r.nombre)+'</b> · '+
  esc(r.direccion||'')+' · Días: '+esc(r.dias_trabaja)+' · Horario: '+esc(r.horario)+
  (repartidorTrabajaHoy(r)?' · <b>Hoy sí trabaja</b>':' · <b>Hoy NO trabaja, elige otro</b>')+'</p>':''}
function exportarReporteCSV(){const T=_tablaActual;if(!T.filas.length){toast('No hay datos para extraer');return}
 const csv=[T.cols.map(c=>c[1]).join(',')].concat(T.filas.map(f=>
  T.cols.map(c=>'"'+String(f[c[0]]??'').replace(/"/g,'""')+'"').join(','))).join('\n');
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));
 a.download='reporte-erp.csv';a.click();URL.revokeObjectURL(a.href)}
function graficaBarras(titulo,ejeX,ejeY,filas){const max=Math.max(1,...filas.map(f=>Math.abs(f.valor)));
 return '<h3>'+esc(titulo)+'</h3><p><small>Eje X: '+esc(ejeX)+' · Eje Y: '+esc(ejeY)+'</small></p>'+
  filas.map(f=>'<div class="barra-fila"><span>'+esc(f.etiqueta)+'</span><div class="barra'+
   (f.valor<0?' neg':'')+'" style="width:'+Math.max(2,Math.abs(f.valor)/max*50)+
   '%"></div><b>'+esc(f.texto)+'</b></div>').join('')}
function radarMargen(){const filas=[...(E.margen||[])].filter(m=>m.margen_pesos>0)
  .sort((a,b)=>b.margen_pesos-a.margen_pesos).slice(0,6);
 if(!filas.length)return '<h3>Radar margen y venta</h3><p>Sin datos.</p>';
 const maxM=Math.max(...filas.map(f=>f.margen_pesos)),maxU=Math.max(...filas.map(f=>f.unidades_vendidas));
 const punto=(i,radio)=>{const a=-Math.PI/2+i*2*Math.PI/filas.length;
  return (160+radio*Math.cos(a)).toFixed(1)+','+(160+radio*Math.sin(a)).toFixed(1)};
 const pol=clave=>filas.map((f,i)=>punto(i,120*f[clave]/(clave==='margen_pesos'?maxM:maxU))).join(' ');
 return '<h3>Radar · mejor margen y venta por producto</h3><p><small>Magenta: dinero ganado · '+
  'Cian: unidades vendidas · cada punta es un producto</small></p>'+
  '<svg width="340" height="340" viewBox="0 0 320 320">'+
  '<polygon points="'+pol('margen_pesos')+'" fill="rgba(255,46,166,.35)" stroke="#ff2ea6" stroke-width="2"/>'+
  '<polygon points="'+pol('unidades_vendidas')+'" fill="rgba(0,229,255,.25)" stroke="#00e5ff" stroke-width="2"/>'+
  filas.map((f,i)=>{const [x,y]=punto(i,145).split(',');
   return '<text x="'+x+'" y="'+y+'" fill="#e8fbff" font-size="10" text-anchor="middle">'+
    esc(f.nombre.slice(0,18))+'</text>'}).join('')+'</svg>'+
  filas.map(f=>'<p>'+esc(f.nombre)+' · margen '+pesos(Math.round(f.margen_pesos*100))+
   ' · '+f.unidades_vendidas+' unidades</p>').join('')}
let _periodoVentas='mes';
function estadisticasVentasDia2(){ir('tabla');
 $('tabla-titulo').textContent='Ventas del día · eficiencia de la tienda';
 const b=document.querySelector('#pantalla-tabla .grande');if(b)b.style.display='none';
 $('tabla-volver').onclick=()=>abrirSeccion('ventas');
 const dias={'dia':1,'semana':7,'mes':30,'trimestre':90,'anio':365}[_periodoVentas];
 const corte=window._fechaInicial?new Date(window._fechaInicial):new Date(Date.now()-dias*864e5);
 const fin=window._fechaFinal?new Date(window._fechaFinal+'T23:59:59'):new Date();
 const ventas=(E.ventas_todas||[]).filter(v=>{const f=new Date(v.creado_en.replace(' ','T'));
  return f>=corte&&f<=fin});
 const porHora={},porDia={};
 ventas.forEach(v=>{const f=new Date(v.creado_en.replace(' ','T'));
  const h=f.getHours();porHora[h]=(porHora[h]||0)+v.total_centavos;
  const d=f.toISOString().slice(0,10);porDia[d]=(porDia[d]||0)+v.total_centavos});

 const pedidosHora={},diaSemana={},turno={Matutino:0,Vespertino:0};
 const nombresDia=['Domingo','Lunes','Martes','Miércoles','Jueves','Viernes','Sábado'];
 ventas.forEach(v=>{const f=new Date(v.creado_en.replace(' ','T'));
  pedidosHora[f.getHours()]=(pedidosHora[f.getHours()]||0)+1;
  diaSemana[nombresDia[f.getDay()]]=(diaSemana[nombresDia[f.getDay()]]||0)+v.total_centavos;
  turno[f.getHours()<15?'Matutino':'Vespertino']+=v.total_centavos});
 const ordenDias=['Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo'];
 const util=(E.ventas_tendencia||[]).reduce((a,d)=>a+(d.utilidad_centavos||0),0);
 const mvp=[...(E.margen||[])].sort((a,b)=>b.unidades_vendidas-a.unidades_vendidas)[0];
 $('tabla-excel').innerHTML='<label>Fecha inicial <input type="date" value="'+(window._fechaInicial||'')+
  '" onchange="window._fechaInicial=this.value;estadisticasVentasDia2()"></label>'+
  '<label>Fecha final <input type="date" value="'+(window._fechaFinal||'')+
  '" onchange="window._fechaFinal=this.value;estadisticasVentasDia2()"></label>'+
  '<label>Periodo <select onchange="_periodoVentas=this.value;window._fechaInicial=window._fechaFinal=null;estadisticasVentasDia2()">'+
  ['dia','semana','mes','trimestre','anio'].map(x=>'<option '+(x===_periodoVentas?'selected':'')+
   ' value="'+x+'">'+x+'</option>').join('')+'</select></label>'+
  '<p><b>Ventas del periodo:</b> '+pesos(ventas.reduce((a,v)=>a+v.total_centavos,0))+
  ' · <b>Tickets:</b> '+ventas.length+' · <b>Utilidad 14 días:</b> '+pesos(util)+
  (util>=0?' · vas ganando':' · vas perdiendo')+'</p>'+
  (mvp?'<p><b>Producto MVP:</b> '+esc(mvp.nombre)+' · '+mvp.unidades_vendidas+' unidades</p>':'')+
  graficaSVG('Horas de mayor venta','Hora del día','Ventas $',[{nombre:'Ventas',color:'#00e5ff',valores:Object.entries(porHora).sort().map(([,v])=>v/100)}],Object.entries(porHora).sort().map(([h])=>h+':00'))+
  graficaSVG('Tendencia de ventas','Fecha','Ventas $',[{nombre:'Ventas',color:'#ff2ea6',valores:Object.entries(porDia).sort().slice(-14).map(([,v])=>v/100)}],Object.entries(porDia).sort().slice(-14).map(([d])=>d))+
  panelMinitabVentas(ventas)+graficaSVG('Cantidad de pedidos por hora','Hora del día','Pedidos',
   [{nombre:'Pedidos',color:'#7ab648',valores:Object.entries(pedidosHora).sort().map(([,v])=>v)}],
   Object.entries(pedidosHora).sort().map(([h])=>h+':00'))+
  graficaSVG('Comparativa días de la semana','Día','Ventas $',
   [{nombre:'Ventas',color:'#0058e6',valores:ordenDias.map(d=>(diaSemana[d]||0)/100)}],ordenDias)+
  graficaSVG('Comparativa por turno','Turno','Ventas $',
   [{nombre:'Matutino',color:'#f59e0b',valores:[turno.Matutino/100,0]},
    {nombre:'Vespertino',color:'#6b4f1d',valores:[0,turno.Vespertino/100]}],
   ['Matutino','Vespertino'])+
  radarSVG()+'<h3>Movimientos por turno</h3><div id="turno-tabla"></div>'+
  '<h3>Detalle extraíble de ventas · consulta y extracción en la misma tabla</h3><div id="ventas-dia-tabla"></div>';
 tablaExcel('turno-tabla',(E.movimientos_turno||[]).map(m=>({turno:m.turno,hora:m.hora+':00',
   tickets:m.tickets,ventas:pesos(m.ventas_centavos)})),
  [['turno','Turno'],['hora','Hora'],['tickets','Tickets'],['ventas','Ventas $']]);
 _tablaActual={filas:E.detalle_ventas||[],cols:[['estado','Estado'],['fecha','Fecha'],
  ['hora','Hora'],['fecha_hora','Fecha y hora'],['fila','Fila'],['id_sku','ID SKU'],
  ['descripcion_sku','Descripción SKU'],['cantidad','Cantidad'],
  ['precio_venta_centavos','Precio de venta $'],['id_cliente','ID cliente'],
  ['descuento_pct','% Descuento'],['efectivo_recibido_centavos','Efectivo recibido $'],
  ['costo_centavos','Costo $'],['margen_centavos','Margen $'],['folio','Folio']]};
 tablaExcel('ventas-dia-tabla',_tablaActual.filas,_tablaActual.cols)}
function historialCliente(id){const c=E.clientes.find(x=>x.id===id);if(!c)return;ir('tabla');
 $('tabla-titulo').textContent='Historial · '+c.nombre;
 $('tabla-volver').onclick=volverAtras;
 const ventas=(E.ventas_todas||[]).filter(v=>v.cliente_id===id);
 const productos=(E.detalle_producto||[]).filter(d=>ventas.some(v=>v.folio===d.folio));
 $('tabla-excel').innerHTML='<p><b>'+esc(c.folio)+' '+esc(c.nombre)+'</b> · '+esc(c.telefono||'')+
  ' · '+esc(c.email||'')+'</p><p>Gastado semana '+pesos(c.gasto_semana_centavos||0)+
  ' · mes '+pesos(c.gasto_mes_centavos||0)+' · año '+pesos(c.gasto_anio_centavos||0)+
  ' · Límite '+pesos(c.limite_credito_centavos)+'</p>'+
  graficaBarras('Tendencia de compra del cliente','Fecha','Compra $',
   ventas.slice(-14).map(v=>({etiqueta:String(v.creado_en).slice(0,10),valor:v.total_centavos,
    texto:pesos(v.total_centavos)})))+'<div id="hist-tabla"></div>';
 tablaExcel('hist-tabla',productos.map(d=>({folio:d.folio,fecha:d.creado_en,producto:d.nombre,
   cantidad:d.cantidad,margen:pesos(d.margen_centavos)})),
  [['folio','Folio'],['fecha','Fecha'],['producto','Producto'],['cantidad','Cantidad'],['margen','Margen $']])}

function graficaSVG(titulo,ejeX,ejeY,series,etiquetas){
 const W=760,H=340,izq=70,abajo=50,arriba=30,ancho=W-izq-20,alto=H-arriba-abajo;
 const max=Math.max(1,...etiquetas.map((_,i)=>series.reduce((a,s)=>a+Math.max(0,s.valores[i]||0),0)));
 const paso=Math.pow(10,Math.floor(Math.log10(max)));
 const tope=Math.ceil(max/paso)*paso;
 let svg='<h3>'+esc(titulo)+'</h3><p><small>Eje X: '+esc(ejeX)+' · Eje Y: '+esc(ejeY)+
  '</small></p><p>'+series.map(s=>'<span style="color:'+s.color+'">■ '+esc(s.nombre)+'</span>').join(' · ')+'</p>';
 svg+='<svg width="100%" viewBox="0 0 '+W+' '+H+'" style="background:rgba(20,0,43,.6)">';
 for(let i=0;i<=5;i++){const y=arriba+alto-alto*i/5,valor=tope*i/5;
  svg+='<line x1="'+izq+'" y1="'+y+'" x2="'+(W-20)+'" y2="'+y+'" stroke="#555" stroke-dasharray="3 3"/>'+
   '<text x="'+(izq-6)+'" y="'+(y+4)+'" fill="#e8fbff" font-size="11" text-anchor="end">'+
   Math.round(valor).toLocaleString('es-MX')+'</text>'}
 const bw=ancho/Math.max(1,etiquetas.length);
 etiquetas.forEach((e,i)=>{let acumulado=0;
  series.forEach(s=>{const v=Math.max(0,s.valores[i]||0),h=alto*v/tope;
   const y=arriba+alto-acumulado-h;
   svg+='<rect x="'+(izq+i*bw+4)+'" y="'+y+'" width="'+Math.max(6,bw-8)+'" height="'+h+
    '" fill="'+s.color+'"><title>'+esc(e)+' · '+esc(s.nombre)+': '+v.toLocaleString('es-MX')+'</title></rect>';
   acumulado+=h});
  svg+='<text x="'+(izq+i*bw+bw/2)+'" y="'+(H-28)+'" fill="#e8fbff" font-size="10" text-anchor="middle">'+
   esc(String(e).slice(0,12))+'</text>'});
 svg+='<line x1="'+izq+'" y1="'+arriba+'" x2="'+izq+'" y2="'+(arriba+alto)+'" stroke="#00e5ff"/>'+
  '<line x1="'+izq+'" y1="'+(arriba+alto)+'" x2="'+(W-20)+'" y2="'+(arriba+alto)+'" stroke="#00e5ff"/></svg>';
 return svg}
function radarSVG(){const filas=[...(E.margen||[])].filter(m=>m.margen_pesos>0)
  .sort((a,b)=>b.margen_pesos-a.margen_pesos).slice(0,6);
 if(!filas.length)return '<h3>Radar margen y venta</h3><p>Sin datos.</p>';
 const maxM=Math.max(...filas.map(f=>f.margen_pesos)),maxU=Math.max(...filas.map(f=>f.unidades_vendidas));
 const punto=(i,radio)=>{const a=-Math.PI/2+i*2*Math.PI/filas.length;
  return [180+radio*Math.cos(a),180+radio*Math.sin(a)]};
 const pol=clave=>filas.map((f,i)=>punto(i,130*f[clave]/(clave==='margen_pesos'?maxM:maxU)).join(',')).join(' ');
 let svg='<h3>Radar · mejor margen y venta por producto</h3><p><small>Centro = 0 · anillos = 25, 50, 75 y 100% del máximo · '+
  '<span style="color:#ff2ea6">■ dinero ganado</span> · <span style="color:#00e5ff">■ unidades vendidas</span></small></p>'+
  '<svg width="380" height="380" viewBox="0 0 360 360" style="background:rgba(20,0,43,.6)">';
 [0.25,0.5,0.75,1].forEach(r=>{svg+='<polygon points="'+filas.map((_,i)=>punto(i,130*r).join(',')).join(' ')+
  '" fill="none" stroke="#666" stroke-dasharray="3 3"/>'});
 filas.forEach((f,i)=>{const [x,y]=punto(i,130);
  svg+='<line x1="180" y1="180" x2="'+x+'" y2="'+y+'" stroke="#888"/>';
  const [tx,ty]=punto(i,152);
  svg+='<text x="'+tx+'" y="'+ty+'" fill="#e8fbff" font-size="10" text-anchor="middle">'+
   esc(f.nombre.slice(0,20))+'</text>'});
 svg+='<circle cx="180" cy="180" r="3" fill="#fff"/>';
 svg+='<polygon points="'+pol('margen_pesos')+'" fill="rgba(255,46,166,.35)" stroke="#ff2ea6" stroke-width="2"/>';
 svg+='<polygon points="'+pol('unidades_vendidas')+'" fill="rgba(0,229,255,.25)" stroke="#00e5ff" stroke-width="2"/></svg>';
 return svg+filas.map(f=>'<p>'+esc(f.nombre)+' · margen '+pesos(Math.round(f.margen_pesos*100))+
  ' · '+f.unidades_vendidas+' unidades</p>').join('')}

function estadisticasCompras(){ir('tabla');
 $('tabla-titulo').textContent='Compras · eficiencia y proveedores';
 const b=document.querySelector('#pantalla-tabla .grande');if(b)b.style.display='none';
 $('tabla-volver').onclick=()=>abrirSeccion('proveedores');
 const filas=E.detalle_compras||[];
 const porProveedor={},porDia={};
 filas.forEach(f=>{const importe=f.cantidad*f.costo_centavos;
  porProveedor[f.proveedor]=(porProveedor[f.proveedor]||0)+importe;
  porDia[f.fecha]=(porDia[f.fecha]||0)+importe});
 $('tabla-excel').innerHTML='<p><b>Compras registradas:</b> '+filas.length+
  ' renglones · <b>Total comprado:</b> '+
  pesos(filas.reduce((a,f)=>a+f.cantidad*f.costo_centavos,0))+'</p>'+
  graficaSVG('Compras por proveedor','Proveedor','Compras $',
   [{nombre:'Compras',color:'#00e5ff',
     valores:Object.entries(porProveedor).sort((a,b)=>b[1]-a[1]).slice(0,10).map(([,v])=>v/100)}],
   Object.entries(porProveedor).sort((a,b)=>b[1]-a[1]).slice(0,10).map(([k])=>k))+
  graficaSVG('Tendencia de compras','Fecha','Compras $',
   [{nombre:'Compras',color:'#ff2ea6',
     valores:Object.entries(porDia).sort().slice(-14).map(([,v])=>v/100)}],
   Object.entries(porDia).sort().slice(-14).map(([k])=>k))+
  '<h3>CRM proveedores</h3><div id="crm-prov-tabla"></div>'+
  '<h3>Detalle extraíble de compras</h3><div id="compras-detalle-tabla"></div>';
 tablaExcel('crm-prov-tabla',(E.crm_proveedores||[]).map(pr=>({folio:pr.folio,
   proveedor:pr.nombre,telefono:pr.telefono||'',tipo:pr.tipo||'',
   dias_surte:pr.dias_surte||'',frecuencia:pr.frecuencia_surtido||'',
   dias_credito:pr.dias_credito,compras:pr.compras,
   comprado:pesos(pr.comprado_centavos),ultima_compra:pr.ultima_compra||'',
   saldo_por_pagar:pesos(pr.saldo_centavos)})),
  [['folio','Folio'],['proveedor','Proveedor'],['telefono','Teléfono'],['tipo','Tipo'],
   ['dias_surte','Días que surte'],['frecuencia','Frecuencia'],['dias_credito','Días crédito'],
   ['compras','Compras'],['comprado','Comprado $'],['ultima_compra','Última compra'],
   ['saldo_por_pagar','Saldo por pagar $']]);
 _tablaActual={filas,cols:[['estado','Estado'],['fecha','Fecha'],['hora','Hora'],
  ['fila','Fila'],['id_sku','ID SKU'],['descripcion_sku','Descripción SKU'],
  ['cantidad','Cantidad'],['costo_centavos','Costo $'],['id_proveedor','ID proveedor'],
  ['proveedor','Proveedor'],['folio_compra','Folio compra']]};
 tablaExcel('compras-detalle-tabla',filas,_tablaActual.cols)}

function alternarSkin(){const orden=['cyberpunk','formal','aoe'];
 const i=orden.indexOf(document.body.dataset.skin);
 document.body.dataset.skin=orden[(i+1)%orden.length];
 localStorage.setItem('erp-skin',document.body.dataset.skin);
 toast('Skin '+({cyberpunk:'Cyberpunk',formal:'Formal Windows XP',aoe:'Age of Empires'}[document.body.dataset.skin]))}

async function salidaManual(){const prod=E.productos.find(x=>x.id===+val('sm-producto'));
 if(!prod)return;const cant=parseFloat(val('sm-cantidad'))||0;
 if(cant<=0||!val('sm-razon').trim()){toast('Cantidad y razón son obligatorias');return}
 const d=await post('/api/ajuste',{producto_id:prod.id,
  existencia_real:Math.max(0,prod.existencia-cant),pin_gerente:val('sm-pin'),
  motivo:'Salida manual: '+val('sm-razon')},'Salida registrada');
 if(d&&!d.error){$('sm-resultado').innerHTML='<p><b>Folio de movimiento:</b> '+
  new Date().toISOString()+' · '+esc(prod.nombre)+' · -'+cant+' · '+esc(val('sm-razon'))+'</p>';
  ['sm-cantidad','sm-razon','sm-pin'].forEach(id=>$(id).value='')}}

setInterval(async()=>{if(window._ventaBloqueada)return;
 try{const r=await fetch('/api/lector/cola');const d=await r.json();
  for(const codigo of d.codigos||[]){
   const prod=E.productos.find(x=>String(x.sku)===codigo)||
    E.productos.find(x=>String(x.codigo_barras||'')===codigo);
   if(prod)agregar(prod.id);else toast('Lector: código '+codigo+' no dado de alta')}
 }catch(e){}},2000);

function tipoCaptura(q){q=(q||'').trim();
 if(/^\d{8,14}$/.test(q))return 'Código de barras';
 if(/^NP-/i.test(q))return 'SKU / NP local';
 return 'Texto / nombre'}

function panelMinitabVentas(ventas){
 const totales=ventas.map(v=>v.total_centavos/100);
 const prom=totales.reduce((a,b)=>a+b,0)/(totales.length||1);
 const residuos=totales.map(x=>x-prom);
 const orden=residuos.map((y,i)=>[i+1,y]);
 const hist={};residuos.forEach(r=>{const b=Math.round(r/50)*50;hist[b]=(hist[b]||0)+1});
 const punto=(x,y,c)=>'<circle cx="'+x+'" cy="'+y+'" r="3" fill="'+(c||'#dc2626')+'"/>';
 const esc=(vals,w)=>{const mn=Math.min(...vals,0),mx=Math.max(...vals,1);
  return v=>20+(v-mn)/(mx-mn||1)*(w-40)};
 const ex=esc(residuos,300),ey=esc(residuos,180);
 const vsOrden=orden.map(([i,y])=>punto(20+i*(260/Math.max(orden.length,1)),200-ey(y))).join('');
 const vsAjuste=totales.map((x,i)=>punto(ex(residuos[i]),200-ey(residuos[i]))).join('');
 const normal=[...residuos].sort((a,b)=>a-b).map((r,i)=>punto(ex(r),190-i*(160/Math.max(residuos.length,1)),'#2563eb')).join('');
 const barras=Object.entries(hist).sort().map(([b,n],i)=>
  '<rect x="'+(30+i*45)+'" y="'+(190-n*18)+'" width="36" height="'+(n*18)+'" fill="#9ca3af" stroke="#111827"/>').join('');
 const marco=(titulo,contenido,ejex,ejey)=>'<div class="panel"><h3>'+titulo+'</h3>'+
  '<svg viewBox="0 0 300 220" style="background:#fff">'+contenido+
  '<text x="150" y="215" text-anchor="middle" font-size="11">'+ejex+'</text>'+
  '<text x="12" y="110" transform="rotate(-90 12 110)" text-anchor="middle" font-size="11">'+ejey+'</text></svg></div>';
 return '<h3>Panel estadístico tipo Minitab · Ventas</h3><div class="minitab">'+
  marco('Probabilidad normal',normal,'Residuo $','Porcentaje')+
  marco('Residuos vs ajuste',vsAjuste,'Valor ajustado $','Residuo $')+
  marco('Histograma',barras,'Residuo $','Frecuencia')+
  marco('Residuos vs orden',vsOrden,'Orden de observación','Residuo $')+'</div>'+
  '<p><b>Bueno:</b> puntos sobre la diagonal y residuos cerca de cero, ventas estables. '+
  '<b>Malo:</b> residuos lejos de cero o histograma cargado a un lado, días atípicos por revisar. '+
  '<b>Estándar:</b> promedio $'+prom.toFixed(2)+' por venta, la referencia contra la que se mide cada residuo.</p>'}

let _lineasPedido=[];
function agregarLineaPedido(){const id=+val('pe-producto'),cant=parseFloat(val('pe-cantidad'))||0;
 const prod=E.productos.find(x=>x.id===id);
 if(!prod||cant<=0){toast('Elige producto y cantidad mayor que cero');return}
 if(cant>prod.existencia){toast('Solo hay '+prod.existencia+' en existencia');return}
 _lineasPedido.push({producto_id:id,nombre:prod.nombre,sku:prod.sku,cantidad:cant,
  precio:(prod.precio_centavos||0)/100});pintarPedido()}
function quitarLineaPedido(i){_lineasPedido.splice(i,1);pintarPedido()}
function pintarPedido(){const el=$('pe-detalle');if(!el)return;
 const total=_lineasPedido.reduce((a,l)=>a+l.cantidad*l.precio,0);
 const pagara=parseFloat(val('pe-pagara'))||0;
 if($('pe-cambio'))$('pe-cambio').textContent='$'+(pagara?Math.max(0,pagara-total):0).toFixed(2);
 if($('pe-suma'))$('pe-suma').textContent=_lineasPedido.reduce((a,l)=>a+l.cantidad,0);
 if($('pe-total'))$('pe-total').textContent='$'+total.toFixed(2);
 el.innerHTML=_lineasPedido.length?_lineasPedido.map((l,i)=>'<p>'+l.cantidad+' x '+
  esc(l.nombre)+' · $'+(l.cantidad*l.precio).toFixed(2)+
  ' <button onclick="quitarLineaPedido('+i+')">Quitar</button></p>').join('')
  :'<p>Escanea el primer producto para empezar.</p>'}
function cancelarPedido(){_lineasPedido=[];pintarPedido();volverAtras()}
function barras(titulo,filas){const max=Math.max(1,...filas.map(f=>Math.abs(f.valor)));
 return '<h3>'+esc(titulo)+'</h3>'+filas.map(f=>'<div class="barra-fila"><span>'+esc(f.etiqueta)+
  '</span><div class="barra'+(f.valor<0?' neg':'')+'" style="width:'+
  Math.max(2,Math.abs(f.valor)/max*55)+'%"></div><b>'+esc(f.texto)+'</b></div>').join('')}
function estadisticasVentasDia(){ir('tabla');$('tabla-titulo').textContent='Ventas del día · ¿estoy ganando?';
 const btnAlta=document.querySelector('#pantalla-tabla .grande');if(btnAlta)btnAlta.style.display='none';
 $('tabla-volver').onclick=()=>abrirSeccion('ventas');
 const tend=[...(E.ventas_tendencia||[])].reverse();
 const util=tend.reduce((a,d)=>a+(d.utilidad_centavos||0),0);
 const mvp=[...(E.margen||[])].sort((a,b)=>b.unidades_vendidas-a.unidades_vendidas)[0];
 $('tabla-excel').innerHTML='<p><b>Utilidad últimos 14 días:</b> '+pesos(util)+
  (util>=0?' · vas ganando':' · vas perdiendo')+'</p>'+
  (mvp?'<p><b>Producto MVP:</b> '+esc(mvp.nombre)+' · '+mvp.unidades_vendidas+
   ' unidades · margen '+pesos(Math.round(mvp.margen_pesos*100))+'</p>':'')+
  barras('Horas de mayor venta',(E.ventas_hora||[]).map(h=>({etiqueta:h.hora+':00 h',
   valor:h.total_centavos,texto:pesos(h.total_centavos)+' · '+h.tickets+' tickets'})))+
  barras('Tendencia diaria de ventas',tend.map(d=>({etiqueta:d.dia,valor:d.total_centavos,
   texto:pesos(d.total_centavos)})))+
  barras('Utilidad diaria (verde gana, magenta pierde)',tend.map(d=>({etiqueta:d.dia,
   valor:d.utilidad_centavos,texto:pesos(d.utilidad_centavos)})))+
  '<h3>Tabla de ventas recientes</h3><div id="ventas-dia-tabla"></div>';
 tablaExcel('ventas-dia-tabla',E.ventas_recientes,
  [['folio','Folio'],['total_centavos','Total $'],['estado','Estado'],['creado_en','Fecha']])}
function consultarSKU(productoId,nombre){ir('tabla');
 $('tabla-titulo').textContent='Producto / SKU · '+nombre;
 const btnAlta=document.querySelector('#pantalla-tabla .grande');if(btnAlta)btnAlta.style.display='none';
 $('tabla-volver').onclick=()=>abrirSeccion('ventas');
 const filas=(E.detalle_producto||[]).filter(d=>d.producto_id===productoId);
 const perdida=filas.filter(d=>d.margen_centavos<0);
 $('tabla-excel').innerHTML='<p><b>Ventas del producto:</b> '+filas.length+
  ' · <b>Unidades:</b> '+filas.reduce((a,d)=>a+d.cantidad,0)+
  ' · <b>Margen total:</b> '+pesos(filas.reduce((a,d)=>a+d.margen_centavos,0))+
  ' · <b>Ventas a pérdida:</b> '+perdida.length+' (filtra Margen con signo menos)</p>'+
  '<div id="sku-tabla"></div>';
 tablaExcel('sku-tabla',filas.map(d=>({folio:d.folio,fecha:d.creado_en,cantidad:d.cantidad,
   precio:pesos(d.precio_centavos),costo:pesos(d.costo_centavos),margen:pesos(d.margen_centavos)})),
  [['folio','Folio'],['fecha','Fecha'],['cantidad','Cantidad'],['precio','Precio $'],
   ['costo','Costo $'],['margen','Margen $']])}
function tablaMargenes(){ir('tabla');
 $('tabla-titulo').textContent='Ventas, cotizaciones y márgenes · clic en el producto';
 const btnAlta=document.querySelector('#pantalla-tabla .grande');if(btnAlta)btnAlta.style.display='none';
 $('tabla-volver').onclick=()=>abrirSeccion('ventas');
 $('tabla-excel').innerHTML='<table><tr><th>NP / SKU</th><th>Producto</th><th>Unidades</th>'+
  '<th>Margen $</th><th>Margen %</th></tr>'+
  (E.margen||[]).map(m=>'<tr><td>'+esc(m.sku)+'</td><td><button class="grande chico sec" '+
   'onclick="consultarSKU('+m.producto_id+',\''+esc(m.nombre).replace(/'/g,"")+'\')">'+
   esc(m.nombre)+'</button></td><td>'+m.unidades_vendidas+'</td><td>'+
   pesos(Math.round(m.margen_pesos*100))+'</td><td>'+
   (m.margen_pct==null?'—':(m.margen_pct*100).toFixed(1)+'%')+'</td></tr>').join('')+'</table>'}

async function crearPedido(){if(!_lineasPedido.length){toast('Agrega al menos un producto al pedido');return}
 const rep=(E.repartidores||[]).find(x=>x.id===+val('pe-repartidor'));
 if(rep&&!repartidorTrabajaHoy(rep)){toast(rep.nombre+' hoy no trabaja ('+rep.dias_trabaja+'). Elige otro repartidor.');return}
 const notas=[val('pe-notas'),val('pe-repartidor')?'Repartidor: '+val('pe-repartidor'):'',
  val('pe-pagara')?'Pagará con $'+val('pe-pagara')+' · cambio $'+val('pe-cambio'):''].filter(Boolean).join(' · ');
 await post('/api/pedido',{cliente_id:val('pe-cliente')?+val('pe-cliente'):null,
  items:_lineasPedido.map(l=>({producto_id:l.producto_id,cantidad:l.cantidad})),
  fecha_promesa:new Date().toISOString().slice(0,10),notas},'Pedido guardado');
 _lineasPedido=[];['pe-buscar','pe-pagara','pe-notas','pe-cliente-buscar','pe-repartidor-buscar']
  .forEach(id=>{if($(id))$(id).value=''});
 if($('pe-sugerencias'))$('pe-sugerencias').innerHTML='Escanea un código o escribe para ver sugerencias.';
 pintarPedido();await cargar();buscarClientePedido();buscarRepartidor()}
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

function verAlta(n,directo){document.querySelector('#pantalla-altas .row').classList.toggle('oculto',!!directo);const sel=$('a-prod-proveedor');if(sel&&E.proveedores)sel.innerHTML='<option value="">Sin proveedor por ahora</option>'+E.proveedores.map(p=>`<option value="${p.id}">${p.nombre}</option>`).join('');document.querySelectorAll('.alta-panel').forEach(x=>x.classList.add('oculto'));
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
post=async function(ruta,datos,msg,pantalla){const r=await _postOriginal(ruta,datos,msg,pantalla);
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
function continuarVenta(){window._ventaBloqueada=false;
 ['buscar','entrada-cantidad','efectivo-recibido'].forEach(id=>{if($(id))$(id).disabled=false});
 $('gracias-cambio').innerHTML='<h3>Resultado del cobro</h3><p>Aquí verás el cambio a devolver y el folio al cobrar.</p>';$('gracias-titulo').style.display='none';$('gracias-folio').textContent='';$('btn-continuar-venta').style.display='none';$('buscar').focus()}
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

def pagina():
    scripts = ""
    for nombre in ("tablas.js", "bom.js"):
        with open(os.path.join(BASE, nombre), encoding="utf-8") as f:
            scripts += "<script>" + f.read() + "</script>"
    return HTML.replace("</body>", scripts + "</body>")

def en_transaccion(operacion, *args):
    con = db()
    try:
        with con:
            con.execute("BEGIN IMMEDIATE")
            return operacion(con, NEGOCIO, *args)
    finally:
        con.close()

COLA_LECTOR=[]
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        # Sin esto, un error interno corta la conexion y el navegador lo
        # reporta como si el ERP estuviera apagado.
        try:
            self._get()
        except Exception:
            try:
                self.send_json({"error": "Error interno del ERP; revisa la terminal"}, 500)
            except Exception:
                pass
    def _get(self):
        ruta=urlparse(self.path).path
        if ruta == "/api/lector/cola":
            codigos=list(COLA_LECTOR); COLA_LECTOR.clear()
            return self.send_json({"codigos":codigos})
        if ruta == "/lector":
            html_lector = """<!doctype html><html lang="es"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lector ERP Tienda</title>
<style>body{font-family:Tahoma,sans-serif;background:#ece9d8;margin:16px}
video{width:100%;max-width:480px;border:3px solid #0054e3;border-radius:8px}
button{background:linear-gradient(180deg,#3c9a3c,#2d7a2d);color:#fff;border:0;
padding:14px 20px;border-radius:6px;font-size:18px;width:100%}
#resultado{font-size:20px;margin:16px 0}</style>
<h1>Lector de código de barras</h1>
<p>Apunta la cámara del celular al código. Al leerlo, el ERP lo busca y te dice producto, precio y existencias.</p>
<video id="camara" autoplay playsinline></video>
<div id="resultado">Esperando código…</div>
<input id="manual" placeholder="Escribe o pega el código de barras" style="width:100%;padding:14px;font-size:18px">
<button onclick="enviar(document.getElementById('manual').value)">Registrar código en la cuenta</button>
<button onclick="iniciar()">Activar cámara</button>
<script>
async function enviar(codigo){codigo=(codigo||'').trim();if(!codigo)return;
 const r=await fetch('/api/lector',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({codigo})});
 const d=await r.json().catch(()=>({}));
 document.getElementById('resultado').textContent=r.ok?
  'Código '+codigo+' enviado a la cuenta del punto de venta.':
  'No se pudo enviar: '+(d.error||r.status);
 document.getElementById('manual').value=''}
</script>
<script>
async function iniciar(){
 const video=document.getElementById('camara');
 const stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:'environment'}});
 video.srcObject=stream;
 if(!('BarcodeDetector' in window)){
  document.getElementById('resultado').textContent=
   'Este navegador no trae lector nativo. Usa Chrome en Android.';
  return}
 const detector=new BarcodeDetector({formats:['ean_13','ean_8','upc_a','upc_e','code_128']});
 let ultimo='';
 setInterval(async()=>{
  const codigos=await detector.detect(video).catch(()=>[]);
  if(!codigos.length)return;
  const codigo=codigos[0].rawValue;
  if(codigo===ultimo)return; ultimo=codigo;
  navigator.vibrate&&navigator.vibrate(120);
  await enviar(codigo); const r=await fetch('/api/codigo/'+encodeURIComponent(codigo));
  const d=await r.json().catch(()=>({}));
  document.getElementById('resultado').textContent=d.nombre?
   codigo+' · '+d.nombre+' · $'+((d.precio_centavos||0)/100).toFixed(2)+
   ' · Existencias: '+(d.existencia??'—'):
   codigo+' · No está dado de alta en la tienda';
 },500)}
</script></html>"""
            body=html_lector.encode()
            self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
            return
        if self.path == "/api/bom":
            return self.send_json(en_transaccion(bom.listar))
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
            self.send_json(buscar_codigo_barras(ruta.split("/api/codigo/")[1]))
        elif ruta.startswith("/api/tabla/"):
            self.send_json(consultar_tabla(ruta.split("/api/tabla/")[1]))
        elif ruta.startswith("/api/ticket/"):
            pdf=ticket_pdf(ruta.split("/api/ticket/")[1])
            self.send_response(200);self.send_header("Content-Type","application/pdf")
            self.send_header("Content-Length",str(len(pdf)));self.end_headers();self.wfile.write(pdf)
        else:
            body = pagina().encode()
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
                self.send_json(registrar_abono(data["cuenta_id"], data["monto_centavos"], data.get("tipo","cobrar")))
            elif path == "/api/producto":
                self.send_json(alta_producto(data))
            elif path == "/api/bom/simular":
                self.send_json(en_transaccion(simular_bom, data))
            elif path == "/api/bom/receta":
                self.send_json(en_transaccion(bom.guardar_receta, data))
            elif path == "/api/bom/producir":
                self.send_json(en_transaccion(bom.producir, data))
            elif path == "/api/ajuste":
                self.send_json(ajuste_inventario(data))
            elif path == "/api/proveedor":
                self.send_json(alta_proveedor(data))
            elif path == "/api/compra":
                self.send_json(registrar_compra(data))
            elif path == "/api/lector":
                codigo=str(data.get("codigo") or "").strip()
                if not codigo: raise ValueError("Código vacío")
                COLA_LECTOR.append(codigo)
                self.send_json({"ok":True,"codigo":codigo,"en_cola":len(COLA_LECTOR)})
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
    # Por defecto solo esta computadora. Para usarlo desde el celular en la
    # misma red local: ERP_HOST=0.0.0.0 py app.py  (ver aviso de seguridad:
    # aun no hay login, cualquiera en esa red podria entrar).
    host=os.environ.get("ERP_HOST","127.0.0.1")
    print(f"ERP Tienda en http://{host}:8765  (Ctrl+C para detener)")
    if host!="127.0.0.1":
        print("AVISO: acceso por red local activo y aun sin login. "
              "Usalo solo en tu red de confianza.")
    ThreadingHTTPServer((host, 8765), H).serve_forever()
