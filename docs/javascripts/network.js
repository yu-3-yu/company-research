/* 業界ネットワーク図: hooks/gen.py が埋め込む JSON を Cytoscape.js で描画する */
(function () {
  var TYPE_COLOR = { "出資": "#2f55a4", "計算資源": "#2e8b57", "設立": "#8a5fbf", "技術連携": "#b8860b", "子会社": "#7a5230", "提携": "#13a3b5" };
  var PALETTE = ["#2f55a4", "#c2603f", "#2e8b57", "#8a5fbf", "#b8860b"];
  var CONF = { 1: "一次", 2: "二次", 3: "未確認" };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  function init() {
    var box = document.getElementById("net-wrap");
    if (!box || box.dataset.ready) return;
    box.dataset.ready = "1";
    var data = JSON.parse(document.getElementById("net-data").textContent);
    var css = getComputedStyle(document.body);
    var fg = css.getPropertyValue("--md-default-fg-color").trim() || "#333";
    var bg = css.getPropertyValue("--md-default-bg-color").trim() || "#fff";
    var countries = [], roles = [], types = [];
    data.nodes.forEach(function (n) {
      if (countries.indexOf(n.country) < 0) countries.push(n.country);
      n.roles.forEach(function (r) { if (roles.indexOf(r) < 0) roles.push(r); });
    });
    data.edges.forEach(function (e) { if (types.indexOf(e.type) < 0) types.push(e.type); });
    var colorOf = function (c) { return PALETTE[countries.indexOf(c) % PALETTE.length]; };
    var typeColor = function (t) { return TYPE_COLOR[t] || "#888"; };
    var deg = {};
    data.edges.forEach(function (e) { deg[e.source] = (deg[e.source] || 0) + 1; deg[e.target] = (deg[e.target] || 0) + 1; });

    /* ---- コントロールと凡例 ---- */
    var ctl = box.querySelector(".net-controls");
    function group(title, items, cls, styler) {
      var g = document.createElement("div");
      g.className = "net-group";
      g.innerHTML = "<b>" + title + "</b>";
      items.forEach(function (it) {
        var l = document.createElement("label");
        l.innerHTML = '<input type="checkbox" checked data-' + cls + '="' + esc(it) + '"> ' + esc(it);
        if (styler) styler(l, it);
        g.appendChild(l);
      });
      ctl.appendChild(g);
    }
    group("国", countries, "country", function (l, it) { l.style.borderBottom = "3px solid " + colorOf(it); });
    group("層", roles, "role");
    var u = document.createElement("div");
    u.className = "net-group";
    u.innerHTML = '<label><input type="checkbox" checked data-unconf="1"> 未確認の関係も表示</label>' +
      '<label><input type="checkbox" data-iso="1"> 関係が未登録の企業も表示（' + data.nodes.filter(function (n) { return !deg[n.id]; }).length + '社）</label>';
    ctl.appendChild(u);

    var legend = document.createElement("div");
    legend.className = "net-legend";
    var lg = "<b>関係</b>";
    types.forEach(function (t) { lg += '<span class="net-key"><i style="border-top-color:' + typeColor(t) + '"></i>' + esc(t) + "</span>"; });
    lg += '<span class="net-key"><i class="dash"></i>破線＝未確認</span>';
    lg += '<span class="net-key"><i class="ring"></i>太枠＝企業ページあり</span>';
    lg += '<span class="net-key">円の大きさ＝関係の数</span>';
    lg += '<span class="net-key net-hint">ノードをクリック → 右上に詳細</span>';
    legend.innerHTML = lg;
    ctl.parentNode.insertBefore(legend, ctl.nextSibling);

    /* ---- 要素 ---- */
    var els = [];
    countries.forEach(function (c) {
      els.push({ data: { id: "zone:" + c, label: c, kind: "zone", color: colorOf(c) }, selectable: false, grabbable: false });
    });
    data.nodes.forEach(function (n) {
      var d = deg[n.id] || 0;
      els.push({ data: { id: n.id, label: n.name, kind: "company", parent: "zone:" + n.country, country: n.country, roles: n.roles, primary: n.primary, services: n.services, href: n.href, evals: n.evals, color: colorOf(n.country), size: Math.min(26 + d * 6, 58) } });
    });
    roles.forEach(function (r) {
      els.push({ data: { id: "row:" + r, label: r, kind: "rowlabel" }, selectable: false, grabbable: false });
    });
    data.edges.forEach(function (e, i) {
      els.push({ data: { id: "e" + i, source: e.source, target: e.target, kind: "rel", label: e.amount || "", type: e.type, note: e.note, when: e.when, conf: e.conf, amount: e.amount || "", color: typeColor(e.type) } });
    });

    var cy = cytoscape({
      container: box.querySelector(".net-canvas"),
      elements: els,
      wheelSensitivity: 0.25,
      style: [
        { selector: 'node[kind="company"]', style: { "background-color": "data(color)", label: "data(label)", color: fg, "font-size": 15, "font-weight": 700, "text-valign": "bottom", "text-margin-y": 5, "text-wrap": "wrap", "text-max-width": 130, width: "data(size)", height: "data(size)", "text-background-color": bg, "text-background-opacity": 0.8, "text-background-padding": 2 } },
        { selector: 'node[kind="company"][?href]', style: { "border-width": 4, "border-color": fg } },
        { selector: 'node[kind="zone"]', style: { "background-color": "data(color)", "background-opacity": 0.07, "border-width": 2, "border-style": "dashed", "border-color": "data(color)", "border-opacity": 0.55, shape: "round-rectangle", label: "data(label)", "text-valign": "top", "text-halign": "center", "font-size": 24, "font-weight": 700, color: "data(color)", "text-margin-y": -8, padding: 34, events: "no" } },
        { selector: 'node[kind="rowlabel"]', style: { width: 1, height: 1, "background-opacity": 0, label: "data(label)", "font-size": 15, color: fg, opacity: 0.8, "text-halign": "left", "text-valign": "center", "text-wrap": "wrap", "text-max-width": 90, events: "no" } },
        { selector: "edge", style: { width: 2.5, "line-color": "data(color)", "target-arrow-color": "data(color)", "target-arrow-shape": "triangle", "curve-style": "bezier", label: "data(label)", "font-size": 13, "font-weight": 600, color: fg, "text-rotation": "autorotate", "text-background-color": bg, "text-background-opacity": 0.9, "text-background-padding": 2, "arrow-scale": 1.1 } },
        { selector: "edge[conf = 3]", style: { "line-style": "dashed", opacity: 0.85 } },
        { selector: ".faded", style: { opacity: 0.1 } },
        { selector: 'node[kind="company"]:selected', style: { "overlay-color": "#3f6fd1", "overlay-opacity": 0.2 } }
      ]
    });

    /* 国＝列、層＝行の格子に並べる（重なりを避け、位置を安定させる） */
    function arrange(visible) {
      var cells = {};
      visible.forEach(function (n) {
        var role = n.data("primary");
        (cells[n.data("country") + "|" + role] = cells[n.data("country") + "|" + role] || []).push(n);
      });
      var cs = countries.filter(function (c) { return visible.some(function (n) { return n.data("country") === c; }); });
      var rs = data.roleOrder.filter(function (r) { return Object.keys(cells).some(function (k) { return k.split("|")[1] === r; }); });
      var maxCell = Math.max.apply(null, Object.keys(cells).map(function (k) { return cells[k].length; }).concat([1]));
      var PER = maxCell <= 4 ? 2 : (maxCell <= 9 ? 3 : 4);
      var DX = 150, DY = 74, SH = 75, GAP = 36;
      var colW = cs.map(function (c) {
        return Math.max.apply(null, rs.map(function (r) { return Math.min(PER, (cells[c + "|" + r] || []).length); }).concat([1])) * DX + SH + GAP;
      });
      var rowH = rs.map(function (r) {
        return Math.max.apply(null, cs.map(function (c) { return Math.ceil((cells[c + "|" + r] || []).length / PER); }).concat([1])) * DY + 50;
      });
      var pos = {}, x0 = 130, rowY = [];
      cs.forEach(function (c, ci) {
        var y0 = 50;
        rs.forEach(function (r, ri) {
          (cells[c + "|" + r] || []).forEach(function (n, i) {
            var row = Math.floor(i / PER);
            pos[n.id()] = { x: x0 + (i % PER) * DX + 60 + ((ri + row) % 2) * SH, y: y0 + row * DY + 40 };
          });
          rowY[ri] = y0 + 40;
          y0 += rowH[ri];
        });
        x0 += colW[ci];
      });
      cy.batch(function () {
        cy.nodes('[kind="zone"]').forEach(function (z) {
          z.style("display", cs.indexOf(z.data("label")) >= 0 ? "element" : "none");
        });
        cy.nodes('[kind="rowlabel"]').forEach(function (n) {
          var ri = rs.indexOf(n.data("label"));
          if (ri < 0) { n.style("display", "none"); return; }
          n.style("display", "element");
          n.position({ x: 70, y: rowY[ri] });
        });
      });
      cy.layout({ name: "preset", positions: function (n) { return pos[n.id()] || n.position(); }, animate: false, fit: true, padding: 24 }).run();
    }
    function companies() { return cy.nodes('[kind="company"]'); }
    function apply() {
      var cs = [].map.call(box.querySelectorAll("[data-country]:checked"), function (x) { return x.dataset.country; });
      var rs = [].map.call(box.querySelectorAll("[data-role]:checked"), function (x) { return x.dataset.role; });
      var unconf = box.querySelector("[data-unconf]").checked;
      var iso = box.querySelector("[data-iso]").checked;
      cy.batch(function () {
        companies().forEach(function (n) {
          var ok = cs.indexOf(n.data("country")) >= 0 && n.data("roles").some(function (r) { return rs.indexOf(r) >= 0; }) && (iso || (deg[n.id()] || 0) > 0);
          n.style("display", ok ? "element" : "none");
        });
        cy.edges().forEach(function (e) {
          var ok = e.source().visible() && e.target().visible() && (unconf || e.data("conf") !== 3);
          e.style("display", ok ? "element" : "none");
        });
      });
      arrange(companies().filter(":visible"));
    }
    ctl.addEventListener("change", apply);

    /* ---- 詳細パネル ---- */
    var info = box.querySelector(".net-info");
    cy.on("tap", 'node[kind="company"]', function (ev) {
      var n = ev.target, d = n.data();
      cy.elements().addClass("faded");
      n.closedNeighborhood().removeClass("faded");
      n.ancestors().removeClass("faded");
      var h = "<b>" + esc(d.label) + "</b>（" + esc(d.country) + "）<br>サービス: " + esc(d.services) + "<br>層: " + esc(d.roles.join("、"));
      if (d.href) h += '<br><a href="' + esc(d.href) + '">企業ページを開く →</a>';
      if (d.evals && d.evals.length) h += "<br>第三者評価: " + d.evals.map(esc).join(" / ");
      h += "<ul>";
      n.connectedEdges().forEach(function (e) {
        var out = e.source().id() === n.id();
        var o = out ? e.target() : e.source();
        h += "<li>" + (out ? "→ " : "← ") + esc(o.data("label")) + "（" + esc(e.data("type")) + (e.data("amount") ? "・" + esc(e.data("amount")) : "") + "、" + esc(e.data("when")) + "、" + CONF[e.data("conf")] + "）: " + esc(e.data("note")) + "</li>";
      });
      info.innerHTML = '<button type="button" class="net-close" aria-label="閉じる">×</button>' + h + "</ul>";
      info.hidden = false;
      info.querySelector(".net-close").onclick = function () { cy.emit("tap"); };
    });
    cy.on("tap", function (ev) {
      if (ev.target === cy) { cy.elements().removeClass("faded"); info.hidden = true; info.innerHTML = ""; }
    });
    box._cy = cy; // テスト用
    apply();
  }
  // 初回表示と、Material のページ内遷移（instant navigation）の両方に対応する
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
  if (typeof document$ !== "undefined") document$.subscribe(init);
})();
