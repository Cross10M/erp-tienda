"""Recetas (BOM) y producción conectadas a existencias. No sabe de HTTP ni de pantallas."""
import uuid

EXISTENCIA = "(SELECT COALESCE(SUM(cantidad),0) FROM inventario WHERE producto_id=p.id)"

def _componentes(con, bom_id):
    return [dict(r) for r in con.execute(f"""SELECT p.id, p.nombre, p.costo_centavos,
        d.cantidad_por_unidad*(1+d.merma_esperada_pct/100.0) AS por_unidad, {EXISTENCIA} AS existencia
        FROM bom_detalle d JOIN productos p ON p.id=d.componente_id WHERE d.bom_id=?""", (bom_id,))]

def listar(con, negocio):
    recetas = [dict(r) for r in con.execute("""SELECT b.id, p.nombre AS producto FROM bom_encabezado b
        JOIN productos p ON p.id=b.producto_id WHERE b.negocio_id=? AND b.activo=1""", (negocio,))]
    for r in recetas:
        partes = _componentes(con, r["id"])
        r["componentes"] = ", ".join(f"{c['por_unidad']:g} × {c['nombre']}" for c in partes)
        r["costo_centavos"] = round(sum(c["por_unidad"] * (c["costo_centavos"] or 0) for c in partes))
        r["alcanza_para"] = int(min((max(c["existencia"], 0) / c["por_unidad"] for c in partes), default=0) + 1e-9)
    return recetas

def _usa(con, producto, buscado, vistos=()):
    """True si la receta de `producto` usa `buscado`, directa o indirectamente."""
    hijos = [r[0] for r in con.execute("""SELECT d.componente_id FROM bom_detalle d
        JOIN bom_encabezado b ON b.id=d.bom_id WHERE b.activo=1 AND b.producto_id=?""", (producto,))]
    return any(h == buscado or (h not in vistos and _usa(con, h, buscado, (*vistos, h))) for h in hijos)

def guardar_receta(con, negocio, d):
    producto = int(d["producto_id"])
    partes = {int(c["componente_id"]): float(c["cantidad"]) for c in d.get("componentes", [])}
    if not partes or not all(0 < q < float("inf") for q in partes.values()):
        raise ValueError("Agrega componentes con cantidad mayor a cero")
    if producto in partes or any(_usa(con, c, producto) for c in partes):
        raise ValueError("Un producto no puede ser componente de sí mismo")
    ya=con.execute("SELECT id FROM bom_encabezado WHERE negocio_id=? AND producto_id=? AND activo=1",
                   (negocio,producto)).fetchone()
    if ya and not d.get("confirmar_reemplazo"):
        raise ValueError("Este SKU ya tiene receta activa. Confirma el reemplazo para sobreescribirla.")
    con.execute("UPDATE bom_encabezado SET activo=0 WHERE negocio_id=? AND producto_id=?", (negocio, producto))
    bom = con.execute("""INSERT INTO bom_encabezado (uuid,negocio_id,producto_id,nombre)
        SELECT ?,?,id,nombre FROM productos WHERE id=?""", (str(uuid.uuid4()), negocio, producto)).lastrowid
    con.executemany("INSERT INTO bom_detalle (bom_id,componente_id,cantidad_por_unidad) VALUES (?,?,?)",
                    [(bom, c, q) for c, q in partes.items()])
    return {"bom_id": bom}

def _mover(con, negocio, producto, lote, cantidad, tipo, orden, costo):
    con.execute("""INSERT INTO movimientos_inventario (uuid,negocio_id,producto_id,almacen_id,lote,tipo,cantidad,
        costo_unitario_centavos,referencia_tipo,referencia_id,usuario_id,motivo)
        VALUES (?,?,?,1,?,?,?,?,'produccion',?,1,'Producción')""",
        (str(uuid.uuid4()), negocio, producto, lote, tipo, cantidad, costo, orden))

def _consumir(con, negocio, parte, cantidad, orden):
    """Descuenta primero lo que caduca antes (FEFO)."""
    lotes = con.execute("""SELECT rowid,cantidad,lote FROM inventario WHERE producto_id=? AND cantidad>0
        AND almacen_id=1 ORDER BY (caducidad IS NULL), caducidad""", (parte["id"],)).fetchall()
    for fila, hay, lote in lotes:
        baja = min(hay, cantidad)
        if baja <= 0:
            break
        con.execute("UPDATE inventario SET cantidad=cantidad-? WHERE rowid=?", (baja, fila))
        _mover(con, negocio, parte["id"], lote, -baja, "consumo_produccion", orden, parte["costo_centavos"])
        cantidad -= baja
    if cantidad > 1e-9:
        raise ValueError(f"Falta {cantidad:g} de {parte['nombre']}")

def producir(con, negocio, d):
    cantidad = float(d["cantidad"])
    if not 0 < cantidad < float("inf"):
        raise ValueError("La cantidad a producir debe ser mayor a cero")
    bom = con.execute("SELECT id,producto_id FROM bom_encabezado WHERE id=? AND negocio_id=? AND activo=1",
                      (int(d["bom_id"]), negocio)).fetchone()
    if not bom:
        raise ValueError("Receta no encontrada")
    orden = con.execute("""INSERT INTO ordenes_produccion (uuid,negocio_id,bom_id,planeado,producido,buenos,estado,fecha)
        VALUES (?,?,?,?,?,?,'terminada',date('now'))""",
        (str(uuid.uuid4()), negocio, bom[0], cantidad, cantidad, cantidad)).lastrowid
    costo = 0
    for parte in _componentes(con, bom[0]):
        _consumir(con, negocio, parte, parte["por_unidad"] * cantidad, orden)
        costo += parte["por_unidad"] * (parte["costo_centavos"] or 0)
    con.execute("""INSERT INTO inventario (producto_id,almacen_id,lote,cantidad) VALUES (?,1,'',?)
        ON CONFLICT(producto_id,almacen_id,lote) DO UPDATE SET cantidad=cantidad+excluded.cantidad""", (bom[1], cantidad))
    _mover(con, negocio, bom[1], "", cantidad, "entrada_produccion", orden, round(costo))
    return {"orden_id": orden}
