# Diseño ERP Tienda v1 — de la libreta a digital, escalable por fases

**Objetivo:** que una tienda lleve su gestión sin libreta, con clientes de 30+ años y casi nulo conocimiento de computación, y que el sistema crezca por módulos sin rehacer la base.
**Archivo compañero:** `esquema-erp-tienda-v1.sql` (probado: crea 29 tablas, sin errores de llaves, con datos de ejemplo y vistas de reporte funcionando).

---

## 1. La decisión de arquitectura (y por qué)

**Local primero, nube después.**

- La tienda opera **sin internet**: los datos viven en una base **SQLite** en la computadora de la tienda (un solo archivo, rapidísimo en equipos modestos, cero costo de servidor).
- La interfaz se sirve como **página web local / PWA**: se abre en el navegador de la PC, una tablet o el celular del dueño dentro de la tienda. Botones grandes, español simple, lector de código de barras.
- Cuando el negocio crezca: **sincronización a la nube (PostgreSQL)** para respaldo, ver ventas desde casa y varias sucursales. El esquema ya está preparado para eso (ver §3), por eso no hay que rehacerlo.

Por qué no empezar directo en la nube: si se cae el internet, la tienda no puede dejar de vender. Y por qué no una app de escritorio clásica: actualizarla en cada cliente es un dolor; la web local se actualiza sola.

Sobre Windows 7/XP: el sistema puede *correr* en equipos viejos dentro de la red local, pero esos equipos **no deben conectarse a internet** (ya no reciben parches de seguridad). La sincronización a la nube se hace desde un equipo actualizado. Ligero sí; inseguro no.

## 2. Crecimiento escalable por fases (como lo planteaste)

| Fase | Módulo | Tablas que se activan | Qué gana la tienda |
|---|---|---|---|
| 1 | Núcleo tienda | negocios, configuracion, usuarios, productos, proveedores, clientes, inventario, movimientos_inventario, ventas, compras, pagos | Dejar la libreta: vender, saber qué hay, qué se debe pedir |
| 2 | Dinero | cuentas_por_cobrar, cuentas_por_pagar, abonos | Fiado controlado, pagos a proveedor con vencimientos |
| 3 | Planeación y producción | parametros_producto, bom_*, ordenes_produccion, estaciones, defectos, mediciones | ROP/EOQ automáticos, recetas (BOM), OEE, Pareto, Cp/Cpk |
| 4 | Nube y multi-sucursal | sincronización, respaldos cifrados | Ver la tienda desde casa, segunda sucursal |
| 5 | Otros giros | alias_entidades + módulos por giro | Farmacia (lote/caducidad), restaurante (recetas), consultorio (citas) |

La clave de la escalabilidad no es tener muchas tablas: es que **las fases 2–5 no obligan a cambiar la fase 1**. Por eso el esquema completo ya existe desde hoy, aunque la pantalla solo muestre la fase 1.

## 3. Reglas de diseño que hacen sólida la base

1. **`negocio_id` en toda tabla operativa.** Hoy hay una tienda; mañana, cien clientes en la misma base sin mezclarse.
2. **`uuid` en cada fila**, además del ID numérico. Al sincronizar con la nube, dos tiendas nunca chocan por tener el mismo ID.
3. **`movimientos_inventario` es la verdad; `inventario` es el saldo rápido.** Cada entrada/salida queda registrada con tipo, motivo y usuario. Si un saldo se descuadra, se recalcula desde los movimientos. Esto es exactamente lo contrario a la base que auditaste en Corrcraft.
4. **Dinero en centavos (enteros).** $25.50 se guarda como `2550`. Los flotantes pierden centavos; los enteros no.
5. **Foto de precio y costo en cada venta.** Si mañana sube el precio del arroz, el margen de las ventas de ayer no cambia. Sin esto, ningún reporte histórico es confiable.
6. **Nada se borra.** Producto inactivo, venta cancelada. Borrar destruye la historia y la auditoría.
7. **Llaves foráneas + restricciones CHECK.** La base misma rechaza una venta sin producto o una cantidad negativa, aunque la pantalla tenga un error.
8. **Configuración y alias en tablas, no en código.** Las variables `g_*` de tu Excel viven en `configuracion`; los nombres por giro, en `alias_entidades`.

## 4. Coincidencia con tu Excel de fórmulas

