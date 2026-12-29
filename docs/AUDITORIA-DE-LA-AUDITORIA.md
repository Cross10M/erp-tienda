# Segunda auditoría (2026-12-28)

## Errores que la auditoría no detectó (corregidos)
1. `cargar()` escribía en `co-producto`, que no existe: se interrumpía y el resto de la interfaz no se pintaba.
2. El conteo físico descuadraba productos con varios lotes. Ahora aplica solo la diferencia (si el lote sin nombre no alcanza, puede quedar negativo).
3. "Volver" del historial de cliente llevaba a la pantalla de Consulta que se daba por retirada.
4. BOM y producción tenían tablas, pero ninguna función.

## Veredicto por punto
| # | Veredicto | Nota |
|---|---|---|
| 1 Explorador | De acuerdo | Dejarlo solo como acceso técnico |
| 2 Reportes | De acuerdo, con cuidado | Antes mover los reportes únicos; "mayor tiempo en inventario" en realidad ordena por ventas de 30 días (verificar) |
| 3 CRM / Consulta | Incompleto | Solo salió del menú; la pantalla sigue existiendo |
| 4 Altas | De acuerdo | Un formulario por entidad |
| 5 Cobranza | De acuerdo | Un solo nombre: Pagos por cobrar |
| 6 Inventario | Parcial | Unificar vistas; Ingreso es captura, no vista |
| 7 Estadísticas | De acuerdo | Tablero solo con KPI del día |
| 8 Cotizar | De acuerdo | Botón dentro del punto de venta |
| 9 Actividades | Parcial | Conservar apertura/cierre de caja y caducidades |
| 10 Factura | De acuerdo | Apagar por configuración, sin borrar |
| MRP "conservar" | Impreciso | Es punto de reorden; no calcula materiales desde las recetas |
| Muda de captura | No verificable | No lista campos; no quitar los del alta de cliente que Miguel pidió |

## Definición del ERP: POS + CRM + MRP para una persona
| Proveedor | Entrada | Proceso | Salida | Cliente |
|---|---|---|---|---|
| Proveedor | Orden de compra | Recepción | Existencias | Almacén |
| Almacén | Materiales + receta | Producción | Producto terminado | Punto de venta |
| Punto de venta / pedido | Producto | Venta (FEFO) | Ticket, caja o fiado | Cliente |
| Ventas | Historial | CRM y reorden | Qué ofrecer y qué pedir | Dueño |

Según el producto: reventa (comprar y vender), perecedero (además lote y caducidad), fabricado (además BOM y producción).

## Siguiente paso propuesto
MRP real: demanda (pedidos + mínimo) menos existencias, explotada por receta, para sugerir qué producir y comprar.

## Límites de BOM en esta versión
Un almacén; el producto terminado entra sin lote ni caducidad; el costo calculado se muestra y se guarda en el movimiento, sin cambiar el costo del producto.
