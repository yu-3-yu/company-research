"""data/*.yml から業界マップ・比較・第三者評価を生成する MkDocs フック。

データ: companies.yml（企業）/ services.yml（サービス）/ layers.yml（層）/
        relations.yml（関係）/ evaluations.yml（第三者評価）

Markdown 内のトークンをビルド時に置換する:
  %%NETWORK%%        全体ネットワーク図（Cytoscape.js）
  %%MATRIX%%         層 × 国のマトリクス
  %%COMPANY_TABLE%%  企業・サービス一覧（国別）
  %%COMPANY_INDEX%%  企業一覧（ページ有無つき）
  %%SERVICES%%       サービス一覧
  %%RELATIONS%%      関係表（全体）
  %%EVALS%%          第三者評価の一覧（レポートごと）
  %%EVAL_MATRIX%%    企業 × レポートの位置づけ
  %%LAYER_MAP%%      本サイトの層と第三者の市場区分の対応
  %%SELECTION_SUMMARY%%  選定基準ごとの社数（国別）
  %%SELECTION_LIST%%     選定企業と根拠（国別）
  %%EXCLUDED%%           選定から外した候補と理由
  %%ADOPTERS_OF:<id>%%   その企業（と子会社）を供給元とする導入事例
  %%LOCALMAP:<id>%%  その企業の周辺関係図と関係表
  %%EVALS:<id>%%     その企業の第三者評価
"""
import json
import os
import posixpath
import re
import yaml

BADGE = {1: ("1", "一次"), 2: ("2", "二次"), 3: ("3", "未確認")}
_cache = {}


STAGES = {"展開": "展開", "試行": "試行・PoC", "準備": "準備・計画"}


def _stage(a):
    tag = STAGES[a["stage"]]
    return tag + ("<br><small>AI以外のIT</small>" if a["kind"] == "IT基盤" else "")


def _badge(c):
    n, label = BADGE[c]
    return f'<span class="badge badge-{n}">{label}</span>'


def _read(base, name):
    with open(os.path.join(base, "data", f"{name}.yml"), encoding="utf-8") as f:
        return yaml.safe_load(f)


def _check_keys(rows, required, optional, fname, label):
    for r in rows:
        extra = set(r) - required - optional
        missing = required - set(r)
        if extra or missing:
            raise ValueError(f"{fname}: 項目が不正です（半角カンマで切れていないか確認）: "
                             f"不明={sorted(extra)} 不足={sorted(missing)} / {label(r)}")


