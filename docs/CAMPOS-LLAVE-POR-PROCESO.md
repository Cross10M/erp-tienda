# Campos llave vs complementarios — entradas y salidas por proceso

Regla: **llave** = identifica y no se teclea (folio automático o código
escaneado). **Obligatorio** = sin eso el proceso no debe guardar.
**Complementario** = enriquece, se puede completar después.
**Automático** = lo calcula el sistema, nunca se captura.

| Proceso | Llave (automática) | Obligatorio capturar | Complementario | Automático (salida) |
|---|---|---|---|---|
| Cliente | CLI-#### | Nombre | Teléfono, correo, RFC, dirección fiscal, límite crédito | Saldo fiado, historial |
| Proveedor | PROV-#### | Nombre/razón social | Contacto, teléfono, correo, RFC, dirección, días crédito, opinión/calificación, PDF respaldo | Cuentas por pagar, historial compras |
| Producto | NP-###### (número de parte) | Nombre, precio venta, costo compra, proveedor principal | Código barras, concepto genérico, proveedores alternos con su precio, lead time por producto/proveedor | Margen $, margen %, existencia, ROP/EOQ |
| Localidad | LOC-## | Nombre | — | Existencia por localidad |
| Venta POS | Folio venta | Productos escaneados, forma de pago | Cliente frecuente o genérico | Total, cambio, salida inventario, movimiento |
| Venta factura | FAC-#### | RFC, razón social | Dirección fiscal, correo | Estado pendiente de timbrar |
| Pedido | Folio pedido | Cliente, productos, cantidad | Fecha promesa, notas | Total, conversión a venta |
| Orden compra | OC-#### | Proveedor, producto, cantidad, costo | Fecha promesa | Total, recepción, cuenta por pagar |
| Recepción | OC-#### | Confirmar mercancía | Diferencias | Entrada inventario, movimiento, por pagar |
| Conteo | NP-###### | Existencia real, PIN gerente, motivo | — | Existencia sistema, discrepancia, ajuste auditado |
| Fiado/abono | CLI-#### | Monto abono | Forma de pago | Saldo, estado pagado |

Lead time: vive en el **producto/proveedor** (cada número de parte tarda
distinto según quién lo surte), no en el proveedor en general.
Concepto genérico: agrupa equivalentes (Leche Lala y Leche San Juan son
distintos NP, mismo concepto "Leche") para comparar precios de compra.
Toda alta debe tener su edición y su baja lógica (activo/inactivo);
nada se borra físicamente.
