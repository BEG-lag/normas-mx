/* normas-mx: catálogo de NOM en el navegador. Sin dependencias. */
(function () {
  "use strict";

  var PAGE = 30;
  var MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"];
  var MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

  var EN = {
    "nav.catalog": "Catalog", "nav.energy": "Energy", "nav.alerts": "Alerts", "nav.rules": "Rules", "nav.data": "Data",
    "filter.open": "Open public consultation", "filter.date": "In force on",
    "alerts.heading": "Alerts",
    "alerts.lede": "One feed per sector with every draft (and its comment deadline), publication, entry into force and cancellation of the last year. Open it in your feed reader, or turn it into email with a feed-to-email service. You can also watch the repository on GitHub.",
    "hero.kicker": "Open catalog · rebuilt daily",
    "hero.title": "Mexico's official standards (NOM), <em>with their history.</em>",
    "hero.lede": "Every <strong>Norma Oficial Mexicana</strong> that appears in the <strong>Diario Oficial de la Federación</strong>: draft, response to comments, final publication, entry into force, amendments, corrections, extensions and cancellation, each step with its date and a link to the official gazette.",
    "hero.coverage": "Since <b>1 January 2025</b>, every publication comes from the archived DOF table of contents. Earlier steps come from the Secretaría de Economía's <b>Catálogo Mexicano de Normas</b>, each with its DOF link; what neither source has is flagged <span class=\"tag\">[BRECHA DE DATO]</span> (data gap).",
    "tile.norms": "standards", "tile.inForce": "in force", "tile.drafts": "drafts", "tile.through": "DOF read through",
    "catalog.heading": "Catalog", "search.label": "Code or words",
    "search.placeholder": "NOM-035-ENER, natural gas, labeling…",
    "filter.agency": "Agency", "filter.sector": "Sector", "filter.status": "Status", "filter.all": "All", "filter.reset": "Clear",
    "filter.activity": "Activity", "filter.allNorms": "All", "filter.dof": "In the DOF since 2025",
    "search.hint": "Accents and case are ignored. The <b>Draft</b> filter also includes standards in force with a pending draft amendment. With <b>In force on</b> you see which edition applied on that date.",
    "status.loading": "Loading the catalog…", "results.more": "Show more",
    "energy.heading": "Energy",
    "energy.lede": "Standards from <b>SENER</b>, <b>ASEA</b>, <b>CNSNS</b> and <b>CRE</b>, plus those of other agencies on gas, oil products, electricity and radioactive materials. For the rest of the sector's regulation (agreements, permits and prices), see <a href=\"https://beg-lag.github.io/radar-energia/\">radar-energia</a>.",
    "energy.filter": "Show only energy in the catalog", "energy.radar": "Open radar-energia",
    "energy.soon": "Upcoming entries into force", "energy.drafts": "Drafts in progress",
    "rules.heading": "How status is computed",
    "st.vigente": "In force", "st.por_entrar_en_vigor": "Published, not yet in force", "st.en_proyecto": "Draft", "st.cancelada": "Cancelled", "st.sin_determinar": "Undetermined",
    "rules.vigente": "The latest final publication is already in force and no later cancellation exists. For standards older than 2025 it is enough that the DOF later records an act that presumes it is in force (amendment, correction, extension, a program or call that applies it, a draft amendment or cancellation); confidence is then <b>medium</b> and it is flagged <span class=\"tag\">[SUPUESTO]</span> (assumption).",
    "rules.soon": "Published in the DOF with an entry-into-force date after today. The date comes from the first transitory article: <i>N calendar days</i> are added to the publication date; business days only skip weekends and are flagged <span class=\"tag\">[ESTIMADO]</span> (estimate).",
    "rules.draft": "Only a draft, public consultation notice or response to comments, with no final publication. The <b>draft in progress</b> flag also marks standards in force with a later draft.",
    "rules.cancel": "There is a cancellation notice, or a new standard says it cancels it and is already in force (replacement), or it is an emergency standard that reached six months, plus six if extended (<span class=\"tag\">[ESTIMADO]</span>).",
    "rules.note": "<b>Catálogo Mexicano de Normas.</b> When the computation from publications has medium or low confidence (a pre-2025 standard with no final publication in view, or no entry-into-force date), the status the Secretaría de Economía gives the same edition in its <a href=\"https://platiica.economia.gob.mx/normalizacion/catalogo-mexicano-de-normas/\">Catálogo</a> prevails. If the computation has high confidence and disagrees, it is kept and the discrepancy is noted. Old agency codes are merged with the new ones (SCFI with SE, SCT with SICT, SAGARPA with SAG) to follow one series; the original code is kept. See <a href=\"https://github.com/BEG-lag/normas-mx/blob/main/docs/fuentes.md\">sources</a>.",
    "data.heading": "Use the data", "data.json": "One JSON with everything", "data.jsonNote": "Each standard with its status, editions and full history.",
    "data.csv": "Two CSVs for spreadsheets", "data.csvNote": "One row per standard and one row per event.",
    "data.source": "Where it comes from", "data.sourceNote": "From the table of contents archived by <a href=\"https://github.com/BEG-lag/dof-diario\">dof-diario</a>, the text of each standard in SIDOF and the records of the Catálogo Mexicano de Normas. Rebuilt daily; the Catálogo is read again every week.",
    "footer.disclaimer": "Independent, unofficial project. Not legal advice. The only official version is the one published in the Diario Oficial de la Federación; the status is a computation and must be checked with the standardizing authority.",
    "footer.source": "Data from the DOF table of contents (public SIDOF API, Secretaría de Gobernación) via <a href=\"https://github.com/BEG-lag/dof-diario\">dof-diario</a> and from the <a href=\"https://platiica.economia.gob.mx/normalizacion/catalogo-mexicano-de-normas/\">Catálogo Mexicano de Normas</a> (Secretaría de Economía), cited with its consultation date. <a href=\"https://github.com/BEG-lag/normas-mx\">Code and data on GitHub</a>.",
    "footer.more": "more tools"
  };
  var ES = {};

  var TIPOS_EN = {
    proyecto: "Draft or public consultation notice", proyecto_modificacion: "Draft amendment",
    proyecto_cancelacion: "Draft cancellation", respuesta_comentarios: "Response to comments",
    definitiva: "Final publication", emergencia: "Emergency standard", entrada_en_vigor: "Entry into force",
    modificacion: "Amendment", aclaracion: "Correction or erratum", interpretacion: "Interpretation criterion",
    prorroga: "Extension", aviso_vigencia: "Notice that it remains in force", cancelacion: "Cancellation",
    cancelacion_propuesta: "Cancellation proposed in a draft", referencia: "Other publication applying or citing it"
  };
  var SECTORES_EN = {
    energia: "Energy", salud: "Health", ambiente: "Environment and water", trabajo: "Labor",
    transporte: "Transport", economia: "Economy and industry", agro: "Agriculture and fisheries",
    turismo: "Tourism", proteccion_civil: "Civil protection", otros: "Other"
  };
  var CONF = { es: { alta: "confianza alta", media: "confianza media", baja: "confianza baja" }, en: { alta: "high confidence", media: "medium confidence", baja: "low confidence" } };

  var L = {
    es: {
      found: function (n, total) { return "<b>" + n + "</b> de " + total + " normas"; },
      none: "Ninguna norma coincide con los filtros.",
      error: "No se pudo cargar el catálogo. Recarga la página.",
      history: function (n) { return "Historial: " + n + (n === 1 ? " paso" : " pasos"); },
      dof: "DOF", se: "Ficha en el Catálogo SE", seSearch: "Buscar en el Catálogo SE", radar: "radar-energia", copy: "Copiar liga", copied: "Copiada",
      via: "vía Catálogo SE", discrepancy: "discrepancia con el Catálogo", seState: "Catálogo SE", consulted: "consultado",
      comments: "comentarios hasta", ruled: function (d, c, a, b) { return "El " + d + " regía " + c + " (desde el " + a + (b ? ", hasta el " + b : "") + ")."; },
      noEnd: " Dejó de regir en fecha desconocida [BRECHA DE DATO].", all: "Todas las normas", copyUrl: "Copiar",
      derived: "calculado", project: "proyecto en curso", emergency: "emergencia", gap: "[BRECHA DE DATO]",
      untitled: "Título no disponible en el sumario del DOF. [BRECHA DE DATO]",
      published: "Publicada", inForce: "En vigor", entersForce: "Entra en vigor", expires: "Vence",
      by: "por", effect: "surte efectos",
      tiles: [["vigente", "vigentes"], ["por_entrar_en_vigor", "por entrar en vigor"], ["en_proyecto", "en proyecto"], ["cancelada", "canceladas"]],
      soonNone: "Sin entradas en vigor pendientes.", draftsNone: "Sin proyectos en trámite.",
      lastStep: "último paso"
    },
    en: {
      found: function (n, total) { return "<b>" + n + "</b> of " + total + " standards"; },
      none: "No standard matches the filters.",
      error: "The catalog could not be loaded. Reload the page.",
      history: function (n) { return "History: " + n + (n === 1 ? " step" : " steps"); },
      dof: "DOF", se: "SE catalog record", seSearch: "Search the SE catalog", radar: "radar-energia", copy: "Copy link", copied: "Copied",
      via: "via SE catalog", discrepancy: "differs from the SE catalog", seState: "SE catalog", consulted: "consulted",
      comments: "comments until", ruled: function (d, c, a, b) { return "On " + d + ", " + c + " applied (from " + a + (b ? " until " + b : "") + ")."; },
      noEnd: " It stopped applying on an unknown date [BRECHA DE DATO].", all: "All standards", copyUrl: "Copy",
      derived: "computed", project: "draft in progress", emergency: "emergency", gap: "[BRECHA DE DATO]",
      untitled: "Title not available in the DOF table of contents. [BRECHA DE DATO]",
      published: "Published", inForce: "In force", entersForce: "Enters into force", expires: "Expires",
      by: "by", effect: "effective",
      tiles: [["vigente", "in force"], ["por_entrar_en_vigor", "not yet in force"], ["en_proyecto", "drafts"], ["cancelada", "cancelled"]],
      soonNone: "No pending entries into force.", draftsNone: "No drafts in progress.",
      lastStep: "last step"
    }
  };

  var $ = function (id) { return document.getElementById(id); };
  var q = $("q"), dep = $("dep"), sec = $("sec"), est = $("est"), act = $("act"), rige = $("rige"), form = $("filtros");
  var results = $("results"), count = $("count"), more = $("more"), share = $("share");
  var lang = "es", data = null, shown = PAGE, matches = [];

  function store(key, value) {
    try { if (value === undefined) { return window.localStorage.getItem(key); } window.localStorage.setItem(key, value); } catch (err) { return null; }
    return null;
  }
  function fold(text) { return String(text || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase(); }
  function esc(text) {
    return String(text == null ? "" : text).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;", "'": "&#39;" }[c]; });
  }
  function fecha(iso) {
    if (!iso) { return ""; }
    var p = iso.split("-");
    var m = (lang === "en" ? MONTHS : MESES)[parseInt(p[1], 10) - 1];
    return lang === "en" ? m + " " + parseInt(p[2], 10) + ", " + p[0] : parseInt(p[2], 10) + " " + m + " " + p[0];
  }
  function estatusLabel(k) { return lang === "en" ? EN["st." + k] : data.etiquetas.estatus[k]; }
  function tipoLabel(k) { return lang === "en" ? TIPOS_EN[k] : data.etiquetas.tipos[k]; }
  function sectorLabel(k) { return lang === "en" ? SECTORES_EN[k] : data.etiquetas.sectores[k]; }
  function words(text) {
    var out = [];
    String(text).replace(/"([^"]+)"|(\S+)/g, function (_, phrase, word) { out.push(fold(phrase || word)); });
    return out.filter(Boolean);
  }
  function mark(text, ws) {
    var safe = esc(text);
    if (!ws.length) { return safe; }
    var folded = fold(text), spans = [];
    ws.forEach(function (w) {
      var i = folded.indexOf(w);
      while (i !== -1 && w) { spans.push([i, i + w.length]); i = folded.indexOf(w, i + w.length); }
    });
    if (!spans.length) { return safe; }
    spans.sort(function (a, b) { return a[0] - b[0]; });
    var out = "", last = 0;
    spans.forEach(function (s) {
      if (s[0] < last) { return; }
      out += esc(text.slice(last, s[0])) + "<mark>" + esc(text.slice(s[0], s[1])) + "</mark>";
      last = s[1];
    });
    return out + esc(text.slice(last));
  }

  /* --------------------------------------------------------------- i18n */

  function applyLang() {
    document.documentElement.lang = lang;
    $("lang").textContent = lang === "en" ? "ES" : "EN";
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var k = el.getAttribute("data-i18n");
      if (!(k in ES)) { ES[k] = el.textContent; }
      el.textContent = lang === "en" && EN[k] ? EN[k] : ES[k];
    });
    document.querySelectorAll("[data-i18n-html]").forEach(function (el) {
      var k = el.getAttribute("data-i18n-html");
      if (!(k in ES)) { ES[k] = el.innerHTML; }
      el.innerHTML = lang === "en" && EN[k] ? EN[k] : ES[k];
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach(function (el) {
      var k = el.getAttribute("data-i18n-placeholder");
      if (!(k in ES)) { ES[k] = el.getAttribute("placeholder"); }
      el.setAttribute("placeholder", lang === "en" && EN[k] ? EN[k] : ES[k]);
    });
    if (data) { fillSelects(); render(); energy(); feeds(); }
  }

  /* -------------------------------------------------------------- filters */

  function fillSelect(select, values, label) {
    var current = select.value;
    var first = select.options[0];
    first.textContent = lang === "en" ? EN["filter.all"] : (select === dep ? "Todas" : "Todos");
    while (select.options.length > 1) { select.remove(1); }
    values.forEach(function (v) {
      var o = document.createElement("option");
      o.value = v[0]; o.textContent = label(v[0]) + " (" + v[1] + ")";
      select.appendChild(o);
    });
    select.value = current;
  }

  function fillSelects() {
    var deps = {}, secs = {}, ests = {};
    data.normas.forEach(function (n) {
      deps[n.dependencia] = (deps[n.dependencia] || 0) + 1;
      n.sectores.forEach(function (s) { secs[s] = (secs[s] || 0) + 1; });
      ests[n.estatus] = (ests[n.estatus] || 0) + 1;
      if (n.proyecto_en_curso && n.estatus !== "en_proyecto") { ests.en_proyecto = (ests.en_proyecto || 0) + 1; }
    });
    var byCount = function (o) { return Object.keys(o).map(function (k) { return [k, o[k]]; }).sort(function (a, b) { return b[1] - a[1] || a[0].localeCompare(b[0]); }); };
    fillSelect(dep, byCount(deps), function (k) { return k; });
    fillSelect(sec, byCount(secs), sectorLabel);
    fillSelect(est, Object.keys(data.etiquetas.estatus).filter(function (k) { return ests[k]; }).map(function (k) { return [k, ests[k]]; }), estatusLabel);
  }

  function haystack(n) {
    if (!n._f) {
      var se = n.catalogo_se || {};
      n._f = fold([n.serie, n.clave, n.titulo, n.dependencia, n.autoridad, se.producto, se.comite, se.dependencia].concat(n.ediciones.map(function (e) { return e.clave; })).concat(n.eventos.map(function (e) { return e.titulo; })).join(" "));
    }
    return n._f;
  }

  function filter() {
    var ws = words(q.value);
    matches = data.normas.filter(function (n) {
      if (dep.value && n.dependencia !== dep.value) { return false; }
      if (act.value === "dof" && n.fuentes.indexOf("dof_diario") === -1) { return false; }
      if (act.value === "consulta" && !(n.consulta && n.consulta.abierta)) { return false; }
      if (rige.value && !regia(n, rige.value)) { return false; }
      if (sec.value && n.sectores.indexOf(sec.value) === -1) { return false; }
      if (est.value) {
        var ok = n.estatus === est.value || (est.value === "en_proyecto" && n.proyecto_en_curso);
        if (!ok) { return false; }
      }
      var h = haystack(n);
      return ws.every(function (w) { return h.indexOf(w) !== -1; });
    });
    return ws;
  }

  // La edición que regía en una fecha (AAAA-MM-DD): desde <= fecha < hasta.
  function regia(n, d) {
    for (var i = n.vigencias.length - 1; i >= 0; i--) {
      var v = n.vigencias[i];
      if (v.desde <= d && (!v.hasta || d < v.hasta)) { return v; }
    }
    return null;
  }

  function syncUrl() {
    var params = new URLSearchParams(window.location.search);
    [["q", q.value.trim()], ["dep", dep.value], ["sec", sec.value], ["est", est.value], ["act", act.value], ["rige", rige.value]].forEach(function (p) {
      if (p[1]) { params.set(p[0], p[1]); } else { params.delete(p[0]); }
    });
    var s = params.toString();
    try { window.history.replaceState(null, "", window.location.pathname + (s ? "?" + s : "") + window.location.hash); } catch (err) { /* file:// */ }
  }

  /* -------------------------------------------------------------- render */

  function claseEvento(t) {
    if (t === "definitiva" || t === "emergencia") { return "pub"; }
    if (t === "entrada_en_vigor") { return "vigor"; }
    if (t === "cancelacion") { return "baja"; }
    if (t.indexOf("proyecto") === 0 || t === "respuesta_comentarios" || t === "cancelacion_propuesta") { return "proy"; }
    return "";
  }

  function evento(e) {
    var t = L[lang];
    var extra = [];
    if (e.por) { extra.push(t.by + " " + esc(e.por)); }
    if (e.surte_efectos) { extra.push(t.effect + " " + fecha(e.surte_efectos)); }
    if (e.derivado) { extra.push(t.derived); }
    if (e.fuente === "catalogo_se") { extra.push("<span class=\"via\">" + t.via + "</span>"); }
    return "<li class=\"" + claseEvento(e.tipo) + "\"><div class=\"ev\"><time datetime=\"" + e.fecha + "\">" + fecha(e.fecha) + "</time>" +
      "<span class=\"tipo\">" + esc(tipoLabel(e.tipo)) + "</span>" +
      "<a href=\"" + esc(e.url) + "\" rel=\"noopener\">" + t.dof + "</a>" +
      (extra.length ? "<span class=\"conf\">" + extra.join(" · ") + "</span>" : "") + "</div>" +
      (e.derivado ? "" : "<p class=\"titulo\">" + esc(e.clave) + " · " + esc(e.dependencia) + "</p>") +
      (e.detalle ? "<p class=\"nota-det\">" + esc(e.detalle) + "</p>" : "") + "</li>";
  }

  function card(n, ws) {
    var t = L[lang];
    var fechas = [];
    if (n.publicada) { fechas.push(t.published + " " + fecha(n.publicada)); }
    if (n.entrada_en_vigor) {
      fechas.push((n.estatus === "por_entrar_en_vigor" ? t.entersForce : t.inForce) + " " + fecha(n.entrada_en_vigor) + (n.entrada_en_vigor_estimada ? " [ESTIMADO]" : ""));
    }
    if (n.vence) { fechas.push(t.expires + " " + fecha(n.vence) + " [ESTIMADO]"); }
    // Para las publicadas, las fechas ya dicen lo mismo que el detalle del estatus.
    var conFechas = fechas.length && (n.estatus_regla === "publicada" || n.estatus_regla === "publicada_y_en_vigor");
    var chips = n.sectores.map(function (s) { return "<button type=\"button\" class=\"chip\" data-sec=\"" + s + "\">" + esc(sectorLabel(s)) + "</button>"; });
    chips.unshift("<button type=\"button\" class=\"chip\" data-dep=\"" + esc(n.dependencia) + "\">" + esc(n.dependencia) + "</button>");
    if (n.proyecto_en_curso && n.estatus !== "en_proyecto") { chips.push("<span class=\"chip info\">" + t.project + "</span>"); }
    if (n.emergencia) { chips.push("<span class=\"chip info\">" + t.emergency + "</span>"); }
    if (n.consulta && n.consulta.abierta) { chips.push("<span class=\"chip open\">" + t.comments + " " + fecha(n.consulta.hasta) + "</span>"); }
    if (n.discrepancia) { chips.push("<span class=\"chip warn\">" + t.discrepancy + "</span>"); }
    if (n.brecha_de_dato) { chips.push("<span class=\"chip warn\" title=\"" + esc(n.brecha_motivo) + "\">" + t.gap + "</span>"); }
    var links = "<a href=\"" + esc(n.catalogo_se_url) + "\" rel=\"noopener\">" + (n.catalogo_se ? t.se : t.seSearch) + "</a>";
    if (n.radar_energia) { links += "<a href=\"" + esc(n.radar_energia) + "\">" + t.radar + "</a>"; }
    links += "<button type=\"button\" class=\"chip\" data-copy=\"" + esc(n.serie) + "\">" + t.copy + "</button>";
    return "<li class=\"norma\" id=\"" + esc(n.serie) + "\">" +
      "<div class=\"meta\"><span class=\"clave\">" + mark(n.clave, ws) + "</span>" +
      "<span class=\"st st-" + n.estatus + "\">" + esc(estatusLabel(n.estatus)) + "</span>" +
      "<span class=\"conf\">" + CONF[lang][n.confianza] + "</span></div>" +
      (n.titulo ? "<h3>" + mark(n.titulo, ws) + "</h3>" : "<h3 class=\"sin\">" + t.untitled + "</h3>") +
      "<p class=\"detalle\">" + (fechas.length ? esc(fechas.join(" · ")) + ". " : "") + (conFechas ? "" : esc(n.estatus_detalle)) + "</p>" +
      (n.catalogo_se ? "<p class=\"detalle\">" + t.seState + ": " + esc(n.catalogo_se.estado || "") + (n.catalogo_se.producto ? " · " + esc(n.catalogo_se.producto) : "") + " (" + t.consulted + " " + fecha(n.catalogo_se.consultado) + ")</p>" : "") +
      rigeLinea(n) +
      "<div class=\"chips\">" + chips.join("") + "</div>" +
      "<details class=\"hist\"><summary>" + t.history(n.eventos.length) + "</summary><ol class=\"timeline\">" +
      n.eventos.map(evento).join("") + "</ol>" +
      (n.brecha_motivo ? "<p class=\"nota-det\">" + esc(n.brecha_motivo) + "</p>" : "") + "</details>" +
      "<div class=\"links\">" + links + "</div></li>";
  }

  function rigeLinea(n) {
    if (!rige.value) { return ""; }
    var v = regia(n, rige.value);
    if (!v) { return ""; }
    var t = L[lang];
    return "<p class=\"rige\">" + esc(t.ruled(fecha(rige.value), v.clave, fecha(v.desde), v.hasta ? fecha(v.hasta) : "")) +
      (v.fin_sin_fecha ? esc(t.noEnd) : "") + "</p>";
  }

  function feeds() {
    var t = L[lang];
    var base = window.location.origin + window.location.pathname.replace(/[^/]*$/, "") + "feeds/";
    var lista = [["todas", t.all]].concat(Object.keys(data.etiquetas.sectores).map(function (k) { return [k, sectorLabel(k)]; }));
    $("feeds").innerHTML = lista.map(function (p) {
      return "<li><a href=\"feeds/" + p[0] + ".xml\">" + esc(p[1]) + "</a><button type=\"button\" class=\"chip\" data-feed=\"" + base + p[0] + ".xml\">" + t.copyUrl + "</button></li>";
    }).join("");
  }

  function render() {
    var ws = filter();
    syncUrl();
    var t = L[lang];
    count.classList.remove("loading");
    count.innerHTML = t.found(matches.length, data.normas.length);
    if (!matches.length) {
      results.innerHTML = "<li class=\"empty\">" + t.none + "</li>";
      more.hidden = true;
      return;
    }
    results.innerHTML = matches.slice(0, shown).map(function (n) { return card(n, ws); }).join("");
    more.hidden = matches.length <= shown;
  }

  function energy() {
    var t = L[lang];
    var en = data.normas.filter(function (n) { return n.energia; });
    var cuenta = {};
    en.forEach(function (n) {
      cuenta[n.estatus] = (cuenta[n.estatus] || 0) + 1;
      // Igual que el filtro: "en proyecto" cuenta también las vigentes con un proyecto en trámite.
      if (n.proyecto_en_curso && n.estatus !== "en_proyecto") { cuenta.en_proyecto = (cuenta.en_proyecto || 0) + 1; }
    });
    $("energy-tiles").innerHTML = t.tiles.map(function (p) {
      return "<button type=\"button\" data-energy=\"" + p[0] + "\"><b>" + (cuenta[p[0]] || 0) + "</b><span>" + p[1] + "</span></button>";
    }).join("");
    var hoy = data.estatus_al;
    var pronto = en.filter(function (n) { return n.estatus === "por_entrar_en_vigor"; })
      .sort(function (a, b) { return a.entrada_en_vigor < b.entrada_en_vigor ? -1 : 1; });
    var proyectos = en.filter(function (n) { return n.estatus === "en_proyecto" || n.proyecto_en_curso; })
      .sort(function (a, b) { return a.ultima_mencion > b.ultima_mencion ? -1 : 1; }).slice(0, 8);
    var item = function (n, f, extra) {
      return "<li><time datetime=\"" + f + "\">" + fecha(f) + "</time><a href=\"#" + esc(n.serie) + "\" data-go=\"" + esc(n.serie) + "\">" + esc(n.clave) + "</a> " +
        esc(n.titulo || "") + (extra || "") +
        (n.radar_energia ? " <a class=\"r\" href=\"" + esc(n.radar_energia) + "\">" + t.radar + "</a>" : "") + "</li>";
    };
    $("energy-soon").innerHTML = pronto.length ? pronto.map(function (n) { return item(n, n.entrada_en_vigor, hoy && n.entrada_en_vigor_estimada ? " [ESTIMADO]" : ""); }).join("") : "<li>" + t.soonNone + "</li>";
    $("energy-drafts").innerHTML = proyectos.length ? proyectos.map(function (n) { return item(n, n.ultima_mencion); }).join("") : "<li>" + t.draftsNone + "</li>";
  }

  function tiles() {
    var tot = data.totales;
    $("t-normas").textContent = tot.normas;
    $("t-vigentes").textContent = tot.por_estatus.vigente;
    $("t-proyecto").textContent = tot.por_estatus.en_proyecto;
    $("t-hasta").textContent = fecha(data.fuente.cobertura_hasta);
  }

  function go(serie) {
    q.value = ""; dep.value = ""; sec.value = ""; est.value = ""; act.value = ""; rige.value = "";
    shown = data.normas.length;
    render();
    var el = document.getElementById(serie);
    if (el) {
      el.classList.add("focus");
      var d = el.querySelector("details");
      if (d) { d.open = true; }
      el.scrollIntoView({ block: "start", behavior: "instant" });
      // Las fuentes web y la restauración del scroll del navegador mueven la página al cargar.
      window.setTimeout(function () { el.scrollIntoView({ block: "start", behavior: "instant" }); }, 400);
    }
  }

  /* --------------------------------------------------------------- events */

  var timer = null;
  q.addEventListener("input", function () { window.clearTimeout(timer); timer = window.setTimeout(function () { shown = PAGE; render(); }, 120); });
  [dep, sec, est, act, rige].forEach(function (el) { el.addEventListener("change", function () { shown = PAGE; render(); }); });
  form.addEventListener("submit", function (ev) { ev.preventDefault(); });
  form.addEventListener("reset", function () { window.setTimeout(function () { shown = PAGE; render(); }, 0); });
  more.addEventListener("click", function () { shown += PAGE; render(); });
  $("lang").addEventListener("click", function () { lang = lang === "en" ? "es" : "en"; store("normas-lang", lang); applyLang(); });
  $("ver-energia").addEventListener("click", function () {
    q.value = ""; dep.value = ""; est.value = ""; act.value = ""; rige.value = ""; sec.value = "energia"; shown = PAGE; render();
    $("catalogo").scrollIntoView();
  });

  document.addEventListener("click", function (ev) {
    var el = ev.target.closest && ev.target.closest("[data-sec],[data-dep],[data-copy],[data-energy],[data-go],[data-feed]");
    if (!el || !data) { return; }
    if (el.hasAttribute("data-go")) { ev.preventDefault(); go(el.getAttribute("data-go")); return; }
    if (el.hasAttribute("data-energy")) {
      q.value = ""; dep.value = ""; act.value = ""; rige.value = ""; sec.value = "energia"; est.value = el.getAttribute("data-energy"); shown = PAGE; render();
      $("catalogo").scrollIntoView();
      return;
    }
    if (el.hasAttribute("data-copy") || el.hasAttribute("data-feed")) {
      var feed = el.getAttribute("data-feed");
      var url = feed || window.location.origin + window.location.pathname + "#" + el.getAttribute("data-copy");
      var original = el.textContent;
      var done = function () { el.textContent = L[lang].copied; window.setTimeout(function () { el.textContent = original; }, 1500); };
      if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(url).then(done, function () { window.prompt("URL", url); }); } else { window.prompt("URL", url); }
      return;
    }
    if (el.hasAttribute("data-sec")) { sec.value = el.getAttribute("data-sec"); }
    if (el.hasAttribute("data-dep")) { dep.value = el.getAttribute("data-dep"); }
    shown = PAGE; render();
    $("catalogo").scrollIntoView();
  });

  window.addEventListener("hashchange", function () {
    var hash = decodeURIComponent(window.location.hash.slice(1));
    if (data && data.normas.some(function (n) { return n.serie === hash; })) { go(hash); }
  });

  /* ---------------------------------------------------------------- start */

  if ("scrollRestoration" in window.history) { window.history.scrollRestoration = "manual"; }
  lang = new URLSearchParams(window.location.search).get("lang") || store("normas-lang") || "es";
  if (lang !== "en") { lang = "es"; }
  applyLang();
  share.textContent = "";

  fetch("data/normas.json")
    .then(function (r) { if (!r.ok) { throw new Error(r.status); } return r.json(); })
    .then(function (json) {
      data = json;
      var params = new URLSearchParams(window.location.search);
      q.value = params.get("q") || "";
      fillSelects();
      dep.value = params.get("dep") || "";
      sec.value = params.get("sec") || "";
      est.value = params.get("est") || "";
      act.value = params.get("act") || "";
      rige.value = params.get("rige") || "";
      tiles();
      energy();
      feeds();
      var hash = decodeURIComponent(window.location.hash.slice(1));
      if (hash && data.normas.some(function (n) { return n.serie === hash; })) { go(hash); } else { render(); }
    })
    .catch(function () { count.classList.remove("loading"); count.textContent = L[lang].error; });
})();
