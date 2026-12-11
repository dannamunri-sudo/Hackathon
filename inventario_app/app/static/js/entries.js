/* entries.js – Módulo de ingresos SIGIRT
   Modelo: 1 ingreso = 1 nueva unidad física registrada. */
'use strict';
(function(){

const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

window.ingresosLoad = function(){
  document.getElementById('ing-fecha').value = new Date().toISOString().slice(0,10);
  document.getElementById('ing-stock-info').textContent = '';
  // Poblar categorías para el select de tipo
  const sel = document.getElementById('ing-categoria');
  if(sel) sel.innerHTML = '<option value="">Selecciona…</option>' +
    ['Equipo','Herramienta','Kit','Material','Consumible'].map(c=>`<option>${c}</option>`).join('');
};

window.ingGuardar = async function(){
  hideErr('ing-err');
  const nombre         = getVal('ing-nombre');
  const categoria      = getVal('ing-categoria');
  const ubicacion      = getVal('ing-ubicacion');
  const id_serie       = getVal('ing-id-serie');
  const id_dispositivo = getVal('ing-id-dispositivo');
  const fecha          = getVal('ing-fecha');
  const procedencia    = getVal('ing-procedencia');
  const responsable    = getVal('ing-responsable');
  const obs            = getVal('ing-obs');

  if(!nombre)       return showErr('ing-err','El nombre es obligatorio.');
  if(!categoria)    return showErr('ing-err','Selecciona una categoría.');
  if(!ubicacion)    return showErr('ing-err','Indica la ubicación.');
  if(!fecha)        return showErr('ing-err','La fecha es obligatoria.');
  if(!procedencia)  return showErr('ing-err','Indica la procedencia.');
  if(!responsable)  return showErr('ing-err','Indica el responsable.');
  if(id_dispositivo && !UUID_RE.test(id_dispositivo))
    return showErr('ing-err','El Id. de dispositivo debe tener formato UUID (xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx).');

  const ok = await confirmDialog(`¿Registrar ingreso de "${nombre}" en ${ubicacion}?`);
  if(!ok) return;

  const res = await API.post('/ingresos',{ nombre, categoria, ubicacion, id_serie, id_dispositivo, fecha, procedencia, responsable, obs });
  if(!res.ok) return showErr('ing-err', res.error||'Error al registrar.');

  const idGen = res.data?.elemento?.id_equipo || '';
  toast(`Ingreso registrado. ID asignado: ${idGen}`, 'success');
  document.getElementById('ing-form').reset();
  window.ingresosLoad();
  window.dashboardLoad?.();
};

document.addEventListener('DOMContentLoaded',()=>{
  // Poblar ubicaciones dinámicamente
  const selUb = document.getElementById('ing-ubicacion');
  if(selUb){
    const ubs = [...new Set(DEMO.elementos.map(e=>e.ubicacion))].sort();
    const base = ['608','609','Taller Redes','Centro Acopio'];
    const todas = [...new Set([...base,...ubs])];
    selUb.innerHTML = '<option value="">Selecciona…</option>'+todas.map(u=>`<option>${u}</option>`).join('');
  }
});

})();
