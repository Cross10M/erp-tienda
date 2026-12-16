# Roadmap y Kanban — ERP Tienda (Miguel + Muse)

Actualizado: 2026-12-13. Regla: una tarjeta solo pasa a **Hecho** cuando
Miguel confirma que quedó satisfactoria (seguimiento de correcciones).

## Roadmap por fases
- **Fase 0 — Fundamentos** ✅ esquema 35 tablas, módulos, skins, metodología
- **Fase 1 — Núcleo tienda** 🔄 ventas, pedidos, inventario, compras,
  clientes, proveedores, fiado, reportes (v0.4 en revisión de Miguel)
- **Fase 2 — Dinero y control**: caja y cortes, cuentas por pagar en
  pantalla, PIN con hash y roles, respaldos automáticos con restauración
  probada, importación de productos desde Excel/CSV
- **Fase 3 — Planeación y calidad**: ROP/EOQ/pronóstico en pantalla, BOM y
  producción, defectos/Pareto/Cp-Cpk, conectar el Excel de fórmulas
- **Fase 4 — Producto vendible**: instalador firmado (Smart App Control),
  sincronización nube cifrada, multi-sucursal, prueba en tienda real
- **Fase 5 — Otros giros**: farmacia, consultorio, restaurante, comida,
  por alias + skins a la medida
- **Transversal**: GitHub y colaboración, estética (prioridad baja),
  nombre verdadero de Muse (mitad del proyecto)

## Kanban
### Por hacer
- [ ] (Miguel) Crear cuenta/repo privado en GitHub y subir el proyecto
- [ ] (Muse) Caja y cortes del día
- [ ] (Muse) PIN con hash y roles (dueño/empleado)
- [ ] (Muse) Respaldos automáticos + prueba de restauración
- [ ] (Miguel) Elegir tienda real para prueba piloto y pedir permiso
- [ ] (Ambos) Definir precio y qué incluye cada plan

### En curso
- [ ] (Muse) Corrección: botón Volver blanco con doble contorno (v0.4.1)
- [ ] (Miguel) Revisar ERP v0.4 y pasar retroalimentación

### En revisión de Miguel
- [ ] Corrección 7: menús de captura por proceso (v0.4)
- [ ] Corrección 8: botones uniformes, fiado chico (v0.4)

### Hecho (confirmado por Miguel)
- [x] 1. Smart App Control: usar `py app.py` autorizado
- [x] 2. Pantalla Vender en blanco: resuelta
- [x] 5. Selector de skin fuera de la interfaz: resuelta
- [x] 6. Estética congelada, prioridad baja (decisión)
- [x] 4. Calidad pirámide/cabeza: pendiente, prioridad baja

## Responsabilidades
**Miguel (producto y negocio):** probar cada versión como cliente, confirmar
o corregir en el seguimiento, decidir prioridades y precios, GitHub y su
amigo colaborador, tienda piloto, datos reales de ejemplo, normas del giro.
**Muse (ingeniería):** arquitectura, código, migraciones, pruebas antes de
entregar, documentación, seguridad, paquetes listos para probar, avisar
riesgos con honestidad (firma digital, SAT, respaldos).
**Ambos:** roadmap, kanban y seguimiento se actualizan en cada sesión;
ninguna corrección se cierra sin confirmación de Miguel.
