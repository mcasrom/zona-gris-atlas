(function () {
  "use strict";
  function esc(value) { return String(value == null ? "—" : value); }
  fetch("assets/data/relations.json").then(function (r) {
    if (!r.ok) throw new Error("HTTP " + r.status);
    return r.json();
  }).then(function (data) {
    var counts = data.counts || {};
    document.getElementById("relations-summary").textContent =
      counts.groups + " grupos · " + counts.events + " eventos · " + counts.documental + " relaciones documentales";
    var wrap = document.getElementById("relations-list");
    var table = document.createElement("table");
    table.className = "incident-table";
    table.innerHTML = "<caption class='muted small'>Relaciones explícitas o agrupaciones descriptivas; no son prueba de coordinación.</caption><thead><tr><th>Tipo</th><th>Grupo</th><th>Eventos</th><th>Límite</th></tr></thead><tbody></tbody>";
    var body = table.querySelector("tbody");
    (data.groups || []).forEach(function (group) {
      var tr = document.createElement("tr");
      var type = document.createElement("td"); type.textContent = group.type;
      var label = document.createElement("td"); label.innerHTML = "<strong>" + esc(group.label) + "</strong>";
      var events = document.createElement("td");
      (group.events || []).forEach(function (event) {
        var p = document.createElement("div"); p.className = "muted small"; p.textContent = event.date + " · " + event.title; events.appendChild(p);
      });
      var limit = document.createElement("td"); limit.textContent = group.note || "—";
      tr.appendChild(type); tr.appendChild(label); tr.appendChild(events); tr.appendChild(limit); body.appendChild(tr);
    });
    wrap.replaceChildren(table);
  }).catch(function () {
    document.getElementById("relations-summary").textContent = "No se pudieron cargar las relaciones.";
    document.getElementById("relations-list").innerHTML = "<p class='muted'>Revisa los datos publicados.</p>";
  });
})();
