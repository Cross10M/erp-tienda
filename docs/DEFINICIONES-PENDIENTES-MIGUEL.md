# Definiciones que necesito de Miguel para adelantar sin adivinar

Responde con el número y tu elección. Si no tienes opinión, di "tu recomendación"
y aplico la marcada con ★.

## Bloque A — Operación diaria (desbloquea Fase 2)
1. **Caja**: ¿corte por turno o por día? ★ Por día, con apertura de fondo.
   ¿Fondo inicial típico en una tienda? ¿Quién puede cerrar caja?
2. **PIN y roles**: departamentos ya existen (Administración, Ventas,
   Almacén, Compras). ¿PIN por usuario o por departamento? ★ Por usuario.
   ¿Qué PIN de gerente quieres en vez del [PIN de prueba anterior] de prueba? (dímelo en persona
   en el chat y lo cambio; no lo subas a GitHub)
3. **Ticket**: ¿impresora térmica 58/80 mm, o ticket en pantalla/PDF por
   ahora? ★ PDF/pantalla hasta tener tienda piloto.
4. **Báscula y lector**: ¿el abarrotero piloto tiene lector de códigos?
   ¿Báscula que se conecte o peso manual como ahora? ★ Manual por ahora.

## Bloque B — Datos y migración
5. **Base de datos**: hoy el ERP YA está conectado a la base SQL (SQLite)
   con todas sus relaciones y llaves; no hay dos bases separadas. Lo que
   falta definir: ¿respaldos automáticos diarios en la misma computadora
   + copia en USB/nube? ★ Diario local + semanal fuera.
6. **Importación**: ¿tus clientes traerán productos en Excel? ¿Te preparo
   plantilla de importación con NP, nombre, precio, costo, existencia? ★ Sí.
7. **Datos de prueba**: ¿los 100 productos/30 clientes/30 proveedores se
   quedan como demo o se borran al entregar a un cliente real? ★ Demo
   separable, cliente real empieza limpio.

## Bloque C — Negocio
8. **Precio**: referencia anterior $299–$599 MXN/mes. ¿Instalación única +
   mensualidad, o solo mensualidad? ¿Qué incluye cada plan?
9. **Tienda piloto**: ¿ya tienes candidata en Valle de los Molinos u otra
   colonia? ¿Qué giro exacto y cuántas personas lo usarían?
10. **Factura**: timbrado requiere PAC y datos fiscales del negocio.
    ¿Lo dejamos en "solicitar factura" hasta tener cliente que lo pida? ★ Sí.
11. **Métricas**: de las actuales (ventas hoy/semana, por cobrar/pagar,
    productos, pedidos), ¿cuáles dejas fijas y cuáles sobran?

## Bloque D — Interfaz (prioridad baja, pero define dirección)
12. **Botones**: ¿tamaño actual o más grandes para dedos en pantalla
    táctil? ¿Menú de 5 módulos se queda?
13. **Skin estándar**: Valle Olmeca se queda; ¿la segunda skin a vender
    sería clásica clara o mercado?
14. **Nombre del producto**: ¿"ERP Tienda" es nombre comercial o buscamos
    marca? Esto conecta con el nombre verdadero a mitad del proyecto.

## Lo que yo adelanto sin tu respuesta
- Caja y cortes, respaldos automáticos, importación Excel, edición
  completa de maestros, reportes con gráfica, prueba de humo ampliada.
- Nada de esto se cierra sin tu validación en el seguimiento.
