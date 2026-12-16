# Auditoría de estructura del ERP — de menos a más

## Diagnóstico (qué se cayó desde v0.6)
Se agregaron pantallas más rápido que definiciones de proceso: cada versión sumó
funciones sin cerrar la anterior, y la interfaz empezó a mandar sobre la estructura.
La base de datos, en cambio, se mantuvo sana: documentos con encabezado y detalle,
movimientos como fuente de verdad, dinero en centavos, llaves y folios separados.

## Regla de reconstrucción
Un módulo a la vez, cerrado y probado como cliente antes del siguiente:
1. Entrada de productos / Ventas (esta versión)
2. Almacén
3. Compras
4. Proveedores

## Módulo 1 — Entrada de productos (definición de Miguel, 2026-12-15)
- Entrada: cantidad + código de barras o NP de la tienda.
- Pantalla: renglones, suma de productos, precio total.
- Cobro: efectivo (tarjeta pospuesta, visible pero deshabilitada).
- Cierre: mensaje de gracias y pantalla refrescada para el siguiente cliente.
- Interpretación: el código se resuelve contra productos de la tienda; si solo
  está en el catálogo precargado (17,305 códigos), se informa y se pide alta con
  precio y costo, que es lo único que el catálogo no conoce.
- Datos que nutren al ERP sin captura extra: folio, fecha, renglones con precio
  y costo foto, salida de inventario, pago en efectivo. De ahí salen margen,
  rotación y corte de caja sin pedirle nada más al cajero.

## Catálogo de códigos
17,305 productos de México (Open Food Facts, ODbL) en catalogo_codigos,
fusionados al arrancar sin pisar la base del local. Listo para prueba piloto:
escanear, identificar, dar de alta una vez con precio/costo, vender siempre.
