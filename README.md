# ERP Tienda

ERP local-first para pequeños negocios que migran de la libreta a digital.
Interfaz tipo menú de consola con ambiente olmeca-granja (skin estándar
"Valle Olmeca") y skins intercambiables por cliente, con la misma
funcionalidad y las mismas tablas.

## Principios
- Offline primero: SQLite local, funciona sin internet en equipos modestos.
- Módulos activables: lo que no se usa no se ve, pero su historia se conserva.
- `movimientos_inventario` es la verdad; el inventario es el saldo rápido.
- Dinero en centavos enteros. Precio/costo se guardan como foto en cada venta.
- Nada se borra: se cancela, con auditoría.
- Captura mínima: el cliente captura poco, el sistema deriva el resto.

## Estructura
- `app.py` — servidor local (solo biblioteca estándar de Python) + interfaz.
- `sql/` — esquema v1 y migraciones (módulos, skins, pedidos).
- `docs/arquitectura.md` — diseño, fases y reglas.
- `docs/SEGUIMIENTO-CORRECCIONES.md` — correcciones y su estado; ninguna
  se cierra sin confirmación de Miguel.
- `tests/` — prueba de humo de los flujos principales.

## Ejecutar (desarrollo)
```bash
python app.py
# La base erp-tienda.db se crea/completa sola al arrancar
# (esquema v1 + migraciones v1.1, v1.2 y v1.3).
# abrir http://127.0.0.1:8765
```

## Roadmap
1. Núcleo tienda (ventas, inventario, compras, fiado, reportes) ✅ MVP
2. Cuentas por cobrar/pagar completas, caja y cortes
3. Planeación (ROP/EOQ/pronóstico), BOM/producción, calidad (Pareto, Cp/Cpk)
4. Instalador firmado, PIN/roles, respaldos cifrados, sincronización nube
5. Otros giros por alias y skins a la medida
