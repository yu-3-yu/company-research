/* 業界ネットワーク図: hooks/gen.py が埋め込む JSON を Cytoscape.js で描画する */
(function () {
  function init() {
    var box = document.getElementById("net-wrap");
    if (!box || box.dataset.ready) return;
    box.dataset.ready = "1";
    var data = JSON.parse(document.getElementById("net-data").textContent);
    var css = getComputedStyle(document.body);
    var fg = css.getPropertyValue("--md-default-fg-color").trim() || "#333";
    var bg = css.getPropertyValue("--md-default-bg-color").trim() || "#fff";
    var palette = ["#2f55a4", "#c2603f", "#2e8b57", "#8a5fbf", "#b8860b"];
    var countries = [], roles = [];
    data.nodes.forEach(function (n) {
      if (countries.indexOf(n.country) < 0) countries.push(n.country);
      n.roles.forEach(function (r) { if (roles.indexOf(r) < 0) roles.push(r); });
    });
    var colorOf = function (c) { return palette[countries.indexOf(c) % palette.length]; };

    var ctl = box.querySelector(".net-controls");
    function group(title, items, cls) {
      var g = document.createElement("div");
      g.className = "net-group";
      g.innerHTML = "<b>" + title + "</b>";
      items.forEach(function (it) {
        var l = document.createElement("label");
        l.innerHTML = '<input type="checkbox" checked data-' + cls + '="' + it + '"> ' + it;
        if (cls === "country") l.style.borderBottom = "3px solid " + colorOf(it);
        g.appendChild(l);
      });
      ctl.appendChild(g);
    }
    group("国", countries, "country");
    group("役割", roles, "role");
    var hint = document.createElement("div");
    hint.className = "net-group net-hint";
    hint.textContent = "ノードをクリック → 右上に詳細";
    ctl.appendChild(hint);
    var u = document.createElement("div");
    u.className = "net-group";
    u.innerHTML = '<label><input type="checkbox" checked data-unconf="1"> 未確認の関係も表示</label>';
    ctl.appendChild(u);

    var els = [];
    data.nodes.forEach(function (n) {
      els.push({ data: { id: n.id, label: n.name, country: n.country, roles: n.roles, services: n.services, href: n.href, color: colorOf(n.country) } });
    });
    data.edges.forEach(function (e, i) {
      els.push({ data: { id: "e" + i, source: e.source, target: e.target, label: e.type, note: e.note, when: e.when, conf: e.conf } });
    });

    var cy = cytoscape({
      container: box.querySelector(".net-canvas"),
      elements: els,
      wheelSensitivity: 0.25,
      style: [
        { selector: "node", style: { "background-color": "data(color)", label: "data(label)", color: fg, "font-size": 14, "text-valign": "bottom", "text-margin-y": 4, "text-wrap": "wrap", "text-max-width": 130, width: 30, height: 30, "text-background-color": bg, "text-background-opacity": 0.75, "text-background-padding": 2 } },
        { selector: "node[?href]", style: { "border-width": 3, "border-color": fg } },
        { selector: "edge", style: { width: 2, "line-color": "#999", "target-arrow-color": "#999", "target-arrow-shape": "triangle", "curve-style": "bezier", label: "data(label)", "font-size": 11, color: fg, "text-background-color": bg, "text-background-opacity": 0.85, "text-background-padding": 1 } },
        { selector: "edge[conf = 3]", style: { "line-style": "dashed", "line-color": "#c97", "target-arrow-color": "#c97" } },
        { selector: ".faded", style: { opacity: 0.12 } },
        { selector: "node:selected", style: { "overlay-color": "#3f6fd1", "overlay-opacity": 0.2 } }
      ]
    });

    // 国＝列、役割＝行の格子に並べる（重なりを避け、位置を安定させる）
    function arrange(visible) {
      var cells = {};
      visible.forEach(function (n) {
        var role = n.data("roles").slice().sort(function (a, b) { return data.roleOrder.indexOf(a) - data.roleOrder.indexOf(b); })[0];
        var key = n.data("country") + "|" + role;
        (cells[key] = cells[key] || []).push(n);
      });
      var cs = countries.filter(function (c) { return visible.some(function (n) { return n.data("country") === c; }); });
      var rs = data.roleOrder.filter(function (r) { return Object.keys(cells).some(function (k) { return k.split("|")[1] === r; }); });
      var PER = 2, DX = 190, DY = 78, SH = 95;
      var colW = cs.map(function (c) {
        return Math.max.apply(null, rs.map(function (r) { return Math.min(PER, (cells[c + "|" + r] || []).length); }).concat([1])) * DX + 90 + SH;
      });
      var rowH = rs.map(function (r) {
        return Math.max.apply(null, cs.map(function (c) { return Math.ceil((cells[c + "|" + r] || []).length / PER); }).concat([1])) * DY + 40;
      });
      var pos = {}, x0 = 0;
      cs.forEach(function (c, ci) {
        var y0 = 0;
        rs.forEach(function (r, ri) {
          (cells[c + "|" + r] || []).forEach(function (n, i) {
            var row = Math.floor(i / PER);
            pos[n.id()] = { x: x0 + (i % PER) * DX + 60 + ((ri + row) % 2) * SH, y: y0 + row * DY + 40 };
          });
          y0 += rowH[ri];
        });
        x0 += colW[ci];
      });
      cy.layout({ name: "preset", positions: function (n) { return pos[n.id()] || n.position(); }, animate: false, fit: true, padding: 30 }).run();
    }
    function apply() {
      var cs = [].map.call(box.querySelectorAll("[data-country]:checked"), function (x) { return x.dataset.country; });
      var rs = [].map.call(box.querySelectorAll("[data-role]:checked"), function (x) { return x.dataset.role; });
      var unconf = box.querySelector("[data-unconf]").checked;
      cy.batch(function () {
        cy.nodes().forEach(function (n) {
          var ok = cs.indexOf(n.data("country")) >= 0 && n.data("roles").some(function (r) { return rs.indexOf(r) >= 0; });
          n.style("display", ok ? "element" : "none");
        });
        cy.edges().forEach(function (e) {
          var ok = e.source().visible() && e.target().visible() && (unconf || e.data("conf") !== 3);
          e.style("display", ok ? "element" : "none");
        });
      });
      arrange(cy.nodes(":visible"));
    }
    ctl.addEventListener("change", apply);

    var info = box.querySelector(".net-info");
    var confLabel = { 1: "一次", 2: "二次", 3: "未確認" };
    function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
    cy.on("tap", "node", function (ev) {
      var n = ev.target, d = n.data();
      cy.elements().addClass("faded");
      n.closedNeighborhood().removeClass("faded");
      var h = "<b>" + esc(d.label) + "</b>（" + esc(d.country) + "）<br>サービス: " + esc(d.services) + "<br>役割: " + esc(d.roles.join("、"));
      if (d.href) h += '<br><a href="' + esc(d.href) + '">企業ページを開く →</a>';
      h += "<ul>";
      n.connectedEdges().forEach(function (e) {
        var o = e.source().id() === n.id() ? e.target() : e.source();
        var dir = e.source().id() === n.id() ? "→" : "←";
        h += "<li>" + dir + " " + esc(o.data("label")) + "（" + esc(e.data("label")) + "、" + esc(e.data("when")) + "、" + confLabel[e.data("conf")] + "）: " + esc(e.data("note")) + "</li>";
      });
      info.innerHTML = '<button type="button" class="net-close" aria-label="閉じる">×</button>' + h + "</ul>";
      info.hidden = false;
      info.querySelector(".net-close").onclick = function () { cy.emit("tap"); };
    });
    cy.on("tap", function (ev) {
      if (ev.target === cy) { cy.elements().removeClass("faded"); info.hidden = true; info.innerHTML = ""; }
    });
    box._cy = cy; // テスト用
    arrange(cy.nodes());
  }
  // 初回表示と、Material のページ内遷移（instant navigation）の両方に対応する
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
  if (typeof document$ !== "undefined") document$.subscribe(init);
})();