def _load(config):
    base = os.path.dirname(config["config_file_path"])
    d = {k: _read(base, k) for k in ("companies", "services", "layers", "relations", "evaluations", "excluded", "industries", "adopters", "facts", "layer_notes", "industry_notes")}
    d["layer_notes"] = d["layer_notes"] or []
    d["industry_notes"] = d["industry_notes"] or []

    _check_keys(d["layers"], {"id", "name", "group"}, {"analyst"}, "layers.yml", lambda r: r.get("id"))
    _check_keys(d["companies"], {"id", "name", "country", "conf", "tier", "basis"}, {"page", "listing", "checked", "note"}, "companies.yml", lambda r: r.get("id"))
    _check_keys(d["services"], {"id", "company", "name", "layers", "conf"}, set(), "services.yml", lambda r: r.get("id"))
    _check_keys(d["relations"], {"from", "to", "type", "note", "when", "conf"}, {"amount", "url"}, "relations.yml",
                lambda r: f"{r.get('from')}→{r.get('to')}")
    _check_keys(d["evaluations"], {"source", "report", "year", "target", "position", "url", "conf"}, {"note"},
                "evaluations.yml", lambda r: f"{r.get('report')}/{r.get('target')}")

    _check_keys(d["excluded"], {"name", "country", "reason"}, set(), "excluded.yml", lambda r: r.get("name"))
    _check_keys(d["industries"], {"id", "name"}, {"group"}, "industries.yml", lambda r: r.get("id"))
    _check_keys(d["adopters"], {"id", "name", "country", "industry", "initiative", "when", "url", "conf", "stage", "kind"},
                {"sub", "vendors", "other", "note"}, "adopters.yml", lambda r: r.get("id"))
    _check_keys(d["facts"], {"topic", "fact", "source", "url", "conf", "as_of"}, set(), "facts.yml", lambda r: r.get("topic"))
    _check_keys(d["layer_notes"], {"layer", "role", "size", "japan", "trend", "sources", "conf"}, set(), "layer_notes.yml", lambda r: r.get("layer"))
    _check_keys(d["industry_notes"], {"industry", "summary", "uses", "regulation", "japan_us", "sources", "conf"}, set(), "industry_notes.yml", lambda r: r.get("industry"))
    d["ind_by_id"] = {i["id"]: i for i in d["industries"]}
    for n in d["layer_notes"]:
        if n["layer"] not in {l["id"] for l in d["layers"]}:
            raise ValueError(f"layer_notes.yml: 未定義の層 '{n['layer']}'")
    for n in d["industry_notes"]:
        if n["industry"] not in d["ind_by_id"]:
            raise ValueError(f"industry_notes.yml: 未定義の業界 '{n['industry']}'")
    for a in d["adopters"]:
        if a["stage"] not in STAGES or a["kind"] not in ("AI", "IT基盤"):
            raise ValueError(f"adopters.yml: stage/kind の値が不正 ({a['id']})")
        if a["industry"] not in d["ind_by_id"]:
            raise ValueError(f"adopters.yml: 未定義の業界 '{a['industry']}' ({a['id']})")
        for v in a.get("vendors", []):
            if v not in {c["id"] for c in d["companies"]}:
                raise ValueError(f"adopters.yml: 未登録の供給元 id '{v}' ({a['id']})")
    d["layer_by_id"] = {l["id"]: l for l in d["layers"]}
    d["layer_order"] = [l["id"] for l in d["layers"]]
    d["by_id"] = {c["id"]: c for c in d["companies"]}
    d["svc_by_id"] = {s["id"]: s for s in d["services"]}
    if len(d["by_id"]) != len(d["companies"]) or len(d["svc_by_id"]) != len(d["services"]):
        raise ValueError("companies.yml / services.yml に重複した id があります")

    for s in d["services"]:
        if s["company"] not in d["by_id"]:
            raise ValueError(f"services.yml: 未登録の企業 id '{s['company']}' ({s['id']})")
        for l in s["layers"]:
            if l not in d["layer_by_id"]:
                raise ValueError(f"services.yml: 未定義の層 '{l}' ({s['id']})")
    for r in d["relations"]:
        for k in ("from", "to"):
            if r[k] not in d["by_id"]:
                raise ValueError(f"relations.yml: 未登録の企業 id '{r[k]}'")
    for e in d["evaluations"]:
        if e["target"] not in d["by_id"] and e["target"] not in d["svc_by_id"]:
            raise ValueError(f"evaluations.yml: 未登録の対象 id '{e['target']}'")

    # 企業ごとに、サービス・層を導出する
    for c in d["companies"]:
        c["svcs"] = [s for s in d["services"] if s["company"] == c["id"]]
        layers = {l for s in c["svcs"] for l in s["layers"]} or {"holding"}
        c["layers"] = [l for l in d["layer_order"] if l in layers]
        # 主な層: services.yml で最初に書いたサービスの先頭の層（図での配置に使う）
        c["primary"] = c["svcs"][0]["layers"][0] if c["svcs"] else "holding"
        c["services"] = "、".join(s["name"] for s in c["svcs"]) or "（資本関係のみ）"
    # 選定基準（L/P/H/R）を導出。tier 1・2 = L。いずれにも該当しない企業はビルドを止める
    ev_targets = set()
    for e in d["evaluations"]:
        if "Leader" in e["position"]:
            t = e["target"]
            ev_targets.add(d["svc_by_id"][t]["company"] if t in d["svc_by_id"] else t)
    rel_cnt = {}
    for r in d["relations"]:
        for k in ("from", "to"):
            rel_cnt[r[k]] = rel_cnt.get(r[k], 0) + 1
    for c in d["companies"]:
        if c["tier"] not in (1, 2, 3):
            raise ValueError(f"companies.yml: tier は 1〜3 です ({c['id']})")
        crit = []
        if c["tier"] in (1, 2):
            crit.append("L")
        if any(l in ("app", "model", "platform") for s in c["svcs"] for l in s["layers"]):
            crit.append("P")
        if rel_cnt.get(c["id"], 0) >= 1:
            crit.append("H")
        if c["id"] in ev_targets:
            crit.append("R")
        if not crit:
            raise ValueError(f"選定基準（L/P/H/R）のいずれにも該当しません: {c['id']}")
        c["crit"] = crit
    return d


def on_pre_build(config):
    _cache["data"] = _load(config)


def _link(c, page):
    if not c.get("page"):
        return c["name"]
    here = posixpath.dirname(page.file.src_uri) or "."
    return f"[{c['name']}]({posixpath.relpath('companies/' + c['page'], here)})"


def _lname(d, lid):
    return d["layer_by_id"][lid]["name"]


def _countries(d):
    out = []
    for c in d["companies"]:
        if c["country"] not in out:
            out.append(c["country"])
    return out


