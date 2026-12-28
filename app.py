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

ESQUEMA_EMBEBIDO="H4sIAPE5H2sC/+09y3IbR5J3fkWFYiIAapoQAIoSybUcAUGQh2uSoPnQ2KeOQncBarJf7m5gZJ33D+YLfPRhDhu6zZXX/ajNrEd39RMARYBy7NIhE+iuR1ZWvjOrOLwcDa5H5Hrw9nREfDYLLCeISXuHEMcmJ+fXox9Gl+Ti8uRscPkL+XH0iwFv5nN4dz36+Zqcj+HfzekpuTk/+elmhC/9wJtELP8an8+cKCh0ejd6P7g5vSatxGG+TVsGkT97e0Q8MsiURh61HPgUsTih84j6Cet0OjBiNLX4gDi6FTFqBybza6Zo2zRhieOxdssP/tHa3cVO1EqcRZCustSpt7P7HztDHUFW4E+dGQABWPI5liTKTA1b6TiXo/ejy9H5cHSVYrbt2Hxqy6WLIpJIzQ9gg912SGtm+s6CuWbMooUDg7VgnAV1g6iMbJvFVuSEHEqFIm0TSTsD2xCw7JbWSl2HxoDRxLEpjPc1q5WDrLReWG0YBfbcSgIEDcggYQY+WjBmB5HYekFk5sKJnYlbQWy1a5WQlFc7j+c0+lrSfxh26jgmCtzCVMO/jYY/kja+ODkn7ZY9Z37QMloWvWURfqAuMAvzHeAUfBz4CXBFJMk9dHzzI40/CoogjT+wC+c358MBYS65gLmAsRL2KQlI6FI/WIV3HsSVOwaQbkijhHqwUzlMagjUm3AsltgUhp0FEdBv03ZubzNXw5aYO0+vYrgKcvUFV5oes+HT1pe5pvwKP4MAv5sZxE2AqektbSD7KjTUiKhUKrBvZaM5y4HokjyWMJdNA199ZR513FQgp/qL2ChpgVlsJ2kgki52coGjTGQZEzsBgINGxNv3/4JWwIYuoOjXOSMJjYBcgCPjeZQ40SY5eRq4TpCuMGJWpo5IAMIo+2aBrpk6ltCqEhBQ+PRz4JtW4LEIDABXjRR4oPxgZHPqxFb1Y8dS8y7AikACkV9Deyq7mdRnn2BJDeguSRWhjL4VUqunrZxl5DqekzBFXSZoh4QuQM81k9l2iaKwlQVa8YMEaBg/V/A/NxS2vyXx3bwsuazAdmaBOaFRJAFuUu+pkqrRcpkSU5MKoV/TvKARUkEdxKvtujIuCh2+fwOMwK0H2BRnrZGKPdKhPOC9W2q6QcKayFDJMOUCvAApIXT+MZjm6TAWBRrg5uVTkDQX+RYLlcivUWBAL7r6Ojl/N/oZCPaTmZKwIpvxeUbWeR2oU1eJE2gE9lASwTiqN+cJ9cWsZg6dgLJZJenYIFLAB0NFA1S4VNXMTK0DCUHmqhGRX5yZR83VRkS1xeKFA3t+/8WHz8SlCpj1NWDsSHk5jylaszb8S+2GFzM3mFAXuTTnWvFRM/LpHB0YxcXmO6ScFkQ280tcYlShS+uQdvfQvfVZ1DyC1l11IG3qz0GEIt6FKNhFtCeBdWd6oGs9uaZq3rBoSDkPmWjAwHioMnn7anMOqI3cUX9C/Z06mWymSK4lxCpBW6LCdJgVeipjsFn41ZlR6Kgi+zi+5YTUXSJOci6mtjojB3GVW81dNPbncU10nb2mm+L4C0Q+ONZfRwQSacv6pbhV/biKqQk6tQThK+WRRpKoDFY0sEv93meAGnzyMkq8YAEWGVdjZgE92ySGb28rEicMquMd/A0PeNCQRck8EsENL+QfOAox9nE7jxMGH8Bf8PCBzRaBO0dDUsRC4rkXSO0oH0LPiII+0h6KUEk1ERh1OgYGRw3nB8fkr4QPahDQPOB0pUIIZDLf6EppFLEpixiIHWqmWDDqVZpaMkmRQHishwUtGRnNxsu2iVuQIspVZ0LKGJjaMi/gouHBMdZKgwfoPzVRzCmzPlI0eaq5Is9b6fxFluLNty9PhVgs9hDREe4p1hn20o/k44hIG0z0hoT3/5646LrOUKFzq2S9/cIAuV0bZEdacRm0oC3FWLIDZy3tNQYUwaZ18bPgh3g+ScALc1d1HzH+POcRvBU7OF44B2hg91fssBY4D8oOVOk5vuVlmc4JEKxbAMllSyLIou0SUhMU/dWyukaXKU9Pvf0+7+LViipdEKJfFoCTIcxp7AciX4RbouVCL4OF5Ifi/UCnooHp0Qg4gQevKkJ/dPYEbn9p82r3TEhmXfw2Btvf/0jc+y8zx6KEyr6wOjqht8EuFzWg0qqVo3jFWRikPjfmgIEB7beMq0VQRn6s1AGytggESSL3gmYmlZMUmimC+RqNoBJqcqnbN38e7FVwIaC5N0o/Notf5JGJUyN8uRMoRG/ariyFubYUDqM0EcQTAMVjMc09g2FYPv+3WYmZC+1V7/KKArLEOZX7Igln2yJyVblWJvQ5Fw8m+OfgY08iGj1BzqZklVRiVjdP1pJ5S4QJNySoay9pIuh3gfJKWIQrMhidOOAcVPOXeme0QG8IPuMTVLLZI0g1bbNxwuhPJd/KDFjPd/+/5SqsMwn8JzBIBKVJiVK3ZSXRU+jNSXSFzrzdiju/xHKoMmjSbc3smIfa7nLydhk9V7z3Lvnue9IuLV++LO/uJPAAAotO2GcksHaVCYcaN6HkBXGx/ALD1h5AFjmYev1TBHdytTcEQPccsEmC2sjhgkWxlrCtyaisX2SFyNZNBfy+ZCH5/dEFWeCvovNqzQJO9yKe3mwh6A0VkfNAlMnikIkok5WsHFQUazbySyjTJQo8NPK+nfoHx3IDM2azXF5GpQwSepcAg0yoi/I3eBB1cPOXxVrMbutLLxDkUjpUu1TTKdvElH8BPyj1mshFrN9pbjTBArG4cRiKOUPg9NpG5czPeDRaqprlEqp1c/oSQ7C4kxaLudcqZU6t86PqRb5aXdtcxzyBwhb5wWpCKJO26oVRYVPCvKzqSu3SBY0Yz72mTkyzoA5AgiWqimBJ1ELN8e7ibPwo5hMWLShB1jjjMHwxDO8M8vP//NceQPcRdG0wi6hHtx0Jwgx2ufa0sYA3BCo3ZxitT5iHSoGnMtIq3nyuISvdcfwpmBGygaGexvNQe/pgynoEy3eO8SSsY3GD2RLf/oHIXi8MnsC+0OK+RGwGpBIFhYQIzQqNtMbK+niMzMeHk9HfyUJLapig8zBTP7jauRqdjobXJOzoMeawAyAOrkg+p9yJ7+b4S6hdBIr/DMeD09HVcNS+ujlrOx3F6rtGdxfHYJ9g0Tzyl/YIO/msOA5aqNTZeX85PtOKq0JyOnp/Tf5zDMJbS1k6mLhxOrqx+YZDv/P3v8HewEep3d+AGv/hcnxzQd7+whsUkSP0AVeRqf2poye/drLo5NcVhp18ZYmBj/Ipfv4oX7PBHYXB1YgAuOfl17xeqXN0RK7xdb+zv69Q2Nj+QLTvdV4drNS+q9r3D8noFKDpdg5fktH5O9y/zwhj+0FArg3lA8Hc5f2fZ5QII1RV+yBFPidXP11et/WmhV3q7nK6FXUrYEbOIyTnyk2G0Ur9yV//b+IrnKOXHTEu50t0XVdaBH4Kh5JDxGfqC6SWEL3/6kC8qSxyetEwCS5XEjMLfi1Jlh0uVKrE4wKly6JKumTCqKrqLQx5CV24mlwqSiJw1iMMd0hUalLoOeGwVworNbC+CzyaoBTFADCQySzy3Zt82yIUIqwq0R9rQOh6AnVOO8uJI4a5jazphpvz6/Zz/iZxrDuWgBREPZHPBOy+6HW7nS62EqFeNFOkDpCZdbE8YcG/0TPFmVhvgKy4OpHXW0nSI7R2ptUQxrTOFXON8DHG9ebbPbc7dalMbbGOP4vQIOPLrRikXT/Knt2pSQTsahOodarxM55cHdzvNQ7tdbrPHwdGSSEvVodD8bBak5VoBJJGa2zJzoJqJAc79hu7kyYRkBNAf1eQkuBozehANha9NVZeYkhwn8dMvbuMtHQPStBVjqqmsPA5Z06xrnSEdLqcCza+fAc2KDzN+oExeDUswqOipzLyrAPUEkHJluDOEIDidcK5YHlGS+K5IKVyuFzAXJFiyjNuGi7HTSjH3L8TjCtM2B3wkGADBqenKcA8Ttqqh3MlwEQ65OFwlarp7Lkr3XjtTFLO/Sv6YoI8Dc2UBcgdgCR3ttBj/rzeuYNh3IAfqIEpsW5BJM2OybMPvATiWc0hzCmN2TI/nCtXPn1tw6Oj1NERBw0aiwtkO4QWi6DbdmDNsZBeFFiXPToly3XkPtBzE0OYFcfF9F5yorY45rVK1JiHpWBpPVDisdgEH/cBlnX/b/IbPrNoiP61Gkxz4BpPiOoQVwRcEwfQiMRsUS/8OtxU+ak8XOOFqwR5ZADWAbKLsPKw6MSRFNjGwXhgxUf5TY8BK6PhCUZ01MnaprJg7NoF/AuAgaZcYFZAcYb4YOI6M4rBgWXH2qTJ1EzvtXvGMWkIQCp8b+QlU7bXjSkv53d7Hb7n+EETAfgVmRZ/Z5wp5FqRT3xPmKXqu8crG8WwgCeYTycuaTTCU81NThWLPltJy6VnRtTOaavCk0mgMJ4NTwcfRs8Kx0bEm/t/vjv5YQzIJW8Hl5eDq2eqgJu/Ph+fvb2EnsqMzIcLMpX0bDi+uh6TvzwziqSntREEBY2Klr9YfIUhLvgsvnP8RqnecLCqSu6CvYjaBpyaqIESy1VmeJYq+JOWli6P0aMFje2rg/TpW149vQAVDbjQIvNBriwpX4SUndlbu/RojRq7DZd1it1fsWxJNl6WaBQE9c1Wdmo4kIgSldvzT6aiLVMQJ4i2lNo0XApU1g6ilZtk4+g1KKsPlZ4wyAbKDh2sPowsaNFWJStc6oeoO+jElt0e8USHoLgCKNQrpjJbFPusekZqnRNSa1x6sM4BKmW9iqCPdsSsTkB/DfKkJUAj66M6CqEnFeZJlQH31SmVKcbAkChjIDzLQf/4m611LpwOU0fPdSzxc/xxkB7i1zMtlUfAUXNpx9lX1GJIq9ylfpxNyN0y0oj9p7oqRBdRdSfwrCBCmY13bmydgsppu9rrXYTR48OOqSNea5kLYN3JmrE1u8k6+VV7rVKOGDSUI3LziYElnhpP8vl6J87FCKpPec+5a2qKy6o2Qbmp21Gs/qlyXWu80JUUxBoeZJklFJRG5heenF+NLq/J+JKc/HA+vkQzAFyY7Noz6IWMILnJwDvLdsmHwekNIKHdM1rQcq8HezhAdyrAu0BOKRnFv84dH9iL3TIvdINdPIyoGrRqZy3cJaYBLvxQXhRgaM5MDpIZeJ0+45UyZz+f4//F141NJ+LuWE7rsM847Y0odpuAc7y5WUES+AGWJ8GEr7pdXKfjz1Eg24wEWEMhLgkAzYFX3WwOkMLVa0YLk4Lw6xyfIzDpq42BkLfHYO59+HcKDwk+VKcGNze/lvuDiXsHXb4fQ35iC68dEDEcDAApYdr+C7Ta3RxE1A0/Ur4X+wjKAL+iFefff4kTPEl5NbraIAOKXEgwAQ0iTl1JOM7EwbX0xcYgwCgJ1rWje2oGrscsxMYVPMUAHmZR8UydHHZzYODFcjM8YQY2GF4wBzC8pgf29GA6pV2bWf1+/9A+6k4O7S7tTnuT7utXryevXx5OuvRlb7/30ur197uvDyaH/cMj9pJ1D/anLYNXYtdBnEamBYB6vE4D0+CBuyyOZohAeAa9OEiNrCSi9vDhAvOyyM/8lZElTjGjAnvcg/9aKoOQy34Z4kxia+NAZ3kLgPdE/zJKU8yxuIqMYbqIlyHHeDcBz23j4mTeGZfTB4mu3M18TqT6TPbm1ycdcC5b1KcLGYj7jciDbfJmGM1lw8Xs88WoJ4by5Y3CCbTNr4HnkwDu9/L3UN0d9pvKhnGRKXOAsAkvwTCUbYyKTJ4hD5hsAftqbpHta52KNJfNJnwdGvAilUfze9A3DoxWKeG3PfCz6gykGvkFiAW+XY4vDDIa/2ToKsIgZxdXL84uL1pAPK/wsFCppGQLQOuXUlzILxJofqokfvF2fAa0c/9FFHJK0s/a7RuvjVa++tzQD1IYFSWghlZ5vgW6oq40IIfpp3cyy25o9b+GLFw2ZKkvru0QL/MoN9080BELuf/MNyL9+EGKf2EAGAQMfUFkBhm8HaIcOgIdgaeAYrIwn7eWOR5ZolVTvXqqyBCekqElMnMqOMVtt1ltPtp8Si7D5363/2qv19/r7ZPuq+Nu/7h7tIUF54XUlpYthfpTLVrX+08Fgy5et4R1XThuacqM7Z8Kz8owXXd+mTfVxV5O4ml5UN0MzjsQH3i6a6y+juLk/nfscSzLK0D54HVKAebcZxH1b7Hg2onuf/cceAUWDtdARIxnkI9BRLkjgh46v84D1vXIK4DmeOsrIjcS9tb97/wa2KF8cAF0i3fg8gZohsVgV2HMh58q+XUOphemRKYO+DFY2oMXQ3E1g9B2HxlavNFW2IVn6adh4PIM0sJZiOiGbAS/PzkW9UEhumCXMIQekW4jedYDVoheY0yrGCyWNKjTHZDbwMbrAuMkUnZT71Hn6OMcHxR1P+rQ+xx8TAHe//HocL/EwVN/pH7sQuw1P3Y+ImmoyKgSBlqws7Ap0jXgR+TErb/w8Zq593+Iz71tQtTPQ8QzNZyAI3ArEZbu9mDZz8MSTS001d4PtwzGyzwYaVYLbVzxWbDSNmE6yMPEKzIwYBlIxbJFUF4ZPc0xx33KX+2Ne0Y/o0uvPdoqhK9LED4RJR0WASned44kpR4R9WirIB4VQVSXrKs4Gv+4VZB6XaOXxbF4wZJW9YbC6f4LPkC9qp5tF8BeCUBxazQXnPICaXAm7/+IwGppBq70tx/SrFUxcCuTwrphCZ0xg4XA8CzOBc/mbGCuvpirz+e6m8FUPzouP6rbFInW/nBHxUy1dgt4wIlcVpqaa9bSD5mnL+YRS3rL8JauDcyyL2bZ57OcOp7Mt9VPo90ovGwWWcmkYw56S8xdy7/ChNOOh3vdXgNZpH8tp37GKHAN9Sdn1PRpVYZRqAPI02gc7XW7XQHVuzm7/+98clX+2RueRi44SAfH/f3jg8Ml6YMNgt9PwRdkMuR/micHvvprPavA/7/Gcybon2sAAA=="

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
          (SELECT COALESCE(SUM(total_centavos),0) FROM ventas WHERE negocio_id=? AND estado='completada' AND date(creado_en,'localtime')=date('now','localtime')) AS ventas_hoy,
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
UklGRqJSAQBXRUJQVlA4IJZSAQDwtwKdASqAAmgBPkkcikQioaEa7b4sKASEtjTeULKXTj2ABbskcsT0I/d/4j0O+PetT2t9u/zP
/Q/xXy4fvuov4X/keV77B/Sf+3/U/mN8zf9z/7v9d7pP6Z/n//d+f//h+wn+gf3L9kv9T8Hf+9+8nvK/xX/W9SX9k/3H7d+8P/4f
3N95H9+/637if8r5D/67/t//j7Zn/x///unf6j/2////2fAl+5X///9HvFf+794fhk/vP/a/cf/q/JB+2P/2/3PuAf//25P4B//+
kX7Vf6r0IeUH7r6yvVP8j+hf0H95/zf/X/xnyM/df/V/lPD961/O//P/Z+o380/Ev8f/Df6b1Q/7H+T8V/z398/63+U9gX8s/p3+
4/wP5R/At9B/5v9b/0u/b17/U/+v/U+wR7T/av+p/h/9R+0Xp+/9P+V9TP1P/M/+b/TfAD/N/7J/1P8l7B/7b9uvJM+zf7P9rfgB
/mX9w/63+K/0/7hfSx/d//L/W/8H9zfaP9U/+7/V/7z5Bf5t/cf/D/j/9Z+f///+9z/7e4D9vf/t/rfg2/YL/1/th/+2AXfI5sNK
1n5IWj5x418xa+3zeSSGuyWxIHybqq5EY/ufvP/HqVN2Z3POURk/Mx9iHQjzSPz3pOwaWOAPgAItzZp9h/Ypbsgoo/N6c2+mwzKg
pVdYc8kDK4vmIRgf7nXWYEAM4YxFY3rDaHQ8UPI9morsHWOxkjyb8O135y0orvqbTdhwVVghqZqdvFA3W70Nz7gwCO3+e3KGqxsu
UKO7DQhdg1TmX3sv/H7nuaVwialQan9vmAELwZqX2R/k2f7uUXBIKDxgAVJlMj1tzzOLVuIgQHjFlaMrGauxhG/lvhO0pt0tt5Ko
hfdok+E8Wf86iLC8Z3qDxvssMtihu0DIWEPMpF//DhiQ384xlpF/yE703j3Tr//lN+14LIp3/sgNEjJPwEQaP1Y2ngogAVp9QqF8
WAa3GgXGoX/V1m0M49oDpvQ/jMRFQwnR7eah3qBXYh6cMma/SmPouor0IEeN/fQy9NzGNCeuLb3uBnQN8jJ4U//Njz22HgLV+wpU
pSZHrJfTJAraNY35nWsF14A4xlR/z8el3l9mJ1T1SbcCgu6dC3Ou4+L1EnSDfMv5dWn0eQ2PcD1sYkRz2g8J0U/D9gw3Yb27eHPM
LqfKThSKrHu49t0KdL10yMYccoD0MTpAR5J6yJHj9+DvViYiowci/Pjd4d/j/aV7ZcsReK1NgXV+ytLfbI3yVDm3g3GisZpVLdpO
uWX13tb4I8FIhAJyqCh2UPrdnmQ5fXyZHO/BnlLy9B2DOmgFmwp6nkNP/pObvzVPkSCYDTUjsOjudFFpC0UXHnW+wsMbyGniqv1s
FBJfdGQFk7TyPq0k9U/afocLN745LNGxC0/ClKaXKd7+/mtJ1ZaOHzthSXqNr1RKbJQQT56nYDh49uguW1iwwZ5dRfn4xcIc2PqM
e1Ot5Nhzjib7bB1GdGxbhn00mQ9HTtKa04sPDRUmJhGX64udQ1CqmjrxoNOWQsn7j8HVzv2ODgZCP++lPiDZjl6r0LH3DNiVkztE
B5cToeH9DVGSyvO7hQ9Axr0mVipv49nGP8Zx7i+HLr/NYLC1vFjktQDKJzmU9pqIZpljFSd8nYBrG1Tni5a4nnTdlJ/kiUCaWjUl
AxQrrhKdq5jssO0lU4BfBg6a8AV7N4WqK/m3PgBYWC+Qaj3pebLxX0B/VIdN1L/PVeX2YyRXCWVXo3Odm0s06TkreVmHR0WKM0MO
9lGHgvsSWn0Oh8wqwzd34cE35mlQsNG3qioV5u9ScqKJ8vKoruaABzKVHwbssk26Fy5xOnVKyOfJdiMfZ+ZrxTr9vHR+LqsXO8Il
5aG5HpxXWg4IIy2lOye4PQa2HUkM7ROxZbMeekF17K1gWwSHzx5JAigvBWCWmX4MDbE7jlSnXpxaOPO5C//qWZYyodTicb2D/mII
Yq5q2/iWRSQhEJ+T5lB2+5JBf1RcsQ5kbINooHdj3Wz7FBeG8QqaNeHB/XBKNvKlJ2h0856UuGJ1YJyKeZRZqR2IAX9nAT/YMOMo
cKed5p+DGiVQnjF0J8hNyCU1rpK/I7xo3s6kdsqSGt3Zsqehxrd9FZQPRMQJzLy2KGqo+IK+KNePdnP8528wZkMyIi+9UeD94n8S
dK2v2r/2LGFi4Liy+OvVU6FnLvoVo1vqQzDvHo/ewgPEXp2BkQfux+NlSVKPJVTlQuPQXv6M+uN6gCo82Azw04Ybr5twG2BlJRTq
tWmmjxuJtYNtCvBL/HqyE/FXxzb6dNIyMsSo5HNbtoADNq1rjm4Ug7BoHo10Gox6EK0qx+pjO7pvjwZ/QE3MWIMKb+epEN9H3HMY
Isbx+yVzv0DMBmn+3iKfS4izXm52+zaX0dhNDJlCwktEO3pyZ9a8KvqorOVDVN530CETvZRGzDnqcqBr7JJk4zyykyiAHRXlIJzS
/NNmmANp69cWRL7LXiUY61C5Jev69er05jckgOsF76EEjoxrwzi4o+hfrXjU1yx9ijQo+SZCvZNXTAzG66cf1UVTzkh3CgSr5cll
VdwDXTZDJ0B6kB4/R6G5K1MLu4DzKuzIFbaScopKyAXfC9d0ZNrrsbbumQJWKBQaELrRjeE4RYfrc2TbdNA5gXmfH64WCaVl1OEE
+/Y0puIkqfsDO4XdsaKNhPWtDe1gxlZ2A2CLpnQ4BXqoGK2ZkKbv1kt4BKJTvmO4QLJAyNiMnx4DzMWpPlHuna3a/ovSQMKa4yGM
ML/nqZh4eZ9EOfTHbfYKMP25FopeyX9Cj5xiEvyZr5oVxCqwJGITLfi/7lB4c7yLwvoeoiVt7rOS/N3LniAs0y/ledsbx1uIHhqr
bE0JuRmASS+N5+jLZpjbUJHCdQM7RBbpzQFOidjpVPvCl6ki2mvwYs8+B0D7VEVgj7xM5lUOlHwgrzOa83tR0+NDywP6abIOvvQW
N/3TS1OGtDTGtyQbZRO53MDjHaf8WrMQZhyKjlW/+T0kGKjA0e6cIl3pbH7gG89mA6EalRsI0C2UNibBWHJOpjAry4EXM5pd8zDB
14KS2mUIdg8uGcYGfiCP/wDJcyW6l12NV7aJL3LiFgZebJSBP9ux9bo1i47lgkc10QbgNFE84g8sMDSwqTNVT2k34UdPXl19aop6
TST58+bD9FI5lImnJTQ2VlbnOmynBSzIAd0ub6r5fZvqTpI7YYdA38Q/SaYbGEHJ+VuwxefUChpJYPWdomUoZ/Sn22ngSX25x2CP
bfvlycxsTEFxp0tqJS33+YYRkEYRyOOG/NUDRrwgBnmqZeYRARq9td3Q94K4hQcNnitNOuhPx/YfoqfI2/Odn6FB+TJs3I2pXjER
m7RGm4CGTKG/3tfvhe5CE2Zb8gnOVEY9XVUJljVJFsAZiXnenJ9Xvm4nrBHOv1Synfzpb+XBMR8jeDm4aVqwWDmN2T5lsLYBMveF
yEtEyrRD5rL6kQykjBXF33E6ciaMl3M0Jbnj1w17YfOdvIh7krrbVtrl8FTA4jJo1HatdQ0vslZPj2JnVrzxOCxCJ2rCDk0q1igf
wjsg7VF6gwgIJ2Vex7GwpdcBLSDPHgqiKEb/STVRGqBJwLFTlcn1ZKkVbkq+pI7SUtYBvL6ARKc8DszmQHf5VyuTYZN9HdZRqSe/
SY1BbirrRW28K44FL1/NEEVDiyan4K/R8PL8TO4giiRisjkuQiXym+mdqIRDz6pvwbbEbYxczcWwYKYL7H0CIlbPm0Tjk89kUATQ
CDbxlr8X+zKFxstnmpCOcq00CXFvgW3qzawwIN8K+M8l6VVIEndlueOqDY6on1itnTwA/TIArlKQ4+5SUSkXkL/YT1je5aQKH5Gx
vZRX6Yc9K1DqJdlUi+Hq1QA7hqmUx90VkaYsM+nnPyW58wAZCDnK8O0F6Gi/auXva0HqSU/IhMZeuru4+mKs1IQh7ydPtQRak5HL
e1aqrO88gITp68vwhHElMzbcfFunDc7r4euM6UKCK4aneYYEQ03fUUfFN1XffngcaUcvhXYoh07urGsAyFPCqi2C2g+xFUvPIxhv
ZWwKsKPtU/7ac898OU2JEZ27eCxQvImGQ+/yrCqigah5WU0hBQDi5/uSrp7HKy0zmxMUFeXdJGWvb8SbNTq8w5D/Vw7PFCqrerUt
v6CYVFEMjnqtbYcWqK0k0pvDIBB92LODb1X4TF2jNsUcAEZ8FS9q+qm7KYTo8Jm7Zzfwmwib7YAAtHl29QYkJHswW9UxFKOocnXf
4yGrh3D6f+GallimX2ikaJeIjEXhhqyexA1SVWgR8C29OxtmRoRzkl+QjMn7KbMpWR+GFjDQbbNtKvyYwETuXQZ+j0pUdKfD2e1g
28suBST7Sc+/Fu9nJMsWwrok5hkZwTTVdMUDRXFEITM3DbNq+z2kHURXGZudcAF2b7IBy/OjMyqFHMS7gGWA+yLrmokrt0ok+cim
4iSFAEjTVmIvv4wFAP4SV6lpWxZJU/GLURHjbozl4YUWWqsGiqN4UXNuQBse95dfq7ZPPc9GPOoo8d9NhfA+pVJfUzKrmiD/x17L
dnN9/d5Pv6nwMOanaE3yhvvm0SKdoYcNIPr85ODmNhBGmb2Aje8Mat/5UZaT6h+g2MUVIswiOnM8j+oCZpaodC9t4F2J5iYay5Sf
I5cOqNBauzGljD7vIBfrn1wTOPHn9WaB8YzEA/DYSddY6amSJsnDJhieOQMYdC0ubLgJbQYHlm8OFInH8zbvQPyVY46c7bvhoCik
q87FtO4J8tDa1Yj8o8bzY1MlVp0PdyGJSGBK8r4RVpY8wLucihL6h2r2WtAcrCubRqEBkh0CF1DDWYsjn3WNCu351Z4KMftOwpTr
ruE0q+cPtvC7XowAyyGurYDriHxzXJB0quNs50N/llgcUaqvkY/RyPp6NPBhtPxdmohQm7dLa9w96/XlyBzsmDjjTqCSdKOj5rZ5
XykOeYxa+2B4nLTOiqgw4xle02AeBPZtqo5VUH921TX5lDP1L5X6EUP5IdPOrxAEKrPpCCFc78MNir5kCgj9IksWbgVPAoVeJEQ7
dPLh4lZB1vIzyuA9OsAMhwLytuaj1wxaRsjTv6o1uUzv9ZUk/vwm/+7LPaQlF5KFk/NsMa7Y1wX+1pByz/qsjHfpMD8we3G7zdV+
/EVNot2pz2wVs92Mx3V6bsliuYLmFaBt+S4H2WdoFDL0CHZYDHwU6XM6GVYu0FMGhN/FBZELp81DeqH3atqKHSbuOno9TCQ7yO4m
bydN0vvZicWnNapDzMeL6IdeZK4bxG7wfLZGQ+R9+flmW9EeoW5UlDz4adSuZQtrRwO1FQ0ARW4q/IN64bD1ZdLj6C5YJSeuZmZE
K7duRcq6bXgqc15WRwij/SHg6MZp8L3TUKSu3fBbX08dl7K8/c1TH4Lh7IYHQuJ2vqPfeXfKgULDwDK79rpQZdpBnWqdsjaymMio
BBFjN+bJQU97agB5NeBJcTISu2jplNwyut+cajoIhIXFsmU1StlwbH6t5V0plHCANACoexV/WoyWjI2ABLTHlaT/Do2ieDYPJd2C
ZBP39/MyH1AZgscz9PLCFT1UqYkPVudqixfaNraEGSIhOBDDjeG6J2Eicls/Mn7VtIAQoOHBWcj+XuuNCJ7U1Of3hP2UZiSpI68H
Be/Gp1itUe3ry7jLhnU+TwYcGbMvoyYeBw2gbkSghdSKeHe7THS/65cq6hvPyGCwPNnHX3hPMYd59ik92sKexb9kwv3a8BHPLvOp
LQZKx7SZHsZs0HPjlxwmT0+7C9gu3NGs8c1VMv4nuODWcq7x6PTl0w6/v+ES6yiQipIPB3/JuKWYBo7rwDuR5NGut9x0kdRB49bH
/CjeFV6tG4Ewt7ZN8KQjDXnPzTFF+OsLDEx4smic4SEx7QbbX/w5MCGPyA2GcLxw3YdZJw5xTqd4JS+L8bjoS994AyY3DjSyk6WT
fhZ7xSYbSU/0U2hDC13SJQlf9N2RjgxH0VYQ1HH8wrqVb7tMAP2KCbjesk4c0cwb9w+eII2Z52Ohk1OvI5qQGm1bFDbIggszT3kl
exkeJ2b57ogeuWPUiCV5eVMJonP4lQ0jTTgB9L5Nby1Sqf2nWsSKxZOrZrHueWG4ZcEDGj1KhDstQ3pcO41m5FLRZlIGxVuHnVHC
y0SXuL7zx3jaA74+SlxvL2OfenOWKWliNEkVe3gRhxJCNHOjyaMLdkQNW9Vi+OIrbU37fn5+JvShKS2W5aUGzPVIx+KrxF+YhRny
NEWIvIqLk/s1OdAfb2W6z4EKGmy0lGevgKRG/3rskODQ6UW5huOQHraHRfAFaYS804Z7rHhmi58ly0ikyP9Xy2cKsSTXfMj7aU1D
Ux/eVzldnFKh80/i5DbPKQR1H7QnZaK8jgJy3yzgdRyG/cFyyHcsbWMFtJJZt0WuxECX5Iw33frCvsoiaW81tLfeUdFt31guIDcD
izCD4t3epr9lV1iy+YajM0mWVaeiyjI53qB3F8Z42yH6ADCa2v9fBBP+3H+HdZxmkCBbCaSKP7ef2JplWGg15EaJP1UBXXzOVIEP
QK01NoTD6UIEBEs3hDiZc4AkzNFymF/yiU61elioaE4LnIhzuAk7aMoKkS42vK+4YUZ/xoKk7rx9pu3b7TCCfzJjvuGllMhuTGSz
EtaHzE1Y/UYTzoA14P+9Vs7SiXGX8D6ZO9sCk08p4be67+eGxkN5r9b8kIaJ+ZaWdKZLUUZxYTr6F8VJ8q6wRpQ1zkGeq077lc6C
3O3RMykCn7xzbWbpTdSLZzr4Fq3YVESo6Tb2lGrZBUPQvX+1h6KbWTIU+i8TQ1PwYjhpwGdng486GBgH7Y7Q1RmftcQFgF9Nqpbo
cMrUHHlVsBqmmINJmS/Gs30srSXI703U/8apj1rJ4MOG25K2OeHrCgeSTxZcNEkOmKbis2jSwTsdEdRAfzvgECT3G0sMVucqoXKa
3ZODW/7hmBnv9XbJEkGGG7WQFFYkmJqPtgHTnYnYSCgMnZ14wO0C32CuaAl0/X0btxLvf4+eGHIHtxspZYfFDjdjj+Hm01gMX1ft
R0OacvfKO/rK4NqxCumCGccVmfkqTjhEXtrjsDQoPHgDPtasokKp2B60gaHpEG3L7gghqrLEc9gryLjyelaPT+0pFuTn7Lm5MK1J
Q7RCWh3R26qjuj2vbg/W/7djrpJwVEYOPZT+0769kLlROqA2TAmZnYhhUVpP1o4CaULpn+E8b+hSFa02FnFeKRlhzI46HEVapzfJ
fdmbrCGQbIrZ1fFYJSMwVvClbhXhTwpQZ0IWClagbdUwHUfELTWfrW3jAJKEQaz+p+Y88qISXQeX9zTw1Ru3ddhtiRhuGwt38TOj
lKH8TnXA+DQwL9g+HIeghGrz01w67kIFuhB07Fd1//Ja3q+9TiFzmRgKlyWKMAD+/qTsEF/NyhtYd9XOHItbLI08lk7c7y9sTdHA
4Pbe1iL7nN1vKk7ADyR//nCmPlmn5TsxVnjB/od3UVBh53be6xEXaixHzGCzVe1w3Wimnlz9n6GY1vcVGa1nL6aXT5wtPlwYcykc
r8xOq3suRpqDbqnfbUhgLRYkLHEqV1XFFGp4rnFDCxXIwZ3NWKqAw/wp589wAc8t1AtUO+SzDbggx473NA1dmnJdgKrLzMswBF6F
P2qKjTH13RHGMQP1PdAml3r+WrvYMdIj17iBKhDAyR2RuXqT7qfsfFKjj3LYpv5QSmrn3h+ECObptGTj4ENfJfDtgHNoi3umK8ZK
lSGNpfVyVxWmksVU2M7uLO8i7mYGvGr/M/NfrDklcbUevMOqeNX7/PcmMS6jQDID/7RbbcRBZWflcAzqwSwqvjg0lV0ZMPI96lH0
P/DYNVAwDZvXAjYGf4MPOyOOaNFwicfr5KrNyQ/Sgq8oZsFoOfnBxzzBTM/GnN7CgP4t+UNOXADdS9yUgUVGID2fNfR9G4fHmmZb
QuGgAgO/c6mgHiHQfWCE1sWWxHBl49myKUwQHFd/fUlu9AZi+/bjuhcMOb0zf3syHmUDNeX47UpMxsMQX5DAzvsoLb90KnSKPTub
qOWk/fm9eMhddaNf2Cei6/ENjqG6GoIMHvvqsng+H1cr3SW/NkZiFss9PErxsZbys3ir/w2QJudF8YCM5rbmOma+fzC1IZTqxrkG
brxWasjslfv/E5/kuRr+J1Feu6vb7uJHGCbf+iKYgLWQCUVOFV3YxVubCmJXxd8+b5uLPl6cBJykmiULioKVlrunnogOdm1rxMb3
lH3YsUqi52hcTF3rOjYleqzzBALb/jU9Fqj2Yk4Z97g29V4VZQHbZ4igA4FEvewVwDKKlDzgmYlghd6DtGWp9AbRURWBnKWUSqZ8
HrT7yZTvpiQV3kVOsPRxSyGlg2UPoFgb2+EYje347S8JsO/rjomkSb5b5A83N9+187y/41DUK+V23yzdsK/Dq0ICcyCRD3jm/7WU
HFw1ZgDZnN7V0dWjf8ekTUwte36GRZcYNcF59p1wk5P6tHUOXLJEiNEDcPWHGuHJNlBSjGHwfS62gRRBIfDrR9hsqmfJwMRklzoz
KzGjfApjZ0esF2iWAYdf65qBzZdqkTspOCUoRWEH/PoXMi6qWcM9rwSXjF1JLS1V9ChDJRdkbWetQegU4SJmONadqlJLP8i5qGtn
ozbjxKFPWMa8iebp266d/ukwSse3YrW1wQGYFM8bytkAUlhtSWxYHFRibZp8mSp4lX28naUg08ByC+GEtxJaRNpOFjiCYn7xSH4A
NYj46c8mEwMjmh8IUgK0NBEKKT3w8bKT0Os9oPfEifcORAKTrOl/uwPiA412Cgrny7C5jM4e+MyY5sDwA8kJ/r+hB7jayRqzhewH
LreysuREy+gQXkN0oEBEsf4noWDMdMgJ6zISPuWtcJDHGMW1+0lMWFaj2V98hVeuyCkD9Qa6mVRrmCwNCiwIbo6yVbVPoyaoHlaf
92wKhDFo04AJamIe08rYozVaNS0HF7JRuPOxYS9j74efg2+/+S0eiF41B7ONosfnvbhvbnvgYoJYohCpkZ9C+SEkZiN+Ud4j4US7
x2CwFqftMJ9q6kLF0fL3wV+39gAUFgAHcTpKEkBIxYVdX0g24x7WVJwiOtkBBt2GPJOdXs+AVBQfBJ5Xa5MSOzNu317Mbwzksf/E
WiGbip8kp/svm6pXmkSalPRZDe6y5Js1IFOUiW/8OOJkveTWpUfV3uY6eX6fvtyt4xnz4j2TabTso9aq/Z0gHIih/1JqB+KkaCgw
3GyqDUODEt0KhnRbUp5+e1GctCIYaXql6eqvQG9iLZ/YyMirZqiGHAXddTHc0aTrC5LFhvWZLsf6ay+gQRcqTSIT0idBXXPHYHUG
ZpRgimzjF5KBWjpEmrFvz/UGe/pLYqMg2HabJ5TpHXRtzdArvosGX6bORDtWWbKWMcbuf7F+0CXNHE19/nlnYp2mMc7OMw12S0qd
XhF47S0PP61MJzLwXjh6BBnA4pRWWnOl11d4ipk5EVxn0lCS8QmTmvi+rttOq03WMCi0Ijx3tTmlrpGAPIetdS8LvOxjC+M+Ot/7
ztMsmKxq1wCbjf76J9rUbtg2eyD32phOfSOIi3/tz+r8tH1TCkh0gVmdAUNzQcVKJmZr6QAfHlsfzAK6YF5fYf0lA+drXX4Bd4WZ
oY0NMFgKR/G4s+bqaPS3xUdZ+ErWPmg6V5yGiN3mkaOTNiID04mfeFKuFG3kmntSHL7Xyke0nhRj5Mv+STJbSU6ETI0v/GHipqaE
Ra1lzRycqZGKFWLvxMt7DSNf8sxbWhDNkPEzgrtOVfzyVDWfJDS7PH8R0ZtFkdKob/MIwcI1w2rz2sJJuUwFkuEIalX31b5jRbuV
MFnAWaSMaCApitM0w+CwoFsO+9eqNLEBIuK8h6Hj3WzEAU2Mr3P5z1cYleVS5MEL2PdElEq51+XI2yV6WR9hiltYiU1PPW0t4gV1
JMyIdjeJZiPSE433dJMwGtsqwmznwUOcvrpNRFYcwjNUbSNCoSbFvFe/Dn3EqQ1Gd4ZDSGnyLpvOKSRRyI3C9RRXyl1LM0p7ENBw
0RHpb6mFcqfrmtTmusdV3WQD9I4bwOxxoFO/IQDvIwYehI/rsAd/Q2g/oOgfflxfMbQ88OzqYgIdmSiwnbl3wPBGtVtzityp0aY/
rdQRa6vGB2lDYzcHgKI3SBJP7Ok8cVdb66kA7rbPWP8UIc6UDNu9ElUCEIx5yHeWoSF2lfzTos/XvMDu8s2QifNNwsJFDOcdOuQs
5+a7HcqD0GEI5ZgnzLpHbd1FjeR0a1CT4vtL1SpcKf5UB8ji7pZ3rygOm0D6GOUv01axx2dKs9JXM61numU0TS3xYhcEupSH3kA2
2W+r0odVx/KwB9xpdaxqCklavCSmFEULQGzshBNsAFeQCWIM0u7Ihtz3DbtCDOjFGi5S3TYXYmiCAFcaYtu/IF7Mb9fyxR6dGjOL
ybzuJiW8jmh+HTGNI8MoZMqubNpuqQKO/H6N/ebCArX4A9wUQ4lGUn2UQ07Wa/8t2XmURISkPW4KKfDFB6pkdK3y4xUPVWsqDdNw
Q93gR4whHwlJhYkmhwximmthqSHgiFWy0i+6+Vf4M73+e0y3z8wcWu5Ce5f26qMRJmoP9FqdWj5DQ0dWsWWvqL2YWcucWnAfz1J8
4TzR+vsdqRxbux+R9iE7SgjtIE05boBSIW15kQYTjJN9j7UiM1gtcwwJLeqpEZthzHyhiN53g1eXsF1ArWH+CgKHQQa0L+h2YwFl
/YFe6+2KYRM6s7zoygoHEJTwDIYnEGJFm05Ql0SC2ldDRpQsGk+dIB5Z2L83U72lYztofoYJhUuufvHFa3nv6UgujSDK5sjgOjKd
6n02skOJAyiYppZRRRwDQiwmVYXOVmlyQfxzkzuVQwoC0ogj48cWm7J1/aRSxWsqAAHzfZrcTGymQOEyFT0zLwjaKGL306yj+Kxa
92a+/tg0wZPAaNi53BAdVQidcmuM9PBsCvhnXP3A3MffOJqkQfcm2sSLabfh1lQa10tU9NIPlnsw8s5ReEGgGq6bt8kD/IJ+ITVt
YMi27M0fV6Dt4UwsfhATyio9LrtqJMEZjCTiT5B3h8jbvs7PCJPjHzo5axJsU+q4zfIkQhbTfrDyTYCJnsGvrDMlkLicf8JnF/7s
IbbrF4wv8A/mBoV0Plf8aR5kO2XViSOYMyobU29GQRI3TUBxwpbGAy9PPdtEb6a42CWTZo1QVAU37451EoNNNRkZDRB5Zwckfd9Z
YITn4fKPgS3qtBCUuTFMHstKI7RYW+fhT8NG0YfOyK1uK0tRLlzYWt1zv5V2SBCusLO8Ggn7EcABdtJYhOiJX9Rqt448Xy61ZbYS
1otQRcCsGS4cv3luOcHd18dEvxoTbOEb8e7jTA9h4cHr+so25oiV+m2HjKTsnoLnPtL1qLWE/cWyUuruKcGQ5HifqctFtGR4iuI6
3HYt39JD6K56HmLwLLDpKEwOCREji2cibs7V2MEGn7isBtEilMkpsZ0KMhvR+7y0CEyO7jscRA+f2LuQ/5u4o8XWHVQ9VOIdXMuF
S/5C0WeLAYBP4Byc4jUmwPXdv+FOhH9k4ONlOZb5HfCLnP0T8oI2TXS2aY7N+QUoBFCFIIZoehLbiswaAFdKbwCMkfToWrtyLR3i
tBNDhA/hTuhhW7a2Sf1F4QL9w8ha/gYPjOH95dkGRPbxLcWvEW9sbtiZ6WPsHAFAdYghA2A/1oGSr+YD91JPnMSuCT+XhBcHeYVl
ePTfrJRGMw0KiytvONb4E6RBPNUbIobGqH+YwYVY4BCrv1gcDtdRlZIEfLCCn0dKP2OJ9gXW1nZeu7Ghgw0IWsU4Vx6/wgiTot5/
dsCotI6W/VdN7cA7NvJu/mMurkB4QtD2hccuA7FY43wAOW4EBiQ85NR2U9d+GRnJw2Ht77H4GDIBd171avb5+lioNby4zUGNEFQh
rQWaTIVKlgQmTMjHeghPtCX2Pxx4sowzQFzjkkd94BzxZu41SGTUUGYsK12d/cdcW0e+GwI78G7jzCYAesxxvmS4Bwl8HcpyAvEI
RzA8DUiLTy//uTvQI9rAjq6dD0IeZ6abtptb26PP+B8ZfNWXwo7T5+3s39rOcnaB13O8i9wd/5hBn3qXz/dX7ZEEvCiPynNnthgv
/fTu8SJ8Kja5XlS05NO2O6DNRk4ZWdedKgiv9N89HzOVEYA1lRbICCMJ9JwR1RKcbEFB4NDD1xts2vJ5aWQ4bI2s8kouYjYDjMMH
uq7UYZD/N7hgdsA6Bw4Zn4Up6eQvJrjr91oMb1sBRu0QL7LaR8952neMzUC+E5gZfrXJT74lxaeZul1+WmUXUhU3h5vZkPEORstz
aseFN1ezCaMVFskHVosrHGnOpLb9x4nunhVEVD8bbyzXOjxsE/Tj3AG2qO/EV5fy35PCRks/Ptekc03RMA+uZhMzTQ41HqL1zaIm
IBaTXZ2ZgirPmnZljQ8wB9dCxNnahcHKtpnJFA7P7qc3n4TFRVDYWxRexx1TgUPRLxTqVgwIOAdx3PNJM4PCtYt9uJd8/kjb9zv8
xoqtFFfJ564gxqQPHvLSHCT2TvBd772c9iDUBAPgjC6v4/tgyp2wfTaXvLu5C21dgG/t8z2hdZFOWEnIm6UDWuUHEB6LUclauItH
m/DvkMSirKsomHL/7l7QW0fcDAhOodnKulzHV9JV8aafBsu9W194VPYrB0SVqcZH26bU+XzARdNUngPfaX1I4SPwDchq+vkMJOI+
Iy0nWIcXtvqpHQHePNIUtuhoiJlC0hkOU9Z+hUrxwLzY2BYfnO6aFa/t/mFX0euThmtBr2LmdAvOa7737J1GYGlDxWU71ib1Zv1/
9dKXgp6l2xJMaj+uVS6wq25RdBKf+Izqd27cIsCiIHkbN1yNCajqUBGyAy/P9kpvLAhnvHRjECdYHdJ2ZDv3GBtPbn5IBBXzHfLe
DjUfrzzcVAyI7c0khdjfQwvDouVQ+BNVy8coEdXiusv27gTleuKQnTRAKGdV3rlloxgcxgRExi1L6Gx3PQQ9tw4SsHNrCaqxCEiw
PukULV0kMFZVW0bM8TxAQkirtOW9FLRwcpDL4neARHCDles7N/Xvc9pEqBRcMyx2tl5wZdmWm/SNILVbSOFj5oNv9U7EmscJwczz
Vutfrm2kPAy5QSQGsno8qk2vaA0FYcVvlz0fS112Frs0PlJagXwMnALGeQ9kEIfPzFfbzHoQM8St8WM2vgStj9jegvbhj61+uZvY
gkTFW5H1ih5l+xVpkc/wSq0TvGqjKZknGiR38v6j0fgO7WWuItgpUEXXaSrcAMpV3IiNWd/gsVYXSp9CD2TSDUPG55Ijo9Pt/5fT
NccwMljN3R6t6g9pFOhyZNqX/JN/9T+4Wa9LuKelcX4lokIKX8zUsdZ3d8oYNuPef6m+Mh9z/7TK2l/gvM4ghrt0UvCSRNEnFzL6
mMM5KcF1goxBi3zBBO+Xrh/VHJNCruIkLRJYoZW5J+QgI55+h5m8PXKhtV7v80RyNKfwmFU8APsqchOWq+j6/r9+Ok6mhiSJwE71
ppyeYyUb4BC3ZZ8AqqFhAJnmOPc8shMPG21hS3cSnaWnd8bhdAuu6ZqrSdpQ6gqyOZkNWGLHXLCZCtAdP9iINMsbXEN0O4CMvZ3r
T1xcOxOdvcN6iMxnq79gzvWvLG/ZRxHk+UypwGA77E4UJqwequZypmD5WWUL9Lmi8B7A1WSJIQC2rqVkgvrV2FBl5MTxCtZyd5K4
lcakDIasCQzOsel6qy7AjUHmnLoQMlQFUAwghBamPF+MmUse3XkmkUWG5TSlPOeUjkyFBkUlHn9tObZjoIjISt4Nrcwfb66O4oxU
sdAspdsDHLxDJWTGLjyA4zkD6rD9KwLlYHLQ5ZkWP2RZz3G0rynFtDqGLhZ+KR4D/f5wCyFXaTmKgUO8+9DEct5us2vk0bJd7roq
wHjrjeMc8tW1aQtga9G/XfTNK6tnfmVKBy5t0pLlU+7AdVqN1W/ME6MYZMR3Qyb7ljen3vxZUDzCzFdGd+h8B869UrkMkwyj16Fe
D5dEI12egzfm9yOufcNhMnEC14HPMvWe4YW4AGZq8SyEckhhtwHATiYj5o4r7zo3xupsFEEAl/wsoepLwpea68AMmU8XArTdOk/X
rd1QaVFlXEaIJ+qulctcmUw3JlMwEhy0QIPFG8wPwwWSkKS0+grClLEG1wpUB53tgOZVwq8QsZW7gjgFEovjIvtbT31NQVv6bT+d
5kN3nV9YU/eV4ho9iykDSK+p5YSUwSyaZQ5qrTq3HU4RAZuYxenGnx5FhHf+i5ylhqrAECgC9W34YigtBJYjgX3H40F2LkFgzznL
pBanJFm0XrCKdD6r/7kfZGZwlQXFvPX2mfy1L4DX2o1M9cVnpGCVUE8g3Fq0ET1JZawNupxoTmbNT24ulb1aqDrkp7wMLi+Uo9AA
7KBhNj3wo2UtklXnn/+CoJi5NAo0oByKm74HWWzQi8g6wivTqVGQJc7O4kC3tXRY6Wpbd/tGI57Gur/zNHUsX/4aUlvG/xHozVin
HHJkLjmFBX2YCZw1zPVi8i4XqOsGmcn+MhGrvA4Q4aXfb9KF5oKlef2W5GreM0X9kQf/Ie4ujPS5NYaRd4BDU5tIBWYQIA1rywQX
aCOd82rnNYoS0Ytztm1+8Yso45hEmJL2omsNvuq64aK4cB56VpcpE4e7DxOg39anT4CGaskjktAgfmmZyJgeHgOmnlA94oXJfLEi
nJGHii4XbdCH7GclNIQFTI6AiOrU/at4b19RQ1mBKakXu0slFRTQFw4cwfPKBwUZxiDHkpWohhgru8vELsM+2Z0AgvkK1sCNbdoK
Pj2e76Df+qIVXTE23eX6mIvFHg7lwcli2lTOSIMdA0h37t//RoP7WUwD8zojhi2BIDn+GNgaMOfNujT/jkD5sVYwwyOjU8RNBxg5
lhC/hGxdR9sEW4C+m9M04kkqfaCJfDedW96rQIQjV6wrZiDXph3ZD4dJTACgk1kfCSAJyIH4rMRqjI16T0XjZBNQWBgReASZ2DBr
ZrZBoGitp8fi6RyZlLeUwAj5GcTdvott2VdhTUDD8GrxdJYiMnNuMl3Zqj2CmQzMYtkiRXI1zcpaPBsNzWQjVEOdslZnqWjX4N0p
3UpNK3xn6Y1pdovcwYTaJTDPHGaJZ5GUjnXI3UPWfKeamkStSbCEmu0ZxYr4aHpNcFTUy80hTtE/W7AGgd/lhSeizGg88MeYCnlR
CocvFdt/b1Jr9OKqJol9EMCx9WaW0Blte1n76bEbUm1UX1xT45X8B3ZDYX2HaU/u+YhJwC+qV5hRw28utKPo23cZvtYR9RZBwN81
ZMq5ICiiV7gLqv4DnZt8TuKYkWEdi469a4qfjio2xi4Zbk7fLL9gOqj/VV325VvuBSkcIELILSDsGbiF+dI7H3isxxPr0a7EqFvh
cZ9XmqCu9aObC266HYXVseDHsMa/sxa9+G3eRuoRSNtKJ3Y/BSIsSrCFBzmrBR4Ej25o/PtfoJmcZUMyA3A85jK2a1zxhdWxQBbV
PItWCGAOLd0Ii4Rjmq6PUClERh105LfLbW5JS2fypfr9Td7bb6kT0H7wkhkIOnA4AmW7DY8iWT7gNemIqSzgzhSj677rGAEQjgqB
J2jufSTsmyiyBZy3TJczpxhz4oUDGNaqAAAglc4myuurf6AtG0/DuL/VAyL0eySckJPsmWkXYmfIL1iiv+YumBrBSi6H64Hwfdf7
8cgPNgNmtxEfnaqQvp8K8YwvZGymjGWzdYEGZSyY1hzs4Pbf9oKagMLmS2pYbGL/hufIje1OWLygIxQNaw0iLJjxwdm1aAIXOogq
iTi7o5GJpHAmTMO3ICWe46fjf8ieVMLGa86t7qBLrhPf4PZaoepz3LujhZfYefPZFr5Ip5Bi8AhmEzvzRbRaPsL50/5F3nEN22hp
qbxiTkbl2SjN7xjGP9PT4qx69G3DLRtkA1suvK3QQBiYPHxNLYgBk9J+zU4DmPIUwzDBfKlcf1nEal34j0LvUEY68MroTYL3nJz5
6Ra2EqSJsdottelgYULha8519S3steHDLxKQV4/QFUEriJ5ov/HyURHzpW6FDDDnV9lKJe5e3W9M05p1wyRHHZxvpInFlpB05egq
WmiRaO0sCUj+9djyWcLrpy4BvMzzX3PeNNVol7ZdJmj8fiX7b1YudFZd2a2rT/uuDIa1ej+TLv5H1+5fuoLcn9w0ntJsTKAm8OYV
awT6wlQtnEIqO4AbKcZ5kcXx89ZdDD2Dj4n3Suj3ee4dstsyLuzg2y91ae6kOtaG2OvKoT8uywf5JFI3uUPv8+7oxKok2TSZLNmk
igBBbOMsrTVn9GnbzXNPaz+VA3abHbgd1qo01Xof3GWqhMtmk2jbMzCGLNHdjKhGS+NaAiOsW74yZNUPiytgFI0r7xHSseaTdcgz
5zzXvXZxxPK3ty/kgf5UQNVRFWhmDJAPgLa2Lr21ZmgD8kcxtgZ1XfceHyJqtUujdPl8NA30bzjKJ2zMoPxe3eUK3WFqPCLKZrlf
CEatxhOt/qml8lRvhOF6DFBfs8OAzhFYp6UHpee44s+5DHdOqbuSbNuwIrVApykpgmOJUpZ8tL3nPbHqIlU4Brb7Op3CxjaHmgOV
2RjiU2a6ZAAchv9hpYmfU+AXGTCkKpAC7P4KSHtRclOk9E+DbRalbkdkV5mL+InthqkSD4K90xS+/ZnwetCRItvenl15NpFGZF/w
TxKnzXLGW+DEvdz+OL+3E/+Vtcv8Skl1iz/F69agukpoiVDTuGJKcLLTOlFsfztyyx0sBNyD/aAdflbHAMhnZxZL9ma7FTvvrq+a
HoAUKDNN/3ONbVWuJ836SatG22ySEkf56inEPivd1yceFJz3QgDWF7AO4muWfC/KB8DblHp96K/GCTi8HRAZGDqYKfu6/yvAZo/C
9bi/ARkzdztHUska8L+RlFkyaezPAnixlX5gP0te/sUa+jTFxTelkiNZOLy0+07m0Tx557lSQwpDaa5wlqwz9G0sXyIiAyb91Qk3
tPtG2baWCQqLt3KywPr6tXPTp3YV9G/3ktUcGO8fB9d81WYQAbLE0Iz+hjdLDk5PprnqG3woACPXKPqRJBgKLTa/wsT//0Sv+jI/
K0P/zxu9dBpwECtEFqqsLP+XQVLesKBFAKna9F4ALkqqRkLnT/bbjKhPEPfjV2jTwqPslBzuqIUnG5UHeB1OJiVhus88DvmTl47r
UjGD1MkG0yzRGcghS/MOJ+KRPOd3Zq7uhMBzATLUOr+jpVKmj1cxMioj9/eByyc8jRHk4TY4KtNRh4s7q4Xukjlimxwzkk+yGMZv
3g8+Fm0vB5ySsGU5JZM1lFJwIlOIyKV7C8gYfuzH9a5IgGmCh9nrhxPV+db3afoCt2k/wCiMoKPGoVFt607CicGNkoscXtF69SwY
ZrCc4tlyWREnU6UI0xBxXOAxZyvQYwNQaNPegL4nr0xapAPPnUs23yai0KUeboUHzSJ2OQzgyE8hm+rMZS/euEn66dlp5aUlKdVz
jaLNTapwMfWatmzafEmYe0TMmoxOZi3paOPMoPkSLPCyZfbFsRAddeM4zEU1l983ks8g1aGKC209c7WkcUG9fUjowM4PbCJpx78R
JK8ohmL1OQwA1uBqRLggzh49Lh+LTALHW2ZhiCHk8NmRJnyQK5JQFp8yDHtp5A82dtmhL0+MYO4svhVxeBfF68irFfL2zaOKFvde
sE8iOuoQzDyy+UC9s/EfGOm63O2ku939k4z/UdLFvYWJbsyQjhC6pfJTlwYAmwNvDQPQVa+GLl/NWJAkZsSk8yD50x+EYG9B08Ya
d6nf5lGIaNf5f5B8wANRdt7t7PptsF0gSMMmkuWASVdiUxgN6CM2sqp4T3zO9ERPgZgszPm8Xx9Ofl0f8FAZDurQaKqRwhciw00j
efYLQQKE0xL54YNzwz/Xn3x6qI86hlGG7eiGGG2nK528YAM7QBCKmv5z//pooFBcMO/x4tProqRGx3+3/PdcZXgYh+JxFmI10IUZ
34aO0/ymvw/5oRFVhcH1Z3hErRa8jMQZQA+WvlEoL/OqtEZD4q2u9sCWZ/DU6S66pHiH4lucVcZJ1tpkV/LIjN60PHdsITjdN37c
tYDbDc4tjbfD3Bf7ms3TSPnXvhs9JI6Ogkf3enJNdAgbZZWQnayLpXuvWqGwLbgq8hNhOLaCPwwysTIcH8Tcq+bwGpjnLXadDc8k
fPT9bu9iNNzmhKEvmao7+ajMxo9fCeRUdc5ljt1g0lxIDIkpbaMSBztuu/RkA2U7rccbLtdHnJpmAxSV9z7OMc1bfiMXXItXFoH3
6LPaSeub0QyJIfpex9f+6b4JS884hB0v5O4US7wWws/V+SVbpDhmJyQHggItyxVT45Lc1gtVCKd9sjdARPUhD+7lyC2JzQoU8d3m
4Ht5Bk7R6bw8QiM1krvmwhAfKPIXO+XpZL3yu6iHDB3Xghdrwnm96P3YoHLxG4QNjk1tdxzToQ3g8eKNXjLaf3TMAGX4IyPJTiYf
hqjtnjw7JX+EA5f4EOzws7i4cFKoYd4gjUP1s3URvN8a+eaqllqHgBbNBUBv+ysJBP8UB9NaKxSPc4IXlKqpewiRjDdG6MoYRY6T
gmbmbHK85+q8mJtFRAE1Ibj3FzRe2yyH0GHfRNXzPrndE1/1w0GL+yg4Dg0V55tD9J9OyuhukYPkEGTOQmc8Q6tSF3d9su9+9s/n
lDyegOrn8Xb4uBpjZ8f5DXYIoD5S0AHYYdt8mJhi7Mx5yGYGvJ6j2TvAONfJXqLdTGa4uAMQlnvlu0PCbVDW5F3xyAeA8Ie5bzAi
PTyL/Mc9bSgokAheZLUWIiRiSxiF3cHUvCmldLsXpAHnYxqRSTEWL5pxz/XHsZbvNpjr6nk+RTRRQ5baMoC4fnA8Vh19i+NGl+Jx
zplPICFc5B2JIBMHCF4MTNSPwLFmNd+5ToeGT4RnchWa3Z3kB7XdCtIFNxNO4H3X7EIKDmVKOLr8vBmD487PxxtHhAE58kxxF/vz
0i+hVPoRg+BnhzSh5jXZvS0XnXmkrLEjY1mB9XwDL3JTNnFMMuJtKAHS+T8qwjcdDSFXu29G+EYVdJBTjNLZBYtDsuL5kFn51TR9
Hii4qJZEN2terAY5JqLcmH4lbAU/j88DmZ54Cz+/wsvnuOb4NkZ2gUfKpA8KhJtCai09ruoMDOZzbXYxhWamtFruel40ggI+5hdT
M0DxInwA/CwYmBZha75KFbIkz1zh7q9Y9C0qh9EHs0ckPvIrlpRWd0wRvevxjvmke6vOqZPryHsqBhliKc25QAtczuRyxjEgE7BR
kerQl57nPOu4QbSSrVtUMZdD7tA6thU2t0uv0m1HEHjFWSM7GK1MWY96WRfNirwYbN4OrAx/Vhzccv8GZJrgMCMTthU2T4jTS0Ok
n0e8j5ZGkqwemoyVs24Hx7OrwMLk5Ui9bwnK+0taHBf/a/eNpZAfo+d3B8BlEFf6fBWe6OvmFYYORcr9jop4IsQAZbJmLf7g1lhr
poKBkGLoGFTO9ieJHr3K7F6nnst2Rdn1EQU87cJoAmjNvoSOTAy8NRc2FH0DuLXzf/a2Dn0LlHKMz2PNGGs7MAyE04k9Jb1qpEH8
mQG4SQATrLEQOyOgsU/QQO/yt0NgVNvZn2TBXlG/o6Kykh5b0rRxBHrgiWQBewI4eoZLmL7z23oFvSlNNO4/H589lcfOTKFezxIQ
HkOvX7LVzpIVCVugnCz0Btm1ugsV8+MRq/byc9iXK2HexB9A+MW7dP4JrhhCw02KjThbeFt2mJlEeC2Wj+J1lhAbnkpBzzB+ESNL
0wwFXLhK2QCcLsQR60wE0dL0RX3kutMiXXwy2PTBHMxCCa9JyouhWkK/O5S0TRYz8nt7AXbA0Q81aPNI0MC4cq92i9JlcqXmtcxR
0+PwZrwmLKXmRbFr86DGCT7GxgjjvTk88GMLXCeYOWlHi1vc6SbUxPWpy5YqSgcygiJP8WFxZQz7UremMV74mTlVg7RJwgmvctSt
70cb1g7BW2O2xGDEgdj6OoZ4Mw94+1F6JJHzrF+sBDGjYShs2hR61LeWy7DP9Gs0cJKcvVF2HNksXJLpLkBqK3fi0AqmrvptNLRT
M4DMKfUfvBrck4X98UeXIFqIF3HDYQDwQZPslFtG+ODCjcg5QiGpVuDQ93yCbR+N9Yf7i2Ab7HyxWDYn5Vn4GHhSMd6DCTdan/4k
fmVvWxATO75zxK43XZJL7wOokiGL4sEMeDC7COUohQFiVCl9huDXdcIkduoM5sczQa5fI0vk1ltrqYw9Vh75RsRqasJmtCXTb9Ju
w1GuzQEBWMoj9i42jS2dcnwBSQxVK122xKR6uKsizaWVbw8laSpikTaz51E3Zoj0bxwT2LLBw2Jdosu3qa84IPPnVHTbx0ouc+Kx
/NeicmjS1Rs7EAKTQuz9ma8NwIygEvyb8MWdUkvddmYf5m5AHlPM5/9PqxVceNB5AS84cGUVLGCFjZM3RpuMTgb4islDhUHMhas7
nFhlLH0zqQBLkCTXpsqG1pZHfR5CxRBU+xmhmQl3z2F4xcPnAo52V9qiv45O9uLvhC7fAcOIVIzRQgOADkZnSrkT/G20f5I3/mHi
jiwODEn08GxG8LraTUT6Y1FCabXIjM2UuILWE1YVLFbPKRqj+/WauMHmPtbnwXqUNfSiOcnvVIOR7CjdysQFua0FX5uzTM30mezD
sMewR6y1sBNXfktgBpdQbCurzFW77OGccGfPL+0wJQsX+bshIPBU8vlm54teqkfsIDckkX5IgYcEAL4YYfyXEWx/u3Cj+E/n6Nrg
RGVnKHqhXctKOay131RCsnyUKpCh4EAY3sZjAOf1NhGvT94jQEZ3VOE+Z6bDnru2JS1+MnG9Bu/hlSHj6uKu/sSzUKMLG2TuCgfU
nb3fY9Xpf65ZdbIEYEivKh2WHCxCmYrLmSDya38BRESFr7UvtvaKmt0ZJMnGEO15QyKEV6PbScPJRRb64skeIiiRkSTcTHYiR3ro
/Jd05UXxTTc045oPQNgwxWGOZPYS6W0wurbfVaQWBG4f3ZJXtxmFjaky4I8NwYItYyDp5F+liZRmjq2XT7hIVZ2A7uDw0/ehsCiy
bN8bIjW75cKWQjra4dfWUaHw39mvf3gCgJDFLQVyv3kjk+ifv7UoTFkbOi/i7rYRDlD0MNuNfs3KyIOMliF+fJDl69drno0ecfzf
jCDfL/Tgj9G4gCATyzxe7NJG9AZRZwTcrr6stkj1CO4QHsXXfF4XPy2IGTiromttZ/sMTGZHcla6NA9a8Q5NQWKbZNqYxIDu1qlY
k74cWkt/kY/TYQoW/8DMgsHUU+6KrU2w3chjwOS8C/wOG1RyswUCWsi2Tlh7cuZrA/FYZu113yNO18AMtGFAm0SYvs3Y8k7t844A
IOSGO62Zdvn5cOZ5inbKh37iCMWVA4LF1J55/1Ku6EFdY9b5VZHrgcFRIL/OHtzP9eQS197ctXWvm/iOVlXN1A1gkAPZrzBmoR4c
cFuq6+YTnGBktfB+njAtfUkRLgikKY3P+Utp71usGKKZZuMnNciWMthPyOY4i+qNrWdAJNAzDrUv4amyzOB9pqylEn0Mb4hVNzas
eVeN4/UwCuRewpKFZwr7QbdI28AklEbd8Vhct2gthRW1bYbCNqKqkDYxdrt0b083PhkgzMb9M+ovYBLTnNhzXHlxxBsTn2M5hlWy
3K97oShZfJMknMVF/f7A4p6S0xzXfTU0DabTfXjITBt4pjIPYdxVGj1SiupZObtpR6PeQiPXpc0CdZdjc5SxgGkEQb3U1YcYONiB
boIp3ly2GQ2UxoRS6OlVI4VDGSVvn6oi9ZqDkx2pKU586MaUtF90ZTH0/5AhWwEamm1cKbEpoJ+Kdb8mqw5N3TiKO4Oklw2ryQc7
4ZNoKZ1oGXmHLl0fxTREAxw8K9yd+v7AC9dbKWgg9nSYUo2Bpa6Np21AGCEGsI7eMb3udarSa+uh6xsT179yNFpKZqjs18y7MK7K
jLLeXvePz23ZmkLwQloBM/ZAeVK5E5l2doQpHSw3IVCmgJRkZ9VeiK9jbVVVahV6hnWWbjlmD2ChNhM/0BA6G+Rbh42i3fUD0yYw
GO8EuryJCLGmDo6s4Aefl3+1aMOY76J5GJHFjSzufZvAZ3clZTKLUohtPYL2NlPWWv9Dw6sw9iWlvhAmEbnCl21imwb/Rk3jWBDI
xUp42NAVE3jvIx4hv/5bsXPn/k0Uy45iE9MZwjkULo9EZKKMfpTU9psDkPrGdi14LoUOQKc5a04Z++2Px99Pqe2rfQyL1muk5tkS
+NqhMos0VqXjpWbFs4UMlzhpQq0GjhozlU4LByYp+x6HhOSUogbfoAppvzovUKt9eFhrap29BKuInpoVqwEJroBdEimAvyd1KxjO
L5QYnJ+2zqg39JyoCzJcorxARYXBHIjhIhSJysFJOwuG1Cvsq1QlxibhGy6hLXUjolvOjCmPd6VV/Cxi4tQFvCt9l+cEvz3s/pl4
J2qqQISbjP2hXjFE7BWHGN+0rPSBaaAPRQ3x2bRJ+XfUT98YeIz410ZMa6LIcW1Ka1jGXDgrtwMO0eVjQ3dRt6HBlRHYMiPBI9me
SBP71FkmDa/CDQN/pMfxOe0rEFbdimMlAN6p/5Eilc2Qp58CwBcmuA01k796tDzJ/Cqrlgs26PrOTBGqyt2ORBin6k8MeHdcn/KH
chfi974CpSCjhpexxgrPTXQbK/NHUhdMffl5BooRo//KpZXzQ4MwefF44DFc5EifWsX/U/X9R3ZMoBgKw03XBWl1F548VfuJr/BY
vw8Vh0sN/BV8xrWiTYZZ8lx9v5NBxnCPd0rafoVnALAmjuWPjUl6D8wz4JKomkspxM+zt3GIBqGGSc6OG6qtIUq7uUUPMphWAL9y
sVej00HrzfJJcvTnGcN/jjEBcfZ0Deu1VctQrNS9mA8zCQEeieiOMZelR3NzmhatMIpsRlYJhgpWh1T3tJzY/Ffoc+RVW/iTt8rp
iFsW3mLQfVt9Km/GOrxPjYFoUd3OzzTuXHUUUpL+ETMmsi/dMljjQ5CClDppQ+UBC54oH2cSQntIMIbrYMGDU2LxNi+qG7yIF5cM
qYOfLei9n7Yc5JqEfFtDfpLPTmV9sHiH1zGpmZpvF/QWFybzLRscvj3Lu8bySGr9MqS/1tQhxAKWIgCNGbCD+HNrw8EQzeHZ6nep
y4kTXRqXlLpwapPoMEAVM/2TklrdgHvP/yvnGd51DXsOM89ZK02l1fc3Bv+IycAi4b3LmkbLnOJ7cUvmrAeolDSp9SS0YXQUci0z
7FiMfKJMhu1OIbGi1f50YzywgcPD8/uovMAdyFUHfpuR4qcwxClKWqnc6WrAN+RzWy8isYHU4mpS4sPS4oOLO/Ejab8Qbz16rc/q
v/oD4244sAs3yvuYExV3l/DN+RBq+oYUXJ+n2bkb8B8SzQ3p8FchZM3mFcmBZ/O2MPk1dhhVslmc2LJGQ5DfdIliqXYnJJ5azAxn
y1jFuoo3t6tFvQWg91O9u3EbuGTSDls+A+Y2HuQ0fEVB2vxLEDY9JZlqMaezhBr5q3rCT2eUYFe2aM0QytjXVdOoA1w/D2HgwTxl
k1Z/ERu0ZLZuHdLnKNkY9Li5Ev0ABX8aojAoBgb+qOOQgWIkNrWLsgAlzhjGNrRfXePy4S8eW0XLHjy20JkOPgMkFciOUzXnhPVA
v6V0lJumlGOpm6jQ1qwdFaXAHLbjU8sjhkqr2P5Q8BdH2T20MTqYGXOa9USc+zJqSkXTD3DuP85SnBtxSgD5xxx/HH9Aq7FVs0xy
uyxp5xXSiio0fx3dCcAfBKonz7MoD+bJEwVb02OO4nRGIu3gL0qLXrQlM01QI1p4twhj5ngVgyJIJh93+CvRy7s8yT7QqbHS8h7N
dtaDhU6K5RgOV79J9UPZLJNZLRN+o0ia148BFTj4tU4s1OueLMbVb69CuFmv3Bo8fhepm0wvgjnXvhdTXplDFsj/wx3qt37nEQqd
cTCW8dETO+IXn9AHN0ZWvAJk7fdeON/WhPLQ4kQFADzcJnDqCvnPnu7vPfvevRBhwm527Sva3qd5FJJo1HnHHB8O5qDiRUEsAqFy
iyjabwYSmkqwbhvYx746o7KgTJ+kwGzn9mDrV0qpyOCyll7Uy+M6dIB9/2WKo8P8UarFSR+n34hBKlCSs5X7nzxxLWIUJyVbvHmB
lJ85Q6K9GRQpHJ8nirWZp5GT0a1iZ+yILVxnaE5x0PlsUXxymbtH35l+W32ZibmiVtXKeLRkaoXGa9PSIAuXkK3ESUCo9zgtxd8n
ilaawVOqdlzFGlPoUdd3pqUX+z043WKVQfvUKcrorim6Gj1rJd1SNsbVZqt4+DODMTzY/M1NbDz5XHjOjDngYFdOeJVKYQ01PLR/
lCZd8wcb+/lZa9MnHwmhue9EjAIdP2qVQyYHUUeCXPDQVkOu0iufWw2bA+PV228qfIdtx4qSADjHdJ+EE9rXYfWHHu8F6Au7Vhye
k42CTtQ/ojKXDojFScgAhNE2obdD6HovG28JBf5yECJoFO89IOKRjTwD+X7fC4n5g+Vqd6N6dacGfhEi7ReE5v1N6O0fCYIRJLZT
Wnu8Vp40p7hqm7rSG74EeUH/YLCwXm9G4j3V9TiMEs4F5QPKnaARYcL74ckXoNODjNYYEjpjojUH5dqdj1nxt33UCRl2D1WCCs8Z
snlQCtQm9r9YLqT0WURXT6x69Exu2D1A2dlNDeEglGnP4evK5IW1x4Cnw39rZ+qBhJARnScw0OG/L8DOb3IAJw0jyhYq0DY81+8r
4LRrpdqa72gn0vwsXfOEXOOLPv9Bc20uW/4tjaSHyxxbrG5fhnSex6MnDotpaetxMdDyaryF1uMzmETw0+k7gackJ08kJVA8Gutm
kNYTDdjiVXouKl6oYLQKBLAtkI2YvLAd0Tu1lzy4iUeOnL4Ao39RDLtmLggwFfcdIAOx8EdogSKQZrXCQpBolmlmMGFRnfEGxVDQ
ctRwcElbISD7IXbXotf1Ju2bepQKyF+14nFO5Vwy7ZNOcqB2IphTGoltOXe4fo6fSRLirWZ1BLOA57BmDz2lYUY8SOZlEHBjjRFW
jBQ92MAn0P41BSgy+O87M98CXySV1ummrh2P4NuhAeGLKXjjmeumUdNxx9/5DU7RVTz3665zMaw+PA2kQkoZ45Y3R7Zm/T3TSe7b
kRmvZOK7tW6iTTjWZMUjo/zbLVetfBxhG559kk/HwzrSVUN5tOTtolm7DyFEMoWKGnPoptMVJDmQk8pTqTwlZQPB0Eacpsfrg6cL
qFTFkYwgVv9T993dg302cKXcYDTTzi40kxy58eNSmv14K8GHwn2T+rWs9LQVtZYwlpNIiiJMFuYZnKl/Cw3l9CSyWdeOConUeVYo
W2Nx/ppMgCL/XETnIUdszbEAUZ8m26Z9EGNsykllYvYd7SgYI41WLMWoHa2GAf7UFpdW/efPA/AlX8xba5ecIA6FAX//CpL7g/nd
RzPyj5beU+SucbPiPpu8M5wQXyGYVb3qoaJYaInGBGKmkpTUHaXTuyu2bGVSuDNs5e1w8hQ/37bPcvCNX68NuhQTX+SlERuim8wV
DMaV2sWQUGt/G3awkzSMexSigX1Op75LuAfHb+HxvQplS1SdAZM5OyHHSoaMxcn0Ea2QCEdma8HkEcXDjWAGyRPYZ4ZYeyrzQo/5
piHL6a7wMSlWCbu0j70jj4s8NWyIeRKjkKFP2uvfyG2trZ8WoCLiDfmdkdFb/bw6QUBCCONw1NkQYt7eiMD+Y3H4/051rr/Cx+Z2
2Kgp/+Np6ZqKY1d3Oh461AvjgWdS/7xAPrCjLvVhE3GNeyzzsIaNjTnajLMvhUYaXobfTWFg4+gFMP523gtAy9trUOF1bLcQT2rW
Roc9xJBIDuLMG9gEiB/mRRWgI8hPPaWaBTu25AFSv2vCcTUQejnl3mnhbyxIr4JJ9jA34nhW6/W07wNG71isFdAf5QDCt3VtQPfl
XxPxbmmkjUr6LAfLBsYpTIW4DFgLA80XcpXIaG3z3AE8HBND9LQrnACDwDVQij0rVfNR2K7XMeuBz8Sf5O6jdv5aoE5BFzvQLRar
72aY7MA+5wDNVEy2j01cu09xX5919SygSjM3zljat7iKDz96CZOGay3AozAEv45Ax6wsMxamj4sIuowNw5vGEpLqOHjiOuU557/u
VXOCGhj/Ho6BDm6wgZvlvOGxkYiH8t0l4ti8CQjjz03IuQwbIA9iRLWKgX0+8ryEsEQCOsNgbcaG9p83wK+uWCiBC5nuko026KnM
gd8IztHbf9QAIo0GuZJtfrvxFp1YrD8FFeDosW4ZhTyvy/+TmxNWDvkJPcOHqrBlEoxjFzg5rfJ897oJ6zyU5B5wZgi6mDQziuCO
cJEp0DILP4ocagEOn5hctKNYtkDS3kw8AQeJIJVg7xBt8COnBTAwX7BF9mFE3Na2MKTp/EnZKWJqPV9KqtTx4zWgQJIg1AUx6ydg
SibcJKaooa8/wrQHdMfsRR+6aTWyQraiIqKtmkLfqJCBu8VAgEQComWcGDw69xrps0vFjOJKlIgiTgJ3Lb6tmRKYjAihiSnbSvz2
AGyWtFbCT464Ez48CBLvqIhupD3oLwUghU8cOfm/F4IuixR/izuNYhCU6Ck1nA3v21LFESLZUAPHPOHc4qI6ZzRLxVeYGCSpInpg
S8j8maZYUbjzWePuqCTF8tb1Ih/MkEhD1ehi/cQnOo50IWGW8X1tO+O2AeuueWpJjOsZKhFWQ/Rt/WJjkwnfBxLvqlVRsc6EGA52
pvoPtaCsCXNkjeZ41cqDW9BtvygP56FhdcGCZLvSpGUE7tXGPFr2dFwLsAWC0WTQRJ7wtreqToRX6l/uu8kMrGoWGKkq6AIwpymt
xhK3a47gcX+unHXkxZurAugzGlTlVLOCk41TdPjprMx9AHPACnXbEZCW90WBvh5luzhFs2eeZTWab0ccaSM7q70+/oQKb/Ls3F6R
o4Uw4zyqxZ5HAz8gE4zR933KuJVoAD9oSawk5T5Y1d4dPbEFkqmR1xC/QqzVkG7Qqx0WpF93w3tQLFzzbf4zCUxWTWnW8Hj5etkq
tLXDvlI2P5mX5at4sXoo/sBeaMU/5+Pt6NNDAoFB8Ho/Mec6JtnZOEDGXh9mq6em3JSoKU8Jp/UCfjGZM/xQsjDydAUnIZbET/1B
p/o4kg4AMqgSBhRfD3aC1PdXNBuM8tKugKpQz0D4YLW9xOxq7qOgySoTeNNmqxnyqvH9WUWdbDZMJ7rjwKD+v4wyu/5y4a3vqPFJ
36695gP4OBAmaz5f6948Eg0DMDdAua+TqPQH0FrnzjPl7gmONtr7FFsTGF6rAWu2CGTKc/mvvsVxd3OmwkRO8HAWXynl2O2eUvXR
ocdie5mlYxKrkBhqyBHrmE218Rq0+UyNPUQhLT5B2CMp7nCfaodHVXn+wwt+bsws6W8Ab7IYKRrywoN3I0g+KNT0ZpCis51UMDG7
MYxkkz0zJZfWt4/2cdEpaGQ3Gtmq7j6+yEj/UmICWumUenagsCGWX/qPLc7z4cO9oNHxYYhRGHA+RsiFgy4t5Kyyge4UTRwFknUU
EI3YUjV0p9pNsuhhG37mSH0n5uWoj30qfiOSSTzd7CxAkwPC0CV3wjz3N2XdvI1yFOP7yvr3ucpN/WlkMafcBBp6xeDiKzj5j3iP
dvX6TPYJv2PexXrSmRxoodqLrb50PniIXck8A4rhI3fLuYb1OCBXfu8m7F2ABF5vwk28KY330td/q8KdpIXzPONX0gO0XbKegaQ7
zAs7NVi28E+T+5tk0o6dZ/7thcr+PDnyfKabmcx+1XkaJBwcYnusKVHolfFl5SJVmyw5UXEAwv7AVZf5RJcM9u8q613cm4TGCcE3
/N/g3h7Hws3RNkwu9iM5AzQ3vIEui6m10VZSLjc+GBV3jlb7yCLcTSTl6/MVfUeuf7X7m6GdY3NWmcdrAvC8WMNrV+IWQE8zzuS2
uSb8cYyi1NuJzxuj9Vhe8D6bT61mmrLVvhP6+PsOAwDInxrImaErigF9SU4pdAcHLqpyE9/oVNzHjBf4nuay5tEIH8MDxE0Fq1pj
xR8IoVjl4K3LVk7FxGIFjmRU+mAw+SKgikD6nSJTcjGZ1XMyq1Ou/IRmdwcDjHNa7zYtZDlBLBk57T7eZIY7KWGFBQ1IbJy1rfwW
PzoFK9LRWCXPn3o/yMuTwfFhcZ2ya36P5mdC9HuC+sli/GLRoU2Moa7pQSsnDlA/0pe/YxZYJxVQKnYd6TM6uh7TJREyYHBmgBqm
s8KlQL6oCo0AFKBxI+l0jdG+1O1nJ8bZDAufmB73OxF3VUaFqO6VVw/VuqsLFfZ8o4R70wXwy/lO/gtqYP4X9stcBrwZxalt0Xau
DEdWh7knPS9029OyrgveYC+Ai+EGSKRyReS+MOgSYbxHb9nrHR8VWht9A1EEggPZt6mk/759g2QfzcLnCcaeg4QktwyvfrBAgAUE
CiIeNVwIBsWIDQlhQmeVcLa3FoycvO2eStGAJ1z98Myg6d4MMTd5AOBzZa+bazpJDVw6hnVJVQS/kyFH2yqCUY8KLGR0ib22Q/dj
ICsrF6rc1IVlI8gAFdb+lDghFj95K6ZeAUJx+rND+age/dasnbdvs8GDP4xEbbLfqHqptmzAuimkm2Mo4XaAbwWzUJgp1tAXNPuj
kSapuZ3LYEjU03gGn0qg68LIfnFMsbtuNd77vDUF60Zcs42EMXXHfynQlbQQQtrpG8Vu9fp0G2542MdWAM+bpzVnJRIXpLElhBF0
mYw6bJp18hiXRYIwylzsYYh0THyTuhx0z4/VgMT+Gxuuw/0lSzO0D2NYtRvYI0DG2QPLVl701NNqu5Ha4aDgrrGr/QxjEJcBTgiR
5EKvqG6GiACvI3XzhgNnW70Wf5PnL4wf2gIri0MA3GqLqM2qaAJOE/cp+HmxWP+L3G/NAXwTjVi5F0JKZc8g/PI33CSZ8Lv8tk1g
J6rztvefuAjUFIMhZUGNm2LZt6MxI/4SoC2hPfriT1Fd30yHvuYR6Ee8ktbMYH1PC8tIngjs0izMuGvk9pSSsPA5qIQsu87RJosI
FKQXGTXLA8usA+iheKIPqXV88WcP0BwuFP/Ls9tuwHUJECv7ejKe6tWAZYlvXiHo8KSEHqi/1C7hSVAtTI3NzML7HC/3nVHCGGak
bCtT1Kx6+Zj2AzbFGIrYma5yzZrlnEhuQuiWwCsXZPSOUNCV7w0fIUaZ6D/kSJfVJxztxLg6rh+H0WrfRr6Oh9s43SUiO+iGQtyd
R72y5grdlUNekxfJJw5xxXRWSfK7wKttFI1a4ugcOH/4ig3iyXZQmrzU6JR/T+2REWfqKc+bbyRstZdUEkd4kWp1ndp73wD9+E0d
jO9/ZPaRvnJzwJWPAmM9GkgtlYZXirgcNcG+ZyLfT+f4gOyqYdTjW8K17N1df4TOBdgH4BQ1sUWbZeWMu8DApXB6Ex8Z4cHcvuoy
g2tH9Kr8fEJQVygUrwr2qUyibUOCMHFbKefzoX5TvCKC0Ifm3G2a7W6YYyhYx6gC7QIbk8vBSn3zM6E/pQrFhz3qJhGXidpwYjGD
ETWf6kgU31YmIkXxB57qSdlXh3t1lMgYw+sEZo96X3iO1hxRPslopaYDSn8vefpMh9OmjgG1P9JlzcQ+S4TQGCLhRndC23yboh9N
Yp1dNGzBn78Y/nDC9ocUTnJeJ6ZdUt/PjL+W+33UigmSxVAq5sGgpVSXouNhNMy/nVutZ+DsHUwNHNu3NXafMF4XxAh7i8lU3x0Y
fhXmHe/CfPdyUl9aPJC0m0q+RI89x9u2Rbra4LZf7WyDoB0Qyu22rrY1GbsFgfn/mN/cMVD507FihCoC3LPuc1caJkRJtF7Kp+6n
kAeVNGlLPkau0zDG9LyBiwArLKpnTxpOSxEGEIqglCeWMoUyh4/QmZwRIzYy2m0kJFJaXbd37nSxmIhNmZdklRezVySgvjPjjd71
eU/sDDdc7s7fzjXADMx+1lm18Dj6RGq8YJ69yXPn1ddG228bt+sNNJOyu4OsDtuTlklzYqeKPqJn/spXP3+vZ7mf0cJaN1b1NtcC
6gIp+OId/Db85HYHqkvIExq2Y74JtkmUZneS2Bc/4Fn9SAqejY85DSqWTlUR0gUjy4eYLmiHT14ObhIs40lVRbXGvxZzBJIM8Rpl
IYKde0BG7VfQOCGoxyQChx1aP7SiqLKbgBIjgKN75zbSi8cZY8IL6doucSSqSv4wE5Sf0yQvcrrjM5VT6RE6RWm31/+SAGBt/4np
heFfMcf8eOCGOuSCzgJJXwehLpzTHMGFJfoGMEpQk3uceY/7GEN8eim+xg57Mf9DfqGtblazB2Lj9IFJ5u7QRqs1bw0MkWjrZH7k
NmDz/6ndAAIYZ3kQayH5Vhhhz6pD0aFkfS087f09DjqIOmPr9pfoReZeYFE+39TdPQyn68w9DKZUu1i19FpHdyAWEAo1ZaO8A2i2
ocLQarFMGJg8pmbM6uxOnRAN+/anMqXwxq2Jk2VqOlZagqlHjUj9Qv11AqMWOn0deZ/F0VJ5/10B+UcKF/PjPoK2SQIvFoXZzc3Z
6HF64J0U8Icf//yQSbu6jRiLbbcoCaN81XWIVMH1GUVnFNgb72x5HV9I4fYPu3nkScLIEyGsyFS2UB+VRqX93Sq/+IYKb4Nctr0K
TZZj+H7mYayLNGhWCPAYNBeXwMzU3IN2aepIBDNvny6hLvO1C+Ogu4DsOc++dlu548keZLlj9FgQl/lhGHlGjJodM1KT1G8rKwbI
d1NHmsIR7o0VfavjGz5kvcuPJxrG6JBCEf4ovY9wFjZXpJVKHYnW7ax3fU11w3baYVeQi7nRDQgCf8WRTfF+Zab3RfMM2aOn0sUU
NlYvahlKRP+0wWoiO8GDKAp+h0cVXSJVqMSjnbBsMUEfPtdyZEX2bYVCfQ5cu6/23VqtTbCoWsJmDURho9jz2nidS2SvL8EXDADo
KV7zATEGxo91YeQYe+F1xlz8giSIlGt7AXUMr/cW6la8LnK//7RqawBA1thxmB05iuJRax9QNM3S1u2QuIPGKrgSlLPtegOtTzpj
JVS5RdrSGeuazAc88SXmybbUF8nbZQxP6Q0xzl2ebhWo4dYt/qfq0uQQc5MgCDivaKauOhcgppabi5/1YpBaQP2VMZCTXeX0A6W1
Uqtj6BMyq5qaDOv8zffpSwd2W8an2iR5z+6p/AxpvT4sgJnx9m8mySPPfO4mH37W/skVZpietX4WV4Ynl7/QQx4lOMkvZpnd3PoN
zdioEIfX8ftdrdxQNv9xwpQyq4qhr19c0dI+5QdeJFDwgfLDaq6ZkYBg2IIHl3NdjvJdpjY/QIfiI4x6EDOMG4aBPTp+ScY61H72
zmC6KurCjCbGWosrDBYeuEolq4r8KpYk2cH+DtHrjnnJNpL23qtfl34wWTLZSd9jwd98Mj5XkGAdm3GFrIh/TDnXE0R+UWktjA87
obBmbShkHlGxWiwsIr45A6mt3cR46ListNqHjPBo8f6WWCW+rXvALyzLa93i4Hb7u8oDUwSdHWg6f2DTcQqgYqmYOzqORHamCNP8
lnWTtctVv4lxCLEE/M2bzTx2IGMN8kegZh4qb/hQcwYrLSOlBukEAEwyw0m6L6BBv7edtINju9ZT7J2Eub92mbagtYJnUGdbGT5I
xPKCsrlAT8Gi0hT+2fdQDrpzwFYIO6KH29PqGud0Q8Wtu/W2HXdqkRgKVWK8V5ZWUEC6i53eicfsG4arLMjV8bMOExuGXT92vL0h
ukC4d5BoMBl75l/u2Rggj+3pQA725/mye1D7rXdXuCgGpwsIqIWS+ur6XKe4bIb0gQRj9QjpQwl2HYwDAWK5IrIB68zh9xkDbOVC
PqgDyLNqcjRtO9JRU4vneeebfdvlrXkLyiuw0LmCgV0pTkG+vJmoEdwegu+O9RKPsrgDYXOvUrzMX2DpZXkL+K/YBy4SkelZQCah
Ld7SCOuZWRGcmsP+JAWvkjQ9F1rm2vHin4S1r4OGF8Cj9qSOdrRPGRAnpI3Tn6HJrdQB6q7p/VApBJ882r4yYrw52PIGssFcGgOv
kvD4/DlozReoNdBfzlqVjY97SuDWKknabBWSLGGtbHHpsXoWsyfA0yg0fA10fqhtJl9+K/IWEVzOyHT7Kt4QoBX3w5Y98hTuymm7
HQq/Ls++k812Qs0LoL+Tlid1viNDCqxIcM+E8Fl+ld8iVleUxnEP1Q7lE9z0XrdKxKIBQornPbOtPeKXigaDP6N/CAQyWsJ5ANgQ
+ybcrq3U/WfQEkw5UEVC8mn5qB9UcGoRyZMssDQEEAOwXgz4lwy/Lq/sIHYbAHy6Ne7UnlzTniLEp/76gubG76NxnEpdfjiu5Ikz
nUwM+La385+PFzrl7tkMVW8CdAeyk4vxT0eJ3wjRkpgxHFFdczy7iBiVotF/aIlDLsmKRBsw+njMWpJ29vPbzdREeO9TqDoytVXQ
LUT5Q7EV3pmQB/qOUP0SxPZWq//AGYAdWXId1ImuOb6vSIk990WzNzwsGqDc+JsNOih/F15q4LRhvRqU95XIhyFq1ldqYqFPpYDv
Ax9yjCKyHxi6YMVjvJNm+0IkQsrF1ckQ7yVci0IuyjqRRhRlUQ4bKq2nYo19mXrSuin1edWw638oFPsDOzdVwMHz5bSAauPxj4oH
ln35YmParMtfvVp3U7+d/m+1uNwUOiEldfLc07seei4UjfdQHAtPGaUFmNPtKcLj0nJCdTkTr54kf9txCepZAwbOJAqfN7YD/0RO
o2qFEWjKBgrmz1ctC0j/aZdHZ8mFMX0SVKlsy5HKSiaj6QIkJjdV43ZUjTd9dP39z2bLNEMGUWZ6VeP3o3u5ELhUZeaIHjuthM+X
HljifUOBbJ+yWXYl/wkGidPNh2b1BCoWw6en0sNrhnHLv74JUzyfEfmVJj44xlnCVFhDsDfVEkF1p/K455C1+C0pDRspeuiS/rF3
AvpbUVZuqEnXYY/Nz4JzDytsyU9JvZnkkFRHd3yRErUuCXWrifcHXQ/Ey/TJFGAx15nAVwGrSllxORFmIo+MqmwRjpjHcf10BZ3E
ITbhz7kF+/87FUDvKyaQ34zLA+3Oz0zOhOFY5/Ct5lKBCoiO7ZzhfuXBxC1CnntNZxkcHB40Smg/fnZqZpXlrUym+nwEfxU0XtLQ
Hi0d69fM/oiGdI1FFNwTEnDeE4uxc+w37Jgac4lAS8SKpI2jlX0wLYnqVQrFbm40EpDk41y8eoasILVidqcnJe7ufTdyJ6fJbE3y
3O0hEuL3NiJm1rfAaTLmUkqWR/cQlvbOsz8ZLu+mYftEHMD8Ot0cCeBERSs7eJTWaeOuph0D2Wbj83p5PFuWxTEruuBEVE/AjrW7
sOF+yTHCNK3BNE+TUBkvY2KX+dfOUnXYeKNmzJ3zi1VFMmUPxCjSEZTAo6ra8y8Q4H0xxmhBDYtG/AGFxOT/lVbMTD683ns6JVaD
mcErPm/SCFwJGr5Ijkfv9EmSr6C2RZ8dmzeh9IfYUtebLqIAS/kkb9wNszg32a7xx/RrDDhf5E9ie3q3MIIzvcLTwS2Qu5CJsZbG
a4lPJwDTZEs4B5eBLC1I/gsSF34e6DYKUnuL//koPfitBuMT9eug+Ya7ul7mfu5V5Rzn5RXbnWaFqAJzWSExjYN+BjhSsTtp08gw
xeXKAv1wHSMw4WLD4aZbzQL7MTCHi/6Sh0MsEdKGDOXbElmKjDehvHpkbFa8xW6EyqK2R7Xxh39qhBHImv059FHedqXFofOXkaGj
26iqAWC7rM2Sl9ILHw+8FH4NbtVXnv1EpSKs2VC6iLYoF6qpsZOpvAVYzlvtN7KCNCdoKuet4CwLVOW1bJgmzbtBKW5AJYaPwLjs
IzgSKVTjFwUV44Vo2zcFvt0ctFechWEpTUILZqvfiBEyiHOLUlnhcsjL3QrdrjtjM6y731QP7XiS84g+mnoZ/WUGROi5WVcZf3a1
WtmFbfTAv1WS7F8wBuLw0IX9DvrqvnlWCLlZXwzPTnpdQJRFCatqfXorEQluKn7SXE6Rs+Dffm5CbWpS4Yau6ZaNoqhxYkTSal2k
S+JHtSu83c7v5paRREc7nQcy1GLU9BLm8H7CIHfE+uz15DDYZSg6RpuhambPrG75TsF0dtfobJI3/kWkgmFnoLMr+r+LhKpcbjv+
Iz5Uw1+jT8822NpWr7/Hk04kdGZpa49y8j/o23qEcYm71QkdMxZUMyzhQSLWe7gSGwquqmQQcdNWWUUGTEQPqFWQEa8/TBIn+xkt
yO8tzwMLn/IXusOhkDME/ocXtGEDQVZZ2YSjDFJrit4xR0XwyOWk+Svgv8apkW3izTBkUaqemU/VS5w1RhPYBtMx9XTwCuO9sY+s
wsp4y1gLuxC276baIvBdBPfC7IBTG2oHMmZGNf8a5sRGBlRscAJ9pFPDmvI/lk/ZQzzH//lF8Cq2K0ObVgLDT1NcQr5c1YqZs6zV
dbnoUbB91sfStQCKKX6D5fuXKfCkNhfjt2lnMn71oPu4HdFOQKzRta9fUHQ7RLZDXycorDJW5REdStm9bmn+IxBxXCfr8CUUVeW0
FnsxR+uI4PZ5qej6QqWjd2b14YxTYLyY/Bg729Q1vYsw0/EXBrlAHZnGWVlOGgA9OFJUwu5+O6Fl9yXfI7mU0I1NSf7RYjuzfhBl
rxUgJl3+IbTnGU4/4JPY8Ks0ITYK08nEAuKe4j4g9Q+I92o/FtdiKEkDVddXAeavdJ0tHUhbODXO+Wpq0leU3k3txB8udjX4WB/O
P20plyMhj/vGPpRUM5kyDT9BqHJ4zHRYxWl5u4AgbCUJlY28/sauus7XMqxh2d42ICChzEJpzx7R8yFoPUyt4xtlcc7sw+5SpR8y
In4ZAxqzi7loC/ibE85uy9Q4N73s/vHoGZbi5qVzSQdK9odKiuVkhlgrXDX4J3YOPWo12xAekHhKIZe1X0hyTZ8L/b6xOtrrEvAm
v6Aux5zf4jHlspwlZ4MxR8aPQ+nve6iN7cHu7mOoiuUnU8iuv7XSChurFBi01OAbPDJZRJN752Y1a4/ocFR0zlT/ikX1iiCl3SPU
MdeDSRtQT35U40Bon/wtC32Gr4osuq+ndX+z+FdwlOkCUctINrRjZDjLNl+T6WSXkw3didzprqz1pHTRd2kjwuZBhCJYY7OuVdyU
DIfqAObSVlFXzn6q2hDcT7hlgSNtsDer9FpRGM+Xg6eqIsxafVAc5MXhtwXnA5JlcCNePShJNke1OBLPEqCJDC763FL8Y5wIA/9v
Z3SGbHZuHNTBwMyhR+nujzrNdlEiVakqJFbAURyLmz2QtmDOud3AVA/yvGhyh8W0WbKNt6qL7ZsFbqUJEkcDZqqF139Kl9PREQuV
Qjr4hWQXqhwbtSBBtukluMo4IkE9omUsEIfVBXCWT1hwCAS+1Jr3z5uSOg8n/D27px9+GW300ivRUWc/8GndemnOa3P7Vb14K2J9
k7tJKFhAyuvptAg2VsSQ2TrvBhRbyCwiY+UaX8rgMo5DQay9hPVj+kOflO5i/A0CdHXFsY7cSGb65W4+F9pUZ1Gor8X+tpDhBzte
MumZl0Trmyjzhav9E+Flk05LVWb8jA3c/KhOHK3fTo9iIFodCxm3dhC6w8vImuB/f8x3ls7mzO0QVIitR7m3pQOL6DDM0V+1dh3Z
u8K8WX5sfikNuEIGieRamaD988ejo3i/ZLGJky+teoPDXA/1gUTpjskCZKoCBtBIeubnjmhK8uQHzFJ1kzof8pJNNUMzXzwilYuU
AckxRIVDUi6AlahiZLFQuz5ozvjgeQ9gW7eIfenqNjhL1RggWh4Cn70DrzIPKE6/4/dymn0ZHMTXuk0QP0OzRjnfS1efCS6kunXv
g2pG2yHfbgdlJYQJp+LjTsKi4IEl8D51zUrfHJ7lCKYW0gCRYIEuTK/YQ/EYAmPOMRv+UYmIS72YOIpTzmGHtd8AXfFKl3z9UdEK
b1xcUFQnhGWJOu3kbBmIaBQeAJJainL6g1lpNL/na/A4MI1qiEQUfwI+Nk92+i3+Ou1n1+Qrt/Yx25LCEIeyej90YZLcnBOrtCHv
NlWo49xU1NCAS8wVmPVTiDV+bOBABYW3I2rCnV2ChNVYs/krKnJRfkc9O9sEWOpq5P/leE6y8+pD+jbZNY64GZzyF1wRkPJshUEZ
wUrVktweu7ayFbnyYtRVS8gQcHtb3iQY/1wbCRaiT5z6t1DLcrXM6uEfLk2j3TD7IANCw4AkufYxzVi26FN2z37O++s0vNPJcaYo
Bj3dSDEfMVJIk8i8+faH+xXUA1USCWBsNmOPRN9b8FwtdMnZEk183ipJQg7KrfST3u1jgss8oeLKbKoZWkAcRuzhFrQ/2uD22vpQ
A28C5OjGqc/xb0w5ZnzcFtyVszTewUJjJU+O0efz2kvP7g5xpQ+31eVJYH1Hac/xAuwKFIV7fdjHk7nrhZ37WhtKQQZreo8yAUYU
vjzW05oAhJIJV41HF76Oma6xRmwfojNF38KS6cb9Dm60nXFguAcmfQekOpYZhBL/eyaqgcI48paVktN9Tj7cci86r4yVs+7XZ7DZ
mFdB9FJgzQICaX8GnVr4VgrzWC/lIJg6K1pgU4718LFpF3tPBtMGrtol7xXiSXHWsh0Fj5xn0az7v2cyl5Hhr4QGqZ9zurtMJY1L
praB6ARuUAUnGlI0rDjQdjnpYni4S4LJCOz4dTc5h+YHOnMQIMpnIlKn87I3VagX+ORJe1055/35/Lbcdu8aySn1Vemt6w3XzVMK
kiOVl+MI7sxHKyOnv/z5XfPKWXGgqQ7dwrvN9SMiWt7bB1L69e0ClG3SqheMucsgbkEcUM5jEK+dC8fO/8/ZEYPgHK5W+vLk4sJC
5tWIezhQBhL1GEBFlxOlXrspYsDR62hlt8i7pq3tkYpTP/ILDbVHYDdh318ZoDDDRbdXdtRPLLEtQPJ/iTjdpugBkN9uDJn/Tfla
CHlY+YkSyCH0OP2YyEcmlGmk4LbMbqHDQ8qlqt4UMjvx54b6aK/NZZGJhCmmVr5iLLCJBU4k1IUpm2Z7gLpIIC/GmEUUzd2bv3HJ
esmR9aCXFrMntN9B+UzTYjEd7cWFMiu/wwjVEtAy9hCQHj7FsSMGp6zAAixqnaM5dCVISDT5h4KTDZLhx3jRNa4JEEJoZcjAC0C8
0+hRHm4xl3LqX+TR0BZ+VfNMvIRxhf5i3pSnmFPCsqskvBcoIu2/+5682aTtBNMm7cW9Wcan4uWsqxoMGzN9WWSXXQtBxVf0lNYH
CgRkdAw7oxLKYi7Ds+siV8/GCSPTUPTO2wYqcAmJ55OUq9AkBwUqvwTHX6jIVbR7EmUAmiOwVnzBbbVtnyrBZXkBiLarlynS8JK0
UU/BIBtLBIMkV8MdS9EPuBFvu73MvLMYbnxCQIgZWKtMc+rjC+J9+gmcyrSk/mvkxolFmefRdmwzqsHgAeyGuUVciq37hpdRLdE4
b/LkCRLdi9Jb84/cevT/Ie+zgCVl3AIOVsQSA/cuhxTvtENuBITnu7QxZ9A9crCCIyFipRa+GF5vwUvxWsoKzGaH/9vSZNoBXxZ3
N1emrps7yJ2ZmbLDWHq85oj2Ji6gzAIhiWHTMX940JinuVWhMsgUoC32Gf0l3tCnpdfnRR2B5rCnh0Ivdo599gDI5T3OyD6KmMeI
rI48u4xGwkmLyVkcNjAK9895NS+LcF8dT07YbQHNEHZrBtvF0C1mA+QPIWknmzlkVssq4Q+IiqsKpdoWr7o1GAV1eWJOWrX7OyQF
Vp/JV1zcRfDX8i6MgOMLeHq2sclvQGQMPpU9QtIGK6M6+mq0NHoPXq8CLZvIvHuc+By9FYQ5Y5X+JZsMvrUeNsMvhC95p+vnVLbI
WIugG9yG/Q/s0fR0STBUOCsNEfDPQyktaVaG77Ck9+YtI6jx1CNtVSPwB9QrCvDWM+pD2ZzLB1cT+zwHEk8axM7hgx2j40ud5MuU
/ZpURwMYwZIMdeeN4/3ZGywI++Ksw93tm0jZFkPSoTbdeKOUTkP699exEpQdrO8DGrYoNGUkQcdJK6lrODDHFELjNpZ1eLCCNEJt
AQFQ4TYwL9UeMCvOpvFgJjIf4OOFbtrdvz6H9C7BIT32SYejCPpovYjegl6ouhO9aiyAPzoNWzxgzD7Jz+tU1C+FQY0CvoHsoe04
GWHI51u9zOe5niAQW3VB/9TAOhe4vDf7/MPQ2bVVXJVfOV2WEKV+0v4vwJ/cJ9w9azIwu8kpZpYdCKgx/NP+0KwVjQyX+2t9e3uO
duZYXYjJIBzXDMwvsfgO4Z8lgqDnZt+i5fJpYILU5xIXVYxkE3/j8nMCfwrGE+WmM1YhrIj1qYtIMLPDV9ltId1Ko3/9cxU6/BRw
IhUzS2N3XdT/d2ea53nHC8uEyzLcxinyLVRZYM0m9vsJAUvdaFTGRSXGkOI1ssBMAyQ2Sp8u/lVsyVMolQxVSUK5QiPRt50LTYQP
jh8vavl7SMojYxKhitHb7TpKMeKDAMGrWCAxhhClPnXcIZ6EDOo74phxhxnqofQO510BXt/T0Pm+6FwZhLQGY2ezjWoRBTdOuY3s
201BU2oo4XqLrpC8l7fKDWf0m8dXGuUPdQNFWZVmv3iQTIZtsZpjGa645OI4tE43IdAl0hdrP8Nvaipv3uYMhbht7CEzNkD+5MG8
0CHL1WhAzQ6nrXHJQHbaCCxFEj+J+g+hOx6oCumcw8FrZteUqP2G+NsjcKYfcFci0Kc8oVNk9jiA00/9fUlPfrpQ5i13xCKHy6ky
o3Rds2gS8KwVrTLqGZ+/pxhJS5TyBxz4ikUgw6JjWQAjwE7vEGb4ht1E4HSmETx8gDF0Uf+gZuWu7UnxZ6mpXRo700wXdici36Qa
tgNXgV4g6gyJaXqkV/DKk++5Xh1vqoCyDkePxpeaiSXA3XV6Cn7C6BNb8SvXiM7H4AlB0IwSEWpHEAmS00jYNRiq5j4gDNsYz5JC
U2Zq3/ydPRs+nsOG3JKC60LaCM+QIPccbXiqrfFWqiPSBamRR6QGIbXsfnDMVI7OHirwIDU9E80l3sjFLt6eu6FwkOL9s+ASkqYB
+oOVXnUYsE8ql5YGUljmteVsj1pr6/nlKGsao7cWKE0wodI8CUJx591qjmK5m8vSLL2SbLFM/t5Lk5JZw5E/cGC989zXaX0LCTRd
B7i6I7Ofdbh9VXEoJTPhmJectAWhufsKstfRT6tTE+jmzvJWi1DzmYdifpkODjZbuKGNnqwHQDhGUiWng6Z1iLusws6uTZ1s2SOP
wZUK0O2utlEB8ZDFbrz7gTG7v38uv4bDqfEloZGd0u0vKcLjAW9VeC2gn4QJ8giwbCURMZgK2YLTWk3zsVXXV5BAvdEluFDkZLLF
tWawTONN85CcO5wUAcXifjRdfxCyp/cXmXx2xbPemfFkrgtHfRK6kHEKLEZ6ruUXk/LjZWg/KvVGYv7ZqLjeVAymbLXiJGJUVkx8
4WvqI04yIgxUrO5ewDpLfXFcdSuqVFulhldVmsWnDF40qKxyTsI+41PRu4RgutVN3ppxcsDCXbWCa7bjv2XnmoU0nq9O9wNHHHco
Yt+zTXZeb8eW+HTauYJnjME5yqI2eVNYP8ceA8bJz8GInZRuLEDJB0r41/OqA/qPUnRzhabH9CIQuxTH3/tU7NL7vuzvv3WhNMCh
8n4hO21kViOJPyzCwNKVYy5FtA6avC9FT1fNNA3NiB67Nrx6Gc28j/8xTQzfdwMT1G4eCQ6uVX95hWYzqvU3ButNDu0f1kHfTwCQ
V52355GgQKvT86YGu3tPXCWPLxHp3LAKa12Qq95MIFBOrPro6drY56Dhdj5KB0d/OuTb1fVAE20cJcl0RisooCA2MCoUcdYZEAwy
Zz5mNgQRzO7kY4UN2puY7jA8SRtD8hBCYm7M3yQrUVnPehOSuxw68scmJCbjTuCw/nuTU7tH4xBcyJr6s9BdFSmeTAU5MXNdA1YH
OkuSSqGNkd56gVnixNteFOjGE/Inzt/zqETL/gxAUVRg+vAGaHoHS4zo/PwxMcjo2J58b+PMc3TIsm/r5PFg/nGkuKKx8dcxZdgz
szFNZCDaiecYjdl61pfQKCRinvoiTMUEbxXIXEP53DWgMmXTBCotlvlHTU3wiVGhwSVtS24lb9/X1+SSkq3m3aQJstu74AnE6ufP
Z5vOS47FXdN6Gfztnx4uw9KoXCRYhCqR1QSGlQpm2iE/B6bkP6y2KuSFw0ojMoGvmFeKrk19Rbm9ttXVb0L90zp7RNd8O/Mz/VFF
p3EnBngkRaJvM5r0+kTLtuE5ZtmwzJ5ySFM451TgmZEdyzy6iiggJ4Y7L/s3WnnxA/MX0esTKGkG9HRyHp8d88ZjNiqObLG2l5N9
gWd5hO9fDji0mSMWqb1ezHXYYZvpoURmSSLZHkdkf5mpese12rv50hBwvEu+gWhR/J4cUtqwmKofGI1hQdADvcda/vuJYaylc48c
w+zFO0RRQA+EvN8W+Vtvww7P524lGg/WPahXS4ZZvuVWfDkM0OckclapkwaKFtjP5ppN1D7BmivQ+KFqc6IonKGjGVwyLVpCO56E
nPVlNx55XtlO7r0+Gb6ENy2Zs+xQtsZzLXM0FdQ3l+ov0EboRzXVqCJuhKL4dpl6+3M+M2j/vo2TRnblBruIgIfd26xhZPl7gvqO
Nv4waTaHAq0pv8tYm5BfCRA9eixLFQfb8+QuZ05y0Pwg5C7YCcqyue0pl9S5C1Op/wyczFfwjU8E1PhTGh71rAFxPa2DVKfHuK1W
zcypMXabGgul1VKuO74LeTaPD1EQLru2PH2SOkFtMxZwFwEXKjR6H6hyJ9vR/ZhrdS7vHqFLB6NEENMLCY3VbyLf77IwkEjyNUme
Ll1p0zKtHhNYeE4L+sAUjcgeEXhuUDet3Nbg+z6Q7nVYykLbFMkPj2qfkmtbkwm16qTG+4oKi/QvS7KvB9GvsQCo41JIjE4oG6Fs
kfppCfdK7L22NL//uzPedU7aGvmZ3+7QXk2sfDe3n1y32mGIbsCV5QumupLDsSDLx8Jfa4VClyZvErWIWVTmDqZP3Hz3IEOiTgWM
PbOXwDLEy6SSP7eNhPtYhnwAE8ymbkC6q4QCxPsMY+9rlLkkeUmo/B5t2mCZwCQrvn4P6xt71bhULeg8aLGgEi9GEy7+nU6fbJe9
CckrN0+MaRtY76er9nFgOBQdRkPIqTP9LnB1hrxmCwpzS1OwrK02ALK2LY+ZBAR081S6OpS9ph1N8jOHH/wu5bqKac8qzr5ryPoa
YwWUVYiBH0FkK8rGqVIU8NzT3ekmCs86MZ3J9ifLGt52h1l0M8RTBOBbEs2iO+3kr3QT72E5nBGw3nNy/8r5Ib6jj5VX4Fv4xf13
mPbsl7GaVep5aXQZTI1FUh8Nek7vDaDcZXA+RaYSug7P9T3604s7D+ixBaP7/j9vD+GGmbucVt9fQc/zv9rjrLS5dYyhtW0cA09t
V/zDgbLANEhzigtEoOHX3bx3VPEKcsOVnnbTe1lBbkivHIVq2B8fSpKzX2U2+GL3BYBxihDTai5K3lGTyzYuZmSCXY0xJnHuJZBX
5x1/CdwI3hA+0D/0L1VNANaYKyJiulQ2BDzq9bn++LZyHLjdpfnczuXXeyfDadWQPovGo7aH+8Lmc8GjhNly7vPOJpOPZ8NatWQf
oLDRRxWVOXPuO0x2jn6YHljDjd9iXrImDEh+Kd9RVqaFZCjnWmrW8Qf8/GRyj0iAjY9EdPEiBc2ObRWGJGPg89+/T5ip5vS793GW
vEMrKcvquN0EacWASg4qJ9xPw3mgODOro4w5SViOZbd6C1IR8xQYIzCgkoAYdgCdoAck7bB6kPNA+ghF2BY4Fz2scqnD5WrslVc5
DwvfziBgquydlyCnwz2T2QkZpSixLui6lBXzyj7C1fsQ1JVxIEnzUMYs1YHN6BCDQ6/jatWo4Iw4c0YucQnIwIOWw7EZaZXzd/s+
zEvbiIWgp7Pi0fLAbVnYK9wT+eDvE3LNZtn2BFRYFFLteVo10vdfA8K9ORFqEJVwgtzS4WFk2e5qMryu05pOnHTUzsNLOivnbQMW
7l5MBiwXXwlbmGyG1P2u3CeHuegderKzxZu1Y81V3Z6iDaCKIf5godYTpFW5mNhjshj6lbMr4MV0yWJq7P8JGjKTcmIIr0VInchV
hNuKR93klri9l4UvNzylCT23Na6WARycWgqfI8ZGCnaFiCLTKL/U+jHKKlxa8/4kIk0Ho1gNo7Y65JyG7vaFEgCLgFVXSZkzepSS
RkbB8wJnuNOsDjcQtg78FzTV8TM3TsHipvwwoP0XV51rhQeueBnPVkno6THskzI9IohzdlwEplhGJ34/ubCvQLxKHG3QqSPP1vqZ
uuoa4gSKFk4iB9ZipZD1YKHw9R7dD1UyupNLXE4U5xL7Jama5gc5X+AF4XgIcPlIjOE/Z6/8OQrk8A3GfLO2tvSpQJRO2dvuVm3b
ZqXqim5ttetgHrU7KuHNhOakWY0/ILWhOqIR9S6W8TJ0pvcv/KrKYvqlJdm4sjCj/p9c5+AfbidvpWsE6z+6h0mm3TgqpMQsRR5v
tnOL9jAFDXl++ILg5i8xNvvQnoF8PwweFp2MoK8Ei9H8p0ujT5/JW1QVu4ByB81fAlwW46kLrbSsApk95JvkYJZdspQyBuFMVwo1
Esqq868nIucSAfSnJ34UCp0NSG50dRO3ooQz0Q6yR3OHf69AhQfQdRKb65oX6wCuXBMBoA9axrOsF4Sk4ofq7z3an9EG/O/jib2+
aAmO08A6uB0YgaU22fz5yKHIUWxX8p5yzyKnvkP1MO9MemIfdOGx+71JRGP3dzTj4RUw4Zk3OcFdG4HEkJIe+YTA5KZeyh6bu1Hh
OT3x4O5oDI7yVQvgLX2MGNN6nUxfNXnBIZQresy3O6ci/1JjIWhMwAZAJDgkoilHa+kzFFl6Fjgp3E7SrzkeagObsWg5qsG4UN5g
8WqaPuzfYcxXqPR8Tl/NICqGRkTgEO2kex+/xEdIONjJuKCEWogOHMghijVb5Qbvcyciq1Z5z8sSyAjJbFrZOdmknk68OyWFX+bf
BbQ92TO3sL8HwbNWwt09nH3OSopf2wHD9JUkX3wVlxMvCfsSf9bJnMnLMGAU2Q99FAElTE0XjAtjE9w1LytCIZlb+tdX49uIeUez
VaiMmGpIyLqWAwuOIKxcBeVuF5KnAjR7KSmgSk98DyqrdMPQdRHkuzuhfSBK3Ze6ptBa+W11LFFEmpXq7EMUriYFtuVBiR3qlNrS
Ymbk9v7mSogRg6abOiC4xpO3Li9sQg17656OAW9etyX72cGhhoBnxqFpgfgI68PCqvIEcvR6JdXbRj++77aRo8yiqzUI8HTJuXud
3ObNGBrBiSGYy8l1Z5XVPA/UGs9D9IuUtiAS4daPXVsHZ11bGKQfyX8fwhcG+WJS2gGVZBfII12z626+WHuPNJnA1h+x8ahMDPC8
TU6Cp6/84C5v2OkP8d1oLVGX3IYdMkrglqrczjfi25D2LtiLyf2HeRvxX4pT9XNAIJTJx1oTJ6rqq2sBFzGJpkAWwDT1qD6qqiJO
jms0XlAI/3oFPXLs9Kb1wpu2sRbX2P7R6J+lcF6pnafshQVeWfzT1hqN1In8ZQG8xCSBwfHBLyRGtPWparJsGAdcjcYOdJ83LY6T
hvvfgrOKFSquzEORVWT2kaEM97+K/uPJxCy3znhHNcWNEXg4UiaSKbc0qPXX98mFhNzDogoqS3em7MyefT6TvlGGrbu6BjyDtD3+
24/Nx5tvdPBtbIk4/em6aLJxzIXQwNCBUwvz2PUJWEYcDzUPVw8iu4EGrce52QL6DbzJ5GTiPedKQoC86Y6ZX734A/terlt6Z1dm
2o6BvvVjFXMGUtRSfzdGXh4sVzaO8T5IRTx8xBqExjjYLYq6sSpYMilX5XTThm9o0juNFh6p6/LbVBdeM+sMjMIz1nYj9/Rw6+7T
4RgSMn+bizXBOvL6Mx1KwlMzKVt9vhS/B3/mXuoVfzsje6QnWKmQvuMTeUmTThXUpdjRhr+hMPXeSZ98zm0lt9mFenPVuB0HPnJp
OLWmqXaZp1V1pfEN2EQUGj4BMVpecDyW67/2oOpZuDaCEZef9v8sRnrtc2gdOOvplH5hmf6859sWXSZSiFKo81cxqJpAsiRynore
UPlSKdBwt0ZKs9ejSsflvyQxmsu5tTGUVqhdKrcaPBUu53BcEuejFhNK+iK8m1iwSikvuWhXlPqIoHQFnBV4JecRDPOUbGJSWB7y
PcJfFMu6gT8/nIh8lpGXVUdp32qBktox4DD8v7wjdvIqSKUT9w6wHE/rgZJvIM2b9sBWGNdyo3moueBFN0mufhFYd5XUTSc0BtuS
P24ANd/kHFs4LsIdNPktQA6jlhAS0+qAbdNZOEaBPdbA6ZirRnCDuJoeq5Vz3nPDsqIJyBxiacijosdIUCbKiKcnVmGEk3WBMGOf
AlOl2Y32PDAP+1ZDBhbgNF1GXKqhtI5dB285I5RJ7uxPba1PKEkOJ5NhpeTwuej1jlF4YyBBAj5L4tqFeNz1brPRt6+ojfHAihaW
q6kT1HVN+wxGPZpq6rsejvXc5P2VjIN4XvrsBu7VA5fLxH9d6dlbRmNGgu4igC8Edk17HrI/g19Wq2nQMpft1MuJt7AEJH6vHZt1
uQcn1WuWpHiron7KDXzh+2Dr+XiZod6cMZvokb3ccvVsMRI+6jSaOGXjX7wKuwDrehmu0TeGveG6BcXj+JGIHK3uQJYPnZuOy8YM
5MbTnAtBKtHKGok6/Ly6UNAFRLtsCY7nI/aCa20mOWR87OpwEd4dEwjrSR44gVn9UTpF/ucEcPq9NvVkMwdISa+LMMZu6wUE83cs
salGlANpUQtaN4QCLVXONAsAUdgkorGkKpYepHVGIYVggNXLHGlFeGs+aSw6MQ0Nuj08dbLpseUYHDx2lzxKwtZfyUqqen/nG7O7
h54QylecHtdZCU0Z10dcGTRakhGd32umPB9JUdxE3R0TVG1c8i6RQS1shKSX5jVsENBfmeug2xtU+IQDfZPwK4y3KQJXn6E+OTEf
pUgI2bCcd+TrpM4ekntWY33UBIe4lAV2amkNVR/NgeIz0KO/im1+60BfArF1uCuahHaqD2pVhN2STqAgnb1q7OCViRKFRFSK8iUm
14SOXeNSPzfK7j0G7Kk6GEAANb6Dq7WHw7K81A2JxWXsPZqhCSydc0Ks7pEcHt3mFb45x4bnvlBghJvNJcLjqZGAj8ly9QuvLv6D
+Bza+YgOZ07MkK+2dj8YbQTffL+zICmUYzfxPrrqLm0iBK4Qohg9jSlkGeFtO8LGvYOLND7H6Mq+HhJm0IRGI6QYT6I1HkZplltT
tKMxZFhTBxzrEPbfHuES8kkBdQLdegHPt0IyQ2BrZ3v5pc+M/STYMPNBzvT8w2ZfQhhVXCWsIDE3rYqEdX66Wi/3HAjd9s/WO8qq
0uBSbkRKO/wsk8Kl17tnHWcH7YNKKhf0QN+aR6gHHTk7zgJQoA9bhBiPRL+2LNFQQOxUErEQLk9m/TBj5mU1cvQ/XYqLKqO4dL4t
JfHju+G/+fZCChVpBAIGCx9p+G2mVJ1X/YvcPyPEye/CQ18kPvJ4LctOtZaokwgkLnGebLXL9TSrRT7vlGjOYfhaS9GMdrhh9c9K
zT66xb62RxT7tUe0poeTgJ0C3ImW6H+PNmsAq8qgg1b75kxEbbIhMyk+pFI5nvNSf9HPQnYFLyO1xJ0tONjcaDzGizNE+LfToRpL
hPlVqTY+kfDsEwWkh8anMmWtrXenzwkD7gZ6UGmC/Gp/Rue0lmdmj1X6/1lWmtQikvCoE9GNGJpOe08V1C1008+wFwAWzZ2zQzA0
Hdq63ZUW/jpU6gCMRU1c3E34Yg5CXoCMddrf8wDa5NaYgWZe1ne21xdd9OevCJK9U34BfZ+/NDzD1Pzwgjp8v++1YC1iPCOBd9Cy
mXLgE8/fgNcdc1As3EREdE1MuCD0j6Lw2sYVQkZ2LmlrT3DbzBv3kzezx0nASpmruM5ve3nbo9rwsz2dVHuOyRyrOXoaqptyrlFc
oysdyXb5IxJrxc9IOIzNm4tKma+Dh0oKkb8Zm8B0vMvD+lYQ75OhSuArLhavllUdd6VKoE/9WV2ByUtbk55mk7OhMNjbtP2zD12r
0AETU0posmRX5FbwI3GeRJa/kuSeJ9UmoJEEzaJnREDG8HKDmZGuxOBJJXmILt3DWB/72UukHLUKJmZqbngM5ZUTld2rF4/PCujB
k0v6U+ffl16qQBgFk8GK7VUAokY4EiDYCPGBzaVKnUek4dzZBjjiFWmhDCa+aIsjmgR5Rk4ntbcdDdTMhLCXWxRONgN535Uw5BTB
nLz8n/0GkRZ2w/+PD6WFdrxqxPvwfEUHxWWnH83Ks833zoWRt+yFvdNx+SNfGQDrI1el5iTuyupSxoJxV1K4Y8r1sOYE2nTkWlhx
T8Mhhiq6Szz+e4nWAS38fM63F5BiUvMtGMxbM6RohrgU19zHWpY4w7CiWalhCew44jK4A4McKdGCBXAGAHqjmnQ9l0+2Wr7mf+Rz
d/t1Tk9Gonav8/53VrpxRkPUTPUgaqIgzzsbh3oCevIxuMa2+/3sZGpj5ea9bdMP0xmZ7Qcsrpgikhc+QOFZrouK9rTWMaHT/666
J6UDTTk0yeWVTE27sHDauhSX9+pSDQpQIl2yLuM5HFnyCnBN87jHzTZcWC00KCOqMxpPieeo8U5WMWIc41hVCmmYEVP/O2JCsZGJ
5uWHRA03HLvdcTFKOcZs6q5P4MNcIdoaSrrkuIiYqxX344avcAYEwQHPBCrMbdxotmY6MNrf5xufPyCzu7etb69m98FHNAq4pqGy
nh7/B7zbrs0FF8qRSgeBmxuSRHzGeXynJ4vw1geepenbX4kqA0ieyT+snT0Qkebcfb8+CBmsH5dc7+Cv6Ok/fKsg8rO9HwPDoTbW
AxXV2Iy4L321uU3261UtxK9ETdVrhFQkWZMC4KNqu9Vbf/zDVC+Ub8k6I7q70CZA4olrLEZqVGmWTONT8qwnOgH/iW7QXZ23Y2m3
3hBL6El3p9twRpkrTB8S6ZDcHd7871w9sw4k3Z+JEm/v/NR+rAxCdWN+Ljk9iqUoRQQdO2ksRA1yGeCiUuCJ1IzwOGZJ4DcWvqZw
T/7We+MNO/6zVPEjm9z/KQyd0tVaOnlccOWbGjrmEImfRIDa/eVfyisA01JHL6crkVQLceKG6SXkSkoyOu9GVbmsBwdvtFjQF5xX
ktsH238SHt4GRzXMqaKyDvpuBfNzsDG19EQZ62sz+rj/NF+3UPqAixnqxAHFObSRaVWNcWkbt3KtqY0G8Y8MxVxTCc+w6ot/a68I
vaZ7LoOxGuk8x9juZvs62Ks2v2h6up6jCBSQqpXaVdH4TjI6PG5zEano941MJu/n2zSOOPPG4LNWPReYnpraLExiknP3pJLJ5g1L
1QxLR+CxOS4duEMXqOPFfFPrmg9gmfS0ITEbno+RWmPGIYpRHJF9CtYKLZITh6kHq1Aj3zhavTaJ96ZPj14+rr7DLWDCdKjOcqDt
bsVhsQChZS/33MecG2uLvoZLU197qVfuvFs3qvp4V+2hLg1VTyZluSvbj0PVfKUQgxJZUZnEvrmsQbcyy8XhmVbJtLtG24F2D/ii
8H2cFdtwWKAuG+PTQB5TV+hzpz2ON+U2NhHwyO7PLJsvmx6IgzJ2/sEGY9TRLfEMXL++yaZT5JPN3TdP2kHEKaeFdBtaDCAeQsz2
l2w+NG7CoLjOERrlM7t8rniZ3M4H4xSPHH132ulHrzSRSxZpQ859jm4eWcCSO7HBwV+X1G9/fcZdz919gIZt8q01614nhxsrZdK1
F6rDmHMiZkqfxIuDfIK8b53g8XG9X02HWTcwhm8Dy2tNcNigu6qlW4WZyxv6DoXbrnKHVsiQ1MDg5y1dOY0X6B/00U0Y+lv8ay9p
TH28qzM5n59L1AvD/H3CorrFEMKCSaVGpq5IFuS/R+TFzSW/QbaIV6jwa02T6nbYzmplS0Js5LupzqOWpYnCWWhm/NxSEUr++8zJ
dTFOGwSakKQ/gzQuYGc6SG7ZvnoDTkaxkcArmez/kC7P+h2rVezcI99sQxQVe2PNt24zOyEE3hOqGFNXkw6bI8bpza4liu3rOeMk
WcCyxM8nTtJ6hky949XObNjkO1zJLypKQK/lXtL4FEv/7A+W5Hx01vN0ftf72Oj7+QEt1H8KGqms7JYZvzC/R9NYpuOntW0Te/K5
uVRSLUtsPpy95ef9/6XVMsPabHJ5lxDfXjd5BkcSnmco/MIoHND6z7SVFJlUbcEgJNm0znj6J0hkzFR3abIVwVPukUZ2ipH+Zzmp
ddt/gIB67SbSInmDckyL+T5dadXkB8jrQrIvjeUnk0MtL9X00RB0502cDsJL6b0X5hCbzk/I6qibIyPWl8BYkvRxmjhTo0kD3Ajy
StROWLSGwSMecuFlETiEj+pmh6VD9hZ4I9oIDU64DqG5F3NtfzLeoNBNEvQEI/F5YpmbghT9PXWCjpap8PYiYVy/WsjUWccf9ZHc
Svf7syNLaEXl5iRkmCVrGZ0f00KLLw/hXgV2wW7oH19e4ebHoMi0pq59zis7EnRWbvoI0pXuYHmwcSZEd+ssO98kTxXWTC3UUI8U
LY8sf+yjphRdccks00QOXSZpAXJRpvRzvsRmHGS3KMOf1XBS/T6jKC+tA52MXXtfNUyxejrleOcMEGc2MnKcY2Ljp13jcHGNn5eK
oZ+g3+svd5ZLNu88LPMMKXtYDzLYUplcePJoddfCtbstHtThjq0zWTQJT7/EPonZjiW2ch3+9fHLEt2urZZj5mQHhjRyBY5tGoNw
+ZATqIfMW4e5K9klWk+qCDqMDZ4FJIjAnnqnOvNRxcsTnyaZKfZvRbVsjnKjSj86sBgqzMBunHaMIwl74b5PSXAzTbDqYn9f28+f
xjmzeSrg7dcZ2wjBxjYlRbMWodLGN8kxBwvJ8UJwGXxfqaZ7twBjvuIlrJtxLslgnLwsAic3gpHRetdTyWfO0Lw5PoaE9a6N4eVc
BliYhRmYkuQGdWoOATFtL33HlOTaUeI+mxPYZe44FnJfkgzf9RTCts27vNj4SjXJktCrtrYqXjgmx7jsbofRicDtOsLNdE6UiMGd
6YV6h6Trp4qNH3NC2Oo+Xbk5DjKYuz07dobIRPFAeXgHlxlVVoJS1KsqKo1onIqFdB7VVHOjUHH0auMrKouyrZSQgSln6/gtZVRP
AqUz8mhWlv9FqPUrcwsGiq2yDq49PMCcY6776vb7DonwF68n1KUr9Xiwavilx3bQgc5AHgTuWKZ6ExDKNGHDjNL36n/9XHJ/Cyiu
u9blz2RB4ym7/CEvKhDbcRRTC5hTGEDEGHgGc7vYJLhT/WUrTT3PX9MZ1AQVcemj4TWdWyHCT89KfmWnJgNqh1OvmpImXd+n4GzE
gzrzY2qElGudamIzZn7AgklnMg+4UnCKA4If4GKym3Oh6CYOmhB0SsYHElQ8LPbsz49SxkWUAOgZC86VAwdQ3ULMrLupX2WBygF3
1/5ziRahI9rxClGWM98GUw1Z3aFgm4UQlhyaDjj4DuOnD+yvW9suibCWqNM4m8Eso6IcalsNxb38ZNIb8tGNV+wNKpw+0PUcDT0v
fq5lqFGyn1QCVtOVqUrCT0nZRxHrl47/tnqyDT3Fyk0++NJHMiQEg/m6dUNdO7yT6mjchIWAyC/Wuf0X33oT3mdsGwFNQAzO6I/j
iSWo4SAxqp48L9xI8uMffgX09tnjWVXQkRMzag0/+lSD3vr7z26IVIkPUsAw6W2hWZ9S7tA7hKG0ktbkzVTEf/lEDBNhFGfS5ukO
v1ecSVA+X3TkfiNooCX0QtWab7cx2QSCJb25GYSK0ERsPFokOtdBwcwe6mgRdABPlR308uG8ttDWi/r4Fz/GLKnWaDmwOEK/K46h
dLyc6CJZybgRc8giUd13/nug64X0JrnY4trPxouL+l3MIUmG0+GGcwyMo6VzPHQV/ZZB5Untscl+/LPLS5CwnRHXjwsRVg/9/+Nv
jX0HrJ22MMXggmD1C4yo9fZVsbr1D/vCZekwh0HG8a6Tc5s8rrh2egzVW7qydGximc2qcs8gTue/yN8sLfBicWti7uE8oSjw0459
sQvlA5Mdva8/K0/6+reWJjIHOaD79ekraDobwupJepxESssVDjPvxEGzRDqw4O8Sk7ghYrA6DoJNc4JnpJyuZ266EzRBZL6OxG9K
gMYl7OQ6AXWI98x1V/tvfGaRHnF07m/31p/neCB+RFrjocwj6UsqeKc4FJUSgET6c6NzLEej7FUzWfYR4foWduuI996v4Asrmoyp
3FCDqixGzy74xobQD8d8EW0bOnnAVpcJYnh8DHRnnD3+yprEu3vPLucJ3hr0/R8m3n9cyCysVNC2szaxWtVGoJgayTgQNZpkyc37
GeZsIWP7BOM03WzVy7cMTFZE+E/22KbaMqHDkVEOHKlaq5fduT6IKpEpfZl6g2hEYdN+95bdJESHuI4AJYRWVxcZNBh/ssQ10t1l
c16lEWIbiGJO+b8oqBoq4kTAZrXUnCgHhIEmSqsCEOx26pkNXIiLT4GzXolA7Qx1GezBeRWatsA6YjjrOgHzulnDHrPwmYlaShcl
/ncMO5X7XenjdWEDYjnKxQ0dqUvmZcNnxgQGWlSZ6lvJKU14jhVF8GIf6T+Ee1gAG7tNrFhBPdvjrxGbcwVVtk/aJc1R2nZPP/AY
9TTxRu08cYXcwBhZfqk2sxcAepfuUZnh9vZryeBVNtiAlncccxKeLxehw1EDDiLn6KYsi+W8J2NoFi/boQvt0aYsRjE5CGRJ0yQy
8uYJpdPiLVwFATpw7QZqFojTdRUzybWzIDaB2fFu1Ye2ve4yixD5W7jVHz1cduUvCUYjM0nSBz9rCJvfMdWHJ4Ds7L9HRQx8jZmT
ZzT07kQ8T2wrvRDMqXOV6Kn6R+qbieDuadRcxD/I6jXEnpmY4Ma/sZSt2NVK3onEDv/ZQwTt2QfC1P8O01QWmyTJyRc4YHk+bz7p
biFR+JvlDbMaVOgHXpFnXt9kog6h+szkeir+TFl8RYPZUNy07Sg6UpB1d8L7jZFGV3hWwme4SKNQ9Ke0tXxYPWuXztiqSBbVgSib
BCR8AHHjl41qjwBFTfj6AezbRIu2hOJ3BjmdFsy6i+1Jx/K9ajczw3nqFpWK8r0nQHHg8Z2ca4Ra+CQiQUPv1OLoo7NfZYcueZq7
G9IGbyEvx/eBPpO+iyMLWU9ONxH6Fce2TSWXrFuPGvgsXpeY+ExpfScDNQxIUItO1g8ROHRaSxy092d2IFdJK3VEQvy8m7tYNX5B
Xn9u3ey3QfrfbbKl9ODSrXnDV747/45IwWduRVpN4QwDLjWqUNrulCjZ/9cO6jZVZT6kgKLyn8BM4HRiQwM04p6ZcUK0/yoWu4JT
qsoTGIWuUCoJMoC5IucSZxGKLNMDdmEe7iRjEwQLQ/FPqkOR4O/0HwodnNoV6TJ+LrrUHbShYelvhIe7FtyfJXTHpvRwjig8ptQZ
yyVLoPcVV8PINxNNf4pPaWFuOBVjZ5jCNuMRTT+1I/6RqGqX2enxbhcSEbD1i85yNGdm2JRQbZT4Ad04g/9ZgJVHaxFcDsLL0uzf
PlTieQKybBa75xFERNpA8vS0gtLQFJR04JMs/OHA9DTchHUt4Xn7lXM1EvLovo190jB0YUbGSc3x/cZyDIKmJL4Yngp8MKXeN4Dg
Zsl48tdnblesfee05FxBtciCwrL0TyTQ9cVST5BsAP/56paOFSi1t9TNbChwMCViUQLPAhMEFXd3YDWzDPLNgMPCgufy38/YcLgG
3jOySRTk8GI+3aWLQwvxmTbycyWK7wbNOgf+dulTqeEaludbLWkPD6rJHQMLwVHJWU/mV4wtM45wi1A50oO10f7Bvi8kM4DtnMDo
pMMj6MeJfxnHfO0qUTYXNUFsMc6sSS1TT+hzbODtTLv6K6a1ZIgXWub3EXvKitCWKkNePaQdZ83fxTSYJU4zU7l0Cft4nme0euXU
yJwjlWwrgiETz1LSHAEQMW4eSoGHm80TGIrdSJ59GWGK9GiLMlW5ffi2+8X3HNJ68Cl7R+Naxw3OaUjCRcu55xAO8IZvJYuRhiGD
z0kiH8iCCBKVfRUU9CY8TioAqhdVf274+mgDcpgL6IEL38AM/Gt7GurbQ+F/UUY+HVcqtzfocsEk+DUfpvNxgs2+dV8Al6GDyMvY
1RJLp18AL48tr/HpY2KDrXlWH2gHgVTvEZmNZznYHsyxzlkjZEEB1a1UwqwSssc5PjDszdfp4Zr5SL2pDp2CUwBDUGbvtcxtUu5v
6YfxCAG51l4Lkpc52NGU22Cv7Tc59HFrpOF374eT+rJixn4wXn8oo6UfpA8PrcR92t8c8qkFRV2MbIattQUHD1LkJQSs20XyEerz
XePoPL+i64eHaLCHtry+UrDf8KMf39qSeiVtCtvtMuPws1z3Ihvx5+wla/cQZ4C2yWN3Uje8bWhtkET7RvJ31wyCWaCVTPS5huTQ
fQP0Okal4qDNoxpX9BCyl5PWhR90Js4oaM9AFekFJW/EPRA1V+JFTNCSjHMK60EOvkLpwl/k+tsCng/e4eyJMbFD/XasCYyUbLG/
nXK4zMYWXPM7qatKUAJz4zpdVOUYUoSYAa+sxPJfVWtNUMEmzCVwh95S2V8cJdBMiEi2TL1W1V8VBc+sboYatihEyz0qu1as64fl
MEXjycKm8XLwqZNjGiFXGEp4EImurOO9FrxRlwYPGqnHHR7ljsUTqtnV6L41aJJHbnlyfD/4ve8npPWWlBiRqOnJTf7XKTwExwbD
jtFoPYiYBbqxq0A+XbAV74bGrGl8LLXhZ48Dfce/mYlz0lXYy69ufe2Tr/Nu6DD/u2sNQKo1r1PRY5DHEXZIqbBaVIS3SQfvFJcY
Fv7md6Ao9BZxgSQyEzOnZx89zZlAcSsJr7qvbvEb/aDjjYW4a9C28lG6mdwhDgESargimdHoubevbIW11kgPkeNj0yVGqWMfCKLk
UwxLUnm77sbGTZWEFdT2yL9AT47m1EjkaGubyMFcK71jdlN1kTdpywdMedYqhywiBRfO7zJkzNpjApsHWq2Eg5jK2w3eouqUO6RG
kM31eDriX7C4Rt3hzTDGiHdtwHWNyBUz308QkdLwP3zGoOE4/Au8IHq6w/5qw+Ksydm1eK6Gvj050/R8RL09L/czVEKonqFOtRPR
jdi0bAFpIrm2GSyQBKy7GC34/YaUCAT5asZBXMfO70KNtkQ3ETNH2/IPCJQDCBt6W9SoOSTyhopz7WkJ+1X8juaK9EiBCZApnrPz
N9KaTXfOJvDi6fuGUeWz+0Dw/Cv6ksEDSlQeLtmu94ZWcMIxaUml2r02O7aA87iRglGyDdaOGN6iAXvJ906JtPGqKFfO38fbxBmu
dUSIPcoRT2isQVCnP/9KWvDtggciiJ1iuMH8OsiRlo1Cb+MUhzptWja7WHRG/epZ1xWPsg1C6OwMYQOHU4Kjdx59rdqaYv9/TUH/
3b6mgSy8iGqNYyhxDgjTkNhSIoTSWB5qtAaJwdzSMmB4j3eIoDIVHaSMlQkfoRFhGcypvvPokrrtGVlDzh54Dxmd6RPKgJQMI+po
ADsKZk+4EAvWtglzYSg3+RwgLjDcDhjjnuYq3qURQ93d7ecVXPmldzj0E3DxyyTu26welmwgy9mHlf30tXsRyx2OVbIBI660X59Q
R/JnvaTuSgNoDAN64REgWWuJxz+IZKJLu95zzSMPAxy6U8mHRQ3M4N+7CyWnAZo9x+4/P+NpAKI0OTAh7hGcqyx7q2iHGPupH+Kt
PNDtcHtfsnEsf+Q7K4kS98BwMYszUUXwNIEepaKc4nCTXT2w8ndJ3fAQD2u0GF9TL/gDXn+Vn5YYoVxoJ6YnIb52MIwF33PgAmr2
LO/qgNOmML9s0zGpehELiBkmVsS+87wKMt0WjYeKH8GNyBOTCgF/0scp8PTs5zqDWL8PweMabSN38c8a/c22AyjSDPXu0ZRabDFX
uVdcxpo3AhyqLpIpwF6qlwaPrCBnJAk35H9m7WA9cNWJHoWFM6109hfOPNlpQfq6I5COXeWlVbgtFLCnxanHelWYZ8wK7Ef6+01C
D9nhgJDPiTY0G5vcQiNihj8/IlSPKrhJNFCf7nWq17S2X7IHMNMy4AfXWHtKPjontvDNEKRyYLRVLoXZaLtRLEQBEAFo0xrsVE4R
e7lh3DkNhl1AKEz+QaiwHOSXCEd7hg//D4nd8eQCQ8NpayznUy5X/dbJJGKfJvLpkJahUO9KQncaiA6dECE4W57KsSKC8L3npgmG
mQAZ6KHbUbIBJ2Iy5PAsc/4CQ7j54t/bCHYyDD0E6Je4ykPlqLQnqZRj65qzy0dp15S7A/ohBw1khW+jR1jSoIPRulcYVurcGqoA
+R7PK7RAKS6qau3okdgL8rKk5pUTEXhqXU0pkXeSEQjgGTK9sHTDlJDUNiONIQfNeFcyfShzk6uLAje1jPk5xXs7basPmeAGoNI2
FeRPfn5i9+1XRbuqvokEWwftXbC6jWPDl0njKD9p1VOAbLfry84uKBIGuVV64cwUPB2LDfAtcvZK6PbRCV42J1i3Mc2SeQFESGuB
dM+DHuSWFVCFAjZSIUODOLukteGKyy0mBJSavtFq2MOWt3MfRm22kzwRYm7n9M8L0b4LQpNYB0T63MUJpEkzV7bIC5ivJqVJzlPC
zPs9xLU/QZACqy8O/M4DvDCFV2sBuENZ9qCQzuUqumznfbKW4CPRDxPHCjn1H+Kv1Dga4iTupoT/Dgi7onu8hRxBX7578iBuCL0m
/PCIcZyyEVsxJAeJa3cIJve+smw+sQLSwCmpONI09QH/b93XgmzWZ9uUKHzxQvZE69vb6d+xHPGoc89VTyS7micitdQT7HhmCTW9
d4Naw5o0qQiXK5WjhV7G7zI4/EV9lxOVJ/hxnuDk1CbyZph0VitzpARGpLx5/ehR/pOVYlPmKt60Uf3ktoc6pHA6U1GmYHMD804H
019HJVtB3DEE1SyJ8NgRRzABv5LlLX2VSfcvKHmHyOM5BbI2PAGVKIwfxeukIIcjsj6WKsP09Rx1lPc0JHY0bdkzPVVX1XyK+o4e
+ZP2/A9tcE6NlLDIpF1LmIoVxBkOcKizr5vHndoJIni78y17TyXOWBmXreW+G4N+xPcV9/28+D0QBl18eSeixzYxJLnzEQTQZy0W
FUMtk4flsWuD7/5Vkp0LAoI9rpZmInMORYJ9aBos5ubJuzlo35ZGNNivZ11faFfxbZiD7TIKLmHwoSJoHVeGP9nM4kuQ9FSAo1E5
q1jlv81L/DmboRch5/AtwTdn6i5/j03012UsVVBXiCxMwBTIwbubaBz/lMMwZmYcR0Q8YTdS5HAy5qn3TntmTSAP3Dyz814bW2KX
ueKOZYZJo9o8AhDzvAhphnl2S9mHQ4DIRt64Bysm4JCmiMIawJxQeCf+3r/2dwXEMbet/PllflYer9HBazt9xrjwF4CEJVSYubMu
InpdvBeHDnVzY6gCWX1Bu71JQoUBLNty6uMzCXMxZtvdqBr8O6sNkWUKqzOzdbDRL0nRiDin63QN1c/e/JF2ZdARlKaKywccUwKg
jTBEL5SLLTGEUyTrn9EKVXWJyk+ZbdaL35JFKstgv5dWq03LLdGQ7xouDvcgzrt6bzqo8+njm+oYI+i+sH7hv1I63G6cCpwheOuM
pRG7fQOHs9FPfv+mtbO7jwd7HE+Kk/jbGTAtiv+s41z4RmAFfn01HVtTx7jCHA5cM72mPH0hpIQhPvLDEns0Hkbf1FxKf0MkSKWy
G+qV1ACf1zP1X1ryzNhNmS2NXzIE3+0mfOKD0LwWJapyBCxDeAbXNhUvvQ7ExkD+toPTamNB/V3NOJ9XlwtWf9N9o0rQ8eD7GM3k
jekG9K5TyfUnoV0gcy8r/8QZGa8KAtzsRTy8yFv5aWR/UK0yDEOzUnGwtNqsOVPMTkR2Pp2EOou1jXVKSGikAXadHT3NKKTnT9G8
6x/f0B+OaRQZ3z3KR9LHANth69FmvxAqSjplznO2klG0Ol8GSCBocuLHLNbMdKY/+Dqp9Q2tkJgwlcqxgiMPR2vSmsusKWHjCqFN
gnTWib6s39+jialV35JHEzbetsVyIZAv370xQUYkMhxNki/gOm/7+BltRr/XB5bVIgZHq3D+W5UMilVcNj4SbwbwqVHN4B+cz9sR
CV3Q9gQEdARjXJvBLEW9dpGx5r+FK5m/Y22kJwDcA9Rpa114O7v0U3kF39M2SttKr08ibdPZhSxDk1UbT/zEWcr1sXwu+XJMswo5
eTBjV3s0KZfdH/pG0ztgpJ1L36XtK33CpPFuALX//xFq5YX5/Nk9NYqx9T3qMWGz9Mg9dsLJyOSCUlYZ4fhue/D7drCoXvs7r6MV
Hoa493iFumFISnSr2RmevTjHbZUBbgX/p3XfB9s8nNACM6f1CGphoHk053iVvCYegwi+1yu8xilVXFst6261bXzIcQChJMlIbQJ4
8VMslzuk+OuVCfCTvZOuuqb/oeGYYhEENs1MNFXTE6wQZwayXj2yhOUVByzW/S4M0f6sXObdW640zZFy+bXjkzoLGarNakArNi4U
7efvWGItRKOoZzMf3eAxzHmvFfpw4UIX92DWBEyAkbpBIw4Jj4sTXiIVtZC+FxWBVSeh4GmhGOl8TgBrbX47LyZkHgrCxf2zb0nN
N2yDI2ev+ZkRetDVs5Lu7InrLEqpr6344lfioyWZNZDSFk0WSZGFYgzflt2LTROQ/VDRulxAGVTmVcLhwOsNyR+vkn2sMXiy5SS4
TnHmGUfbyswPPnDmDQvO6rj/KUUHBipA3mv6E9Ip2EXoY2k/gf1YuTNB4mSZUWLjVX0sR92oDZ4A6RpxjYm0oz+zIrFcbQzh2Xu9
YCYDMH16Ob6kvMRGa+znFL5gQJVWB6Le17IGvdgSIQ0EXrNC6sCTs+iM2DLaG2f8aKPi9x+ZcLinFK1x9OmUmP5N4sCLWzBPMEFh
2giufMXYWWJ08pVaU0/TLq+IVY/heIN5l16KIeWfclwOztTdcpWVAmQ5kpSlZGl/i6NxfySplwJby1FL3g4d4doNh5dv9bSPtvAN
wmP8262AjkHaa4ogwxpoMEFCoDsscIziK+FJNb1Eu++2MqFGs3WzoQOPLMCmoDdPgjckxrkyWn/PhobN4n4RuXZiatOIPyP2RvJy
IknbkhBQoID1QpWnhDphzoj/1mZlgC0FETI7kWZXH08r+afGZKsKH5bcjMBUVCdN+8VfbFj0GnXPSNYpNVAiYz/qX0Cu3kCCyXKD
c3bK4BNchMSZZSdKbTRTSt8ip8w/JfustS3e4IOwXFgQM738nG0GM1G54qc0+l9lENYThxhx85H0DyrAZ5xx5m8gAGMC5JOAcPpb
0FW5cMGJ34wt0qHaH7XfGXXNwfB6e7KYWUZhbds4UM7nVIS6z3OuCQsZl1XGuL/d7vcBk5BmDjjiMkpHkE217JpXrBRRqG9TzNyj
bIalN4kIq9a3zChSTf1Xaq2G7XoE9jLD8d+OKB65yy/KkdbZIjtynoNnGmkA29zoIBD+2NjjPD9dLF2vUWwjHiNHwoo1RPVw/YPk
dxPirpNMRN1zdMABfDbaftc+l3+9MSX38WHjdz+E6/naefp+zEscnF8xygs7WNmyBApYKVw6A4J8SIhGcLDO6AJUp+Yu77Nn+9ny
yOjY4X+rKKPZKtXnBvGfPeBDGdmbYje33upekEsxYhYGTJdkNOpwms//fpRQRn4wG9phDuAzfPF4ygAcwet7kns6awgpc7COHaeK
GY5kq6sSpdGTNz7QfjBBvXHMdZYaw617W6Yzazb6Me+yFLjePSf3hbcnpylId1uwxLI4PANNDUN9xjddwX3S3dQeer1QsFDXYmK8
aYS9p96N23RiPbq2dV9zP3NIVbyZWKG47uBRiD2kJzX7l4t+m4sviAnHLza5qSsUcgbU0if/kvwfMyW+axC9hM0ZZsUATRKmvaEp
fOo6Qa0NjSMz+NFJk2wuVVHuoNAiCRK1SKhmEKWOjAzDn6YxT9ZjJ7BXky26gYS5968uoR6A8wTH3ye4IIWcWk1NJcaC+jV31Bu+
FSeeckevPBfG4piGrp8D+rJlnVQVREO28cpG2XBu4rdEy0VR3POqXR5S7Q37oFgoMres6t2oAjidOBjufvNmdGzLnwtsi5+fQJjl
e01A7FnTyWOXggnrOOaCs7nATgolusra+cV6TLJvxQwdL7Uvfr/LNA8JjtOtnC/GywC/DqNy/I3egah5p/oMHY32JVu1gz0Ht38U
lYVY4yDsXXlmE++JrWDMkQCyogwRghLkvVkpIJ0U3vL9KCN8vhz9M5sE33v3I07EALkMOMKFiVx74OuN1lHWtzigRcg+iGqIEZtN
fho7gvSwjGjwJbogK9KJm7e0hn7CXsGvhME+sWDUXMpmfzyRwH8bv41WbxXkMxcX0WQnNjuWnHngdYW5vg+KsbvwdC0PsUjpvEVN
QiRe+L9DvsOeKlLSvNqaYbZJq8ZqBEouU0PT6LVYgLD+Ykgxro8OmxJCtvMpmf76abU/dXR7l1gt/gwFrVCpMN8uitXQkbrXjd1h
Oj+b1gHXKw0tFaqXCe6GuXug/xYRCRcgj0SWUvlyr2yDHoSSLh5f+VKvBk+MblqIi6pZT/FXIh/P99Ph2n7Xwe7S/Fjpqb1FOAkg
dikbiMIILo26vwB4OCLlJyd6yR7zFHlxO+NrtUWbkfLxQYKhP0QHvUMqcS5Rannd8XYM6+Dg93Ku087S5zW8o4g2+I8ye0Lp4LrC
O9uI4B35svCGEPsOR7AsAZmdOcoBYLe/Va10jOQW7sEfw0xFZVzTSCn4gj4gKhpLh56mq11wnfIrAxeVSUkAT6pOkhog5ucsDBL2
Hm02f//A42nyrw8czYMm2Tsi07LLvuoox/9F91CxujG81P35iTSAALWloQ2p50u4nr4ZrIZe9je37Xvz2xVOF8oMEDf/E0SexP7O
rMAJL2UN5dIJNQFLAacfwWCqAdbaWBl7HWMJt45de4gezhPYJz4vIyEfyEd34e5/vPJu7EMo4dSoPf3gYEZg//H5hzolCPTsCubh
VHNNtu4YzXmu8/L6u5WkhjPBHnQbUsAhTuFWFbINanAOkWVAj0dDgWXH8Ao2iZ+guZnGgsKaXEqPgXPw/59YVHIkSOSL72CSrGAF
9oDm3wtwzmgg95i/n24CciNcrHgpZdIohyVQ6Nb5+Gz/1BimB0dWn6lk8uPPFEItjWhgyIspztHIryDqf5sZW6vOz3Zpfp/UKZwO
Q6QOxvWPg930jb1CXZ3vSzB81uU0Ikndes0tXfLKbWCVkupGriCjjwI4Mde5NG7MFgW2epQ5nLJakuoKWv4qIBregCdDbKSjtL6S
fEF4ECYUVhwt4sXANPzfFSxar6PVyo9jvervfyLhEb39oyDKkJBXpINRYR2g/dOPu1W1YVcKw5Bw2FC19KwNvxO/Uy7Vm6jtqbUy
4jGMdlJ3gdnpjqVKW0BwLkQn3K41Sy8YveFziMZwjzPjIKNcdGZN1XiqFz+fJzJpOTUMiaQZxgraanMvexr1BLak3lwnZabkUzV6
I6JrFhVXjYaxdiRh1gulG176fnqfTkr1/N7WhekXicTylsS6TW/ywM0NH1vsCJ5WrUvjaf8WCsZg5SItNMRb0rg77HXRYOFa6GnY
LbIntDnmKIKNoRYHb8x2M3SOG3NYxh8PdI6Y5dCKBSvrhFpiF5Nqn3zjKGPxj7NAH8JfiBBr4H+cR6hRENr4gGhUsHhDLL9BcyFd
bJkfltpFNqPwDIUP3rRn+OesgRi/q0sGD8sAIZkRei6TTuiOG83Foe3FdmESrsWQpYxwknAheInZttizwA/MYHGUS3/tqmwr1wkl
ofQkqrP6xEaj+CwJndO40AbhfMxACdTTx9mwfjSHUQbpMDZthcWr6LOimZ+6v5bv/cXzJ479mgbtQltKnCgyI/vS8HTKSjkTPpbo
7G0qdu8WLJ3eBkuy/zo6Ky4FKSd/gpsGW1K+9Rb1J0VKiAGDHImxjixAjARRrmxE8eYLlKoNj8vbB9xNZRnffoNM8t+LgkYOGsgL
bWGT+7BAu7G7qWP5QYrGJUGqDloyfzNd0UqgW6GwFqfasV2f25B3ROabfIdEtJf6/JP9q8GuXx1Y5EMbhIpQnoz5pssKdzjV03Ol
8ZIoP05eVC+thAVrcqWlnn5LCHZv2nxIZfQ4C74bifbBv67P6FNlJvw1YLhA60xLx29axBlYV69B6RVjip1PYh58QuTjtrRK/W9E
ebbp6SMFnookeM0oJ2yBIhDe7ZiEVyv2Rxf4/dSNwMUm+qlnI8OSZQV3laEw021J/9iJ4+SiUBTcRVl/NtAK86KdwobueBJ/Vzg9
WhOZ63rMjXMbkE6TkBziNNZPFVE7HJHKW+TJCFmg1gZc1PwuLGwPPZSLzBnmoKRLWqIrcrJJi05DVQPEFhPVG1e9Su8B79C5uTVz
BRtBBnCcfDyaH6AJl7LxF+DfcJ50myWJxMHTrf3U756SAbX/KLqtTh1RLgEkRyFTr0MWmXU9tO6yJW5cnWVy6jem9gHSicROD6D0
H9PnyZWKdavxIppO0HzOrYCLoKc1vL06PglGX5Uag/4dmqmQj4Y8w6+cCJb+aRDbs3r7EWN2em2YRFfTzuKuMzcEngdtFflFiZbd
/1AQ8chLioMpFHSXobWslTT3G179DHtbA2DAQvpxXex87kXr+1gm+WjzOwBV4X0767EU3Grr3K+Ummt4jYkMxuJAD45ZfagMCWNy
XIDYdw1HockVxasQmZHho4Ubs/Vx6kMYubeYP9TyuOItcj1mrabRRuqIdtHzuSN1bXwZWknFvxBmKlF7skF8xa7hLEuzVOrZ9b5F
OwIGWbHCv0TxLGKMqbwhqWpzFX7Km1UsbMOaZGSaMTbg6NvaxcOEIiS/eY3kMgwUC84LZZ/QoTYFbq8m/nxzECd/BbCS9OkRVRzC
PODabTITov55gS9zAF3HhOQk/7s3QQZpCIPD6ybMWN/ghML+Ra/ABA8zhstgnOXvVtxdY8pKHjdtbL/ljz+eel5PU5GeJZLtV8Zy
K6SuUT3bohjsOUQgnFbyCh6EFAF9JJiH8EdTDvEsF4kQdiQnqA4PAtZpz0j5Ud1aDg4NYyp8iuwKpG6RrUCmgq7cj+cOH0jTk3Zn
MHaG7KJmr9XdzsWz2wyWtHZ9Faont2/Fk/MD03bvcX7yPVVzJStoruMSC+9B86HzlMwy7FfY1gTnxyFqJMuPxYTt9ifb5tYedwrd
smFV30u2YPXSedvyavK95+VdimNE+gD7rXfHyRGnWSHVsg73LqwftzARwHtKPu6ley7pVaLExvEqCdI2vaGBxGyFX6koqVp8tXcj
SYfNVjohcN8YlIpC0yEphSq+YV1uBAx0+safvD+9RSNBJNtBcX0RLqoaLXtPaJGWkcKZFkxpyZAXelUAPYMYvaV9TRl29THkQOgH
1l22LMRPLH9ZCF0ToYcqfcPm9X7g/QvA976daUzZ+MVz+SYQDc1IqjZ6xilvmVbN2hqUKPK2mx2HB6hWyS6UOmtwAa8jCExJr9Tj
XytzXNui0N072Nsk4ANbFbRJx8VSWz4fHF9yy+5yiYKRxI9WIF92D3xLFPHLO5PBIVKQcfNTwTvDOf3uYf9zKLNWELg4CzzNQICR
SqVWSHoX+M8HqO1TH2XqANUXd7wCTD9PZYIp+ZOQ3HV0e67xQfr5RxWfwPNIypxjSpZFPmV4GCr+kStWLVLtxAAhFh5a7ZnYAjsm
XEhkDUtIeU6ZukKHt396O/HngBSeanO/w+j4JwKPDACMH1b3u/9VNTq4qCA5HtD+sv7vQ0InHKTDjhSuRjvqum6JCNQ/BQkbJgyq
JuDyy9x9cBX8pppP/PckdeXD7D6pAi6yF76GLH2V8CsoRgEaILqdCkDWY5bc0KrXr1wvAWm12goUIdAx3z+V3cmiXWraVwT8GvYp
sT0qBhAx3OffpEgSVEWdzyS+V1UAMb46qEUNFbUsyNwTjEmTQFBa3GeNk+5WLSGSqLt1F5+NdNBGtfswLC+E/51ESjfBkSJUfUAo
vmAFDq3nLkpFWrIWyY5OVG2vCnzdY+HRFsDKHWT9zBOT/VKZqPEhn0euEvwt45Fve0XG2XzaI9IHP+5ktKkHPr9opeO20I+In8dH
ILgx3FuJla+zF59Tnn1yGcT6+rsXVMwQYLpa/2+Cn1TyObgSNYfWT0rcthK7HIxQi14z1KdR02X2ez/wpUq+PsvHNclFpDcVE9Wu
ASwYWUnrZsDpVh76Ro/Wbd41A5o+u29/9powJMWO0bZIETzhBYuP46kCWk8kw7QwIwGPoxP6LUhc3zP5zXun+qgNpT7orAqndo5+
ff4ExfA6UbCY0fIto8T2yW6pSRur1tQlDbZlMhTEcXfjB0PNbUovkuzQMqBXneF7Rz1oLvyvPcV7E5rgsTl8Gn9/N7JfRV0iZzUs
JAT2gHPH5aNzeogDj0jn6nrdWV//Zbom+7VnGbPht7q9In8a15ZIMKA1yzuLojSZ692Rjfc87OwqgbDjxp57hLVAdUh7RKaB0Or7
O3uOhGvpNRqpt/7ngzTxqDJoGzdldKCk8wumPFclq6+CQbtqFappAFeODPud2YertzWYF26QBBm0JnQXuvTXtH8FpKbVfNVloSB7
rFo9pPhdn6bZXSHCAx7SoASZ+mbimoXquoVz+cY4Q8SG/meE/fpF/jB98hEgsNVbC+EQpkyELh2rl5LLEXLBwiReTaHsK2Pa1hE3
6AZBtj0341JDASGIo+EXa3T26MsgfnA+QR/pBLq4nKX7cJztyaLCqNHbiOqNhufudOSCo8du+c77PcH9ZaGuaQqQJGjZFNyTWrQc
8L2zxqwjFn5cU8LfzJ2BG626xSpU5ICwb1a6L59+RBS8EnOx5jLDRAHKSPQeLNJhoLWglpwsXLaFx3p+lu8G0Vu07sr5/fQFH+vC
YQWoqPOy1ae9/C1h5c1+oqgzMxEdyp6NR0h+4r1LKz34K1s2k4mrfn/BIGUIAr0zSSsOxf9z4/Re1NqRx5Bxus3sNvv5vmARD9RV
2ohS4tQDDlHLnU7Ns+H/WXd4Xv/EKKJgBLcudaf7AM3S44HUyPqnHfO05Xi5O7Xgr12977Srv6XjO7mbzZtbAvKRx96dXVdpbZTR
b0IdweWWxMsuzeMcJgDHbkV4UGhG5hM2+hccF1YanCfYtLAluQQQGyFX1FVmb/pTw3pZqEAjxyFXnU4W18OBbBYd3D3wVyxbb3wc
8gUrwJQlc3Ypr/293VaHH08Zfp5KdTHwdB4piecCe76VP5nx6EOJRR9Ox06zOEN2sE0TchvUvcXPfmhHjkZPquwPIwPC3FbCMIvT
IzHqo0ZvO/gu3xBbXuKVIwRJCobIClVuvlnzaVq+mCZlJNQ0k/0ifp2Z13NvS5YXNi4FR3hMu/ZRapylT8v2rU+dR7neB8bWY/1n
NlYYi3svHg17m6n91h7oL6hsBllCKvz5z/271FQPFaYBEG4le1usLpKP4istfYeGaY7bRLLMY5tVwE0onK8ILOPzbnGyaNVSJbdm
Y/7ajsovkUs2kauRkkxmcGftkFJPumrh9vxGyuhlcS5GJ2AWuUoiaulMUMom5tTCoOqHyKhsUJlMG0UD/S6YI2a6dMFrJnFfFW5u
5bhZ2aye133OaGxVPp8j8kJ3K0cnaH8BtYTKt4B+bL5seuKfamML/mp8d8K/PZwBJMBO6HZlsWI9pK5wtA5zLHiGS5VzFxet6i4x
it76OCC/vKmqqoHPgMxR5EKN4x1mtSFfc0Z1ImGeWwrI1TY1d+jXMJf3PvfaCPkYOFm+5jyBj3QTQTixuq9ZV2nAVROpUMGP4QOV
Wtk5MPpfYMfs3s4Q+kQlz207AuGXPxP/j0mKRkxd0K9xeyv9OKJ/wZjHkAZnlSEBCkefYOYx5E7lsiu+cNBOZ9dnaZWTe4V2ovAq
XmKbFxNOTbxmvjyoEcfKu05UvxoLQPcZqrBCUEj7ij7+NnlIdwjECJ5FL5OVwMGE2Flt0y9UoMiF8/6BFDFCt71CR2wzyiak9ekA
ySLm6jhVWYDm6CGkrlpFESyYt6kuXs3/soIsrAbdayGx0C8hbRl8pCNamX2keEXBWVEM+fzj9l82PUbwVY6grWOwdfwuKfs0FD41
RIAgLW11NUU3EcqQFG7hNt/W7kliN4sQ6WIVUb4scE2qtW/QUUawko3WZfFMMsSaLQpewyZRJeD5tUrWPQNfImeCVmEZoivLaLs3
lPyc5r4B4LRUUeHy7O1Cg8O4bTf6kD4nA4/LNz5jcXH5xqdzjqrDIT4jpPygP+b3JTt6GZ9ao1IbrKte/6VU9YD+rwFy7i/SnuYP
M//AUX93I6SZI9SfCHI0IMuz80jmeuewOfycKKAncI9lDS7FKR12KbfPyG+BvI7Rit5cCog92//PJLd7AsIob0bnSkllpWmZBISf
UhuShK0llePiGfzkvPgbf44qFwGtEd9e6cRDNktJ7Ryv9x0Ih8FVx4NKjsKK/dG10lnD17HoXwboCkxL87dgA7k9XrcL+WTjxPEQ
EDhsGeW5b8bT1jtfy/0XPFlpEpPyfnO+IW0/9N9B5T/R41uoC67dMY41JTMH2dsXEi/ZT/a40yXrhj0t9PeHHSZiCnBjWMyXwmcu
coy0F+SfzZq8ZIfzZKyyemieSy2sAxP/ozrerAdrTQvChutGgnvkzZzirJ3SxuNdhtY75zEtRWqLiTE1CYAsZWOsxiL9yk4/7ngG
/OtbiflvLsajzpkB6rVmfiuT3cir/q4iffkXWn/EjRXqkvm8A7LvEoKOI9jVv/+bBpmtqDr/xsHCGhI/W/KeI8pTngkmPR4XZdmF
gLGJLQmHymX2Hjj9t3CNo72p+knGr/t2bTpulUtI6yDeqdw/VRzzqUe8HmyJlQ+n20sPGZHQRizCcYojRbL2tdLGqwv3zSvttzHS
+AsvoNLii9WAQIRFyE/P45NzvY46pXTR13Kc+DIXlk96AndwV3LWc6CMB7i5CJqCIMAkgh5GfZtsHr6jS4GlIyECiazttqeFF8fl
REJv09qxe1N+Wpbqlm4FYvXeeTZiDq8Ux/jMnx9feeTgdbWVZ28duCR41oEijQWROb4QbS988PuJ8UeJTP7AwwyFY4IqGfCBht/X
1L4+tN8I/LRMIN3yeD9on7QlTga43WZXjfK+nzD9JXdgXs9kA6/l0+0lD8ifrOIYVCRhOJIPwMecDvCb7z+6meaim6ivTL9Ww7Fo
6t8SpYFbXaiNQLNb0P30HcN9R8oIKqjtsx4ZBh36J7sJin6b9pZkw+ekflG4zbr8/RX0w7YCIfkSACY8kiwA9UsDMIux0+pihirM
Yjj8FWIQI9/xi8/hgYONqE1mvIwdQdr8nX1UGTMoD5Jxd8eGx0BvfyKP1VpFVbOvpPd12hQMpVmEHwlNQ3qeazHFUmGvO7HDaxMW
zhgkwxfGdwLmryh6lCXa9IvKnMdv4Z0Nlj/2Ep8StcUgMylocgs5lAn3SLkpYVrS+y7zfqWtQvtgCkQoGOGY+yAenT0iHcIEziRD
hRNOBaqwFlay65tq+qgNm7Vgew/UiEUcMRhBmddq2vg6q0UJu6xwV0dYnytKZbeyS7F58xpPqVfdiGvxtK/0FUQeTRV+LFhJD5gP
lF8eb8I1xq4qviYVt4zr3jNxugYsuf+G4zxfsPjMqJEVuarqcouXKT+DtB81yl+T+mGjaKUHm6XzYt1qnEOD22VrmfmulZMjaUfC
HZAD6fjZqDT4id316BaxAv+/gRsJsV/ZWbDHy8/dDtEgWy+trtPq/8GHTZNjhxr6oR8SmR30F53WnGbC3GYpsXyFspcH8xaWWQPS
Zq3txg1y+MaZGarlBSsPhbg15RRs9+YR4ZImdKbq6Zd6oThSBLVMs1moOd8EoJFfGNbLznbeZ7uI1JWvz6HLyS6pgLx//niZaSH2
kU6MYJo1VoihmEthZiYtutGet/ETWMlff6MJRMuHzToVE+COxXoLAyBR0mYLkmWV8x+9W/bmvBopV03NfSe1oCVJP43FnJbLdBbQ
GX0newZ/cg1kvq8q3EkWhDgbEK8cVoG+UyKSNye2lalaYRqz/kYVLhbZLGhZObxIF7ROsCAgMZQjUL7EsgYNiVincY0mgRTJb7XE
LL+eKkcS3KpA1cFs3chDa32h6fS93I0k+Q66iKLiNnu50NH14ygKtZZUkoYVcwekG+4jEN5VMRuiTHcG19ooP3QLYpEoNqJvvzEo
liIzTcMdQc0gUfNls5T9pM74+9DKtHy4PH3LIBmXKHgUfd++RVl+Ez71Vx35crG8CYYXEX3vILZtemUdmAH23IdCVy/6wEPReA9w
H7ulEl4HlF8rvfI+8PIbql2F6c85U2w6q4XgT34pdUtQGx0bHK8wM81p71+CtAN15n7cnf9WdOEk/vzxkTdZNUPLB/4uMLUa7eLu
su0jreQ48EUQRDmDFH4/1vkzJeqBnWOY5OUDsGc7+gcYRJEpC217eVVFf/ENQZ//QlMkN3rGu1cGwpwxYdw7soSkvgM8sEpmibQE
1noBQiJCdgf3ITauIFwcFDMiBYBio9cvc6l3nYoPvQ2e7MAcIyV7+MGsrz1rlbqZhkfAP4c2O3//bm0Gcaods7F2oQ33tGdkUWVK
AkKgegK3FAUfTBPOZvD198Hmlfp1Zv7et/3vaIkzGe4po6sn/v4zfui89AF5j4cQIj4eO/imPrW4SVI7jCPK8h3kC93EP3I6I7LM
ARmyOjRFNvkuhSFRgVY6j/Y2rPFSI63x1RmS57B57BM1AXa+AVbgprAw7W+vCtpWpbUI/BZjPlviWLTGXY0g/jyHV/DqZf5AK0T8
JkVVcIxd/tRY1N4aettVYB5IiqDPBP06r5a1FrwTZENi/odXa8SqVM2WzfwSJQ1ftP7xrCuGFBCRQ5sBvwkhKK1Sic4H1BCEPuHX
2V8GW0GI+ryAY2zo168XPXchvvopuWykD9b8bnWF8R+QtBm2LtREjIZqo/NSPuIz5YYnY8a+0legLPhikYvinx8hteQXBe1ly1aq
yREvlcOlHdSHqBKTN652qQaNXtkIOsH1XdRtdMr+g8ZgE09VRaf7mxhjwLcj7jQOp9DqdpNsjccnYzDhLXF0oA+nAQQz0iVTUt8x
kXJP7dKOy5nGF33fTNtVeQ+lloANpv4PUfv/kfvXctI4wL2oXe3yLOQlxIIt0ZO65yupPPBJnzZQHgRT2n4oYLcFIIPhuvSegF7X
hDS3inQlkvvv6LeJHY6t6NxXkIFNsWoqV3uJmPFdfOvesm/spfQVFUhWpHhQpMMTzRpJs9kkgEpcp1qn+7UEovRvIU1PZ9LKFiHz
rjs/0uUrSAo7GGE2asrpvWj1aSF7rEOVEvzpj6D3EautPDuPPY25TekDWPNidho0HUnDIg613BP7rBgmdblVIYDl57FvAZFvfSlw
PjYCVIcinFle/XJydV20l6Y5E6117+ax69a0D5LlpHDXfM/F30Xr2bBQ+5E5LX/KtFdB+NXdRXznJCtVJXFe0Vpnx6DW+l+rnITX
eZz0MpdVrrvr+Maj9mr1tgh8yaV8/mJzOVbCxxNicA3wtERg+9hogYet6y8+NGHvulwk0Sk+TL7loKROpogSMDEVHZhPxpX/U7wB
R8Djm6sBrG0x75WGi33UqrSccxxxgQ3iwn+ghNkHR0ATPGJBQzsCyVGdAnHXNqMZNAzW161BcPkqETr9u2i5VLA6TI+SlYQiUhuJ
cTdGxocyk6BXcegOiOhw01Xey+oKQUCrTa1jXyeaeZ1MwJl3WYYXuJ18kAGO/j9E13MkXPwoRv8nNJ8At/Y+seRNASkcqXSrXOSn
sEIe0Ft3Jc23Py+oDBbbU/CKUq2pWWr225vAcb95r/j65Re8AmmrLpq4DJzbP56MHaHBn3T/n7FDlLej+LaO6On9BrBosxyrtn/3
GYo09mtctJvipGplLT2UHXyXLwOaYYRupyNL2rGv1cg4dmF4XvSKgeKqej/UmDc8g9pmt/kF4XNoVFa89IebiX8Gh5GTBCUrHEeJ
aYYy17P3xSgMXtHhoy+yDioH0vY3fWfzioQ6rwzcq3jlsQnSde9L44i8hIbNEPvs/mX6vj+mSnrQ8M6e3pwrpuAC9niKHw8TVo7c
Rim+afXx/ypiCHxvjBi0ArISpyceIwm9ku1ZzBSa/xYbVya2pXT1LbFzF9yB/r650K7w/UI1R9kl4XRQZSktfA3rN3PYdoxLYeEm
PKcW0gwVFGVRi1ZoDUk5CortzH/9hjQ5yL8J3YzvyoZzSIxYvFCT/3CIIzyARCgtb95WXGn31dmKNOwn7guZcdFE87/leS2Vh+qr
IhGHDPenP02cqC/TcrHqBvIuY2z9GnaIWoEyFBorjlgLnMevpgbEyS4O3TleKyFW/W/5M4GPfFFqMwi9BfSlxXvsyEwZ+3tP+Evx
u3LQMp72En4VW7AwWxPvMAbg8ah1U8xCjOl/kte57Vp09iY7pzkaaJkX1R1FYb7DiZkIEFc9Snr31KkUYlT467BsiHxP5Wc4X2YG
LY3fyGAMeTCj/O8Z+wg3NhKlPsbLecuC3gFcqcyLnuYgS2c64o8c458+S3MKVS1vAZZvMwFHaM4prR+CSxmfabComD1sOA4nwd9m
i1kSuB8jMcsuS37LOiC6gpcc8Jm6nZik4jmI6EApCSGHh4fwQ0HrPbssE+vIIpJXgqF8XMTIjrqYL5rWYz7WoJ9zq3M2SwX020CN
xjMHOgPWdqZh7z7tbci64cAgmin0z3cj6F5rOw8QPiTrTCPb3z6wJdFU1HP8sSZpst6xtvA22PW/K5vASwlgnWzZmlvR8//K1yGS
1YQvTc7oA5c3Tm223LNBUDpeIovZ2USPIZ5Vs4V4ICyW1IEsa2BqqYXXYl38h7fCpkTMC6hDcO/EmgpS3IlpiEyVb+Z99HNpONkT
8iTgWThxE6Hb50ejxU6hkFbqF0uCE0qSdIQIv6ymPPTP1jwQXhf4LGV7rYaVm4ARTofB5j9v7BVFO5IF6vqRQF4GOjNVVZOx/ajm
JOaPAQrXPtTxQMzcA2OLO4mZicY90P9oS+c39WBmBkuuGYpCzez8e7DPv9ah/7ubyIBWbLqhgiJhfBSWFZIaATNvEhI/EwOW3n1n
2pdt0XBrsx+selV5XPq3ubZuBPJ0+hgpirrtc/vqiuuwFOF2zn0AVnQiJ1bP1zhvaiihe5QFviaZHwvr8rKj6eyn4VI8l8yaJnel
lc0/wMc33byZcne6hgSei6Q4xNIbZJMd587V0Bx27Hiw0w/43UiKWM98tX3goFEOsOzeO2F+6WUMEiGFeqYoXu+KsRmIrTh2qNa/
4ZrSQaUXTnuEm+0Ttm4TiX4JJ57VszDlQ4HRTe0O7EAlbZ1j8zNpOwqHnfk8EvCu4oncqpfVp7s1UPyEonQAOKDAx470F8G6beSg
ThQ0aU1WCTv3/TNEmkFlcvQ+UscC+3zLFWilgkDTT9mZ95GOnN2Nt2VqAHDbz8eVhtRp2J/H/2pvemVG0m1soF+Q/HKwVvsq9vFA
Y8z9HKKhtenik9ZhVnxT21WtSwGWiV0UHCpiyABfBMqBZE883faHfTgGkGKgf0YFFcoibvTd2ByvjWE1VGZxK4T0XJFVoglQ7TEo
6e3bW0laFYyyRulq2nC06fLIyokK1hBiMAKwD0iA2HfY8hycw88GQjSum1NHNbK2tDwnMeOmO4W7Xs0Md4BzZ+IGq32S9U+bwXWH
H7E+NoFzYtfRy7k8a/yQPBT/CblLlV7Rs4uh5TCllFT/04Whr0B8NTLI4GS8O/PjEDGFMzTk7fqSD3l1uJpvoyGvIXeJCFalRh9q
QJqxokyGGHndzyvz5kfeq/bPHgv0ouVvIcxeqy9iTFYcnwpC83I1C5wKHQD0zBwjXMUGpjwTWlKWc1ivpG/nZQEMX5ktl86ctvWI
xHsAE/HAwM/oMw3RtWLULl+LEwqjd2DX6FcAH1tMRFWUrfYDcd89BIFEnv84g973ilV+Yi0409u7d7VJ40xYhte+jdmiW6D1ZPwi
GAMZTnjhcQKXYMOpfw8IJHw+SBzreOuFvCbfaNVrr9V/ulTc22mo0Z/gELmYrN2sheuFo8JaAOXYjONoYP1O1bbZP/yaNY35IA17
gDs0HfkBudEMBP4vYUXIx5twVPvuNtVpXYemfC4XRFpfYsRDIhHt9A3Cdtoj9u9OH9utUkje+r9qirW6ebnYTFOVmXKi9fcnfPeP
DHw1eNLePfPGs5Q5Xe74c6R7OvlzgRJ14vs+kZ9rqlQROp4ITu87BlsMt5/UehThMYRN6DX3zkPTbElQVH2ZdXuyC47IRJkoYh0s
j8auh1Fo/+V2RG5SnJUsluWoWPXci7VKmYftnGuLISpBZln8Hp928sEUB//nuY8nZTedQTyrXChkbfqPFA/FCpYf3kFjcQWCYCk4
GXksrBjFQg8792WfftjWacRc9TuqyxhWooSFdYYTKYIbm+BbEmh6iv+2aS0pnusJJ1R7b3sT91yRudB5gdL8Wx4Mj3MoE3dvB6LI
jgY8qLH1whzDeFIhMV9oOXDC/5D7nWTnPcuZIbWJNE62kLPPY5qDUU+2CEVkNdj11Rk05rM1u7PicbMc6QOGNSA10j7onhwu25kh
ezhNCoN8YA/3456ftdEs9Z/f9gu59SyEyIyi0sJwjG9OQWrC1gMyNwyFT/W0Q8yahMbTqqKTElrvq23OxOCu7S4DWpupJ+VJbUPw
9mohLlaSSIAtPJ65l+f+evKo9PYlk9qsoo5dQJDfUehhNuYt7LfMCTbZ4eaGf9UqI/kqz8jK0oj+xle4VJhyNZr6+GtZ2lAv7qcw
m0oSiL41aOm/eWgRnEwwBoh8W2z2+/LQ+CqghLOUit8N1zzumJmUDULRUxIZn2QgaG3WrUaolnbCGxDSknKi493721dGeWBOkBVX
60g3GesSXqlK83cZnfLiA6RAe4S7qpm/kWR+lXqZ/YB4+KLbSMMQsSpuBht41g7rcgnOpO3/VMnvIarLRO5Z+hz1wyXwNhA3Vwss
8gFjq3GhinxCJCfM8iiPbmt55SmS5xnlB7pFZFH8Kn931CyvXsuNKErn8bBdF12RSc+FsDr9T6wYGqW+3klqL8atlGbV80XKNCLH
gYbBLnkm+vz9jieDOyl9JSfjgS4l6i1KHnOsNh1sqIDqmQIF9Uf82ehnxOcWgBD9fXvo+Vkh/E5tXmJNg0ON/QiVT0dqhkhrvUdj
+JJVEZ3fnEEIqrh8D9XomIs/X0O2817eySP0rlUdacQhNQuaIANfciGpjOuIHomfs/emXN/2/z1Vvw29BvGrvhRFo5ins12IPi9I
zotgR1IBcIxQEq56PuquKGFXQDYkrkjdjm+lF5Qm8dJohkAsyvepKnf05D8L18q/a/FtX4/NO7lmKIsa1RiR5RDMK8K1/9rU9Rnc
XW762oT9A9dedpzAVQMXIzFbvsMoz620tRfGTTGw+MOqPp9QNErxsVeZzIKDNpztvxLL3p0EShLCR4jh12LZC5r8O7c0KHnwM9sm
TBHkslW3HKch28vGGasKShBXmv1L9Hq67ORPL+zOvqiI2VM5WwjXU9xQ1Mr7X4czvqfvjLvAE1UP4ZFUaY1Vgl53CMItbZozkVBf
W/NEffTTMOFUZDSyqgsgmNpOb+uP8vMxgBADoEsT+XVH+acxrkbax+nf/I7N4RwuCVyyNtr9nxdbr2R+NdBCr6sbnHU/+dL5xNUo
y1UzAj4ETUNHtoe2KcGuQZ2wR6mTxq1YxAcDauof+J815HbxJoEtAiv6meRoP3NLtVrDDYIppvSozKFx/DOR9yJb+2Xk3nlwIAFP
dKoAZHczeoZe/bKLg2af1qbmrTk9/cXZ/K+X+QgXC10A+2gM8KSepPr4B3O8COve6JVjQuWHtBHloh7GfyPzH0vPaAHs14FM8bBv
897Y2zo4hkFjwIAEo/bFVJiZBV7OfrqKbJ1UpXri7DM8tdPhUNili9BJ3YK1c7d6AW4srax4rTw+q8QwXYfZY97wVWSyHEhWpXKk
oYBspdXADvS4bwSMHbEY26nzNGS1mkd1+iS2duMb+73tE4P+uyiBMRuGPLSRfXvQQ8cNnUKSn7Hodhgn2PLhnrDyveFlWyHcuuwJ
c78jfu3dyEV5Y2pBl/r9+BdnFzOyutcqLT7gKx0bMVy2lbbnHgW2HX9b3vvdr7GDh9V+HcHVEmbk9xpLG0HLBqCcswaHNldQs2LL
eLLqcGMWD2eowaae8PZxc358GKR12Bc2CGlSBE0s/UDEeAhts0EDZLKnGeLeEogwadmTrO+QCke0UtCWe+x1dUSQz7RmLPi3QKBw
ZAY5JeU6it6Pd8rlNPR/EdFv0uuu+BCYjiFEvr+6ZuXyn8wtyS7aoA4aW+XYsjzK5Ghm0gSDKL4viMZ3lEGrvS7AvilCcrUZ4NL4
7FgwPcZJuZNQapypoj8ZcJAJEEaZ8Ijy7vIOo/wDy0Lkgkl6Hu3fSBGgfxvZ4qY109in88XQy0Q480ylQPEYYgWpBdj6peLMmCob
+YmbKlXV8nSAdgQAq52lrR5mYa+ZkdSR4DYYkqKn7NipW+VTHlwwA7so1EN6C6o/7TMmMEU9162nfU2pOVmB8fegAN1y4rsT6zBj
IhI/pCE/zfqgR32GF3JkCPBYmV0dEThZvQ/J5ECkTrAXKmgT5wdaTIEivqC9bb6UZYFDQzphiZrNtZfcENrDnGrSI7gkz0PEnUYm
Eqv/J9i+GdwtJExARqxp6wPi7QxnRVTn8CGWePOjKbuG0pNVd2lk8qpMw9qYPi/0RY1Nkj45G+4ATPutCGFILrpFy6XmM5qVV/zo
eNKUt25dhlBAef4DOsfxf4uzN5n49II+QXxty+7c8bccKn+EIU56uVEhNmiRwxatm9SdFoHmZPHQJT6NSbNnckOsWh2iNSMk+VsN
RIUhU9h2rVCidzYR2rPSlgLwaNfufE7q6sS+GVkh9jSWK7GH9CQIGPp7sBSKR83YMNprd3B7x03kG6ouKs599G903PdL89OvSvSp
qUWvXnedJ81WvSPjv8lhQ2v5fc21izNjeJ0M/R5xAwfIcH5Nu1iVJwco9ILDCq5SP1BBhdiwbvdruNsJrqi5JiEUFHIVpJZmKf8C
BXbFkfdNJRhdfbge2kmz7zvBBvam1uHd37Kzp+vUd900OWcuD6f1NLpgiNwUABN91eUN66zVrxKpQFAfqWnZMCly0yFxw0V4nX1J
kx1xbUmAp33N/2qBywAhNEUUFmln2AeAk9yN0TB2mpGoMyqltHPTnVGq+Foc2Zg65n1EqyZTVKH1iEUWNFTDRkIihzgS5V0Wm1I7
d08o44y6TLBIHE8z6fv+oMab4B0FM9kaLwRGoJG7AJUupWQHrVTtZ3PGqREcXfwqhHXB8bgDMcMaaqB9QurcWGDt1eGrjqNdRzSU
d1PMiy8Fr/It+gk3kGRg4EK/1GztTjgwoEiWUHeIq7ojyrahXBwVVxDyaEDD2Ls9KJH+3Lq0tcdAjazuPaIeKlNRyKEIlv/P+fA2
TFvE/UiCYpv1bt6mvo1ImiGYcqxe2H/wAdJpl/8Dj4Sp6fc+4wXR10/bUlFSJMasNenXtd4ZUGFvyaMIojW0DJZewjkK1X7Ye8cF
LeK77m6NULZ8pP8DzToRm9v0vvhKgx944OWbQ8iGXPiNn9yjfWg5AIHGRwgJLItPKKYTH7JzlhRBWYqtPmZ4WScaMQR3EduGqMQH
sJqgi7rqdN7G5yQteNz7JQwozXeI92aAA9d9/gpPHfHpL8Z12yknOY6cHQirE5oMdaybzOsoePmdXmh7sEYDqBPs5IovjgVsMGh+
bmeuJiXCIQKq68rKLDsNhIARWnrB+ZoxbS4sjdyPNvBsVglLYopBvVvXQnK69F71pSVlbp6WDZrA/IGkBShSMsuj2HHdCCeOGPVL
Aym6GYf954yTOSgKgXZPUkWX8053VDAvZwLTeYoU2UXO3Wk4gMPwaLoqfGSdw6WTRip0VrnORSGW11f8NkImEiulK+yfxEvtvBOC
/ny98xxaAvmJdQq5N9TpsC+aCeBUIkyyk58m/gpMuIkh7x0ovL9phDHF9j8JYUcLmH7rbDJZbiI/RzTiwwrKriq89ccXKmsp19+e
huYyLGtqCrznZUWIWyN8gPlsNOZAdONu+qcv8mqk6ISBpjssGkgmsr3B7w2/KvWsLCdxNSNHwasBHSBvm1HKxAkGON+4Tqgz7q1r
40gjluTTKdDk00oNOdzhpzEmqf6roL66PqT3s5aIAIQgGeXZiD7g8kwyUL55OR/eJDxe5wYa7TGrQ+EjOdU4HitUEHox6kVu4Xxs
YQZWaiJo3mL4TbrXGqQR40zxlmncy/i0YDZ5VUpRhRxvW/O2srb+h/Y4B5y8RDotRYotBcyfx2niaAj/JOcFLOXAQfWowF3KZQP4
Uu99i7jKpJBRUBSbhA4Z9WbHWpeo99wMhVoT83JQ1ywONJZrnJ0KSvui/Ft+j5avZA6G2yBGWMLnmVcFFltq34HzORxQDuwMDSqD
2QUgZb8fb+VELexElkbJURR9wsKEtChnbLeVcblNLIU6X0NADS5hiYEYXeQy9fhloEWUErp8MgZOt490mdnwFbFuR2vsrttwQxJ5
j+xL7vplrOLj1waXbb7h2X6w3G2QFoNdlort9u7YPxs4TpsZVFkhLaHVYjceFgUrAwcbsyTKHDGx1uwpxBAH6Ye5JWY3fxMTnUkN
SxOtze8/PLDPXzcQ7DVrkQqismhwPWwRB/PrhljZ33cz6zVxAEeX/hfGsz5ecxHGvhDiVJ6YwekYTP7w5tF9W3UUdzeQBAw61O0g
zyQANMqMETz2eAnyQAb+oy34TMqWRINtFLQqyqsetiAQlxreKkQJe/zJJCkss7rcGKD3ajbHEmpVjzt/1QA7jw3r7+Qwazvz8Izm
y9R0y7d/VIwcDOOLns8EDN7Fmo9SeowzgMP0Rge9FYoPK/E5an6cgfNmWh3eH5FN3piv9NBgXWwHYqdiLi+ZiU3ons9M7W+iBIyM
zOd0QZr6x5L5Qf1o9E/oJjYqrxOP5xaMmd9Cd1Fwo2jJ3+U3LCv5SDsari1dvy+ZRRvWpVHyQL7c45Od+jVhDF43wsz3ydrzJeJS
a6t7eY3Tei1NCRjwFpNrzMuj2VFf87L/cEc4z5VdrARHXr0Z4td7Q0MdYPn8EEbo8uK9jP4df2SSC6UMqd+1tlovlTIdMf2g7lLx
KA9k0WGKa96E+o1YHth5JNVzSUumd9wL9/ntp5lVaUxMd8JtfVix1gNE7uSZHE9YbqEtauXJNy0oQ1V3viwV1Qty4ilaSwTTMaEZ
IHmkiNrZbm3DP77s51vvzbgMxv6q1yPkW52WwkdqDB3BtRfWlsg3gB8wa/CEfx04QL/ELIRm9ExMSxnIWra4CXWegZtjsIguyVGN
x29XmUzcsKgLUr2uFV2HrJZMIv6fV2RAOBNv5GS3q3/cVSOPXdsnhnPPyGT/Fgxc9La3GicS3QCpWa79X9r+NyPPCAcRfsCLQXL+
u45cdTSgX9RyUvqW9KDOdujEpmsdtR7Rp6YZnTsG92lmhxLszbkPMH2zxP2p79BTt1Fv/C/HkMSAif2hwnnS+qng/T/S3hBJd9sq
remVvJCnBdasSYpV/qqLkcFx6usgqY1Vd+sOANR+iWU2hBqpzFao1H8VC/GyOyblGyUGxot000dBSnWtiyGhMC0m39CFuPMax/gw
92kxjNkQTelbYClGg2W55lCrHyCGFtdS0/gVxjy7RUGhU08gzATKYj/+RHdjp7jpxC7vlFGSPLv5kIMc5BGzA4+3rTN2mf+dBhUU
fyTN9HnqA86acxBmFxsBNJICsZ2mHPV4zdrApkYxFbnExri9lIC0uFXQYjg8786MBhjSERmBycrkA1oHk7ptz0yTP6VOJ90MSi9p
i+Yaa9hsazX/OZDX3ViSSgvWeqIgFwteexOe5vESdldAA1fwO+Kj1+WTvOxSJT514R96os5/im0LOVRIUB6bU4NRnEN2VvYbw844
v6ZLv4OsdnDlgb1CdaRn1SkD9gzwSclVrhVQZ+eo8XB/MNWZtt4PwDXvLg7iLnt3ceFJOJ4zMbeYLefHxhfDnF8zhRFacjbTvR28
uC5nHn8priVNSKPXKQjm5+8YaKmzg9rJjQZ1iT0bp5guW9CpKhkmSrs/+PJnzZeAT30zFL2/ggSTkwjKSBEsWQ6enNzPG+en+GW1
tMJIdBbxKPSRlwe6+o9niZZciZ+g/ZeogzJAvsjGjeuElnWT2u39IeUl5RoXThJ4xX+eBqc5IQcYwMksE9UOaL8KK3WjBrGY9Po7
zpsnTv8I7M73aH5vecx0xE2zRacHluX2k4SeEm6ocbZXvSqobX5ZTIwsC2XcwJSJXbX+uIgIah0p7eJtWIzG3REa/K79FtWNScH6
LRAvotzz9pNOFSud32aDDFvwyiaRVENU1+h5CWGfLvcTvPtfMSc/gSYIzOxSea9+TcpIJRMBt1NNpfBckClhpMZO8lFQDgsjO1wq
6mQ6GZBPtunnicNuy6gE0hESQ0tSFXvpLx/9T4YHCsD3XgM56P1B7g7zzzq7qdsmkRY7FKdIjlsKJw3lj/2PhPFEkYrPIxPu63wa
6Lu45J1Oe0tkU9/kNthagLCsWFWTMVuitAsOt/SIh6SwfMigTA+m4a6YGU7DXpJSALjoQcYz59GuV188W0ozXpOWE8j1hJhoaZTP
7Gs6t5rYrwEHjM+zwXJYmGhVQ8v+fKjPpKycWqal16JiacCNj7qjYnTKN4zYjLAD7NgqstsQcyjrr6o3idqIXhgRenU5JFOyhdV3
cJTXJLNXivjmfzAHSgu2FbvihdzsOBUP2NGApSotuB9aEYYLx/HLCb+2Ggu7/JqspTmlaq98/NUseV9ZAJQ2iTiD50wKyAn/YrqU
VynQSxh4w4/JjsVkJd57Aj+kYICnstRkMm02YjoaCH3gwbxKOkXV4rDCZuTw0FmCcv/Ga863eo9CHbkCq1bmvtIypouHRe8U/7Cx
O5hirMhuqJK+A/7BxOi1IyeGxi8OvsUIEYTAnWvlxZLzXG3IeJylZuEyA50xCzjTkxUMEUkAUtPPvfnHivAPpMlmdDGtZeTtq0MO
5y0hq7lnVZ+ZSiPqa7fgdxbhXuymxUt9Lxl7xtdK/8l0yVBuQVGRE9qgg01pE2biw8c09ZjgcS/pyctPRVBL1dWChgaOIdVEw7Lg
hCkZiEYKU+dxsmd/rNuag8lqLHVXqmpWGILTKsQDbzBqAiBQwRmJoWopC2Tq9K1I9bGXSrLuV2i96zRQ56BHS0X0afaqbuGI8NtL
uUs11DR5hRKUG2G1xl59Wxh0IV0oV+w8NsCmdY/hLPyapYMfZyaJcs08UDgKbg6DNuo3pJlE23F1dNSBIKIZSoDmvp+C07O6rXqw
cxZy90qVskEFeZNDibOS9pzn4Raz9kBqz1W9rwwgeugh4EUPW3X9epYIknpLnYkhCs9gGyHHTE6UgIQ6v1wVKaIXLquKrnbb/Nbl
li7UCrQC7wShgHWVPYVKZtG2hQeJ0pxk4HwHVLuf1MiyN4u3N6N9lkSeYtjY56SIqBPRkn1JOrfXDg084DjXG0KOcFF5r2efnQA1
frrrKmWaiyXEEiWRC/OsCLyOlC3rk9ZxqqOzCJmC+O6I5vKg+DDckNKsMKs+VSqGq/j3+TB3LoGlooqAomtjhGjCHbPH0cuZmD5Z
dODEwI1NftNth0Ub0ka+mFH6XPz6yR+nyP8IpFTtvPM9C3ZAjq3wpaxsK72rCwD/9ESiAxamPIHLUA+linRfEi4sWLCuFEiRxNpy
XAkEqoxpQIXxYHlE713AQOwTO0DujJqS+AgQA5Xxps/IS67tizxW0eENYbSQwfaYdbpCdKIRklM4dNxb/jBIImfxq7Rd93aNDzsw
UFsh6uml5KywTauv/T4gv5MAN2t83OSjY+JvlxMGtovxVsCQnjeq3TU3KGYUWHG6Ux2Whj7UsaaHEty2Wqgs+LJHgyv2DWxrP4AU
bb3BtrGvAr8oIGpEWPSXYDyTlpkdZNy2ZndgKrtc8pfT/Rhax2tuqHi5JyAsDFJJmpfOlcq7rWw/rAIwivrdJVgsggcd/IR6rDKa
eJCOYdn/EJMXetJR6338poZp1oHBJE0rDnoL7kig3vR2ztiPB2Qru6ixuoXdxXbukJwkwjmMifC0H4HzhPh7mRHmEikxfltmHBi8
a4ohyQ9bN9cZ804zMRseJPJrLgYjjpwwJR6BMeastM002/EQJpXVA54xW65Us2Zlp5SItRGj8EmIIoq+7DvG0Pq9ekXxTfnGIuoJ
tbJDMyu31smOAxshjN4cjXFPJz+KMq1bMCQrBh9Rp/0zk88zlp8l2iH55HwDkvtyQlGtkeHEf94QuvBRHJ8kv8bJuc7CqLrygiUo
VxEu/VEWAV5+mI30sYMuw118QdD+BX75JediqxhaSkHEpHFB1575Tef6TYHUMH8TrFSPdA06hkpfQdteBctHJxyVDhOnCRVrvLPk
VVsKfhosyDWxGVNLFqVVlwFlJucNxkTxskeTM2HykCHQssh+pzFd1C7VeHVYkp7eCdqx/7tb4nWYP4naTUvKebnLmyKosU4dZg1B
BBaEiOLUJimhmq0ovROYZOzKZgqdqbzJOGQhDnexapGfREtUH2UBePB4jSHKmML5rBqj2bN/3M1GkuxeeFSM+MKHjr4hNxXZtySZ
nsRIrmtLzVoUYdxYVk3VK7UJjoMXIf/z1n3fTzDOvd6l6D5Ka911MrHWHNtIv4rOEVzaw7Y1wnxVaCbgbDTijHkPF1HvpLvTTu22
yyxTnJUo2h1XepFOz1n7To9KFzo2XFvZOXBSE8Ylseh0uiIq5lm76FDblVhB39MW3g9i0N2KcbxpW86KB0artxAhrAnu+nXVuzAA
DaYls/C7+tpnSXRihqD78VKoyug5FgNfPy+BuzDkNieL5ZalijP8wrl9ZAD/FHGyQ165z7JpfRIGoxDczK0bBugo3Pyj9UUPfaMG
Ohll3Undpzb6HU+gr4r8IlKlnAWHy3uyVF+JsHMZA1J+CRJ9Bknq4Olz8Uol5xDAKE6366XYsJU0uJ8MKmF/De9mMNnY/6Md4Zyw
dnYUjRxTLzE4H/DtEdoTX558h5FxkktJNx856IBr3huXz87wu4nxkl8Bmwf+DiGx1aXVQSHKOC+HoGEAzT3Menqp3v77CyZIp0WN
yo9JYEchvVk2c6xCLy//XlExSlKVmZ4fPekHriXnN5M8bl2Bh/oMwCy5Tj3LcjqXy7tOKjZTyWN/t84fYHxFsPOiTWxZxFwOuFv3
8JCx2jDuA8gSmyT7tuBcOODlDaBXLp3j9PI0iZd64eWVnvO2oXpXsHkHN43COcli+5G7Y0mMuD7JArxnoCGtR3tq6c6jTKaPdUwy
1IJ3w2EO/HhGhncVRlASgVNMwpR1XlWBpPhiWelossJtGWstTY78DBb+t3BHLkPSO3/E1L//SVC/XhQBAHg0D/ANCL8EZ7rGT2Bq
L4GnJvqMlye5j63H2tzhJaoNFLEDeupCmrhDE+3QcUyTgZVYufaTq3p0R6j2I4SB2P2d+pzgfE6k1ov/IXrsyl7YVyHfb0EB1aO3
hD1nXKnUZjf6sofce4JZ3Le27d2Lb45TNU3Qe75ZAXRg2oHv/pTmXlYQxeDuNcq8qicm7gR3pWas9OKXj6fVY7BwO8kgYqCBgHNA
+DocteZxOA/VH1F7jeSINKul+kxPTOOdk7K1CoAmquCXGh82ntBKYpL0Da400wEI/wVZG58elGwdsjueB0N8qBNHm+axc7rFOWZm
LYTHH8jrkcl7unyacxiF9s8pm1kKnjMWdtwjtrq4Njc2kwJ+FGLsZodWvSMKWnxYoKDd1JCWWEvx4XVX5X/fMT5Jn558JqqVCM1i
ZtbCfw47F9AG3li+RawX+/CvIbtmEk9F7TOppS0coPYns9hM8VtWE8P6AeGEsu5VTSVZ6Cd7/zM4tMZDMMLTxQMv3TwtWBFuweB0
3/CJt4Zc86GJvS/3C8cKiix3UMeIC3rZTVLXUr+UY0titnvZUAGml7Dr/3r9WCDbD9Pn+XBGKcRfqhJZ/930dzFGvLAf02Odb0AC
x+F3TqNnHLBrMOaaUARB2eLDggC5UBssReppubUSB5sNzZ+6RFMZeiiiI8l6SOtE3YXS1MoPrEDO98gOVZkOYFCJCeDS8FUAGznw
+Voew6YlpHjnQ3jIVloSUtXhjiJ2xq+bUGU1qm60NIylHFh8uwo28UTpxO0aHOucobHEqhXwrMekeXv8FSn4K80Q3TSwsEz6Z1A/
zfIcWqA31SwqiVU3cN7iZPQOlyst3lbV7mkpSpxjpmZBs3lYnm35dsK9H8xr+y6AvopRBGCGGq4o/RvenZBbaiOElSpLHYB6SrwQ
nBZ/15w82pFLd2clv8GPvRtljNUF3e/U0kisb1wsy0zDpKCaIiMPjoT/dk24G8Ao8V1DtMsZdRBV8/Yd1A7idRni/Mb3G5CZ6uq7
aA3z9fNnaIsuJNJz1LP4wloETj+swUYyCq21dI8fAL8qCb2Ae/Pe6y7Sc4Ay3FcTgtRCx66e3CfQFtjKKbC9B3dMxMGEoVLUGz2f
XzSSZHM4W3h1vp5dJs/NlqtyjH7zPmAe+0CK+R1pPY1SPKDfjBgHh0Br7QPvNykYLsaYNs7bQshMc8fyFG4Z9yBpJ8E0UncMMjsJ
sl/iHJqHJooecLBLJVJ79+gDUtWgA9rNmRAm9M/HQbL+O0J0meNNAERlN/SZpqnoix6nYnmc0lGitqfHZlQDWod2lvMy/6tSwS4S
grUew44iLkg7I7iDs4HMAqja5TWNNLMmS5mudzJ5ApHM1aBYXkQeL7f6w3R27YIYKh+RKzVLFZ/IDJvqoiGPNo7TJraQ/OsimIca
W0vD4raINNQiDbFBQPh+byJs5TITekJeRwQfVDTrexqQAX3BMLKzs+4U/dpQuhDjbNEehJCa93AM02M2X3BFlQIRjZcTPYjhITJH
linQdu3j6HfUJpPZRtnf2FUKfnQLvCH1QxcCtVn1RAbTK2YCXVNn6NXX/90b3RxtxjWQdqb/VQcS/nj3ApUReuoRaZLt/3wk0CHt
eGHfVnZsy2SWCtecnmB7LmijvVfp/EPwbuXV27q7ibx0PtLKnx0Fh+YHzCEm2kq/8+iqB4CsCkeJ3TIV1iYV9z3wHoloI+DSOwcF
7t5X4G+4rohO/FnTCsWA+aLDnkY43mG6eudA/NfxugjKCADu0visdF6VNuIKYjwCw+AmY1riAVEWi7YkFjImja85BaBmPRw6AyCA
jAD8JiMkAJdiCIiTv9JboyTnPVDTXSF14FsVL+HhIliydSQ7HodAyANSKI7Jn7HGs2gp862iLvdqlG7AWHrUecpnLaJzBB/rvkhj
Oy43szfVZbrZDdGam4Xxf18E77TuxvtjdHBpGLK0vCr02GFyMy524xQvqcuX3Dq4B7Pzm/HiN7yul1RgQVleer/s3Bo/b1VUG3lI
9LLgaFGbQA2SNVy4Qd4wfpBB/Gf4DFNH3rFNRFqsjVvFWRFhfIy00ri1UF/QgvduPl2YyDgtwqny5HlsCit0veQB03x+gryWOZF2
VCQ4gC8ksRvYUI8Mf0WgjJIrYZuM39/AQ5OB6/WQNcDBBkGu+jSXb7h1mYJch5N0U/9tcLevtHcF17yW84oMIC+egblE0TbtknPV
9eK0IlIJfVucZyTGk++FtIB8aafTqAeAIabrA/v059Hq83GyCWGS+hJ9i//9QXfOsg7+xGs4wSsbGRANMsk3V0yaxsHHLWnOcypX
bxCWcpSd2d1pDKWB+ud7giapJhODoQJpVhEZUpg3WMYHP9jl7Ov/q9Ih3Fx9/u0S+P+hQleYcShnjf0vafO2xMcnCa+d9wXeMcg9
AxDE/zdHE4+pIt6ftW6ARL6pCLns4jXq2l6Zc4dh0ZXxNlQtpPXrScd8GoitNnvF/i5AnZPqgbTQ6TD6fdkVWqbCYmwQX1Ezi6Jk
NlucpV4VDKIqCweBdGOPOiD3qvUYnBjU7K89LwfDHA+1hZGfiOYhkTaUcCrJD8ea2cBb/KRFmPynY9rCfSKoLRQ9AaQ4e8eUBPgu
s6Y/kqqRzAdQmKYj1oDDALoO+8cp/yZ2rMYZsOY3r9U3TvHbuDC4iF20OuRByZC9qEktQq/e9yrWfPjhyVLcKY0mDinIUC3s0y1T
Tcpz4cGjO6DoPf6kPAquLBeoPyjMGXtpVeR12yQRCRoQoF+A91TavOUI5PfgWeJ/Eu5eyxRAdTYxXZCSpWGBi6o8q9j9hSDDwkAN
YbFcqPo7J9eLl7wxtp/id+raq9GVGtJ39so43d0q+tFid7wwyNDpGdaVm0KyFwDM+AjIgMTxeFh1jaPBzpWUKVsfALJ0oYtRORzV
KKiRlcX8VP7yeUwHl6h/m0uDQtgkmSqK5i9hkX3bmdtfkaeDCZ6z8VpEZrVIup3cfeZs7t/dogbVErL/XkHreGPWdcfhW5FfM3kJ
yxsRVl9eg/YomZo+rSMTt5LOzNBheHhNKqPCoR1xivQFPy2fBpDzLdezCneyAng8QkKuk0FfV8XW71E7ohStKjY7abPgntih4dRc
I6vs6O0Sj/fxDaV7KdiaKZFTw7HH9GTCwbChNPFK/6BZnwU9DHV5FKwtGidA/JfWTFeV1UbbamTlZzPzx2guZUA8H8BgkPxC/IOK
u7qTJOw2QguHlblolReboCohxZlXcxO8f4E/ugYF4Jp0PmtC/JWPX4l3LRy5R/Lycja77QON5MT+JjPMOdSbwlx1z5e0RaYoTFGm
lyrR5E/u84imz4s2KwLRvNwaI63ZR3O0R6zjXfU3RQWGmkn9mNzwY/qzi/42UK3il4yCFKwIs0qv/T7jeUkkzQrYBMFnF9JECP73
n7nt/RTtoa1yqF0JBqT4i7CAOQzgInSpO2uzJHnJJ1v0ATh0Y7vCfIEbvi1K3V8Z5WolPur44SLxDS4FnxsSyafpgX5zM8s6cN6l
4AZjWt8/KyAMoQyjj347N/Kfdy1zTk8kL6UwfMZUUAvIeMfK9l0r2W7BJsjYHCLmLDbB6YvS9ki0HUWnVu3CTN7y1MCTPu0ykeiD
Sy/oekG84abASdDt6sGpRtO5BD/0H9Tc/5oKyoyK54sep1rR57F4slBNKosXlr9qJOmPZ77HWvx2qMoE/BobJuzDwcI7W/1Q0DTK
XQcHVKVKWklbcvnYlN+i3IYIaJVFyD0tw4bHEhW73dF7dfPB7BrgF1a95jnvn8hVvOlIdKkJhC3Xa66Q7NSWDOVWYlxZd9a8WhRF
IqglSiNnaVOhN5ps9CwPcJvniPs+QbC0hk908CiAdX7SsigiQJ5r7XqlRgsUCpom5c+kz/YxP9PAW+DS5/2hmvxmQk+tB9RPDPNf
cgFUR7u0OeOU2VsO9ST/V1oOjktS18k+/23GeMipJsQIzMb2lTJT2sGooBInUC40OL6hjj60RmD616OTi3CnJ3gXRoUikXyBqQES
GSWBbG9UCvZMRpmN+ib4sWoFCMZSW1+W50b91uli+oFqZqBTMggDr8hbvDl+f/s6AD+BGrAz1EtCTLjksbf7mTJ0/NM5/67yPOYu
lTODacJ2Vue0TMcnY/2Kf1C3IXyVHe/j8cYGoVWI9iz5OARkkXKm5LRkJ4Su6fq1NM0e/ABnkRnnVpwHXtVeWA0iaNuL86QWFPDF
WaDTiHBgunJ9XQ2VG3/HsDV81y706VoXyiMFGeotQ8knmGQnz1nmJN4UnsNrFDAty9NI7MSkWxKqMGT5d5tX+GYa+Pgy6U0oADc8
CJ+N5lOdyA/4mBa7RP4KMi5GnjsjwgXM/Tb1SVFaylVoWJHCs5078PAaJ33X37MyWpDWqk5jCAFKtv3BODy8hPuKtZlmNM+guodz
OAjn3Iaj0ZzDW5wt94kUm8Qdraujfis279htcpapszwnfpNOe/2swuxMFz3nnWiz3cCCBzqpHfjjkaWVazfropR7M+HzzNQ1Sl7t
iALm1u6r38K2E+qapyNqiu3FeUFMPyeJJaw5WDdhiMKhtc1aphCwQZCPTQ6EUlgwGlNTkKO66tEqSDwh1j2BB1/YLP/awoDFf8q0
jdZq9Ge3qJy0RYGtMvoA1kSK41FgbgcPY1fFnMVmvDzjJi5Dyfh0DQHs0zpfY/IK7TwJQHq2ZedDneQD6wiFqAtwMPb+d8hK6Pxq
ub08ftcyXaOmtO6OA93CAI6OfDAxb9lll1DWKSbpefiApSZie05KQ0Z7s7oPCSgcLMiij191QQgKwJkbsbo0JeVpQb2rYPle+tBO
gCQHkPx3Yx1ccZ1oaIhoQyl7KjAQ2dM141yxF7KRXedUmr0+5nyOKRBggOS09xF7n1sJd9K8Ibbp69cm5+vhnFubU37Xon4SBif5
88YRi7RhPcthXMUF9mlVbbmtUcULM5dkfnhpIdaT2fSWk3HuYdHYC5pNz5iHKU4U6sU/gvEqp9dzvUFTyDErK7nl505sAG2DyruR
uUVLV4I43aQLFIl831lhbM27vtdfId5Jo0wNLkV2IXIJEA4rkNIOjrX/KqixOi7rpo4igTLccQQCgIG8dKWkJZnC4vMYFRjNYnXD
TI0YZTKBtI3NA3bb90M0GHNNCLUDtGLxQnQXe5ysXux7reURLoeTU7lM+KpOelsEWGNMVoRRMtyzluMu5gwMmorYN1vq+X97kf7X
bAemsJPDKV11C2xL0X8yFFfKRIbgtccU6Z2mitIc0nn2tWcP7CNOB4ykDcAPJQneCcfVBw1cg0s54EvNaSnssqLO5s36PuDkOP/v
c5B27KxVkZLOYIylReoBS3w5li3EE/0tR0fVTZwSG8s/jcprcBgGw8/GWs2etYUi4pmeGypVkvgJCtjKRa9IK/c+kTj19so8rpL0
uiJes9zlOov9CaGNQKUIKFOQoTfUE2guv0He7eFvFODb61rwG1aQza8X9j2HLT6rrTh0KJtYsEudImdGL7gBM7MkXazqTlp6aCvF
rmNNj/ulhiDp0HF7aUUJj8uw+OHVFldz7+G2RggHaA4tuDwg/mKt2xYRTQ3pjBKH+bjkIiuJlqKVKuZOdA6RM356r+cod0iDGWLh
PFKu4WOJAbFNjvnvA08uC7isRdJ4d1K3ugJAMSpNTeFC2j/377/iijDeylrHwUcu0UPT8OOgHGLPZjTOBFMJd86MLpS32h0HhMDr
S9gui1R/fCW/rNj0DoM6OC+lw7NJL6+IfPlrLUek2zXabUwiFgfSlRP1LSg6J9ZemE0f4/Sd3x06I7VXXxwp5nulwEkCzMMeWhnV
hSOIFBOdTlgnOtrf8L5nKt3lWmEIgAlXKwJ1buYfAtn+gzbZ2JIfvnZq0ae4rzLW70XNERPij3dSuLY+DmqYu4TjADM8gaayGaiX
VR+n4HIOIxcuF/HqWniOJVL9Nspnp2xA4hFqgAWVcwzfNqIVIxNiKwUJ+eYJBkuJWlWf4erODFC+uwv9rqNQCdsdwkw3gA28gJpz
uGLV2ttuFNOe0/ykRRxtkaPskFGW25oGU6S13hU6H9iQ7euFIB2jVeNilye6kiB7tqO/r/wcISwfVJ8hxuuLxU6nM1RX4+dx95lu
YluNVTFhwgliq3aJMTkedBIlkSzFSeQ/XqpBqzCOpWlgfJwKTjfpiJkzAQngMCoAzFjK4ulqpA6F87ls/mVDYPzXBDzvXRZcjZoa
WxurZu6e180OdYIs8jRrVwM3F0/3on9vx1ZA3CEiAOEaboO8LKo0aWHasVHzLBKbT9U4u47YtO6n/LhiYxzyhOeNrCztGetDA+gu
34BEmcsUIpSDOprfdy6ULg0f97uKHJX0rczlSRVhnvUFtvvfWnWDqUVO4niwQ98OMak42b5LGA8jFMSiURMQVDfjUXh7zykmciCz
XjzC/pBp8rzIByQlvTUinTKYuj0+rmCQod9LtMI/TaI0ap9ZhA8EP5g1UsiegweJ0AUuzxZjiPkdMA3CasNc9WwZwBZmijESkqqz
CL6c6u8TBIQJw2E3C0MNoA81Rn8k3Kzde/Jf8tqdt0jRhZKCCNUJ8XOGslb0fodRmSZVw48DIJrZSuEnDwLsvqEr2bjhxMAhLK7l
XIXsBI10ZVUa+qz0wHC5ZbBn6CgLz2gdzhiMQAvISPj+nWdDvDQGdAHFTkg948XNd2E4NlAKIreMDYpSo5wrWMfaki+QOH0kcbu8
0WjOxMrrnRGuegLJ9a7VAZtdpWspp4ha8qjJ3JBLwVDPN5mbZt16hIYyWnwSp/QDatq5eE0GjvQJ4PkTFRbxCZcs8vVb9R07M8yX
UaWY8eE8iUCkFvRX4/L0X19LoojTNex46/lMms7se9c832ml0uTtkkkGuacq6fu/0ECDCTCaeWu5xgCfHSrt89Xk/suUOAPFBTiL
EVf5CYfd5OwiR0tV2Cect8PrvRuBLYSHGpxx95XQyzzfOTlEKwggtZNukt8RcMaeyXhphVH/5zshEAVKDlvXgtRJCeLfNfQ2tIiK
Z4E84iY0jFWUL61asZ1HFOaeEYyqzJBRNbxECDEkOhqafvoYBEpakFjX55EcEaMABHx8xwBpJAPMDDMHf3CnHiRCNU1keBRaVq/I
Gd84OvxbGYpZTqW3dvTpqBZNFXlZ5nKC/a7M/G15gcnWsuj1G2rkedZmkpM2ifc3O8b3ntaodoRBHFiiFmlkyz51rt+6xcGIeXp1
T5iWKvXl00kUiV3bxIXgHB2ki6L5CcX/d/Z+ps0BwTpggvI8iwhlW9SrpjSAIzvtQw5J6CrlpmqJzcVpzQ+EmpBFSy0vD7u2zFXZ
SPa4xzQLky1W1sA1y71BDsW1bitOpFbN/6eUFBJdPvUBnWSKpIKfmgUfUSFfk5IZZb2zyztP6KirvuJZB/0FpkTh2/Cd4XKYF1Ef
LBqfw8ejm8/rX7i0WNR5HgNE5vAPT6n4tbnxF4yWDdz5OKC8ZvHa3EHQj5xRY5uNrhoC87JBEvVHIehX+zL+gXi983VvXDJXkpgq
7QF4boeS6u10pjAzLaQ6nLkaAWKexqMvVxiRMuPB5A/fYto597UBZphxTkd00Q8uasgB7q25Tbry06sKpao7+FPRFR49yRl+IeMn
Sl3Dn9vI7nRqQPwjpVVByhUIJBfdNvgOjszv0VivM374s6csHjUoSw6Q3sLoOcSM7BAJJF8280vTamAHtNylI8jhMD98WdtFcKNY
rbc1ZE9vt8OUMvkH9Dsdj/J+BfasEZlVougHfIzSMQzi19h0TaqpCQNqcr5QKEKAkz8CgO/tW1uQ1WPneNmPsLTYmeKIAcOnYR46
fIScuUghuq5y56iuzzmAHRuxAzSPAjUyeG4Mt7DmQQaMigF1JoVxtvgM08wEyvgL2IdyJyRNjl7c8uocLrZCxu4GI/2gU2vxqFFo
XrBqnGtnBj3/U2W2JKdNs2cza+M9aTYPTErH2oxhN63L/vMnbdOTLLjFONH4N2XjrX/SnzmMTKuGr3dwaOWCMBF91ygqHGIOYqig
tqGSkREX6Nbk+19eqrGClQeQhf1sIIk8lgdAkTuOdV/a3WtB0Ne2BQjZ67JtNnehK0d/68Xr5jDgBiRH81TnIIsNqw6ioIePo6MT
VFCiaDJQdPlQThwyIRjD58mav2tgSzvbx8OkorAvYUVRPVAT1FnyamMFap9EDUiNR2sy5uAr/1hijvZQmQogoyFIjFy0dKpVBvzg
jokExf40FE/o6F4P7R+wFkId8lqLxYBxAB7jRvyti/HAgmq2/OjpRyLA5zSSWQ8ZUmW4m2ytoZT9j6hwGMvlvP8Zl1u1M5GM79wC
li+ou29YqXGsyS/YzP9i50+fI2aW64OCzKiipHu9mHXlqfpBO3O+ktTV2PuZeGBLEd9vp8xZTcZ7OAB1dv1YZKm7zXHEcPhKfTqn
lEZY6U1A3wQaU9q9jgNmrwbFcY8BD2muO5ZQTSB3BJWtZBoJum6Dv3iX6WqUA9nHanFPcuumhSB2rd8phdeXcy8/Wq6nPRuGBsQU
/FxOK702hv1G8JJb1XbGjdQLPfS4404laNuTtScQgq7BrhKXfsAGLvtGMpmSc1zkX7nK2q7lVwE3stNATY9TXsIXjUACP8ZGanMF
UnBR4PwJnmWZivbq/BQDjOj1dT/DSCJ0ZnSW3sxwFb9i3Dewjc+smzL4p+wXsKcl51OwwrG2eIwntVhA/LBtr87o7CD9T2yrKx7N
wLQP11fTgPICMDBAJy/Ep/cpLI0NXA0W2DvkHF69PH4JFUtr3V/RQtxHLHv1MjEDrwZaXFXfHdoEHczTpze0x8t9FiMt2Jvd4egB
gryw00SMudQvSNtODEB5M/+JqfoVXPOkCa5bF38/U5o2yyozqyqhlIH5277QDaYKwP5eb/WpNScy1NaO7RAz6txObOlYChtRK7qu
2DDfE/oNw0G1nsWb4yf5fXTFTXxLcHYDt6oVrlMfqRuubPyPzOnnuz3UOPOk7C6NsOyfXy1WkhkOXY3jNgmufKN2ZMr4hHZdYPPf
NqO6gnbcFODqkpAaVV13DVdLBT9DEkTsUBFz+WwbMYou8RO9UYxBwCPZg+6WTvuJT2ZiMu/wIJEtqasTQN/hZ8Bn9NNcDBa2/4rZ
UtZNuAhK3gL/Uog35umhgsPJuqrVbA2C04SfYR+mF+MmTc8GlppNbSUEDcbkCREhFiQiUo/3LR4mKCUQlxmg56Qdhdg2Pt5oOWEg
Hx2gxdJfloigLwy4nHbzf9hz7s1PXL/IDERqi+G1w1+tTY6Dd4JV3NIPeIO/We0p60/Cdhn+PEfEOmCFkHBV6DNIK3PrNtzbTmED
6J7OQkvQwF+QzKWzsMul8VTKRztRdiVGLWLoUjy61CEiIL9h9awdwWBmU2kkBD/EPlrSWyg7F12M3I5B8E3NKcsZ875KR8aDCWxj
+fITYsFcqcYVMK+cH6lyd3Tg8C+F8+hDCIPKVyOaIuM0frFFqe/1y753xVQUnac6TJCxO+vSF9HKVKuYcm7jPI3JFRXptcZyXj6R
E31ZX7B6a+1y++fkJcuH+WlK1nlUv4ENs+Lj2v/5Kp+KuwQmaQsficcAIuOB3v6hCAr3mcNCFYKF7D9I4J0Cutl+EvuLCtIwQltC
lYHN29PwKtcJ3GWNGIIyr8KhpTdGInTStsoJ/Bw4LOwATkaSWaL+Hc1zjgKFTGRBlglb8H1dCmpzDqDAoSz3Wp0tKgeipl2AJUr9
qh9HzICx3ThdVJS+uUc8XFsjUjEMDzgyUs8sPfNBaqgvGqoAjj3zC8/MRc4d+ryyrt60xjxERMfacdZKHUmY+0Ekb9UTRmLJAbnz
2y8XKFoToYfdrLqAXTz05Y6GxuO9yXA3xB5A14Xm1GV2Y0Z3spJGyx4E8FVqBZICdmKXkEtt+H5BxcpTSlg7SBt8QkWq97JauyXG
X/UlqsPi9B3ZYaL8ixa8xyCZDPV2ZB/aMvXGknuFkLkIIsPdLj5CSdh0fbvXvd9qhAVWqdbGNHE0cBK6y5m5IK5d0KIw7aSu3Tgh
imUW7sfYvAZ5Rn33kiuKanfNfy04Q8XlBDvFhIErMvMbSgAdaQ4D0Vy0nTSDM284E0RFtyWWoqXOwqXmBFbZ7ljSPIkCva6HSEfG
VIikvq7mNC07Z4541vLwxdp2yQHJ/GrkEoufmgPjdoEqZrDwww09KBqaBC5Wa4zwhIETcCxKcpy9bEAEhkTTghRI8wqqyjUolk/J
R3slZjCTqx41IdwLk9oYKbVEmheBRfy+hrJ35mjEd/IxNp9+Cg4aFr/IC9SRmZGlCwL6pZQeZFb3kI2vXRFl9nQfuXXrswHGdZAD
79CPKru7s4npSQE3pyZ86HUzEP5S6b3jTd0ZKxs5wmSbdrlStS9NGESN/pw2WKFtQwJ3n2YRUxiLVAVz/0ZIl8P8cW5MaXxRZiUs
7/Zv19CkD75ZYQ2anzdc8iMb45u4y3pijOZQKlMyyCu6/4m4mfJTG7bYfzODFFsA3K55htYVwboa+4p4u+9hB7y1RIIsbd/pzYj9
fi//iOulWYXS9wLJFrlB1Ik6Chm3YuHbrT0OBDtMzqSnXCSV1HnsPfANyrdxNGaiu5BuKLLYqOy6Oc8gFfkeahMuzzdAAG7XKZW+
1a8cYaz3bdmbMfRXqV8RjYCGxN4VCdv7+vioIXRw8yqLgv1+CbMXdtRNHdZjYP6+eBHkhhIE36HvuEfUHgS7PUbrw3KR75PZ/ZFU
PWl9j4ca9KY66aZnkHkw/1UNa0HhSuLVYjajzeNja5uwUu3jBnx74wdxjIrVRmqKMyemptEzYLwSa03IpsARaoPbFrmDubCbv3oG
wDj1JZh84zepbBii+t5DKlirUEgoY2+v0NFNLonH398iRog0Ow+9amRfPB4kqnEzRuvMzFIyqS3xM/s5jyCTTSWgxWep2IxH1wSj
AIxyQ8E3CefBwQI+slv7SAW/u/0hsr3R3iogDSFfAp2xRtK3qAuHW7h82wAiAOF++PC3+E8ELCJyRYFrc5nY6CCmY4eU01IXJw95
Y6hMaH4g6vfTXWN5wnfp6RNlPeCaJ3n3SoLWH0SzIAHvX8oJwwArcn97rGnggpL1Agmjunbyk7nJ32/EI1DKvjw/5WtPgU7N5Amz
KyDBoGWVKSxu+AcgltKBHYsBXc7gc00098Hn7Dc8EmnDDWbtDNRRzA34jvU9jGFYHrC/ExuYXJ+/yF9HCwLTfFk645UPXPwlO6/s
rwONJF7laxJXYWu+mX8zABIH056MsEjBq/bcKQkoUz2knK9+j3bQ7oR6MwuJj5MYAj4wI2O1Gdc2bz6juEbic9wLnEjCVtZbsm4B
ZAc+PeVs9hW/bJpK8mgewH76edGjBTc9gshLWjm+3586ceP5DMGJk2s328kNG7DqvT0lHTjShso1zKCqicS+DnO9R44r4XwkdiSK
EXyDCQ7s3kufg0VVF7TnM+0bZZ2uxwspjHF39RgwIs2pd3oAj46llFWWez8coZpEJv2k71prXUi5P+bLDpw0T+3A/bLLeU994Rc+
m0clc8Jm+fYk3k+L+SflWlxZM+/mFf02c5FxYhWOAbmCFSYezHzN+qz6bj8VlIg+B0IZEsY8Sw3gcudN4Vdwu3ZdwzSv1x2jnf4U
SpzrIuSeJqyepCULtupxTmGEeoaKykxj+cXi9zzD99qqOuWJlnd/p80vxwiOKhi+AtCLF28SjUsSQB5TUoTS3ETMFlpk21ZBWBF8
6ZEp45ucLCS7JweAJVpX2nG9zdBpmy+gAEWZ6iqACyxXRSI4Q+p6WeWyV7MuutIQ81UQZZH3BQrGIaOGnK5fzWLZrMVDm/rjbpyv
JCdAicV9BwyJKgYWuNipZYDlB8HtupdlZi+jTm12lI953+Z7DYTHX4qVa06KfcEtZht1V6hBQ02T0oC6d4K1abHxWr2/iP6sTTD8
e2+eAfo8RG7IMLUiOTxVhp1q7dlCnqDjIJjtfdBHvJXL/qb18urnMObC/X9v8qyt34sdTh625w+gLhOsUbC0EvLe4Ya+29vKXTRH
uxFon0lSqiAkBkkV3S5wefuxER75dyYA/bDPovJY/5H/YOtptIcVhSV/K2Xu29C3zWPhyUbbxbVmQIUqDrWEoMY4LTCC2qCLwC+q
auCXrCXEesyK7tVEWqe/NBhtAu6DQfH1RnkpWvXkE9yao6tK2obRnD0fH7/UwyUDVyzy6bU4r1KfKLFEIse4Bj/3xFNEWCt60tQQ
6F7C318xyV9DOxuYwkZF96BNmRYtVQ5fQlYGvE0OKjuS8S6dRezRzeSusl0s/6R+9vij5nCv/oL1+oOw58I2TJlORn+tp1qSnSgf
u6PZ9HnSum/FB3j0W8Y9UI89imfdcaJhtuDAp5OtlM09YUyyEGseu05xSkVIm2MA+JWLctkKaHSdsh6hEl5a74i/9YzN8TSQaCGd
KomxiSvYGZ5yzUk6zRJ5he3OcsBAYW7y2y+a2I8Yg5fd8kp8Qlwlr7X4j86pIB7r8/n73EkG1afP0nasSBIDyXwRKxeK7fk0vvzP
YMRNUvHykavPmxCtZwhvHdoeQlIHkxtHOmrDkZKS+lezex+IS0/SOUv2zJzFYr9igVmUFVXKXrzoJbXgTKCHHAH9Oa7lFneH3p53
h2Qs40q5PMYe7UcYoELcIFoT9p8EQW73IGOWwXz9B61IvlZL9s1AsR+KsQx0ygMbbZL44qIS9eH6bfE1nIXyhugG34UazubgdDuj
wypRO786YB9EKtZmLTRNKmFTwr7KUqSVHGWSs3C0GjUCluGD2LiwRoG2tfsivTTlgiKWgS7efq7rr8PHChq3BVc+OfUzWizo5tVc
oXFpxwLW18bWek02pLsJMrtxbIIpQnvuxgUBDufZYh6zPPctRRUFMVXkwkz4NAlcVG4V6V9MQpT32bDfHU1mnqLUByfqJUEw4SpN
VClj0shI3Pa0GxwOFjPGIQ15o74FX3iRUTQ5fTc2uvqyuLYa8bt19oEJdTHO1hpKB7spsw+d3bcxcVQ19lBSQKnjkuIDCbN1CPJy
pMaIyspxcWOh8PRa5gfinHW46pDbDz16H2osM/i5BccLpNBt8xa8F8Mof+zUosJ0W/YFCYuKsJdILn28KiPuHxjXlMcAFOKJTckS
ySMuL3IhZb9R3rY6YxbwAlJ8HDNcM+cLYqejEpVy65pPn9EJoR2ryCpqV4yj3XpeBgOfgeFmIJ5SMsimxNNzwqDxwTlcDoulTEna
l8ZUwNhOBhfHrBCHwNFRbyp6f3sJ/3GQTlXkRHPoWJNRlxtJjuRvX0iJ1pXwuQGJwLRp4NVo/lvx9fFwXQA/kAS16AphjVFvL/Hl
/Mq4KbKwVE+uqoV2L27oO26Hh9QgMBpJmMrP3AmkX203/w3NlK1qT6HWJ+f93cQ3Btw+0YqwX2af73HpWaKZ9c9Ue5GnDllqZkL7
HSigTsqaYa7dNYU44BnMv8k6aeD7dvTjLn0Qj89YtkfyL/W9eluCfdiZN58hhqAmbPCR/5vqvt20v1FBpI44Y4lJLqckHjGyjT5t
2kQsUqYgGsnn77+F20XGK9OO9MlImHCzwrzcaycjAn71bsCpTMSm0qAQBfktTvlq3Gfunu8pjXE8Gg8B98rGxjOwJsVqk6Yjkc96
z6bKRJKfEazlD1vi+NQk+lfMCjO3IJei/HeUpKc8GQ2zDiaWYC6XtR6EyAY8F5BIk0wSkq8M+b+GHPJRmnCndzmjmDM1HoEXgbPQ
iYOGTOtCYPu6Sx1UdEJYE7Pv+/Py8yqmnmuk36zzZCapnXEBBR9kumw9wHDiM6+Vl1oV6rt9wQMctEeV51XRY/5g7rw2itP3hp68
ufkZ8kAGmsDYuOdPJ5qpstYN51chxY9LIP0v2r6bRD+bpI+bxB7TQI7BwioqcF9p/9VcT6jwjd0mFB9xvSS0RIrIYFuFgP8W0YoP
40CjtGqueKvDu4+L1KBnfDO+V0NXGYfriLUsA8xwhb4IsHXfYb+qD8yMbK/QzNzEfHyxL1h4+PZZ7RkQ1eja6Ao2Pj6QNhp6+PXC
JrsShJemRHCrXxZFaP1LquPmiZblz6gYLS8GbyHO2aID2VaIKIZJUkynypeM99ydSo+jvUzFuRIxrJnUv05ecrUF2n4X0TGGiQRH
XIIP61bEOP1Nh+PbERz9lbZwKXy3lx20oYlIVkZiatAkKMXzi3soRp8TmxwJSmg8pQSKuqB23I+UY8bwF/z0oiv0kMEDrnpbC8Ig
q5unBuClQPBFmaJci5ERC+JTFjXM3PcRY/dMUuGH2nf0DLAZD97X4hHbnvhBtP4IK+FjDfaWln3x5EuRvvaro/eMd/4UY6NSy1lD
1iIdHeNo1j7irZKMwa4MCoVBZGdlG8szd2qPDxENDfc7/Dw9OLOrwMECpLHSnBRZxMdFF4zQ07pEHyUvpdt/OtqD8qllJjc4r65g
oghRKofHxDs2YXqOjCi+pq3YoyOVjBIxr36l/LwhP4K2VrVcMnig0dARZvdss8sjWNm/srq29YxDi/54CC48XaEkE3rKN9QDz3LM
vuHooMpVIA/BBzlSI75ludzNbBXYm89SCcuKiFUoxtAlDO1BXVeMsYieyWKn14a0Tlj123C/WhV0s6vFGz8nKbgylOJRTwUU97E8
n9tJXJhqa6JfgpQLAL9uYI8tljoFOq6L7UJ3jFh0C49F/LCSCFER5ddZMgtdIeitjbhKOnwENhLCWg1ET6/4mYv1gkvtkjoBz9/o
4kvdSMuTJAOQDmCXom5QA+dpRZ83BB6imMyuMCzoQzux4POhvpIEQRazguDkfFkjxw3Rb5TyESOshA5BvF91GOey223eyWL3bAyP
dgsuQIcygTPCeyeJQAxgsQVN7nx3OfLqqxcn5Hh1kvAUY1T6le2MBQqOoFPVzFljWWhzXRyE5KJ0gm8C3t4AlsP8rb3Cd/Q1JYp1
Zap0cJu7AKZ5qK6E0NbpRNtOzA6Rvug+V3+Btsh+JGm9p5FmHU/0YRLKC9ONFDj2OV2CEqCb3IzV1JepFc5iqz4Z9VPeqN9DCgsX
r93oFnYofPV8Z9qKqw5EAOL6XQL0bDAM4hs92x50yDRJdc5pSBqnd+rf+l3+f/v/TP1fVYggmgEusoDALlcbGNbAm19R7ciMI0B+
BPtl0HXpfEKiZwsFK0GrqC2swxaE01jm6K/Gs9hiTKq/gJxFzV+9UuUySwy6k/qXS4DpKc0NgYn1A87DmOu2Imr7u7hlAGMYchb+
mCrbejGseavidyacQW75L6a9D7jlDhi6nnW8zxU2uiDFL5QrS+m0i8cnvhzgnuytj7YJ6xoWAZ8tKy83GW4WCWcZ+rpEBMPM7En2
I7LTO0+Ou0NopN2K4UNByGeskyyWtVpcFASJ5dLavknKNDxkOC4RW41kAYpPCwuW4IOb743PT28rIb0EUFFwtZ+KO+EYpmKB6hKv
sOzini/yp1hmJ/7STGdAgwZOjSYFCKaJn0FxxKlwnwhHwm46Dbz+labHuhfxYyPxXNQld6NUMt43I/rTkrWWbGCXf0AmfaOMy9UN
SygWNRVHpuuL+nWaGrIvespKKnaqOGvCmPGgJd0bI6+Nd5fCuc/Ccl9ABzE856gqJ2sQlOBJvNnFgqWkqyWmn/1GobcAw67mi4Rr
7F9sfPZsfwIAMSI0qfH2GLSfQiQkdeXTNKRK6vwTHz7q/rECXb/uMeHLbMasIQIBJFFkNZk5Kj6hXQcz1J2tlthP7/7qPnEWlIFB
9zppxPE1CvfwK3rw95h3GhG6mqEPE1mJF8tLyq/BZ6QQbrvgT2IXzs+qXh/qvMeRd54dsl3uMRnXh41RxZ6UF/PuHT0fUuUG5kod
CztrS4+XEm4xR6geSxXV9RPzA4/VoW6jfogbmf5l+XPx3lHIdYbVTmBJV83QQQgK4u3a0R3/N/7WWCR7ZYCWyR9YXqzU5on3BUPm
iDP2rQk4nST6lQ7pDozem1FEJgjT0AP6yJAktRqZu6gniMO3ekgy1ddb8R7HtML9JvJt31saMMG9NJLzYsSWpubtlkRCq9n7iImP
D0nyYKTJTrtdNb23Q4+WKpz4DSxnPOweU/CwSqU701s/xtRPv+XfnJPrcdhn9vPbRED8jOc8cKJ39IH2aHtebA+EIBx9T6UWYdXc
KQGwEUbqVQPWDGTA6j9FmtuIKcPqVMr+NKosUXVGWm7aURmaeyDKkhf5PIcWVdZGxucIignGoEYBOO6DKRz9y6gGDfGVjcgj8fzi
t2rRBPvgbx39ofxneInlvN2GvQQVP/8YeZhWMjVTmYZVyDfFGHFATTBEYO0LJN5D5gjeQew9f4Etmpvm3Ph/khvXMzP0Bof+G6Qp
Zt01J5LdAQ9clj9+Hm6V7BlVx+RzAPsLH+4dRRTqJ2OwSlpBfMWFA/61MiEQqOGq0HZPRNaLBNG7PXcDp6j03jG9IwsAP1rI76WT
kQ91aTRnPOpQ3Norpe9uhBFfs9fcIvwf9aZiKBieLxjwXLZHA7/adl4lE+A7XvXy9KJi6WKHHD+hgboWKl/Ef1kTJTISfYgENCm6
f4q90CCvYVddz3GC6YVCOOr/w9aCua1Easi6OnLTecUSJlMCcaZ2iLjHSqcBCCH1Xcpo9XOgBXZuP53qUPXHufchGNnWTjk8ook+
d62YDQvsxds9/4vl2Irk6i7PualzTukpF4z7HW/Drgi3jqJsUivGM45ljw4jRrL5E/fqrGwutQXXTZ9clsQcsDGYbT0jLvzY8qxY
fHR/qCLyEgwWQFTUoIqECiJ8s8lz1oVpoEDjQsoSkXwuYKqGynPe1avqvyp+t0m1nI7102m9RrZ+YHbNoHoO31A02dfXxKp+JhDc
PisvoqYP0ThFZQjOlBXr/In+GlI/7FVUzS0OqHwDCX2RiImOurSYjoGBrAb0H2adSUR01rJvesC6dy4rGvAq/8yqxMIgTBay5Yt/
x63JK1kWuctJagqo+X7PEto3w0kv/waxIdpz33yOLs8VhNYyzMrMwFbml1eWf2LWMaARc7PEce7XgexNFvdCt93/4minykFGcohO
tRLEJ6FkPGVuFzSAXJzEb3fGGTgBC/1ae+y9/i+pQ6lDzuFZPX8w4aa5E6QxAQoE1GR0xAVHeBC9Iu9NNPBNAAC1bWcgj5uo3VXX
zHbkCj3LNQly35y9t6XvrPR6F0jA2GAmgVtjV4/211OVTU29cpMHail933gF54axVkJRk/avqCRmzkXw/fZjyTcJDubZeiSzVtE4
/4t2RnIQqqtp5rsI8/U2OnoHXUEl1ruYAxdJGPukxJCjzQ9dpFwlvOOYB6hbmXsOpX7KP46iquYkPGPII6uDlWSyul7NPBmagDB+
bXCfptpFVIwmxdbpD2xjR56SfDnUiVGxx50FXPxxG8Y41N0L6zsdkkUcVHI4qKEkkp2ZAbM4WrcxVCF1XWxanAjdKig3WePPl/7T
ULSl4MxehfgYi04OsZh4PA0eqeh3MzARg8Gqv4OgJYo7ICTjQq+IVQyd5DdhRCijr8dOo6CKKD9DH52pnEamT1Z53dX0PGR/j/Iv
QRF0pkqi04i4BTU5Dyw8oKNkPL1G+0rpsusETdDCLtVngnDyGRhghyCmbK7aZJ7sFYpQXcSHwXsaAkRMObq8J0bhzr/lCLx9vQEg
Foeqihr1HfIaq3MtFAfO9W7gxeiAz+n9tJwMdILpca76sMgDYlvfGPCrrJjIywF8wl5Dj4alIaLDOYS6PB+xelkeQbO/9uQ96XMs
L14fT1GSygRVFmbX4zEmU9QtjrZvWxw0DLxVsPhbZtgJBdnMrTTPMonCVwTx467TFqD9w8dUWQiShU9+Uic4WCcP7hJ3ckgmSxX9
Sayzeorpc65Oe5OzG8miB+DTtb3UPe45ETWU/HXnG8sKDyu5ldlaOCLiHW6F8XH5M/YZgivp4PcanjIQEA+BaSwpuJ9z6U8H+h3O
itKOMs9hw7qtuvH3gA8ojzSwZv6yEFFPbOTlt0ze005PmP/if2sFAh/j2Lmjd5oDrfbqWjUXDHMWauc1PIovorZuiGKggJ5npiJN
AF/vH34lOAPYiAVrYftkLHlT7Akqd2An//FDZOi969hfbjL3jL9/KbbJVogIO2GADEFHh62S+ifNxP9bMbGuIE14kM8xAvccvZ4A
2HrZdV1ogCI1HbV3P9p/GEQGvSWaA8TPMSG5f0f7jvbAcX0youB2sEWcQsCDkaIwxY4Binpibjrsns4IYK2XHmbZLco1U/Brj7Ab
Q8rdH8vJewe+bWAt8r+SdLXmgTv7kSxzphEYFMwF4F+uQuJZK6frhEQCNwROfOx00iiN+lz8v55wom2mRfkb6rtZ3ibaBSuHI44r
XUJvOL1n79jSYQDHLfOLQ8gaclwlvQhSl8LZ12NnQKol7sUOuwRcdCC0bM91Eo/bgnB8jBEUOk5jEw/ruA5/RWge93Vs0KoV5++p
vL29AYnDwgmwoI0RKjDW0pMXG0vC35wd7rpmkOh7MDeV2DDLcRASQFot08Rc5M6nzM01l6wWUQ+esEs2IzKivnfM7IYoPfk4ZCHE
S8iiUPWL38M8OrLPj7q1ocaZ+MZf8knpZrJ16G24Gvy7md6/7ISZU6r5qLquNPOWFQOei2Y0Dal6riEjbcTv2BjByAoPu57TDv7W
VJF7+9nctzzBNSm5aK/+05Blo0HHhXvFEfYCYxTqmx+R8Tf24YVIBOW67xD3xUskky251DTDpxKML6uRXVq2ypi6IX0jvd9Y9Ylg
QtiTy+OEJvMgZXGiYaUqx9VcODNEUV8QzngOmcvWZOpG8lrBJVHkzIbv5e3gTPX464v6a6rYn8kdidmhlzyKuB4RJh/AygJ3RpjL
dEOCxodccBucW0B+lM4tAb1l6WFGH63+Wpr6J7kGW0kXIWHdagg8RJQRz8XX9loPBJFVP3gsTCvYdhFE7VpyKn6IAap32Miqe1ie
q+3ubZZ/g1PLVcT8nGd7+TP561D23mOtUoFZKx/j6cBo4jjn2cZ8lv6lP2dIG8wHaUAk5un6IfxZSVYcXUkLTBFtsA6RJIS60yxQ
yiOWbxgT0Muw6Dh485P9XfCT9OQWiDysEVKrU9zdzw7bVU7NvT/SbR0TPqjgiVNAAJu05qKtvLXCFDBT/PYhsRksz47pCmbxZb0/
Z1RYntQO0TJgGN49O/5GLviiCX7AdX4wnSPeZMD3WirUsBzmqPBYYwe7/rfu1Hsf7v1SrjX2kFIMsl2pWx+ktq1wTdOCTBOaU64r
faVXP/NlWcBhOlwZ83DKpP8B7XnwtZEhlHCewuOPz0RrLsRAIdgScMN3Hx1a06Ce9YpLguDM9xkazB2J24fXMpDqTUkdhOBKOLUa
vx5llIWAqRXrrV9bRyQsuR9aM1NJRPzYwlUTfPLcHh85DbtCWSrD6drXm/BIk00B+0WO5/6jjFUBNpPpJRESCuvZf96pq739uGdk
xJ9Y2U/C+rxZslX9LzS0pMzs0mj7tOTyCnobvE4HBOGMXOTMMd4nU3lt5gqqRv++RaYgpM4jE9NP7H+HMX6E0XqUtVbbaCA/0gbV
a7Gjh5PuOd1icBGNTJbz39jmkov3yAzhUNDlNC4CYEFD+2bA0Ylq6zJ2kKFPfCtwTkWBhc2XSTGz6eL+QlrLoENHQqCTHiHNhLA1
Z9o5bTRlhMqhr+RGt/aYKUZ91simYvZF0hXdD+EozfvX/YjmwB5/dcYBOv5jT0TssRm2H2R5p0TSKHkXSaIqLuv79uaDLS1ilew4
YjJFoOYfvmglcBn+gq/hlj57zdHjyZP1cDDBPzWhpIATZi7SBhvz2AQeRbeJPFGh4KLoixlgj4lb8HnHUgB3RwELZEDfjuD2+KD/
bS4rGySmL+iKOeZPci2fa17H7u/Xt+cdnXpyBQUcGeuPa+5QW98ArlhQBpiLZJJm43/isU3Qv8UHO4lvh2zonD8BChWMJRz8LNvl
IkrO+Q5mUtBS+ghIiAJIIKJ4SUyRKB5Dw8jDGvfqALBlOwMuwbLDkCrZIYvaQdHwLlriKxfZhw75x05WUvwzp3o0YH+MEnY66T9e
ryBpweYKD0U6f6m7AO1a+LdFZy2fFLn9Ax9YPe5wiCaaQrxpDOToKFRZdAZc+rN8Oxv6JEL+av1TXFwNyFH0u942PcQE7VioVrSb
K7d6Mejlc0ZdtHsBxtFTiAgB+pKe9COyBiT2w4rZ1tBI2FMlYJrVH2XtstK9N0X+u39ljDXt6+OHtJi4+sCzM2i4lRlePnz+Pj+f
AHt9Gxbs0ElpapfKO+3+1T02uYNyvybPmIh28O+9h0m+6dwCwEimU5w/RIJuZDHAc74dh6Oz1xw743r7kUEvGa3UBN9ovtYD99mF
3ES6MmFFXpQT2fNWZFTQre1jZuhjk4ga1x0rHrL1Ft8iJQpCs2IIpVnpH/Rb3/fMLzgOnonURkIjmfTjrdOxNhDC/0Yp+hPJu+s+
p8xfogmQ4Q/16W3LNkCGlY4HSfdzYU7fWz0Mzr5NnuGtkkKciH7pUU7k1888tIrVJQy590h9YAX345RsZl9kpCu6+gtF3MJ7c9P2
tEQ0BNpw9riO08NUSMbwfqG7v7kgLD7tKmpWHIGLoI0tAZcEUNm3b457AOj3nUsyjquUWTxx6lPWvvL0cCaYTEdMzovyZWDl12ZN
lEfRY8R/QQWEvNGyEz13h7XStS2oHnYmbyuarc1SNArvd2MYJf6mfI+QJObaKHZmPoa9juL7XEOKVsV7AMJJsXJRKFNChFlTTvjY
l+ylIYUybvxF0bWUG1eRjwMNh06mr2BLz7Y2yZJKOipgmOE1m9zu33FbdN/S2MpGxmCZP7CgLsgxZg8IZzUti/Xhj5iYRjXmtWFV
W5Z2I278J6jaMW7YSbN7zWmoY6/B77It74pZZy8qySjxhhVJobxKLDZ5kXp5i/Vb6llMJmsy01qak47vpJLWlwuKNaLJ7XfFQfaJ
KcNCUQkHYrG3oPk9nunkBI493tdkdP12aNd2NmjFunkHBB91JLHmkYemkgtENA3OF3hO/IcmD4T8dlYxWKsMtmgDaMCdW2dn4C13
/ccwnEmAGER1kPdc9K3ZTOJFMB6/6w3f3KCr4/9f03o5Cdjro39tpT2WZMpQIviY4jprhVul3vCkJsODxQ3mEB+cfgd1H7Uh/pMp
miJ/mTcKVIBogCCeNmTTQL9DR/OGVZrdez/xz/22gUe2a/nRmhPGLtzqXWq+rLFvPMiXtgTr9LxABz4tWknWvMOWwSndok+6quoF
eysLsApIO7yFAH7mudUGedRKYtnBdgbOVUGqPGYgPGcJEBQqJv3BTLZg1R400e4kLX+rPg7Xkuez0i3F/4/SmYMKiROr8bIbA9xA
IaEXg2jhfAakREceeZyt66JvaPkJfwrjHltv/GEpv6RNHPaqoVJCRwMjCnnglXAGOWIk3iYrckvUrfzGIqX8GteCtpJbMeSVrYvB
ypvDb2FsGgxjhj+nCOhZW5dMXK/f0qR1rrPJbYBYuivpfpT/2xDFCFF4FAiHkzRbG2JG7ppSgPZGM4jg/j4yhW/fweiaL+WR4FYT
5dGYylOXgqhIwfF6zLhne+V7X0UyT1/io38JYl0wMVp9qsSb+49ZESH7W8vZHrG3aBRmiSq1FrtQ9XA16Z7U7X2Mo626yT9DplFS
/GEX0QUYOAugwKZrEtvW1cqyMe2VDkotSdABW3mF4Fk7pLZmvCN16CzDE4zizuNIiu1/qF22NMMptcZmJFKmxDy27Hk9wVCwvUNe
jRllytT/IlozUSHd81a7HZF7UqB5i8MZh/97SU3JLx0eCPFrHcGRhZDEgyk3mCy9A83k9Xewf4oCIRn7nWlUV1V5fsrLaZEuySeI
GgCHSvU4y6SRU4IFwCKkp/U6R4oPVEwPTFQSS/bpc3Q6Q1sgMDHs4YFyrGkLkJQjru0aJFiTS+A5Tax9UP0IvMpLEha6wjSqyJxZ
2eh0SQzTgSSaZfCY3Of+HNgzNg9NVT1oM3PGzOf3K7F1SeWV1IVqkggP80JDHLGWAL15QZJ8bt4EFgJsheAk7MB3aIT16F64sS65
PE39JKfx+rAlLfT1puzxJFAgevad/NmMCnwUm+emyJiSrCOnSXOmus7jxcZsC435bVxKpc/vllgQF/IpW4a5y2f/l2B2UrOvX/1O
Q79iMzBRMoOCM66nxYMPSQzKvVAt9tGyLnsK49aQNTzC+mz2jy6ej+JB4LKbUfT7038d8k5Hg97XnCegbVbKekJcYz5Qxhj90UJS
y39Wzh798EcfltPRfbnZtNn8ONSS8c/PMHi1fpDK7omj+E3FZUeVFqU3ii3ssDt3S5RUU+ml6P4PaxH4+zlM1Oww+igXK4ytk9u/
6TxwR4ChbGFxZWj/tS+avczJU00YLU0vVVno64gqVLl99yY5PPcUVoX4l6oAh57iQOW/IypNlaCeldtJVr6iCKe2AFSwgi4lOMFc
mWVqeQUXQDiCNUBcFmjKIE8LV4FRly8cfHVNXhA5f3wsjf4S0giBbDHWckO1tJwMcP/fSuVr0h33uidT2psaprIKl7eXFCFRGCAX
eDf+CG8BrmYY2D0kLbZZedjIM/7C7pMaJfoMXZPg5W9BU1QyyFrUnoHjBLeO4fwCDSUJCijfu9phewFlS0ZFwjfF1Q1Tt4hIbsKj
pvmHtgJHh5GBj8z3opZuo4fGste2pXBIdsfcA+BxjDbTJwSLngHiKIaOOJzjWMzMiDmm0EbQ7FTVWXsoV1wxE6n/RDqG2lOq8BEn
mZNfiaMwVSMmj76m7LMEkRp92FTfTGP2UiKtPh/O5YOLIiUpBHnm9vDuVqfyMPicL28B3jzI2eDKb5H5PF7z+bRBbpUMT/KC8Pcj
HQhLgAadcTRja4qU4PQZjhaHx0d3ECoKY5j+NT3EemqeUJdT11S5M0z/ljTyobigi7K5hkDpGmJMsNZG2kpIr9arCLVB9RaaJyZJ
Bbcm/jscdM4nkY1wsu3Z+8D+h7rhDJguAr74iNY+Od2pXk3RS2zFQgxutVFAunyiV6poF86L61qE1VGw3AtT+vMf9amNKiEhZOAI
4G2S2mLUzR/AgHl7tS7a1NPfgRB14oOFr1bbVqbkzwgSqqvssGfC0Mqlp6wD/Wgv6Ct7U0WEoRFDCvI6gyxDmaLOuhcjNQUvlQf4
SAObcFSEeqkE3ggC9H66Jyiyb56iWRpEmA4b/Tput5p9VcbeultU3ts4Pw1XnTJ2eImKO4IRMK4fNe6skdOwczprDtyypsrD0CrP
knUEmDL6rpHG6m9FTQZJtrW1zDVQZgcxaGCb5NGWvdfKl25PRnZ4CQWO7VO0QHlr++LajaSVhl7XX1/rP9PGE1783ck4eyoocab1
HiA19+9kaWOBpih0ocD7IKo7Ptad7rE6JJ68pCaAo6KGHxW/iY/VSl92wnODD+VtsYsaUNIlLqzW9pYV51lBsMM1oZdmlyxkMEW7
8bvFTHuKe8WrC34273J0cYUljKsy7cWBR1xRfhctx7V4MtexT3gq6NoYkxVOzMaKhQ/iWm1fz6CV31y0ZO+oqCYHT2ZfMFNvm67J
Vo42+5OH9LH29R5dItXbdP39ycq1r4IEc61tcGOs9GHByAul8LmtQtPXJaKW9TNlnKbnYnxIVcMS9v6/gyUjCObR3YHWl1uGKa9+
jmKokj1NsydmTiDdl6dvZvZJ9D7KfKM/3R+/ulYDQ0pxGpRL29bP5YgliZkiKn1ZZbGpIiTAl17SxTxiz6stWuF7/Dbm5TeeHuN4
5fndn1hlm5oTuO1Ok5e+FAeT0yI8No4zo+z1Eva/h7V3DJ7VxI3yPdsuvCJPKpZ/Z0bGMsmNq8piIu/SNuD0X4hOacpXubELzU87
8J85kBun0eKfSWlNiTHYxsJYEUpcd8QzYQJhhiCrgN8b4uXtQvWBAk76U6BE1CI/TabquRaacXrd0tIHz9/cKUgFQINjfnVGrRIW
uSEQuDTRqNbJg8vKcdWprBxq07tVZRjOkQXCbvP5ZCx5gFOXnRFHylVEGXvK2lCdrF+ehtVpS5GRql1ENCyQ6gmToYbONKO48VDI
I8TCM3o8DAOR96bIrR8DJWpOXEs4j9iNQe2Y4wmRRxs5daSr/tB+eF+IoVvJp0fQEGEiAwbPyiXeKdvcuB4e/hgmkgJOSJYLPpYK
stI6tryMgVJ+xDN1T8Z9hZjoG5+h99Av1TZrWf8ZMmCNw8pHD6O2IETmENHi3g+1eZLhis4sx+tfs1gLck9vR1uHi0GcKI7jzbzO
1NBGnh0GTvCWcUJMMNNnHdIWjEj4M4z8dYNA2BS0aX/XepSaD3+NtSKbsIG2h00PaCbMZQDsQ68EqZepsXEBwJMb9fgDpBzHnnPS
XeZEt887JcAanRMVfseVITlu0XMy8xGSEAc8CvjLMGX1LMKtqSTaBTP0vbgi2xXlJ1fqOUlkmsb0ASAkiMAAh3QXZD/Y9HuJ9/Sr
4ZHeT+gJrwimgdWA6V38i5g/kEv6DJ1FNM0v709eYhsITbFcnTyu2mFDDEd0tM2erpa990tlYPNOnwAaYnyHEGr+5l83PyPe7mCO
yjSwe/VMtTQSlmEio168GwcZB1c+7YlO+rNQz+mpEouAIUBxNBTnxn0UOWvA54fGcCKg4vA6qnCgLNZfrqWWhk0opotUnnXW54E4
YLj6mjgeh2czRRrr7aJ/mOpqTXoMPu/tdtxm6GeVrz+wOB6iAH9qDDotU6c6jl6A6s1XOzY0aLwbKo5gwGRJPyc4qFB/QP8LB6Qq
5W1tT4zJYi+5bWpal1sKJHtKNkin2uNo8JcYSbzAwEew1vzbUIUDtJMZDFofH12oK2d2xFjdr+nz2h5cbcHNQDvBilTSLcO9+k5M
HzVPPrhiAgpk9J2HJd6rz9+FRm0bIQcsaVaUI+Fq/aos2plPSBJ2cHmWAG1vNfhn3S4/Ip/ZNC5N+5bVQr7zyyBsHsf3WO4mAhAT
bEvGRfvkh8+ttkI20CXVJ8zlhpOKDGWH6YtfZE3RHh+cdgPVPrPCFH9BwRxY/8EVNZgSQe1aUnpnP+LnZdiILKGCmJ+a4SDsiqCD
ANLyGqFiq1lUsdHpeYfq/YAMYCDIJg46xMnvrTGnwgHXhUIKqU60wUV6eKoZ+rQ+Ogpednz2gMUdCXqrILYdxz/Zy2aS3QaUiHtD
mzGHiICi/UfToaO3YzchKT7OvQX2vndzCg6GAW6S5uY5So0XFBMDdsEBXanSEI+HGdzZnU/8NTEc7Le6rsDcichGhNYCM6SnlECn
ILRvRHJTVL+TvwFH+VeC44Nm8MvzJ+1+DBAQtJzVFozq34ku4FtSb2HzM8vUQrlfXAleIA+aRT50lGSQ//51hVLv4bos751U06FJ
G0vgtInN01yG/6+lB5n+F7p58g7th+jjs6y5xikogcYx8NtDvNwbGhd3P5zgrkfV57em1i0iFt/T+X6WYIrQT15cYaqKpEIdTI57
JUsX1Ugfwz/wNIYjIq4HHVIS5gQhEpT0AXwiP2MdkUJDlqtO6aK/9gnXzXfR+17LpONijGWG7BENN8g1dehq5OZNmdXd0M9rpKFq
pcEsaZNpFUyJ++fFkzqgfY/uRzK5t7PJSLF/NiwR1hrXBD/WQcctetBVgmJcw2Abri6RwPK1M96KJ0KlDqOQEoGm31OfC4kQo92I
Z3pm1mvPzwla73M45iGUuZO+WjV38I1vz1U54EWcAeE8BRTty0td/Of7/qUHmh1YhL0xR7PoHwAJt78k6Lfi6TWzKS6ur14EmQIU
YjVBBPCj5xO563WDybkJ0OHXvmj+HSJOBxqHn5TxJFq3wSN2vggJUU5goOwu/labJBCPaBtk4IQT8auMJR32bCMhOBromRmuE7OU
OKQg6Tb0kyPaEejuJ+pxxs/cydney3P6SF2odnfSSC5JriJfZj8dQJi+xoSAPQE3NqNVE02S1jcHMXP4OD2un6y4elDoQBu2PCzH
fFGGPGjg8bJ9aWXKWAP8Mi/msi0+QV4Yt0XkN5g2GYTFGES+bnjinPnoWIcqGeTpWwn/D3oR5/D7sEeRbgnJdzqyPoGABgqReYY4
t9PxE72hqP2nY9ITnzYcMu+NygCSee7k7td0UVwo9ONQctAJ9U5hHUKTLHhQ0yUhxubQbJOm/h8LcoreXpyqcscUU6XRA1mvSY0p
Ppga95wJ+/DFWB8w51GY8B3uk5P59xOTGyEcBiRURsuAdemIg6mc1jLWu2AP/naaVgHWKRQTWzjWr8V83+J7rOHecaPh34zUAcE5
pzM5AI5/hc0c4X/7u4HtigHzWySt3kDvqi7GJrFnC+/xxd5XCUkLBkMBPoTkq74pUvHfXYpAvfemn+UGXqbF2uGdzm0KyCT/rT7i
bGlGQ2JO6tqFnm2W+D8WorPjs0SN8O096pp4/G6hg7uBmCGJLN7ocyL1RwuR6fzhS3RKejl6xPsnmgUrughCjyx24p8htKC+8v7G
Td2Q7d8JbdcUYO7u23yesacznCOaMCrO2e8KYlfwmIhFy/aNqJqgOFHC1FmIfVAAoDTi8v68l3V0WQYnzGBwqUk+Sfpn3sKXXx2R
DYltGDrZ2iroeVydXOFBsdl8Ly1u5Cy4GO8X0SoGPyHaZm9jSR6VLyFOsfLmCguDoY0pWcUP01uhb7G92jl7erAlBcZQf2z/qDzc
SEqnrnhCJjdPbjUA0768YzmguhvIlUK0FB1NThwOvXwFFY3ssQr0Ti71LHXxtvI9aAjXH239l+iH0vlnwQywrNuuXeE/ZPBxL3RB
4aTGzDIdFTF0qY36AwaZ9R9VB236Ec87yXiaC1OlFc6LSU7MbWe4CLUn2xzEdh4jrRn1P2p2peNXpbNWkJjQIUMTFb+VwUXNaTtd
fzLs045Yqfj3RJcJDAgVlLRygMRecHklYR/Sm6em7uE+TAPCdjyYmqd/YXRZPl2CG8d2D01BgWQdNNgcGM5FaO5Cp94WP/PzIyE7
+m90Uc2CSm0MlOjl8n8fQwl8sL/AQuPYemAEMSyoed+AsV2/RAWuHS4DMXsnff6kevZF8aUy1OB3PDSdkcBwMkqO1wcJbiCthz5F
l2bIPgJ4DhzhE0x2xUOj1IpIialKTWtbN0xvGaXqr6TRfxE7JEYD/Pr4xj+SxunQSebcGJv+0bw2arGs1YibC2Yizc06VJ+d2Ty6
dHydZjsSsWRUx6rqncf56Rv8p7wn3X9GsElNf7tUkL0a0llgNiF5nRz6rfvm+r2+jsD0rFwEH5vIxTRxdB3m92B5PonQ3sXWwPyp
/G2mzbmTAan7Y5u0JOP1sJRhvHO8VrOu3RnlECKg3SGX7rHc9o14RhGDfW7PVkoIJTNbO3XY4PlUR1Ikx7wzkgj8Q035AHYJj4Lo
k8PRbcZhUIc0z+mNb0flngDILxxMj3Nk0AQcFLHZqbmkAbDxUD92NtQe83lOTx0Gkx6zqDUF+cI+TNGOSmxPhJEdmLHconw+8yGI
7Ylyw0vdCn1AlJy8rAL3Ko8A8LxzsWI0ujklo3nHFR9QPxzo4VPZxrxHUBXlmp2CNBo/3klfEGWF5ilvwPFRLSPhns3U9YgXvsAk
VBho/MVV/LeIt/k3aUAjDhr9JAVV1fQfUJLSUlr41By4FB7m+PrVSAzbcyq7UNo+2CwxzvOGh+pK6p4Y9H/HMoI9wVYN/F2n99uO
I4dvMkWAHIMYMEgo5jZrz9w5GnWAYzK/QHZIBlz2S5FkpHTh5+IP0aVaLPAjt4geKuGDW9cwQQSPCN8kFlrhsgPriub2eR9yUBzy
oPgdsng9fD9lroje7N+LCMb3PGzKDsLc4JAztsajWjrd38sD+rV2Dz5/g3EF38sYnWgQ/Iwdr7wLuFweAXY8AqD8PLhHdd/FtAvk
mKEroSDOJi9CSE+SAQ2RgG3j/DOvBFxBxWQ5vYWzylAluV0wNeCqffiqEIsV9YNx0vPz+FmU2gmcWwyshbK7Qh43jKTA6HYgrsPQ
OvTM0gtMeFVYPdtGu0cTHJ91kowICiyJn4V0S99cjYp1TkDbJRop+mq+953hU5BDdLQ3ZfFkTRrTKcRdt6T2mjPq3Zhny166W8Kk
YZo+i0KPVGtdtUn+K/Yv1jCI0pYrqSmdb2Ta7aUnq/mUmzAF0WkctOkIXFS3XJrDoYFK8CMhznnIS6tDM2b1fPQc5pHuv1IzhlwE
T1IQzMXLm68jKZxHz/U9Ieh09EDqHauJSg5XUEL5DQW2xmL1vq+mrlHp8JYeI8WV+oZktw54gZTPrad/OSoxO66zeJJwRnqfi27L
0XjLRfjxnLZ6zf+sBM5NxeFUsXF5p6oYyMJcy+W7ZjYzUBGRW0W64tlq3ZiXm0hfB7Bcdasd7I6AiqAABp8rEuYtsIUvgxWvkCYC
SYJ5r9BkDuQvKFK4za6L/WP+S4Km296YLXhKiwxjjmG1fXTbWFAQo+4gZQ/01dUtHEHK2P1V5NR3EFvHgXPedL281xVvFd1crFov
vkVY5EdGTcUUETwgdEQQ3KBLeDkFWTARfZGjNI6g1sHwbV0dX9yz+7q7vT1QwUlxSQv75HiekIs80dp+mfdxs2RsXMb+CaE/qveJ
9Ma3dRhDWHEdu1+UpZY7QyUlsjbo0cVQ+hP0RthMp/b0lo+zW1RUxGrTu2YTTghNBpLlha1EvPS3N+vxyQDPnmdxn5dGm2MYnYqT
utycoatBT/l1v1D1iiBFKxdjQZE4xIwgaljqflvw9OHIsyuGpS3gSMBG1VItBqilG1OuA7E6gPvXKl8WOtBnagp9DWOv//mHykP4
TWXPJuq7jnjnaeoNSGC4YiXyhpV8Eos7Eii8XID5ucdEdkau6zjEZgvZG7ZCtwGnrkL5hMsa9uehmpBBpC7Z5fqGnXcACjodaHxH
ZAzm5V2cl8o99rUSqToTBdj4zFrsXH7a01srpVJSvNgC89bTdTB1cPNXpPIPE+qYL89H3vhOCmU4S0FwmamyYxIV2XGmkNTDgxTI
sdzRBVR1IE5AokJphwi2YYL8vCwlYVBl/qOt08TSwiX5PUW+lW5tqLQCnvDljkiFaA5ZXkQsk83KirPMnwWR58WVTY65Y4kNLxz4
s5HFfH6y1GIlYnM21ay6IXIwORrA4o7NRGrdOfNGoM+k4XgbKgOxP+kszGZOkNpfIYTLx04hqa4BzFs20sYQYMElhdhiaxG0PgIe
DriqUTxiQjim/IgVdWsbydW9rEgoiIVeQq+Gekdrp/xh+/BLpDHpBtXq2qgP1y3kNdwennyulkKvuVMu0FwyuIFI/4S5Ww8p+jly
DnCL3Ix8e8gBbTiB8PAz/09G1A8AyANbgA9rHK69Qnlu31lSkkjnUA4+QeXUfc22a2t0IKBLtakHiRhCT/G7XIXuh0vXNSnAy/l2
hj1Fp0IvDTijAK97TNdweFXViKyn+ggQ5PM0elT/5S8afw8z9H49UjvzFtGB+vCGBviziM5bVOJixafx4tjhl7APrjY7NGUlWsLQ
g/DLWpz+ZdAnMnqTiItF04lDdGhmNrCOdyiLo61LTkDrultIgPgWgXiyy1QflK/62XAmpzfdXUMgIdfB+fhZb7ya7rAVe7n1i7Kc
hAZBqRbjBHHGDt1S2mbsNBIMSPM54uzvVosHl9KiWg0mXhhxGv3Zb/pifZjDSgJsINfg8eoXNuV0YD2HjArJgRiqM/BPc7dUh3m2
odqhNqeQxsQYEG7YMfV+sv2t6LFkz4LgXLtqEMfv0uc4wOapOBfH698a04d9osmFeUMKlxUu2W1gVxdWVltLeiZzOFfvkRg+inzy
AGMNdJY7VjBH2Zj3zkkCFQUG22FFFG1Ap8+xjdFXJ2Ce8E/M56wAx8ooUGji1OsvBMBPqHKp99uc5SlKdZgA10x2j3DP4Z23WKar
uhikgefyA69uYtE/VT9hTRSVRHX/2AxSwGLPW5rYzzsXfX+1+lP6inrS8H/RlnC9uX7XALVmCVNs0+FQW1DZZ3fPa6HbzMOKB+VW
UaSkETGi6RHNFc/LxNMbzn+oLxc2YhVNUukVhm3j6u3978V+b+p9MBiHs/VfiDprpxliBrwFPcb/iEhdSvpiGxZMLIfH/dSB6lI0
j+ZL8v4m1+HEa1LFZikyRKIbvlQ3+N99i4BbDOVkHl4YqxdIakofJBnpNUjq1KcUncZ4oOo3YyUEmRhj3GfDO/5CghtKcre+OQek
j5hv0FJDcZaaJXTsDIDJUl483IvBIzu+TOx1ecTcrVt3VwAh8b2sA165ZQ9xAerJhmFskPJX/2PXu35WjVYdz0pmklBIAgfh0Cs5
ZCIlK9CnTX9xd8B1QSBo8rJ66onShnHKCYtCxWmWx8Dg+ratW9Ly9ql2aLm5FuuPkDufnFInyWC6E64HasSMT/QuIPv+dQPlvssw
1oNgfPbbCaPpylYz0xwv92PW2HhD+9h9HI97J+aMDMcAtxLQd6OQknw9xtp/IWaU58aZwIu9Au7LkXJpdo5qUXCiDKKxdKIPmu36
to1uLum8xhU8aCSaZTxh76ZCEF1aseB78ENts1zomFDqp5PIawN9FAMkhXzo0QaLq6nfBfHi24+WifBPPm98SSCpWm65KWvja6AC
Hs3lBgdjhNFRzRi4ghdSyyZWtSVQSKbsZl0t/ruq5/lnU/gXyaFSzV+vIKjceCRn5BSIC8Myth+eydeJbHHJoDMWlLDqohyyHCu3
kvkxSpMxXazCN0tilh7VCscNfKxpIHlPC/cKgf0c8s4SjtdsgXLqOR2xVca1Bf8s/nxUtX5b4Bx/dDl3OBa5xM4PYNT5zi1EWEPA
krglFj9v1h86AIQQ8jcSKpbMdX0f2lRZ3kjdS9NcaDd72mzQ7u65OGZ+9tayrWlZ6/1tFMM3cftcMsj5tLoydoo3DSheA8IjWP8Q
Dle7DSWmGg/FIadvZq7w4dsbuFXEKtOTkxxjFEc4M2rf12izUuqibgLr040gx8vpN8Ghz0e3+ttSbuP01iv1m9f3htIZRQuTmcme
mCywWIArmJGZcxAXvdhjA7fhKmvcRnq+n1UNAK8QuztY4JEnmB1V/chZ2MwjZm+PDUjpf2gvtBjW4hp0OCMYfMW2t3NIcIn85YFS
+tiXj9emh6wt5lgbQ1+H1yJB6n42RaZAmMEP50s1nsOFlHtBOs0Cf2zdJz40ORb5GENTU7dLpFPF1ATT+0ZXFH3OGyA2dPGVu13O
I8akt7qtt3KePF43zVkLpXthyYp9bTNl0/ZNPrHsHjLb7Z+rwI/83gRUBIwJESb3epDzNWm4t004WTQ7qHD/ykMrEjEqZXTp5g2x
q/IEgGR0jbVTXUCP1i3DUWdrk2ENKVXHKIrCOhOeFQ9AyUCkeuVdUqn3YRy0MXhu/2CwhEYkajVNmZQGIIbbjH+YooNFn2tBOSu0
ue/c+MwA/l1N5a+At1FvqjSzhq0GOarDcEvccWOxF84wM+NODuPzrMv2ioCfp5iaUQJOwokG025P/B6XZiOI2pnWR35tXodKpJK3
oZ0yMylxyI9PiNm/dJfJtm6LKMVU6AYi1cv1mejPzZwfPQzC6SveYjrLUwNfvoL+SihdxOd4WXAvTf7Y9CRHjmkVwiliOPB9rOZy
NK6gg0R8Y2L+2Oc+RBqfL+SSNJugGBV/pVOUGXoP8vYkXDFKcZJwk5GxwxkU8ruJS3V775WuO7Gh/S2WWlOGQj+6PRKZAPKsSOzu
fKxdZ+FxK3jb2B6OSq/stLLZ680JMhjUvAdVObGD+1DmGm24Z1TjDT3bqIsbdNhLebas7ExgUmxu0bV2y9E+2ssYj6gda5sOHRlf
sm1fbwMa8JKtgWtykHaRP0YhfQYIWUpZoOr3DpPnoMTSNZpVtUjk8LBR2BgQv5fTZjHW0YeEhvxJ2iXvisZXF6tk/3CjYLs9tkYE
rpgpfS87M1+dfGfJ7OHHF6TvlSuvKPGTeOsnzjqih6pZE5pl2aQkzL/3JRcu2RFjuK0weeYg93a4tAZ7OSjmteSKHr2jI6PXhPZA
dqkXZ1yUPQ094i8L3oKWY4usZlrlgGDLfC1Tp2pkcLmHZdbZfNt47v6i8+7LYpWI6Tm+/EV1cPABcFko9EPIPrV75jtJ7l2W5+Xp
dGunWqA/jmPE5PJfSrwjM7VUa/AnIowphPkkfBDwlWnW5XQShys069WYuK57SsZ+AuCCnwl1BEe1xBqUIsxVcjg50MlEcAR1kEHM
qpfbIC8oyDtwOAH+JBzpyfCEGx6sbjtnI4LeDV+4NE1GUjNaxlGpbky69L6yk2mXMercZNbOdaamVBhk+fiWaTs6SHKsst8s6Onn
DNSyGdV0rVAKnlS7yNMmRSOgRlW0McNO+FngwEliGOFpMLnlav+09xNAPlbW5bhlXmn7zfexrN7G61db8NaeE+tZt9W6A6fi4REs
PQGDnb7DakPmQN5Sfcg4tki1kGZJcyGmNSkTf6jl55X2nvg7fbHZZ5gPXwNPJ+K8inmTW63WSQDzpnkZSYflZO7D2AhCGcWzXzjq
6bTWPZnrICYOqTV+3mHCEBAoj9PpYzw/hG7WNylop/wiHctFh2WD0eBnJatRQMP4390cjqwIhD6k2PlV1QK3LyPzW8LTl+rzjoTG
rF3dCSG+sKaxNNdfm7BA7NfHfw58QTqKuy2RURQWJMOVUNIi16ZWhpsqSac4+sCM7+YasoFWn7uMbsJZAh77gHfAoMb0Uj40HVjO
7Wf3CMwcSWuGyt1CiDH/MztHb3mBEiUq6yoNbn0RXmlbLpXarOTCpkISbvqiAbq5R49YLC/NHO4vsgTbExHCXfGvO9JX5uXwAEjD
P7+CCnuOykZUcAJ56s8mlMfWsjCk/Iv0bB7FqEzdnphGEBDLkj8oWpvFkRrfymyMMW1PX4tmdnGT1NR6EShDUoPw74ECM53bg/I9
IpGnXBYEdLD89yE3iEcm3uEcy7x/npCTNJpxbYIjaovWmfdhbmACwadrwv7m0WhVAwRhG+TPlnjPnzRzC9Cavj3GktjpnNTjJ1Pg
wYxjMeB/v3JkmRJAiKTCKNBPLLG1rMk2CTvpcQS2LarnGcwyi7IqH298qdRzB7noh5nccj/7WeTBsHs0tMJOThu3I8IzxBKN4AFu
1CtgXTgD28OK4JX2/di80fl+lnYwTNPbmzx8EI89YboZMw9pACFexiEGjh2+OQCQ2+RWeIIzAYrljvlsNALhy66+W+5q2DoD2EjX
sfpyYto1gCjh+ZMQ6J+6E0moJ7f2rOgOrA1jLVD3uBiddmZ6sBzma87yReBJpQK1ED/LMcmlmh9/dlveLKUYDF4HmDe0WufJ8uwW
88Geq3dyfhj+nPoqTBiUITXkIlfos4Ae00fxfpiX6GXoO1ElRPq584UdSEiGRAftzjU4c+lWa4lTFbOPiuw+YCfKAFg+wsNN9Y2P
CNTbBr06qfEdVKXraUIEka7Q6FEZ0ill67qd3J2f7/m5VTAoIruIZ+F9F/ppfLNjCQIU0SM6Bxrodq3//tymQb/xOdAyS8QG/Gnl
hDUYs5b0urHPPYdg301yxCHWTj2ML3d2FjhrN2Y6NKDEJoeOIZ+lsVafPRujHQMmVZ+O7RorQ9D9nHOpKfi44hrHVMU9YTK7OGqq
b2KccRdt3yS+MqKlQ2i9OwSgD0iiEofqy5Lv9KB2pWApMAWkVq26mEhI0dtspAy7aiJU7wbwD5s3e2rAC2oKjxkgdj5IUgxBl8cs
moeTIeyC5c+acHDlarY0WIK39dFFG9ITlXRrzJbPN3RQmdtSREKLnjwKR0ndAQdckALjTFcJ6xe5S0WfPZtz+vdnApD57GiKoHdx
AgSv05ABRPshgN7b8ZHg0A8kBYfMLp9Uh1xEAQRKt7lUhGihJ6fR8rhXN0B2PHEPn1rOBRHoXJw2GTJZgukvMoH/PFMTZwWxu+ov
Dynd5zHqOGccytdDTkd/EIerx6egtRFxKNTGGcdRjyHD5fG0621I7pAY9GrZH+KCCSoIWzLBcRiXOQ3eRS7yT4kIv4VDSPuRP7V7
EoHLoA0fI38VsH9+gSYy9sjG6rnB4LQrq56uIw4HGyLBj98mYBmb9fq598SeJJn+Y6Em/R3aNK1tJl3mu3xlsQg/aggd/k8I23xY
gUd0qNtw1phFwjCknwQBn+9VYZs0Z4fildemrVD7GWqwQaDJhWqFNR2KiZXlOdiHpDyvyk5E5e+qS/Ymj2GxMB2z9yke4PR4ixR7
yhMBJZQCJaOSH7KtDrwtPMM7lPXyX5IWtlFx4ZgW0NfONjrQgHztCtMw+TvxzWP3ceo3hsPpzIivtuy0N0kC1wSRx6Lgg+EqisoT
/Pwpl7jTQJiTymsPNoVub9RdG903GO60U5OMflL4HpNok0GQ38Ty3RdPfj2/upvQ/uoiwz/RLvSEl2QKL+i3x6nJS4C/sMfCrYW2
WaETynUEgiS7gwM1ASeXp867phXube3tDD7RZWm0GCslLhtNG9/a0LadirXrX/gtBgmWUmFBSHoODmJDDPAougdbsY6gmr04WNPL
UnYZnrvmons5NM1gDamNz0fC3hQveJVuEcW/J1NlM22nEHpKH9BwfIs+9Yt+3V9LvFtt3XBuPKhnhO+p/TA69QDFRf2WMrKvhXdI
i/py4bVNHdxLgBOBMtDVpYlIGTQ8LVX5gwrg2yUaLLWCDr/5g9rIjErAtwis2Ie/ZgHvfov8bF0/tVJdMiOq3ygZxBi9jSlgO3So
+5AYlIoGABkywz69BBRvucnDLmiMaCckDG/fw22907dJVA3aWkwBVaXdLluUHOlMaKnJMypJe+uCE9AAEZW2aTBQ3/DmBMtfaNMi
1oIvlLboqyHnTXqZ5usnfPSwpSQNeb2vHjJzH3OcnPTXu1r0B1Rg//bANTfUpNwtT8Y2scvFlC63FqnZEiZPhMNYJG9vO13aQC5y
8MOz2Vk0Ph9b9XwNJVvitFpjTAsxKXUQOvX4W5YCJczUiKzDYsyy6k1oBrI0JegCPAc/edxq9HCQP0Rn7ACDesGwdhRR4OccVLvz
3rnVmTHqwHvmkhPqkEYBAKFIzWULjUX/3388sv4qaaAb6mnsdevY/Wm05MAaH5bcaV7JRJh65sD1/Y35daNnWMqCBuEFSOg3hfZ8
v52KIP2AMcyG5rA9prUDFSz86LZ1RcYXC7m+ATKgW/MnxhobfZ02DptMFr2FDRwHwDP5j1mt9sH6/iiAS5YdvnE2LCN5TnRIOOPj
YNRULRdyggHnLxam4MEsdqvhjGRK9tCv6TXwswDGyxGY6b/9JZxOnPHHmCd7/gEW9ThHeZaMKQb7X5nJrz+3bXppEyCy7D7RTSat
eF+bp7hNarneoqHNiM1FmQT0eYchEfqkg+9tRgTSwK+1wT7g8bC1uBwGrmiY0xoA64Xxboh+eEvuCjfEc9XjJGlFX2+vwK3HTsNR
oxZiHUo0EONjr7yL6dL9YBFjGtaaztFcfXmxLTwoZP5BaTi3DUSIrN8NkN6fpO2HdpR0CJ5y++NyP6HLAfUOIfkPjE3RuF1YBCfM
CX4cBOUKgfxE4LVAHGv7dEJeUZb/sf6axDixANczCce6Ml01/Ra5vTZ4SzYtnC7LJK4QUqwfrSzzgdn3XNK4TrUNTQkWhPldCpfj
ypfOZ2y/UMuRNfLMwaEb78OSvWkCcuCoJYM6AZSiEfJLJvUVUp1u7uZT6CvAoM11nbaGLsk68YsWNorea/BqgSY4qUMYOcnzIcSE
JGhR1Iy9cFDr3b51q/95JAyy27zE5bA3q6ShkNwQc2c4rsIY2YXAQnoA/gZt5Eyx1ChmKaNliKc2GOZmWGYmEfc4v7XUBVSeyQwJ
LhL+eZtlBR2EcQOchTcJicAquBsvs6adFduYlY8FmSi7fP6KKIQyukLDNCkLLrvmcOWDiJGLbNpIJ8gb32qnf/6xtj5c74wAAA==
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
.sugerencias{width:min(720px,100%);height:auto;max-height:300px}
.sugerencia{display:flex;align-items:center;gap:12px;padding:10px 6px;
 border-bottom:1px dashed #7b2fff}
.sugerencia-info{flex:1;min-width:0;line-height:1.35}
.btn-agregar{flex:0 0 auto;background:#ff2e9a;color:#14002b;border:0;
 padding:8px 16px;font-size:15px;font-weight:800;cursor:pointer;
 box-shadow:3px 3px 0 #00e5ff;min-height:40px}
.btn-agregar:active{transform:translate(2px,2px);box-shadow:1px 1px 0 #00e5ff}
.existencia-ok{color:#00e5ff}
.existencia-cero{color:#ff2e9a}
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
     <div id="gracias-cambio"><h3>Resultado del cobro</h3><p>Aquí verás el cambio a devolver y el folio al cobrar.</p></div>
     <h2 id="gracias-titulo" style="display:none">¡Gracias por su compra!</h2><p id="gracias-folio"></p>
     <button class="grande" id="btn-continuar-venta" style="display:none" onclick="continuarVenta()">Continuar</button>
   </div>
   </div>
   <div>
    <h3>Sugerencias</h3><div id="productos" class="sugerencias"></div>
    <h3>Tipo de cobro</h3><div class="acciones">
    <label>Efectivo recibido $ (obligatorio para cobrar)<input id="efectivo-recibido" oninput="validarCobro()" type="number" min="0" step="0.5" placeholder="Ej. 100"></label>
    <button class="grande" id="btn-efectivo" disabled onclick="cobrarEfectivo()">Cobrar en efectivo</button>
    <button class="grande sec" disabled title="Pospuesta por ahora">Tarjeta (próximamente)</button></div>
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
  <label>Rol<select id="us-rol"><option value="cajero">Cajero</option><option value="almacenista">Almacenista</option><option value="contador">Contador</option><option value="dueno">Dueño</option></select></label>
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

function pintarConteo(){const sel=$('aj-producto');if(!sel||!E)return;
 const p=E.productos.find(x=>x.id==sel.value);
 if($('aj-sistema'))$('aj-sistema').value=p?p.existencia:'';
 const real=parseFloat(val('aj-existencia'));
 if($('aj-discrepancia'))$('aj-discrepancia').value=(p&&!isNaN(real))?(real-p.existencia):''}
function tablaExcel(id,filas,cols){const el=$(id);if(!el)return;
 el.innerHTML=filas.length?'<table><tr>'+cols.map(c=>'<th>'+esc(c[1])+'</th>').join('')+'</tr>'+
  filas.map(f=>'<tr>'+cols.map(c=>'<td>'+esc(f[c[0]]??'')+'</td>').join('')+'</tr>').join('')+'</table>'
  :'<p>Sin registros todavía.</p>'}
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
 cuenta={};pintarCuenta();await cargar();
 const cambio=recibido-(d.total_centavos/100);
 $('gracias-titulo').style.display='block';$('btn-continuar-venta').style.display='inline-block';
 $('gracias-folio').textContent='Folio '+d.folio+' · Total '+pesos(d.total_centavos);
 $('gracias-cambio').innerHTML=recibido?('<h2>Cambio a devolver: '+pesos(Math.round(Math.max(cambio,0)*100))+'</h2>'):'';
 $('efectivo-recibido').value='';$('buscar').value='';$('entrada-cantidad').value=1;pintarProductos();$('buscar').focus();
 }
function agregar(id){if(!puedeAgregar(id,1))return;cuenta[id]=(cuenta[id]||0)+1;pintarCuenta()}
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
function continuarVenta(){$('gracias-cambio').innerHTML='<h3>Resultado del cobro</h3><p>Aquí verás el cambio a devolver y el folio al cobrar.</p>';$('gracias-titulo').style.display='none';$('gracias-folio').textContent='';$('btn-continuar-venta').style.display='none';$('buscar').focus()}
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
            self.send_json(buscar_codigo_barras(ruta.split("/api/codigo/")[1]))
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
    # Por defecto solo esta computadora. Para usarlo desde el celular en la
    # misma red local: ERP_HOST=0.0.0.0 py app.py  (ver aviso de seguridad:
    # aun no hay login, cualquiera en esa red podria entrar).
    host=os.environ.get("ERP_HOST","127.0.0.1")
    print(f"ERP Tienda en http://{host}:8765  (Ctrl+C para detener)")
    if host!="127.0.0.1":
        print("AVISO: acceso por red local activo y aun sin login. "
              "Usalo solo en tu red de confianza.")
    ThreadingHTTPServer((host, 8765), H).serve_forever()
