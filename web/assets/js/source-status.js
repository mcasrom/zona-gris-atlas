(function(){
  var body=document.getElementById('source-status-body');
  if(!body) return;
  fetch('assets/data/source_status.json',{cache:'no-store'}).then(function(r){return r.json()}).then(function(d){
    var esc=function(v){return String(v==null?'':v).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})};
    var fmt=function(v){return v?esc(String(v).slice(0,10)):'—'};
    body.innerHTML=(d.sources||[]).map(function(s){
      var state=s.ok===true?'OK':(s.ok===false?'Caída':'Sin sonda');
      var cls=s.ok===true?'ok':(s.ok===false?'warn':'muted');
      return '<tr><td><b>'+esc(s.name)+'</b><br><span class="muted">'+esc(s.id)+'</span></td>'+
        '<td><span class="badge '+cls+'">'+state+'</span></td>'+
        '<td>'+esc(s.count||0)+'</td><td>'+fmt(s.last_document)+'</td><td>'+fmt(s.last_ok)+'</td>'+
        '<td>'+esc(s.error||'—')+'</td></tr>';
    }).join('');
    var note=document.getElementById('source-status-note');
    if(note) note.textContent='Foto: '+(d.generated_at||'—')+' · capa primaria: '+(d.primary_generated_at||'—');
  }).catch(function(){body.innerHTML='<tr><td colspan="6">No se pudo cargar el estado de fuentes.</td></tr>'});
})();
