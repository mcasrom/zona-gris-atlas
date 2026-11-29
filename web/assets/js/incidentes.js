(function () {
  "use strict";
  var API = "/api/atlas/incidentes";
  var PAGE_SIZE = 50;
  var state = { cursor: null, stack: [], total: 0, next: null, facets: false };

  function text(value) { return value == null || value === "" ? "—" : String(value); }
  function statusLabel(value) {
    if (value === "CONFIRMADO") return "Confirmado";
    if (value === "DOCUMENTADO") return "Documentado";
    return "Pendiente";
  }
  function statusClass(value) { return value === "PENDIENTE" ? "pending" : "documented"; }
  function attributionLabel(item) {
    var status = item.attribution && item.attribution.status;
    if (status === "official") return "Oficial";
    if (status === "claimed") return "Reivindicada";
    return "Por definir";
  }
  function zone(item) {
    return [item.place, item.country].filter(Boolean).join(" · ") || "No documentada";
  }
  function sourceCell(item) {
    var sources = item.sources || [];
    if (!sources.length) return "—";
    var a = document.createElement("a");
    a.href = sources[0].url;
    a.target = "_blank";
    a.rel = "noopener";
    a.textContent = sources.length === 1 ? "1 fuente" : sources.length + " fuentes";
    return a;
  }
  function row(item) {
    var tr = document.createElement("tr");
    tr.dataset.id = item.id;
    tr.className = "incident-row";
    tr.tabIndex = 0;
    tr.setAttribute("role", "button");
    tr.setAttribute("aria-expanded", "false");
    var cells = [item.id, item.event_date || "—", null, item.category_label || item.category || "—", zone(item), null, attributionLabel(item), null];
    cells.forEach(function (value, index) {
      var td = document.createElement("td");
      if (index === 2) {
        var strong = document.createElement("strong");
        strong.textContent = item.title || "—";
        td.appendChild(strong);
        if (item.description) {
          var p = document.createElement("p");
          p.className = "muted small";
          p.textContent = item.description;
          td.appendChild(p);
        }
      } else if (index === 5) {
        var span = document.createElement("span");
        span.className = "status-pill " + statusClass(item.verification_status);
        span.textContent = statusLabel(item.verification_status);
        td.appendChild(span);
      } else if (index === 7) {
        td.appendChild(sourceCell(item));
      } else {
        td.textContent = text(value);
      }
      tr.appendChild(td);
    });
    tr.addEventListener("click", function () { toggleDetail(tr); });
    tr.addEventListener("keydown", function (event) {
      if (event.key === "Enter" || event.key === " ") { event.preventDefault(); toggleDetail(tr); }
    });
    return tr;
  }
  function addBlock(parent, label, value) {
    if (!value) return;
    var wrap = document.createElement("div");
    wrap.className = "detail-block";
    var h = document.createElement("strong");
    h.textContent = label;
    var p = document.createElement("p");
    p.textContent = value;
    wrap.appendChild(h); wrap.appendChild(p); parent.appendChild(wrap);
  }
  function detailRow(item, owner) {
    var tr = document.createElement("tr");
    tr.className = "incident-detail";
    tr.hidden = true;
    var td = document.createElement("td");
    td.colSpan = 8;
    var wrap = document.createElement("div");
    wrap.className = "incident-detail-body";
    addBlock(wrap, "Qué ocurrió", item.description);
    addBlock(wrap, "Infraestructura", item.infrastructure);
    addBlock(wrap, "Consecuencias documentadas", item.consequences);
    if (item.gnss_type) addBlock(wrap, "Tipo GNSS", (item.gnss_label || item.gnss_type) + ". No implica autoría ni intensidad.");
    if (item.dependencies && item.dependencies.length) addBlock(wrap, "Dependencias potenciales", item.dependencies.join(" · ") + ". Análisis por categoría; no es un efecto observado.");
    addBlock(wrap, "Límites y lectura", item.observations);
    addBlock(wrap, "Atribución", (item.attribution && item.attribution.note) || "Sin atribución pública verificable.");
    var src = document.createElement("div");
    src.className = "detail-block";
    var sh = document.createElement("strong"); sh.textContent = "Fuentes"; src.appendChild(sh);
    (item.sources || []).forEach(function (source) {
      var a = document.createElement("a");
      a.href = source.url; a.target = "_blank"; a.rel = "noopener";
      a.textContent = source.title || source.url; a.className = "detail-source";
      src.appendChild(a);
    });
    wrap.appendChild(src);
    td.appendChild(wrap); tr.appendChild(td);
    return tr;
  }
  function toggleDetail(tr, owner) {
    var detail = tr.nextElementSibling;
    if (!detail || !detail.classList.contains("incident-detail")) return;
    var open = detail.hidden;
    detail.hidden = !open;
    tr.setAttribute("aria-expanded", open ? "true" : "false");
  }
  function params(cursor) {
    var p = new URLSearchParams();
    p.set("limit", String(PAGE_SIZE));
    var domain = document.getElementById("incident-domain").value;
    var status = document.getElementById("incident-status").value;
    var attribution = document.getElementById("incident-attribution").value;
    var days = document.getElementById("incident-date").value;
    var q = document.getElementById("incident-search").value.trim();
    if (domain !== "all") p.set("domain", domain);
    if (status !== "all") p.set("status", status);
    if (attribution !== "all") p.set("attribution", attribution);
    if (days !== "all") p.set("days", days);
    if (q) p.set("q", q);
    if (cursor) p.set("cursor", cursor);
    return p;
  }
  function downloadUrl() {
    var p = params(null);
    p.delete("limit");
    p.delete("cursor");
    return "/api/atlas/incidentes.csv?" + p.toString();
  }
  function fillDomains(domains) {
    if (state.facets || !domains) return;
    var node = document.getElementById("incident-domain");
    domains.forEach(function (pair) {
      var option = document.createElement("option");
      option.value = pair.id;
      option.textContent = pair.label;
      node.appendChild(option);
    });
    state.facets = true;
  }
  function render(data) {
    var items = data.items || [];
    var body = document.getElementById("incident-rows");
    body.replaceChildren();
    if (!items.length) {
      var tr = document.createElement("tr");
      var td = document.createElement("td");
      td.colSpan = 8; td.className = "muted"; td.textContent = "No hay incidentes con estos filtros.";
      tr.appendChild(td); body.appendChild(tr);
    } else {
      items.forEach(function (item) {
        var tr = row(item);
        body.appendChild(tr);
        body.appendChild(detailRow(item, tr));
      });
    }
    state.total = data.total || 0;
    state.next = data.next_cursor || null;
    var counts = data.counts || {};
    document.getElementById("incident-count").textContent = items.length;
    document.getElementById("incident-total").textContent = state.total;
    document.getElementById("incident-summary").textContent =
      items.length + " en esta página · " + state.total + " con los filtros · " +
      (counts.documented || 0) + " documentados · " + (counts.pending || 0) +
      " pendientes · " + (counts.confirmed || 0) + " confirmados · " +
      (counts.attributed || 0) + " con atribución";
    document.getElementById("incident-page").textContent = String(state.stack.length + 1);
    document.getElementById("incident-prev").disabled = state.stack.length === 0;
    document.getElementById("incident-next").disabled = !state.next;
    document.getElementById("incident-download").href = downloadUrl();
    document.getElementById("incident-meta").textContent = state.total + " hechos revisados · 50 por página · filtros en servidor";
  }
  function load() {
    var p = params(state.cursor);
    fetch(API + "?" + p.toString()).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    }).then(function (data) {
      fillDomains(data.domains);
      render(data);
    }).catch(function () {
      document.getElementById("incident-rows").innerHTML = "<tr><td colspan=\"8\" class=\"muted\">No se pudo cargar la matriz.</td></tr>";
      document.getElementById("incident-summary").textContent = "Error de carga";
    });
  }
  function reset() {
    state.cursor = null;
    state.stack = [];
    load();
  }
  function boot() {
    ["incident-domain", "incident-status", "incident-attribution", "incident-date"].forEach(function (id) {
      document.getElementById(id).addEventListener("change", reset);
    });
    var timer = null;
    document.getElementById("incident-search").addEventListener("input", function () {
      clearTimeout(timer);
      timer = setTimeout(reset, 300);
    });
    document.getElementById("incident-reset").addEventListener("click", function () {
      ["incident-domain", "incident-status", "incident-attribution", "incident-date"].forEach(function (id) { document.getElementById(id).value = "all"; });
      document.getElementById("incident-search").value = "";
      reset();
    });
    document.getElementById("incident-prev").addEventListener("click", function () {
      if (!state.stack.length) return;
      state.cursor = state.stack.pop();
      load();
    });
    document.getElementById("incident-next").addEventListener("click", function () {
      if (!state.next) return;
      state.stack.push(state.cursor);
      state.cursor = state.next;
      load();
    });
    load();
  }
  boot();
})();
