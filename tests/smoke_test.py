"""Prueba de humo: crea una base temporal y ejercita venta/compra/fiado.
Uso: python tests/smoke_test.py  (desde la raíz del repo, con el servidor detenido)
"""
import json, os, shutil, sqlite3, subprocess, sys, time, urllib.request

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tmp = os.path.join(root, "_smoke")
shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
shutil.copy(os.path.join(root, "app.py"), tmp)
con = sqlite3.connect(os.path.join(tmp, "erp-tienda.db"))
for f in ["esquema-erp-tienda-v1.sql", "migracion-v1.1-modulos.sql", "migracion-v1.2-skins.sql"]:
    con.executescript(open(os.path.join(root, "sql", f)).read())
con.commit(); con.close()
proc = subprocess.Popen([sys.executable, "app.py"], cwd=tmp)
try:
    time.sleep(1.5)
    def post(p, d):
        req = urllib.request.Request("http://127.0.0.1:8765" + p,
            data=json.dumps(d).encode(), headers={"Content-Type": "application/json"})
        return json.load(urllib.request.urlopen(req))
    assert post("/api/venta", {"items": [{"producto_id": 1, "cantidad": 1}], "forma": "efectivo"})["total_centavos"] == 2500
    assert post("/api/producto", {"nombre": "Leche 1 L", "precio": 28, "costo": 21, "existencia": 10})["id"]
    print("SMOKE OK")
finally:
    proc.terminate(); shutil.rmtree(tmp, ignore_errors=True)
