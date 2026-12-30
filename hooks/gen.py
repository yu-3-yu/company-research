"""data/*.yml から業界マップ等を生成する MkDocs フック。

Markdown 内のトークンをビルド時に置換する:
  %%MATRIX%%         役割 × 国のマトリクス
  %%COMPANY_TABLE%%  企業・サービス一覧（国別）
  %%COMPANY_INDEX%%  企業一覧（ページ有無つき）
  %%RELATIONS%%      関係表（全体）
  %%NETWORK%%        全体ネットワーク図（Cytoscape.js。国・役割で絞り込み可）
  %%LOCALMAP:<id>%%  その企業の周辺関係図（Mermaid）と関係表
"""
import os
import json
import posixpath
import re
import yaml

ROLES = {"model": "基盤モデル", "cloud": "クラウド", "chip": "半導体", "service": "日本向けサービス・合弁"}
BADGE = {1: ("1", "一次"), 2: ("2", "二次"), 3: ("3", "未確認")}
_cache = {}


def _badge(c):
    n, label = BADGE[c]
    return f'<span class="badge badge-{n}">{label}</span>'


def _load(config):
    base = os.path.dirname(config["config_file_path"])
    out = {}
    for key in ("companies", "relations"):
        with open(os.path.join(base, "data", f"{key}.yml"), encoding="utf-8") as f:
            out[key] = yaml.safe_load(f)
    required_r = {"from", "to", "type", "note", "when", "conf"}
    allowed_r = required_r | {"amount"}
    for r in out["relations"]:
        extra = set(r) - allowed_r
        if extra or not required_r <= set(r):
            raise ValueError(f"relations.yml: 項目が不正です（半角カンマで切れていないか確認）: {sorted(extra) or sorted(required_r - set(r))} / {r.get('from')}→{r.get('to')}")
    allowed_c = {"id", "name", "country", "roles", "services", "page", "conf"}
    for c in out["companies"]:
        extra = set(c) - allowed_c
        if extra:
            raise ValueError(f"companies.yml: 未定義の項目 {sorted(extra)} ({c.get('id')})")
    ids = {c["id"] for c in out["companies"]}
    for r in out["relations"]:
        for k in ("from", "to"):
            if r[k] not in ids:
                raise ValueError(f"relations.yml: 未登録の企業 id '{r[k]}'")
    for c in out["companies"]:
        for role in c["roles"]:
            if role not in ROLES:
                raise ValueError(f"companies.yml: 未定義の役割 '{role}' ({c['id']})")
    out["by_id"] = {c["id"]: c for c in out["companies"]}
    return out


def on_pre_build(config):
    _cache["data"] = _load(config)


def _link(c, page):
    if not c.get("page"):
        return c["name"]
    here = posixpath.dirname(page.file.src_uri) or "."
    return f"[{c['name']}]({posixpath.relpath('companies/' + c['page'], here)})"


def _matrix(d, page):
    countries = []
    for c in d["companies"]:
        if c["country"] not in countries:
            countries.append(c["country"])
    lines = ["| 役割 | " + " | ".join(countries) + " |", "|---|" + "---|" * len(countries)]
    for role, label in ROLES.items():
        cells = []
        for country in countries:
            items = [f"{_link(c, page)}<br>{c['services']}" for c in d["companies"]
                     if c["country"] == country and role in c["roles"]]
            cells.append("<br><br>".join(items) if items else "—")
        lines.append(f"| **{label}** | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def _company_table(d, page):
    rows = ["| 国 | 企業名 | サービス・モデル名 | 役割 | 確度 |", "|---|---|---|---|---|"]
    for c in sorted(d["companies"], key=lambda c: (c["country"] != "米国", c["country"])):
        roles = "、".join(ROLES[r] for r in c["roles"])
        rows.append(f"| {c['country']} | {_link(c, page)} | {c['services']} | {roles} | {_badge(c['conf'])} |")
    return "\n".join(rows)


def _company_index(d, page):
    rows = ["| 企業 | 国 | サービス | ページ |", "|---|---|---|---|"]
    for c in d["companies"]:
        has = "あり" if c.get("page") else "未作成"
        rows.append(f"| {_link(c, page)} | {c['country']} | {c['services']} | {has} |")
    return "\n".join(rows)


def _rel_rows(d, rels, page):
    rows = ["| 出資元・主体 | → | 相手 | 種別 | 規模 | 内容 | 時期 | 確度 |", "|---|---|---|---|---|---|---|---|"]
    for r in rels:
        a, b = d["by_id"][r["from"]], d["by_id"][r["to"]]
        rows.append(f"| {_link(a, page)}（{a['country']}） | → | {_link(b, page)}（{b['country']}） | {r['type']} | {r.get('amount') or '—'} | {r['note']} | {r['when']} | {_badge(r['conf'])} |")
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
        short = c["name"].split("（")[0]
        out.append(f'    {n}["{short}<br/>{c["country"]}"]')
    for r in rels:
        out.append(f'    {r["from"]} -- {r["type"]} --> {r["to"]}')
    out.append(f"    style {cid} stroke-width:3px")
    out.append("```")
    return "\n".join(out) + "\n\n" + _rel_rows(d, rels, page)


def _network(d, page):
    here = page.url.rstrip("/") or "."
    nodes = []
    for c in d["companies"]:
        href = posixpath.relpath("companies/" + c["page"][:-3], here) + "/" if c.get("page") else None
        nodes.append({"id": c["id"], "name": c["name"].split("（")[0], "country": c["country"],
                      "roles": [ROLES[r] for r in c["roles"]], "services": c["services"], "href": href})
    edges = [{"source": r["from"], "target": r["to"], "type": r["type"], "note": r["note"],
              "when": r["when"], "conf": r["conf"], "amount": r.get("amount", "")} for r in d["relations"]]
    payload = json.dumps({"nodes": nodes, "edges": edges, "roleOrder": list(ROLES.values())}, ensure_ascii=False).replace("<", "\\u003c")
    return ('<div class="net-wrap" id="net-wrap"><div class="net-controls"></div>'
            '<div class="net-stage"><div class="net-canvas"></div><div class="net-info" hidden></div></div>'
            f'<script type="application/json" id="net-data">{payload}</script>'
            '<noscript>JavaScript が無効のため図を表示できません。下の表をご覧ください。</noscript></div>')


def on_page_markdown(markdown, page, config, files):
    if "%%" not in markdown:
        return markdown
    d = _cache["data"]
    markdown = markdown.replace("%%MATRIX%%", _matrix(d, page))
    markdown = markdown.replace("%%COMPANY_TABLE%%", _company_table(d, page))
    markdown = markdown.replace("%%COMPANY_INDEX%%", _company_index(d, page))
    markdown = markdown.replace("%%NETWORK%%", _network(d, page))
    markdown = markdown.replace("%%RELATIONS%%", _rel_rows(d, d["relations"], page))
    return re.sub(r"%%LOCALMAP:([a-z0-9_]+)%%", lambda m: _local(d, m.group(1), page), markdown)
