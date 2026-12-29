# 企業動向調査レポート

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