def _matrix(d, page):
    countries = _countries(d)
    lines = ["| 層 | " + " | ".join(countries) + " |", "|---|" + "---|" * len(countries)]
    for l in d["layers"]:
        cells, any_ = [], False
        for country in countries:
            items = []
            for c in d["companies"]:
                if c["country"] != country:
                    continue
                names = [s["name"] for s in c["svcs"] if l["id"] in s["layers"]]
                if l["id"] == "holding" and not c["svcs"]:
                    names = ["（資本関係）"]
                if names:
                    items.append(f"{_link(c, page)}<br>{'、'.join(names)}")
            any_ = any_ or bool(items)
            cells.append("<br><br>".join(items) if items else "—")
        if any_:
            lines.append(f"| **{l['name']}**<br><small>{l['group']}</small> | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def _matrix_compact(d, page):
    """社名だけの一覧（層 × 国）。tier 1 を太字にする。詳細は企業一覧・業界マップを参照"""
    countries = _countries(d)
    lines = ["| 層 | " + " | ".join(countries) + " |", "|---|" + "---|" * len(countries)]
    for l in d["layers"]:
        cells, any_ = [], False
        for country in countries:
            cs = [c for c in d["companies"] if c["country"] == country and l["id"] in c["layers"] and l["id"] != "holding"]
            cs.sort(key=lambda c: (c["tier"], c["name"]))
            names = [(f"**{_link(c, page)}**" if c["tier"] == 1 else _link(c, page)) for c in cs]
            any_ = any_ or bool(names)
            cells.append("、".join(names) if names else "—")
        if any_:
            lines.append(f"| **{l['name']}** | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def _company_table(d, page):
    rows = ["| 国 | 企業名 | サービス・モデル名 | 層 | 確度 |", "|---|---|---|---|---|"]
    for c in sorted(d["companies"], key=lambda c: (c["country"] != "米国", c["country"])):
        layers = "、".join(_lname(d, l) for l in c["layers"])
        rows.append(f"| {c['country']} | {_link(c, page)} | {c['services']} | {layers} | {_badge(c['conf'])} |")
    return "\n".join(rows)


def _company_index(d, page):
    rows = ["| 企業 | 国 | 主な層 | tier | サービス | 上場区分 | 確認状況 | ページ |", "|---|---|---|---|---|---|---|---|"]
    for c in d["companies"]:
        has = "あり" if c.get("page") else "未作成"
        chk = f"{_badge(c['conf'])} {c['checked']}" if c.get("checked") else f"{_badge(c['conf'])} 未検証"
        rows.append(f"| {_link(c, page)} | {c['country']} | {_lname(d, c['primary'])} | {c['tier']} | {c['services']} | {c.get('listing', '—')} | {chk} | {has} |")
    return "\n".join(rows)


def _services(d, page):
    rows = ["| サービス | 企業 | 国 | 層 | 確度 |", "|---|---|---|---|---|"]
    for s in d["services"]:
        c = d["by_id"][s["company"]]
        rows.append(f"| {s['name']} | {_link(c, page)} | {c['country']} | "
                    f"{'、'.join(_lname(d, l) for l in s['layers'])} | {_badge(s['conf'])} |")
    return "\n".join(rows)


def _rel_rows(d, rels, page):
    rows = ["| 出資元・主体 | → | 相手 | 種別 | 規模 | 内容 | 時期 | 確度 |", "|---|---|---|---|---|---|---|---|"]
    for r in rels:
        a, b = d["by_id"][r["from"]], d["by_id"][r["to"]]
        rows.append(f"| {_link(a, page)}（{a['country']}） | → | {_link(b, page)}（{b['country']}） | {r['type']} | "
                    f"{r.get('amount') or '—'} | {r['note']} | {r['when']} | {_badge(r['conf'])} |")
    return "\n".join(rows)


def _local(d, cid, page):
    if cid not in d["by_id"]:
        raise ValueError(f"%%LOCALMAP:{cid}%%: 未登録の企業 id")
    rels = [r for r in d["relations"] if cid in (r["from"], r["to"])]
    if not rels:
        return "（関係データは未登録です）"
    nodes = {cid} | {r["from"] for r in rels} | {r["to"] for r in rels}
    out = ["```mermaid", "flowchart LR"]
    for n in sorted(nodes):
        c = d["by_id"][n]
        out.append(f'    {n}["{c["name"].split("（")[0]}<br/>{c["country"]}"]')
    for r in rels:
        out.append(f'    {r["from"]} -- {r["type"]} --> {r["to"]}')
    out.append(f"    style {cid} stroke-width:3px")
    out.append("```")
    return "\n".join(out) + "\n\n" + _rel_rows(d, rels, page)


# ---- 第三者評価 ----
def _eval_company(d, e):
    t = e["target"]
    return d["by_id"][t] if t in d["by_id"] else d["by_id"][d["svc_by_id"][t]["company"]]


def _eval_target_name(d, e):
    t = e["target"]
    if t in d["svc_by_id"]:
        s = d["svc_by_id"][t]
        return f"{s['name']}（{d['by_id'][s['company']]['name'].split('（')[0]}）"
    return d["by_id"][t]["name"].split("（")[0]


def _evals(d, page):
    reports = []
    for e in d["evaluations"]:
        key = (e["source"], e["report"], e["year"])
        if key not in reports:
            reports.append(key)
    out = []
    for src, rep, yr in reports:
        out.append(f"### {src}: {rep}（{yr}）\n")
        out.append("| 対象 | 位置づけ | 補足 | 出典 | 確度 |\n|---|---|---|---|---|")
        for e in d["evaluations"]:
            if (e["source"], e["report"], e["year"]) == (src, rep, yr):
                out.append(f"| {_eval_target_name(d, e)} | {e['position']} | {e.get('note', '')} | [リンク]({e['url']}) | {_badge(e['conf'])} |")
        out.append("")
    return "\n".join(out)


def _eval_matrix(d, page):
    reports = []
    for e in d["evaluations"]:
        key = (e["source"], e["report"], e["year"])
        if key not in reports:
            reports.append(key)
    cids = []
    for e in d["evaluations"]:
        c = _eval_company(d, e)
        if c["id"] not in cids:
            cids.append(c["id"])
    head = "| 企業 | " + " | ".join(f"{src}<br>{rep.replace('Magic Quadrant for ', 'MQ: ')}<br>{yr}" for src, rep, yr in reports) + " |"
    rows = [head, "|---|" + "---|" * len(reports)]
    for cid in cids:
        c = d["by_id"][cid]
        cells = []
        for key in reports:
            hit = [e for e in d["evaluations"] if (e["source"], e["report"], e["year"]) == key and _eval_company(d, e)["id"] == cid]
            cells.append("<br>".join(f"{e['position']} {_badge(e['conf'])}" + (f"<br><small>{d['svc_by_id'][e['target']]['name']}</small>" if e["target"] in d["svc_by_id"] else "") for e in hit) or "—")
        rows.append(f"| {_link(c, page)} | " + " | ".join(cells) + " |")
    return "\n".join(rows)


def _layer_map(d, page):
    rows = ["| 本サイトの層 | 大分類 | 対応しうる第三者の市場区分 | 確度 |", "|---|---|---|---|"]
    for l in d["layers"]:
        a = l.get("analyst") or []
        cell = "<br>".join(f"{x['source']}: {x['market']}（{x['note']}）" for x in a) or "対応する区分を確認できていません"
        conf = _badge(max(x["conf"] for x in a)) if a else "—"
        rows.append(f"| {l['name']} | {l['group']} | {cell} | {conf} |")
    return "\n".join(rows)


def _evals_of(d, cid, page):
    rows = [e for e in d["evaluations"] if _eval_company(d, e)["id"] == cid]
    if not rows:
        return "（第三者評価のデータは未登録です）"
    out = ["| 評価元 | レポート | 年 | 対象 | 位置づけ | 出典 | 確度 |", "|---|---|---|---|---|---|---|"]
    for e in rows:
        out.append(f"| {e['source']} | {e['report']} | {e['year']} | {_eval_target_name(d, e)} | {e['position']} | [リンク]({e['url']}) | {_badge(e['conf'])} |")
    return "\n".join(out)


def _network(d, page):
    here = page.url.rstrip("/") or "."
    nodes = []
    for c in d["companies"]:
        href = posixpath.relpath("companies/" + c["page"][:-3], here) + "/" if c.get("page") else None
        evs = [f"{e['source']} {e['report'].replace('Magic Quadrant for ', 'MQ: ')}（{e['year']}）: {e['position']}"
               for e in d["evaluations"] if _eval_company(d, e)["id"] == c["id"]]
        nodes.append({"id": c["id"], "name": c["name"].split("（")[0], "country": c["country"],
                      "roles": [_lname(d, l) for l in c["layers"]], "primary": _lname(d, c["primary"]), "services": c["services"], "href": href, "evals": evs})
    edges = [{"source": r["from"], "target": r["to"], "type": r["type"], "note": r["note"],
              "when": r["when"], "conf": r["conf"], "amount": r.get("amount", "")} for r in d["relations"]]
    payload = json.dumps({"nodes": nodes, "edges": edges, "roleOrder": [l["name"] for l in d["layers"]]},
                         ensure_ascii=False).replace("<", "\\u003c")
    return ('<div class="net-wrap" id="net-wrap"><div class="net-controls"></div>'
            '<div class="net-stage"><div class="net-canvas"></div><div class="net-info" hidden></div></div>'
            f'<script type="application/json" id="net-data">{payload}</script>'
            '<noscript>JavaScript が無効のため図を表示できません。下の表をご覧ください。</noscript></div>')


def _selection_summary(d, page):
    countries = _countries(d)
    rows = ["| 区分 | " + " | ".join(countries) + " |", "|---|" + "---|" * len(countries)]
    def cnt(f):
        return " | ".join(str(sum(1 for c in d["companies"] if c["country"] == k and f(c))) for k in countries)
    rows.append("| **合計** | " + " | ".join(f"**{n}**" for n in cnt(lambda c: True).split(" | ")) + " |")
    for t, label in ((1, "tier 1: 層のリーダー"), (2, "tier 2: 層の上位の主要プレーヤー"), (3, "tier 3: 関係の中核（親会社・投資家）")):
        rows.append(f"| {label} | {cnt(lambda c, t=t: c['tier'] == t)} |")
    for k, label in (("L", "L 該当"), ("P", "P 該当（生成AIの製品・サービスを自社提供）"), ("H", "H 該当（関係が登録されている）"), ("R", "R 該当（第三者評価でLeader）")):
        rows.append(f"| {label} | {cnt(lambda c, k=k: k in c['crit'])} |")
    rows.append("| 子会社・日本法人など（親会社を別に登録） | " + cnt(lambda c: any(r["type"] == "子会社" and r["to"] == c["id"] for r in d["relations"])) + " |")
    return "\n".join(rows)


def _selection_list(d, page):
    out = []
    for country in _countries(d):
        cs = sorted([c for c in d["companies"] if c["country"] == country], key=lambda c: (c["tier"], d["layer_order"].index(c["primary"])))
        out.append(f"### {country}（{len(cs)}社）\n")
        out.append("| 企業 | 主な層 | tier | 該当基準 | 選定の根拠 | 確認状況 |")
        out.append("|---|---|---|---|---|---|")
        for c in cs:
            chk = f"{_badge(c['conf'])} {c['checked']}" if c.get("checked") else f"{_badge(c['conf'])} 未検証"
            out.append(f"| {_link(c, page)} | {_lname(d, c['primary'])} | {c['tier']} | {'・'.join(c['crit'])} | {c['basis']} | {chk} |")
        out.append("")
    return "\n".join(out)


def _excluded(d, page):
    rows = ["| 候補 | 国 | 外した理由 |", "|---|---|---|"]
    for e in d["excluded"]:
        rows.append(f"| {e['name']} | {e['country']} | {e['reason']} |")
    return "\n".join(rows)


def _kpi(d, page):
    us = sum(1 for c in d["companies"] if c["country"] == "米国")
    jp = sum(1 for c in d["companies"] if c["country"] == "日本")
    items = [(len(d["companies"]), "供給側の企業", f"米国{us}・日本{jp}"), (len(d["adopters"]), "導入企業・事例", "業界別に整理"),
             (len({a["industry"] for a in d["adopters"]}), "利用業界", f"登録 {len(d['industries'])} 業界"),
             (len(d["relations"]), "企業間の関係", "出資・提携など"), (len(d["evaluations"]), "第三者評価", "Gartner Magic Quadrant")]
    cells = "".join(f'<div class="kpi"><b>{n}</b><span>{t}</span><small>{sub}</small></div>' for n, t, sub in items)
    return f'<div class="kpi-row">{cells}</div>'


FEATURED = ["世界のIT支出", "AI支出", "データセンター投資", "半導体市場", "クラウド市場", "日本のAI市場"]


def _fact_cards(d, page):
    out = ['<div class="fact-row">']
    for t in FEATURED:
        f = next((x for x in d["facts"] if x["topic"] == t), None)
        if f is None:
            raise ValueError(f"FEATURED の話題が facts.yml にありません: {t}")
        out.append(f'<div class="fact"><span>{f["topic"]}</span><p>{f["fact"]}</p>'
                   f'<small><a href="{f["url"]}">{f["source"]}</a> ・ {_badge(f["conf"])} ・ {f["as_of"]}</small></div>')
    out.append("</div>")
    return "".join(out)


def _adopt_summary(d, page):
    rows = ["| 業界 | 件数 | 日本 | 米国 | 展開 | 試行・準備 | AI以外のIT | 主な供給元 |", "|---|---|---|---|---|---|---|---|"]
    for i in d["industries"]:
        As = [a for a in d["adopters"] if a["industry"] == i["id"]]
        if not As:
            continue
        cnt = {}
        for a in As:
            for v in a.get("vendors", []):
                cnt[v] = cnt.get(v, 0) + 1
        top = "、".join(d["by_id"][v]["name"].split("（")[0] for v, _ in sorted(cnt.items(), key=lambda kv: -kv[1])[:4]) or "—"
        rows.append(f"| [{i['name']}](#ind-{i['id']}) | **{len(As)}** | {sum(a['country']=='日本' for a in As)} | {sum(a['country']=='米国' for a in As)} | "
                    f"{sum(a['stage']=='展開' for a in As)} | {sum(a['stage']!='展開' for a in As)} | {sum(a['kind']=='IT基盤' for a in As)} | {top} |")
    return "\n".join(rows)


def _industry_net(d, page):
    inames = {i["id"]: i["name"] for i in d["industries"]}
    sup, edge = {}, {}
    for a in d["adopters"]:
        for v in a.get("vendors", []):
            sup[v] = sup.get(v, 0) + 1
            edge[(a["industry"], v)] = edge.get((a["industry"], v), 0) + 1
    here = page.url.rstrip("/") or "."
    suppliers = []
    for v, n in sorted(sup.items(), key=lambda kv: -kv[1]):
        c = d["by_id"][v]
        href = posixpath.relpath("companies/" + c["page"][:-3], here) + "/" if c.get("page") else ""
        suppliers.append({"id": v, "name": c["name"].split("（")[0], "country": c["country"], "total": n, "href": href})
    inds = [{"id": i, "name": inames[i], "total": sum(1 for a in d["adopters"] if a["industry"] == i)}
            for i in inames if any(a["industry"] == i for a in d["adopters"])]
    ads = [{"name": a["name"], "ind": a["industry"], "v": a.get("vendors", []), "init": a["initiative"], "url": a["url"], "conf": a["conf"]} for a in d["adopters"]]
    payload = json.dumps({"industries": inds, "suppliers": suppliers, "indName": inames, "adopters": ads,
                          "edges": [{"i": i, "s": s, "n": n} for (i, s), n in edge.items()]}, ensure_ascii=False).replace("<", "\\u003c")
    return ('<div class="net-wrap" id="inet-wrap"><div class="net-controls"><label><input type="checkbox"> 事例が1件だけの供給元も表示</label>'
            '<span>線の太さ＝事例数 / 青＝米国・橙＝日本 / 黒枠＝企業ページあり</span></div>'
            '<div class="net-stage"><div class="net-canvas"></div><div class="net-info" hidden></div></div>'
            f'<script type="application/json" id="inet-data">{payload}</script>'
            '<noscript>JavaScript が無効のため図を表示できません。下の表をご覧ください。</noscript></div>')


def _counts(d, page):
    us = sum(1 for c in d["companies"] if c["country"] == "米国")
    jp = sum(1 for c in d["companies"] if c["country"] == "日本")
    return f"米国 **{us}社**・日本 **{jp}社**（計 {us + jp} 社）"


def _cmp_layer(d, lid, page):
    if lid not in d["layer_by_id"]:
        raise ValueError(f"%%CMP:{lid}%%: 未定義の層 id")
    cs = [c for c in d["companies"] if lid in c["layers"]]
    rows = ["| 企業 | 国 | tier | 提供するもの（この層） | 上場区分 | 選定の根拠 | 確度 |", "|---|---|---|---|---|---|---|"]
    for c in sorted(cs, key=lambda c: (c["country"] != "米国", c["tier"], c["name"])):
        sv = "、".join(sv["name"] for sv in c["svcs"] if lid in sv["layers"])
        rows.append(f"| {_link(c, page)} | {c['country']} | {c['tier']} | {sv} | {c.get('listing', '—')} | {c['basis']} | {_badge(c['conf'])} |")
    return f"{len(cs)}社（米国 {sum(c['country'] == '米国' for c in cs)}・日本 {sum(c['country'] == '日本' for c in cs)}）。企業データから自動生成しています。\n\n" + "\n".join(rows)


def _srcs(srcs):
    return " ".join(f"[{i + 1}]({u})" for i, u in enumerate(srcs))


def _layer_notes(d, page):
    out = []
    by = {n["layer"]: n for n in d["layer_notes"]}
    for l in d["layers"]:
        n = by.get(l["id"])
        cs = [c for c in d["companies"] if l["id"] in c["layers"] and l["id"] != "holding"]
        if not n or not cs:
            continue
        us = sum(c["country"] == "米国" for c in cs)
        out.append(f"### {l['name']}（{len(cs)}社: 米国{us}・日本{len(cs) - us}） {{ #layer-{l['id']} }}\n")
        out.append(f"{n['role']}\n")
        out.append(f"- **市場の規模**: {n['size']}")
        out.append(f"- **日本の位置づけ**: {n['japan']}")
        out.append(f"- **動向・2030年に向けて**: {n['trend']}")
        out.append(f"- {_badge(n['conf'])} 出典: {_srcs(n['sources'])}\n")
    return "\n".join(out)


def _jpus(d, page):
    by = {n["layer"]: n for n in d["layer_notes"]}
    rows = ["| 層 | 米国 | 日本 | 日本の位置づけ |", "|---|---|---|---|"]
    for l in d["layers"]:
        cs = [c for c in d["companies"] if l["id"] in c["layers"] and l["id"] != "holding"]
        if not cs:
            continue
        def cell(country):
            xs = [c for c in cs if c["country"] == country]
            return f"{len(xs)}社（tier 1: {sum(c['tier'] == 1 for c in xs)}）"
        n = by.get(l["id"])
        rows.append(f"| [{l['name']}](#layer-{l['id']}) | {cell('米国')} | {cell('日本')} | {n['japan'] if n else '—'} |")
    return "\n".join(rows)


def _timeline(d, page):
    by = {n["layer"]: n for n in d["layer_notes"]}
    rows = ["| 層 | 2026年の動きと2030年に向けて（予測を含む） |", "|---|---|"]
    for l in d["layers"]:
        n = by.get(l["id"])
        if n:
            rows.append(f"| {l['name']} | {n['trend']} |")
    return "\n".join(rows)


def _ind_note(d, iid):
    n = next((x for x in d["industry_notes"] if x["industry"] == iid), None)
    if not n:
        return []
    return [n["summary"], "", f"- **主な用途**: {'、'.join(n['uses'])}", f"- **規制・ガイドライン**: {n['regulation']}",
            f"- **日米の違い**: {n['japan_us']}", f"- {_badge(n['conf'])} 出典: {_srcs(n['sources'])}", ""]


def _facts(d, page):
    rows = ["| テーマ | 内容 | 出典 | 確度 | 時点 |", "|---|---|---|---|---|"]
    for f in d["facts"]:
        rows.append(f"| **{f['topic']}** | {f['fact']} | [{f['source']}]({f['url']}) | {_badge(f['conf'])} | {f['as_of']} |")
    return "\n".join(rows)


STACK_ALIAS = {"google": "Alphabet（Google）"}


def _stack(d, page):
    cnt = {}
    for a in d["adopters"]:
        cnt[a["industry"]] = cnt.get(a["industry"], 0) + 1
    top = "".join(f'<div class="st-ind"><b>{i["name"]}</b><small>導入 {cnt.get(i["id"], 0)}件</small></div>' for i in d["industries"])
    rows = ""
    for l in d["layers"]:
        cs = [c for c in d["companies"] if l["id"] in c["layers"] and l["id"] != "holding"]
        if not cs:
            continue
        # 代表企業: その層を「主な層」とする tier 1 を先に、足りなければ兼業の tier 1 を後ろに置く
        t1 = [c for c in cs if c["tier"] == 1]
        t1.sort(key=lambda c: c["primary"] != l["id"])
        lead = [STACK_ALIAS.get(c["id"], c["name"].split("（")[0]) for c in t1][:4]
        rows += (f'<div class="st-layer"><b>{l["name"]}</b><small>{len(cs)}社</small>'
                 f'<span>{"・".join(lead) if lead else "—"}</span></div>')
    return (f'<div class="stack"><div class="st-title">利用側（導入する業界）</div><div class="st-inds">{top}</div>'
            f'<div class="st-arrow">▲ 導入・利用 ／ 供給 ▼</div><div class="st-title">供給側（層）<small> ／ 右は代表企業（tier 1。規模順ではありません）</small></div>{rows}</div>')


def _adopters(d, page):
    out = []
    for i in d["industries"]:
        As = [a for a in d["adopters"] if a["industry"] == i["id"]]
        if not As:
            continue
        out.append(f"### {i['name']}（{len(As)}件） {{ #ind-{i['id']} }}\n")
        out.extend(_ind_note(d, i["id"]))
        out.append("| 企業 | 国 | 取り組み | 段階 | 供給元 | 時期 | 確度 |")
        out.append("|---|---|---|---|---|---|---|")
        for a in As:
            vs = [_link(d["by_id"][v], page) for v in a.get("vendors", [])]
            if a.get("other"):
                vs.append(a["other"])
            vend = "、".join(vs) or "—"
            sub = f"<br><small>{a['sub']}</small>" if a.get("sub") else ""
            note = f"<br><small>{a['note']}</small>" if a.get("note") else ""
            out.append(f"| [{a['name']}]({a['url']}){sub} | {a['country']} | {a['initiative']}{note} | {_stage(a)} | {vend} | {a['when']} | {_badge(a['conf'])} |")
        out.append("")
    return "\n".join(out)


def _adopt_matrix(d, page):
    inds = [i for i in d["industries"] if any(a["industry"] == i["id"] for a in d["adopters"])]
    use = {}
    for a in d["adopters"]:
        for v in a.get("vendors", []):
            use.setdefault(v, {}).setdefault(a["industry"], 0)
            use[v][a["industry"]] += 1
    rows = ["| 供給元 | " + " | ".join(i["name"] for i in inds) + " | 計 |", "|---|" + "---|" * (len(inds) + 1)]
    for v, m in sorted(use.items(), key=lambda kv: -sum(kv[1].values())):
        rows.append(f"| {_link(d['by_id'][v], page)} | " + " | ".join(str(m.get(i["id"], "")) or "" for i in inds) + f" | **{sum(m.values())}** |")
    return "\n".join(rows)


def _adopters_of(d, cid, page):
    if cid not in d["by_id"]:
        raise ValueError(f"%%ADOPTERS_OF:{cid}%%: 未登録の企業 id")
    ids = {cid} | {r["to"] for r in d["relations"] if r["from"] == cid and r["type"] == "子会社"}
    As = [a for a in d["adopters"] if ids & set(a.get("vendors", []))]
    if not As:
        return "導入事例は登録されていません（未調査を含みます）。"
    rows = [f"登録されている導入事例は **{len(As)}件** です（子会社が供給元の事例を含む。網羅ではありません）。", "",
            "| 業界 | 導入企業 | 取り組み | 段階 | 時期 | 確度 |", "|---|---|---|---|---|---|"]
    for i in d["industries"]:
        for a in [a for a in As if a["industry"] == i["id"]]:
            rows.append(f"| {i['name']} | [{a['name']}]({a['url']}) | {a['initiative']} | {_stage(a)} | {a['when']} | {_badge(a['conf'])} |")
    return "\n".join(rows)


def on_page_markdown(markdown, page, config, files):
    if "%%" not in markdown:
        return markdown
    d = _cache["data"]
    for token, fn in (("%%NETWORK%%", _network), ("%%MATRIX_COMPACT%%", _matrix_compact), ("%%MATRIX%%", _matrix), ("%%COMPANY_TABLE%%", _company_table),
                      ("%%COMPANY_INDEX%%", _company_index), ("%%SERVICES%%", _services),
                      ("%%EVAL_MATRIX%%", _eval_matrix), ("%%EVALS%%", _evals), ("%%LAYER_MAP%%", _layer_map),
                      ("%%KPI%%", _kpi), ("%%COUNTS%%", _counts), ("%%FACTS%%", _facts), ("%%STACK%%", _stack), ("%%ADOPTERS%%", _adopters),
                      ("%%ADOPT_MATRIX%%", _adopt_matrix), ("%%FACT_CARDS%%", _fact_cards), ("%%LAYER_NOTES%%", _layer_notes), ("%%JPUS%%", _jpus), ("%%TIMELINE%%", _timeline), ("%%ADOPT_SUMMARY%%", _adopt_summary), ("%%INDUSTRY_NET%%", _industry_net), ("%%SELECTION_SUMMARY%%", _selection_summary), ("%%SELECTION_LIST%%", _selection_list), ("%%EXCLUDED%%", _excluded)):
        if token in markdown:
            markdown = markdown.replace(token, fn(d, page))
    if "%%RELATIONS%%" in markdown:
        markdown = markdown.replace("%%RELATIONS%%", _rel_rows(d, d["relations"], page))
    markdown = re.sub(r"%%CMP:([a-z0-9_]+)%%", lambda m: _cmp_layer(d, m.group(1), page), markdown)
    markdown = re.sub(r"%%LOCALMAP:([a-z0-9_]+)%%", lambda m: _local(d, m.group(1), page), markdown)
    markdown = re.sub(r"%%ADOPTERS_OF:([a-z0-9_]+)%%", lambda m: _adopters_of(d, m.group(1), page), markdown)
    return re.sub(r"%%EVALS:([a-z0-9_]+)%%", lambda m: _evals_of(d, m.group(1), page), markdown)
