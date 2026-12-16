# Arquitectura ERP — buenas prácticas aplicadas (SAP / Odoo / Dynamics)

## ¿29 tablas implican 29 interfaces? No.
Los ERP grandes no hacen una pantalla por tabla. Agrupan por **proceso** y
reutilizan pocos patrones de pantalla (en SAP Fiori se llaman *floorplans*):

| Patrón | Para qué | En nuestro ERP |
|---|---|---|
| Overview / Launchpad | Entrada por rol, tarjetas y menú | Menú principal por módulos |
| List Report | Buscar, filtrar y actuar sobre muchos registros | Productos, Clientes, Proveedores, Pedidos, Compras |
| Object Page | Todo sobre UN registro: datos, detalle, documentos relacionados | Ficha de producto/cliente/pedido (siguiente paso) |
| Worklist | Pendientes que requieren acción | Alertas de reorden, fiado vencido, órdenes por recibir |
| Analytical | KPI con detalle detrás | Reportes |
| Transaccional especial | Flujo único que no cabe en lista/detalle | Punto de venta (Vender) |

Regla: pantalla nueva solo si hay un proceso nuevo. Tabla nueva casi nunca
significa pantalla nueva; significa un campo, una sección o un documento
relacionado dentro de un patrón existente.

## Los 5 tipos de datos (no mezclarlos)
1. **Configuración** — cómo se comporta el sistema: módulos activos, skin,
   variables g_*, numeración. Pocos registros, cambia rara vez.
2. **Referencia** — valores permitidos: unidades de medida, categorías,
   formas de pago.
3. **Datos maestros** — lo que se reutiliza en todo: productos, clientes,
   proveedores, BOM. Una sola versión verdadera; un maestro duplicado
   contamina cientos de documentos.
4. **Transaccional / documentos** — eventos con fecha y monto: pedidos,
   ventas, compras, pagos, movimientos. Encabezado + detalle, con estado
   (pendiente → convertido/recibido → cancelado) y flujo documental:
   pedido → venta → pago; orden de compra → recepción → cuenta por pagar.
5. **Histórico / foto** — cómo estaba algo en una fecha: foto de precio y
   costo en la venta, auditoría, saldos de cierre.

## Reglas de diseño que evitan los errores comunes
- **Una fuente de verdad por dato** y un dueño por dominio.
- **Documentos con estado**, nunca editar un documento ya posteado: se
  cancela o se reversa con documento contrario.
- **Movimientos como libro mayor**: el saldo se deriva, no se teclea.
- **Validación en el servidor**, no solo en la pantalla; la pantalla puede
  fallar, la base no debe aceptar basura (FK, CHECK, transacciones).
- **Idempotencia y folios** controlados por el sistema, no por el usuario.
- **Errores visibles y accionables**: nada de pantallas en blanco mudas.
- **Consistencia de nombres** entre base, API y pantalla (el bug
  ventas/vender fue exactamente esto): una convención y pruebas que la
  verifiquen.
- **Componentes uniformes**: un solo tamaño de botón principal, uno chico,
  una sola forma de formulario; la estética (skin) cambia colores y
  ambiente, nunca la estructura ni los tamaños.
- **Pruebas de humo** de los flujos que mueven dinero/inventario en cada
  versión, antes de entregar.
- **Migraciones versionadas e idempotentes**: la base vieja se completa
  sola al arrancar; ningún cliente se queda bloqueado por actualizar.

## Mapa de nuestras tablas a pantallas
- Maestros: productos→Inventario, clientes→Clientes/Fiado,
  proveedores→Proveedores/Compras, categorias/unidades→Configuración.
- Documentos: ventas+detalle+pagos→Vender, pedidos+detalle→Pedidos,
  compras+detalle→Compras, cuentas por cobrar/pagar+abonos→Fiado/Compras.
- Libro mayor: movimientos_inventario (sin pantalla propia; se ve como
  historial dentro de Inventario/Datos).
- Configuración: negocios, configuracion, alias, modulos, skins, etiquetas.
- Fase 3: bom, ordenes_produccion, estaciones, defectos, mediciones →
  módulos Producción/Calidad cuando se activen.
- Auditoría: auditoria_log → vista Datos/Tablas.
