/* exits.js – Módulo de salidas SIGIRT
   Modelo: 1 salida = 1 unidad física dada de baja. */
'use strict';
(function(){

window.salidasLoad = function(){
  fillSelect('sal-elemento',
    DEMO.elementos.filter(e=>e.estado==='Disponible'),
    'id',
    e=>`[${e.id_equipo}] ${e.nombre}${e.id_serie ? ' · '+e.id_serie : ''} — ${e.ubicacion}`
  );
  document.getElementById('sal-fecha').value = new Date().toISOString().slice(0,10);
  document.getElementById('sal-stock').textContent = '';
};

window.salGuardar = async function(){
  hideErr('sal-err');
  const elemento_id = parseInt(getVal('sal-elemento'));
  const ficha       = getVal('sal-ficha');
  const finalidad   = getVal('sal-finalidad');
  const solicitante = getVal('sal-solicitante');
  const autoriza    = getVal('sal-autoriza');
  const entrega     = getVal('sal-entrega');
  const fecha       = getVal('sal-fecha');

  if(!elemento_id)  return showErr('sal-err','Selecciona un elemento.');
  if(!ficha)        return showErr('sal-err','Ingresa el número de ficha.');
  if(!finalidad)    return showErr('sal-err','Describe la finalidad.');
  if(!solicitante)  return showErr('sal-err','Ingresa el solicitante.');
  if(!autoriza)     return showErr('sal-err','Ingresa quien autoriza.');
  if(!entrega)      return showErr('sal-err','Ingresa quien entrega.');
  if(!fecha)        return showErr('sal-err','La fecha es obligatoria.');

  const el = DEMO.elementos.find(e=>e.id===elemento_id);
  const ok = await confirmDialog(`¿Registrar salida (baja) de "${el?.nombre}" [${el?.id_equipo}]?`);
  if(!ok) return;

  const res = await API.post('/salidas',{elemento_id,ficha,finalidad,solicitante,autoriza,entrega,fecha});
  if(!res.ok) return showErr('sal-err', res.error||'Error al registrar.');

  toast('Salida registrada. Elemento dado de baja.','success');
  document.getElementById('sal-form').reset();
  window.salidasLoad();
  window.dashboardLoad?.();
};

document.addEventListener('DOMContentLoaded',()=>{
  document.getElementById('sal-elemento')?.addEventListener('change', e=>{
    const el = DEMO.elementos.find(x=>x.id===parseInt(e.target.value));
    const info = document.getElementById('sal-stock');
    if(info) info.textContent = el
      ? `${el.nombre} · ${el.categoria} · ${el.ubicacion}${el.id_serie ? ' · Serie: '+el.id_serie : ''}`
      : '';
  });
});

})();
