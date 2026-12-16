# Prompt master UI/UX ERP — consultar antes de desplegar CADA pantalla

Antes de entregar cualquier pantalla, Muse debe verificar y declarar:
1. **Proceso y campos**: ¿qué proceso es? Campos llave (automáticos),
   obligatorios, complementarios y automáticos según
   CAMPOS-LLAVE-POR-PROCESO.md. Si falta definir algo, preguntar a Miguel
   ANTES de construir, no después.
2. **Una acción principal por pantalla**, botones con separación mínima
   (gap 12px), tamaño uniforme, nunca encimados ni pegados.
3. **Estados del flujo**: botones deshabilitados hasta que el paso anterior
   se cumple (cobrar solo con cuenta y método elegido). Nada activo "por si".
4. **Navegación**: Volver al módulo + botón fijo "Menú principal" siempre
   visible. Nunca salir pantalla tras pantalla.
5. **Listas grandes**: nunca desplegar todo el catálogo; buscar/escanear,
   máximo 8-20 resultados, tabla filtrable y ordenable tipo Excel.
6. **Captura mínima, derivación máxima**: el usuario teclea números
   simples (ej. cliente 1001); el sistema resuelve folios y datos.
7. **Errores visibles y accionables**, inputs blancos legibles, consulta
   en gris bloqueado, obligatorios marcados con * y candado en servidor.
8. **Alta, edición, baja lógica y consulta** en todo maestro; estados
   abierto/pendiente/cerrado visibles en documentos.
9. **Refresco tras captura**: al guardar, la pantalla se actualiza sola.
10. **Prueba propia antes de entregar**: abrir cada entrada, flujo completo,
    base nueva y base anterior. Si algo falla, no se entrega.
11. **Variables que Miguel no consideró**: Muse las señala con propuesta
    y costo/beneficio antes de implementar (ej. timbrado PAC, PIN, precios).
