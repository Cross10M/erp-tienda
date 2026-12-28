// Única responsabilidad: filtrar y ordenar cualquier tabla (estilo Excel).
(()=>{
const estado=new Map();
const dlg=document.body.appendChild(document.createElement('dialog'));
const texto=(tr,i)=>(tr.cells[i]?.textContent||'').trim();
const filasDe=t=>[...t.rows].slice(1);
const clave=t=>(t.closest('[id]')?.id||'')+'|'+[...t.rows[0].cells].map(c=>c.textContent.replace(' ▾','')).join();
function aplicar(t){const s=estado.get(clave(t));if(!s)return;
 if(s.orden){const [i,d]=s.orden,f=filasDe(t);
  const o=[...f].sort((a,b)=>d*texto(a,i).localeCompare(texto(b,i),'es',{numeric:true}));
  if(o.some((x,n)=>x!==f[n]))t.tBodies[0].append(...o)}
 filasDe(t).forEach(tr=>tr.hidden=Object.entries(s.filtros).some(([i,v])=>!v.has(texto(tr,+i))))}
function abrir(t,i){const k=clave(t),s=estado.get(k)||{filtros:{},orden:null};estado.set(k,s);
 dlg.innerHTML='<button data-o="1">A→Z / menor</button> <button data-o="-1">Z→A / mayor</button>'+
  '<p><input type="search" placeholder="Buscar"></p><label><input type="checkbox" checked class="todo"> (Seleccionar visibles)</label>'+
  '<div style="max-height:40vh;overflow:auto"></div><button class="ok">Aceptar</button> <button class="limpiar">Quitar filtro</button> <button class="x">Cancelar</button>';
 const lista=dlg.querySelector('div');
 [...new Set(filasDe(t).map(tr=>texto(tr,i)))].sort((a,b)=>a.localeCompare(b,'es',{numeric:true})).forEach(v=>{
  const l=document.createElement('label'),c=document.createElement('input');l.style.display='block';
  c.type='checkbox';c.value=v;c.checked=!s.filtros[i]||s.filtros[i].has(v);l.append(c,' '+(v||'(Vacías)'));lista.append(l)});
 const marcas=()=>[...lista.querySelectorAll('input')];
 dlg.querySelector('[type=search]').oninput=e=>marcas().forEach(c=>{
  const ve=c.value.toLowerCase().includes(e.target.value.toLowerCase());c.parentNode.hidden=!ve;c.checked=ve});
 dlg.querySelector('.todo').onchange=e=>marcas().forEach(c=>{if(!c.parentNode.hidden)c.checked=e.target.checked});
 const cerrar=()=>{dlg.close();aplicar(t)};
 dlg.querySelectorAll('[data-o]').forEach(b=>b.onclick=()=>{s.orden=[i,+b.dataset.o];cerrar()});
 dlg.querySelector('.ok').onclick=()=>{const m=marcas(),si=m.filter(c=>c.checked);
  if(si.length===m.length)delete s.filtros[i];else s.filtros[i]=new Set(si.map(c=>c.value));cerrar()};
 dlg.querySelector('.limpiar').onclick=()=>{delete s.filtros[i];filasDe(t).forEach(tr=>tr.hidden=false);cerrar()};
 dlg.querySelector('.x').onclick=()=>dlg.close();dlg.showModal()}
function preparar(){document.querySelectorAll('main table:not([data-excel])').forEach(t=>{
 if(!t.rows[0]?.querySelector('th'))return;t.dataset.excel=1;
 [...t.rows[0].cells].forEach((th,i)=>{th.append(' ▾');th.style.cursor='pointer';th.onclick=()=>abrir(t,i)});aplicar(t)})}
new MutationObserver(preparar).observe(document.querySelector('main'),{childList:true,subtree:true});preparar();
})();
