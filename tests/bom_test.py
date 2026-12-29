import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app, bom
app.DB = os.path.join(tempfile.mkdtemp(), "bom.db")
app.asegurar_base()
ids = [app.alta_producto({"nombre": n, "precio": 10, "costo": 2, "existencia": e})["id"]
       for n, e in (("Pan", 0), ("Harina", 10))]
receta = app.en_transaccion(bom.guardar_receta, {"producto_id": ids[0], "componentes": [{"componente_id": ids[1], "cantidad": 2}]})
def stock(): return [app.db().execute("SELECT COALESCE(SUM(cantidad),0) FROM inventario WHERE producto_id=?", (i,)).fetchone()[0] for i in ids]
app.en_transaccion(bom.producir, {"bom_id": receta["bom_id"], "cantidad": 3})
assert stock() == [3, 4], stock()
try:
    app.en_transaccion(bom.producir, {"bom_id": receta["bom_id"], "cantidad": 3}); raise SystemExit("debió fallar")
except ValueError:
    assert stock() == [3, 4]
print("BOM OK")
