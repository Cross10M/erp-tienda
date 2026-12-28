# Auditoría de código y esquema (2026-12-28)

Alcance: revisión dirigida a navegación, tablas, Ventas/Clientes y puntos estructurales.
No es una lectura línea por línea de las 2,589 líneas de app.py.

## Corregido en esta entrega
| Causa | Corrección |
|---|---|
| `ir()` apilaba pantallas repetidas: "Volver" rebotaba o salía al inicio | La pila se recorta al regresar |
| Filtro solo de texto y no en todas las tablas | `tablas.js`: un solo componente para toda `<table>` |
| "Alta SKU/NP" abría todas las altas | Abre solo Producto |
| Submenú intermedio de Clientes | Eliminado; accesos directos desde Ventas |
| Segundo formulario de alta al pie de Fiado | Eliminado |
| "Órdenes pendientes" de Proveedores mostraba pedidos de clientes | Muestra órdenes de compra |

## Hallazgos pendientes (por prioridad)
1. **Responsabilidad única (UNIX / Clean Code):** app.py mezcla esquema, reglas, HTTP, HTML, CSS y JS. Separar en db, ventas, compras, clientes, servidor y estáticos.
2. **Dos fuentes de verdad del esquema:** el esquema embebido en base64 no es idéntico a sql/esquema-erp-tienda-v1.sql. Dejar solo los .sql.
3. **Errores silenciados:** hay bloques `except` genéricos (algunos con `pass`). Capturar excepciones concretas y registrarlas.
4. **Seguridad:** algunos nombres se insertan en HTML sin `esc()` (p. ej. pedidos y lista de proveedores).
5. **Código duplicado / muerto:** `post` se redefine sobre sí misma; el panel `alta-cliente` y `altaClienteTodo` ya no se usan; `#pantalla-clientes` fue retirada.
6. **Esquema:** `clientes.nombre` guarda el nombre completo además de los apellidos; `direccion` repite `direccion_fisica`; las columnas nuevas viven en migraciones y ALTER desde Python.
7. **Integridad:** el teléfono único se valida en Python; conviene un índice único parcial (revisar duplicados antes).
8. **Índices:** la base nueva tiene 46 tablas y 6 índices explícitos; medir consultas antes de agregar más.
9. **Clean Coder (disciplina):** ninguna corrección se cierra sin prueba automática y la aprobación de Miguel.

## Pruebas
- `python tests/smoke_test.py`: pasa.
- `python tests/ui_test.py`: pasa (navegación de Ventas y un filtro). Requiere Playwright, solo en la máquina de desarrollo.
