# IT業界 動向調査レポート

公開情報（IR・プレス・有報／SEC 提出書類）を基に、1社1ページのテンプレートで企業動向をまとめる MkDocs Material サイトです。レイアウトと公開の仕組みは [claude-code-guide](https://yu-3-yu.github.io/claude-code-guide/) を流用しています。

## ローカル確認

```bash
pip install -r requirements.txt
mkdocs serve   # http://127.0.0.1:8000/
```

## 公開

`main` への push で GitHub Actions が GitHub Pages にデプロイします。リポジトリの Settings → Pages → Source を **GitHub Actions** にしてください。

## 企業の追加

`templates/company-template.md` を `docs/companies/` に複製して埋めます。手順は `docs/guide.md`。

## データの構成

`data/` の YAML から各ページが自動生成されます。供給側は `companies.yml`・`services.yml`・`layers.yml`・`relations.yml`・`evaluations.yml`、導入側は `industries.yml`・`adopters.yml`、全体の数字は `facts.yml`、層・業界の解説は `layer_notes.yml`・`industry_notes.yml`、選定から外した候補は `excluded.yml` です。生成AIのバリューチェーンは、これらのうち供給側のデータで見る別ページ（`docs/industry/map.md`）です。
