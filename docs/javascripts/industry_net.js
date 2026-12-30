/* 導入業界 × 供給元 の二部ネットワーク図（左: 業界、右: 供給元）。データは hooks/gen.py が埋め込む */
(function () {
  var CC = { "米国": "#2f55a4", "日本": "#c2603f" };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function init() {
    var box = document.getElementById("inet-wrap");
    if (!box || box.dataset.ready) return;
    box.dataset.ready = "1";
    var data = JSON.parse(document.getElementById("inet-data").textContent);
    var canvas = box.querySelector(".net-canvas"), info = box.querySelector(".net-info");
    var css = getComputedStyle(document.body);
    var fg = css.getPropertyValue("--md-default-fg-color").trim() || "#333";
    var bg = css.getPropertyValue("--md-default-bg-color").trim() || "#fff";
    var cb = box.querySelector("input[type=checkbox]");
    var cy = null;

    function build() {
      var minN = cb.checked ? 1 : 2;
      var sups = data.suppliers.filter(function (s) { return s.total >= minN; });
      var els = [], H = Math.max(sups.length * 26, data.industries.length * 46, 300);
      canvas.style.height = (H + 40) + "px";
      data.industries.forEach(function (it, i) {
        els.push({ data: { id: "i_" + it.id, label: it.name + "（" + it.total + "）", kind: "ind", ref: it.id }, position: { x: 0, y: 20 + i * (H / data.industries.length) + 10 } });
      });
      sups.forEach(function (s, i) {
        els.push({ data: { id: "s_" + s.id, label: s.name + "（" + s.total + "）", kind: "sup", color: CC[s.country] || "#888", ref: s.id, href: s.href || "" }, position: { x: 560, y: 20 + i * (H / sups.length) + 8 } });
      });
      var ok = {}; sups.forEach(function (s) { ok[s.id] = 1; });
      data.edges.forEach(function (e) {
        if (!ok[e.s]) return;
        els.push({ data: { id: "e_" + e.i + "_" + e.s, source: "i_" + e.i, target: "s_" + e.s, w: 1 + e.n * 1.6, n: e.n } });
      });
      if (cy) cy.destroy();
      cy = cytoscape({
        container: canvas, elements: els, layout: { name: "preset" }, minZoom: .4, maxZoom: 2.5, wheelSensitivity: .25,
        style: [
          { selector: "node", style: { label: "data(label)", "font-size": 12, color: fg, "text-valign": "center", "text-wrap": "none" } },
          { selector: "node[kind='ind']", style: { shape: "round-rectangle", "background-color": "#e9eefb", "border-width": 1.5, "border-color": "#2f55a4", width: 150, height: 30, "text-halign": "center", "font-weight": 600, color: "#1f2f5a" } },
          { selector: "node[kind='sup']", style: { shape: "round-rectangle", "background-color": "data(color)", width: 190, height: 20, "text-halign": "center", color: "#fff", "font-size": 11 } },
          { selector: "node[href != '']", style: { "border-width": 2.5, "border-color": "#111" } },
          { selector: "edge", style: { width: "data(w)", "line-color": "#8aa0d0", opacity: .45, "curve-style": "bezier" } },
          { selector: ".dim", style: { opacity: .08 } },
          { selector: "edge.hl", style: { opacity: .95, "line-color": "#c2603f" } },
          { selector: "node.hl", style: { opacity: 1 } }
        ]
      });
      cy.fit(undefined, 20);
      cy.on("tap", "node", function (ev) { select(ev.target); });
      cy.on("tap", function (ev) { if (ev.target === cy) clear(); });
    }
    function clear() { cy.elements().removeClass("dim hl"); info.hidden = true; }
    function select(n) {
      cy.elements().addClass("dim").removeClass("hl");
      var nb = n.closedNeighborhood(); nb.removeClass("dim").addClass("hl");
      var ref = n.data("ref"), kind = n.data("kind"), list;
      if (kind === "ind") list = data.adopters.filter(function (a) { return a.ind === ref; });
      else list = data.adopters.filter(function (a) { return a.v.indexOf(ref) >= 0; });
      var h = "<button class='net-x' aria-label='閉じる'>×</button><b>" + esc(n.data("label")) + "</b>";
      if (kind === "sup" && n.data("href")) h += " <a href='" + esc(n.data("href")) + "'>企業ページ</a>";
      h += "<ul>";
      list.forEach(function (a) {
        h += "<li><a href='" + esc(a.url) + "'>" + esc(a.name) + "</a>" + (kind === "sup" ? "（" + esc(data.indName[a.ind]) + "）" : "") + " — " + esc(a.init) + (a.conf === 3 ? " <small>[未確認]</small>" : "") + "</li>";
      });
      info.innerHTML = h + "</ul>"; info.hidden = false;
      info.querySelector(".net-x").onclick = clear;
    }
    cb.addEventListener("change", build);
    build();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
  if (typeof document$ !== "undefined") document$.subscribe(init);
})();
