// Pantalla de recetas y producción.
(()=>{
let partes=[];
document.querySelector('main').insertAdjacentHTML('beforeend',`<section id="pantalla-produccion" class="oculto">
<button class="volver" onclick="volverAtras()">◀ Volver</button><div class="panel"><h2>Producción · Recetas (BOM)</h2>
<p>Primero da de alta el SKU del producto terminado y de cada material.</p>
<div class="form"><label>Producto terminado<select id="bom-producto"></select></label>
<label>Material<select id="bom-material"></select></label><label>Cantidad por unidad<input id="bom-cant" type="number" min="0" step="any"></label>
<button class="grande sec" id="bom-agregar">Agregar material</button><p id="bom-partes"></p>
<button class="grande" id="bom-guardar">Guardar receta</button></div>
<div class="form"><label>Receta<select id="bom-receta"></select></label><label>Unidades a producir<input id="bom-producir-cant" type="number" min="0" step="any" value="1"></label>
<button class="grande" id="bom-producir">Producir</button></div><div id="bom-tabla" style="overflow-x:auto"></div></div></section>`);
const opciones=(id,filas,campo)=>{const s=$(id),v=s.value;s.innerHTML=filas.map(f=>`<option value="${f.id}">${esc(f[campo])}</option>`).join('');if(v)s.value=v};
const verPartes=()=>$('bom-partes').textContent=partes.map(p=>p.cantidad+' × '+p.nombre).join(', ')||'Sin materiales';
async function abrir(){ir('produccion');verPartes();
 const r=await(await fetch('/api/bom')).json();
 opciones('bom-producto',E.productos,'nombre');opciones('bom-material',E.productos,'nombre');opciones('bom-receta',r,'producto');
 tablaExcel('bom-tabla',r,[['producto','Producto'],['componentes','Materiales por unidad'],['costo_centavos','Costo unitario centavos'],['alcanza_para','Alcanza para']])}
$('bom-producto').onchange=()=>{partes=[];verPartes()};
$('bom-agregar').onclick=()=>{const id=+val('bom-material'),cantidad=+val('bom-cant');if(!(cantidad>0))return toast('Escribe la cantidad');
 partes=partes.filter(p=>p.componente_id!==id).concat({componente_id:id,cantidad,nombre:E.productos.find(p=>p.id===id).nombre});verPartes()};
$('bom-guardar').onclick=async()=>{const r=await post('/api/bom/receta',{producto_id:+val('bom-producto'),componentes:partes},'Receta guardada');if(r&&!r.error){partes=[];abrir()}};
$('bom-producir').onclick=async()=>{const r=await post('/api/bom/producir',{bom_id:+val('bom-receta'),cantidad:val('bom-producir-cant')},'Producción registrada');if(r&&!r.error)abrir()};
SECCIONES.inventario.grupos[0][1].push(['Producción y recetas (BOM)',abrir]);
})();
