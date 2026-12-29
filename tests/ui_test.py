"""Prueba de navegación y filtros (requiere playwright; solo desarrollo)."""
import os, sys, threading, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright

app.DB = os.path.join(tempfile.mkdtemp(), "ui.db")
app.asegurar_base()
srv = ThreadingHTTPServer(("127.0.0.1", 0), app.H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    pg = p.chromium.launch().new_page()
    errores = []
    pg.on("pageerror", lambda e: errores.append(e.stack or str(e)))
    pg.goto(f"http://127.0.0.1:{srv.server_port}")
    pg.wait_for_function("typeof E!=='undefined' && E")
    actual = lambda: pg.evaluate("document.querySelector('main>section:not(.oculto)').id")
    for boton in ["Vender", "Ventas del día", "Dar de alta cliente", "Pedidos abiertos"]:
        pg.evaluate("ir('menu');abrirSeccion('ventas')")
        pg.click(f"#seccion-botones >> text={boton}")
        pg.click("main>section:not(.oculto) >> button.volver")
        assert actual() == "pantalla-seccion", (boton, actual())
        pg.click("main>section:not(.oculto) >> button.volver")
        assert actual() == "pantalla-menu", (boton, actual())
    pg.evaluate("ir('tabla');tablaExcel('tabla-excel',[{a:'x'},{a:'y'}],[['a','Col']])")
    pg.click("#tabla-excel th")
    pg.uncheck("dialog input[value=y]")
    pg.click("dialog .ok")
    assert pg.locator("#tabla-excel tr:visible").count() == 2
    pg.evaluate("ir('menu');abrirSeccion('inventario')")
    pg.click("#seccion-botones >> text=Producción y recetas")
    pg.wait_for_selector("#bom-tabla table")
    assert not errores, errores
print("UI OK")
