"""Prueba de humo y regresion P0 (auditoria de terceros, 2026-12-25).

Uso: python tests/smoke_test.py  (desde la raiz del repo, servidor detenido)
Copia el repo tal como lo recibe el cliente (app.py + sql/ + catalogo),
arranca en carpeta limpia y ejercita: carga de estado, referencias JS,
venta con candado de efectivo, codigo de barras, alta de producto,
actividades diarias y explorador de tablas.
"""
import json, os, re, shutil, subprocess, sys, tempfile, time
import urllib.error, urllib.request

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tmp = tempfile.mkdtemp(prefix="erp-smoke-")
for nombre in ("app.py", "bom.py", "bom.js", "tablas.js", "catalogo-mexico.csv"):
    shutil.copy(os.path.join(root, nombre), tmp)
shutil.copytree(os.path.join(root, "sql"), os.path.join(tmp, "sql"))

# Referencias JS: toda funcion llamada en HTML/cargar debe existir
html_js = open(os.path.join(root, "app.py"), encoding="utf-8").read()
definidas = set(re.findall(r"function\s+(\w+)\s*\(", html_js)) | \
            set(re.findall(r"(\w+)\s*=\s*async function", html_js))
llamadas = set(re.findall(r'on(?:click|input|change)="(\w+)\(', html_js))
faltantes = sorted(c for c in llamadas if c not in definidas and c not in ("if",))
assert not faltantes, f"Funciones JS llamadas y no definidas: {faltantes}"
for nombre in ("pintarConteo", "tablaExcel", "calcMargen", "jalarClienteFactura"):
    assert nombre in definidas, f"Falta {nombre} (P0-1)"

proc = subprocess.Popen([sys.executable, "app.py"], cwd=tmp,
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
def req(metodo, ruta, datos=None):
    r = urllib.request.Request("http://127.0.0.1:8765" + ruta, method=metodo,
        data=json.dumps(datos).encode() if datos is not None else None,
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=5) as x:
            return x.status, json.loads(x.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")
try:
    for _ in range(50):  # esperar al servidor sin sleep fijo fragil
        try:
            estado = req("GET", "/api/estado")[1]; break
        except Exception:
            time.sleep(0.2)
    else:
        raise AssertionError("El servidor no arranco")
    assert estado["productos"], "Sin productos en estado"
    assert len(estado["actividades"]) >= 4, "Simulacion de actividades ausente"
    diarias = [a for a in estado["actividades"] if a["pendiente"] and a["frecuencia_dias"] == 1]
    assert diarias, "Checklist diario vacio"
    # Candado de efectivo: insuficiente bloquea, suficiente cierra
    s, _ = req("POST", "/api/venta", {"items": [{"producto_id": 1, "cantidad": 1}],
                                      "forma": "efectivo", "recibido_centavos": 1})
    assert s == 400, f"Venta con efectivo insuficiente no bloqueo: {s}"
    s, venta = req("POST", "/api/venta", {"items": [{"producto_id": 1, "cantidad": 1}],
                                          "forma": "efectivo", "recibido_centavos": 50000})
    assert s == 200 and venta["folio"], f"Venta normal fallo: {venta}"
    # Existencias: el servidor bloquea vender mas de lo que hay
    s, _ = req("POST", "/api/venta", {"items": [{"producto_id": 1, "cantidad": 99999}],
                                      "forma": "efectivo", "recibido_centavos": 99999999})
    assert s == 400, f"Venta sin existencias no bloqueo: {s}"
    # Duplicados: dos renglones que sumados superan existencias bloquean
    prod = next(p for p in estado["productos"] if p.get("existencia", 0) >= 2)
    ex = prod["existencia"]
    s, _ = req("POST", "/api/venta", {"items": [{"producto_id": prod["id"], "cantidad": ex},
                                                {"producto_id": prod["id"], "cantidad": ex}],
                                      "forma": "efectivo", "recibido_centavos": 99999999})
    assert s == 400, f"Duplicados que suman {2*ex} con existencia {ex} no bloquearon: {s}"
    s, d = req("POST", "/api/venta", {"items": [{"producto_id": prod["id"], "cantidad": 1},
                                                {"producto_id": prod["id"], "cantidad": 1}],
                                      "forma": "efectivo", "recibido_centavos": 99999999})
    assert s == 200, f"Duplicados 1+1 debieron cerrar: {s} {d}"
    # Ruta de codigo de barras (P0-2)
    s, _ = req("GET", "/api/codigo/0000000000000")
    assert s == 200, f"/api/codigo fallo: {s}"
    # Alta de producto y actividad diaria visible en checklist
    s, prod = req("POST", "/api/producto", {"nombre": "Leche prueba 1 L", "precio": 28,
                                            "costo": 21, "existencia": 10})
    assert s == 200 and prod["id"], f"Alta producto fallo: {prod}"
    s, act = req("POST", "/api/actividad", {"descripcion": "Actividad diaria smoke",
                                             "frecuencia_dias": 1})
    assert s == 200 and act["folio"].startswith("ACT-"), f"Alta actividad fallo: {act}"
    estado = req("GET", "/api/estado")[1]
    assert any(a["folio"] == act["folio"] and a["pendiente"] for a in estado["actividades"])
    # Sugerencias de Ventas con existencias para el operador
    s, sug = req("GET", "/api/buscar?q=leche")
    assert s == 200 and sug and "existencia" in sug[0], f"Sugerencias sin existencias: {sug}"
    # Explorador: tablas declaradas existen (P0-6)
    for tablas in estado["tablas_depto"].values():
        for tabla in tablas:
            s, d = req("GET", "/api/tabla/" + tabla)
            assert s == 200 and "columnas" in d, f"Tabla {tabla} fallo: {d}"
    print("SMOKE OK")
finally:
    proc.terminate()
    try: proc.communicate(timeout=3)
    except Exception: proc.kill()
    shutil.rmtree(tmp, ignore_errors=True)