| Excel | Base de datos | Reporte |
|---|---|---|
| `g_nivel_servicio`, `g_lead_time_dias`, `g_alpha`, `g_margen_objetivo`… | `configuracion` (misma clave) | Parámetros por negocio |
| Demanda diaria, σ, lead time, costo orden/mantener | `parametros_producto` | Vista `v_planeacion_producto`: stock de seguridad, ROP, EOQ |
| Inventario actual | `inventario` + `movimientos_inventario` | `v_inventario_actual`, `v_alertas_reorden` |
| Ventas / demanda histórica | `ventas`, `venta_detalle` | `v_ventas_diarias` (de aquí salen demanda y σ reales) |
| Margen | foto de costo/precio en `venta_detalle` | `v_margen_producto` |
| Pareto de defectos | `defectos` | `v_pareto_defectos` |
| Cp/Cpk, histograma | `mediciones` (dato crudo, nunca solo el promedio) | Se calcula al reportar |
| OEE, takt | `ordenes_produccion`, `estaciones.ciclo_seg` | Por turno/máquina |
| Cuentas vencidas | `cuentas_por_cobrar/pagar` | `v_cuentas_vencidas` |

Con el tiempo, `demanda_diaria` y `sigma_demanda_diaria` dejan de capturarse a mano: se calculan solos desde `v_ventas_diarias`. Ahí tu estadística empieza a alimentarse de datos reales y de calidad, que es lo que hoy te falta para modelar.

## 5. Ciberseguridad (proporcional, sin paranoia)

- **PIN/contraseña con hash** (Argon2/bcrypt), nunca en texto plano. La tabla guarda `pin_hash`.
- **Roles**: dueño ve todo; cajero vende pero no cambia costos ni borra; almacenista mueve inventario. Cada quien ve solo lo que necesita.
- **Auditoría**: `auditoria_log` registra quién hizo qué. En una tienda, esto resuelve el 90% de los "yo no fui".
- **Respaldos 3-2-1**: copia automática diaria en la PC, otra en USB/nube cifrada. Un respaldo que nunca se ha probado restaurar no es respaldo: se prueba.
- **Actualizaciones** del sistema sin que el cliente toque nada (ventaja de la web local).
- **Datos del cliente son del cliente**: exportables a Excel/CSV cuando quiera. Confianza = retención.

## 6. Facilidad para clientes 30+ con poca computación

- Pantalla principal con **4 botones grandes**: Vender, Inventario, Compras, Fiado. Nada más al principio.
- **Lector de código de barras** desde el día uno: vender es escanear, no teclear.
- Lenguaje de la tienda, no de sistemas: "¿Cuánto hay?", "Se está acabando", "Te deben", "Debes". Nunca "SKU", "stock" ni "módulo" en pantalla (para eso son los alias).
- **Deshacer** en vez de mensajes de error. Confirmar solo lo irreversible.
- Funciona sin internet y con luz que se va: al volver, todo sigue ahí (SQLite).
- Capacitación en la tienda, con su mercancía real, en sesiones cortas. La migración se hace *con* el dueño, no *para* el dueño.

## 7. Migración de la libreta (el momento delicado)

1. **Catálogo**: se captura/importa desde Excel la lista de productos con precio y costo. Empezar con los 100 que más venden, no con todo.
2. **Conteo físico inicial**: se registra como movimiento tipo `apertura` con motivo "conteo inicial". Ese día la libreta y el sistema coinciden.
3. **Fiado**: saldos de la libreta entran como `cuentas_por_cobrar` con su cliente.
4. **Semana en paralelo**: libreta y sistema a la vez, comparando al cierre. Cuando coinciden 3 días seguidos, la libreta se jubila.
5. Proveedores y costos se completan sobre la marcha, al ritmo de las compras reales.

## 8. Herramientas para ti (con tu computadora nueva)

| Para qué | Herramienta | Costo |
|---|---|---|
| Ver/editar la base y probar consultas | **DB Browser for SQLite** (simple) o **DBeaver** (más completo) | Gratis |
| Escribir código y SQL | **VS Code** | Gratis |
| Versionar y respaldar tu trabajo | **Git + GitHub** (repo privado) | Gratis |
| Diagramar tablas | dbdiagram.io o drawDB | Gratis |
| Prototipo de pantallas | Figma o papel primero | Gratis |

Pásame los enlaces de GitHub que viste y los revisamos juntos: qué se puede aprovechar, qué licencia tienen y qué no conviene meter.

## 9. Cómo empezamos (siguiente paso concreto)

1. Instalas DB Browser for SQLite y abres una base creada con `esquema-erp-tienda-v1.sql`. Recorres las tablas y las vistas con los datos de ejemplo.
2. Me dices tu sistema operativo y si ya programas en algo (o partimos de cero, sin problema).
3. Diseñamos las **4 pantallas** de la fase 1 en papel/Figma, pensando en la dueña de tienda, no en nosotros.
4. Prototipo mínimo: vender un producto escaneando, que baje inventario y quede el movimiento. Eso ya es un ERP en miniatura funcionando.

Lo que **no** hacemos todavía: facturación CFDI, nómina, contabilidad completa, app móvil nativa. Todo eso llega por fases, sobre esta misma base.
