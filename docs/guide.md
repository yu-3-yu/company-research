# 新しい企業を追加する

1. `data/companies.yml` に企業（id・企業名・国）を追加し、提供するサービスを `data/services.yml` に（層を指定して）追加します。関係があれば `data/relations.yml`、第三者評価があれば `data/evaluations.yml` にも追記します。層は `data/layers.yml` で管理します。業界マップ・企業一覧・関係表・第三者評価の表は自動で更新されます。サービスが無い企業は「親会社・投資家」の層に入ります。
2. `templates/company-template.md` を `docs/companies/<企業名>.md` に複製します。
3. 各見出しを埋めます。数値には必ず出典と確度バッジ（一次 = `badge-1`、二次 = `badge-2`、未確認 = `badge-3`。例: `<span class="badge badge-2">二次</span>`）を付けます。
4. `docs/companies/` の企業ページを `companies.yml` の `page:` に登録し、`mkdocs.yml` の `nav` に1行足します。企業一覧・業界マップへの追記は不要です。比較表の項目だけ手で更新します。
5. ローカル確認: `pip install -r requirements.txt` → `mkdocs serve`
6. `main` に push すると GitHub Actions が GitHub Pages に公開します（Settings → Pages → Source を **GitHub Actions** にしてください）。

## 調査の優先順位

| 順 | 情報源 | 例 |
|---|---|---|
| 1 | 提出書類 | 有価証券報告書、SEC の 10-K / S-1 |
| 2 | IR 資料 | 決算短信、決算説明資料 |
| 3 | プレスリリース | 公式ブログ、ニュースルーム |
| 4 | 報道 | 通信社・主要紙（二次扱い） |

## 書き方の約束

- 事実と推測を分け、推測は「見立て」と明記する。
- ロードマップは「公表／報道／見立て」を区別し、公式計画がなければその旨を先頭に書く。
- 業界マップには国（本社）、企業名、サービス名を必ず併記する。
- 通貨・期間（例: 2026年1〜9月）を必ず併記する。
- 「年換算売上（run-rate）」は会計上の売上高ではないので区別する。

## データファイルと、ページへの反映

ページの表・図は `data/` の YAML から自動生成されます。ビルド時に、未登録の id や不明なキーがあると失敗します。

| ファイル | 内容 | 反映先 |
|---|---|---|
| `companies.yml` | 企業（国・tier・選定根拠・確度） | 企業一覧、選定基準、ネットワーク図 |
| `services.yml` / `layers.yml` | サービスと層 | 業界マップ、全体像の構造図 |
| `relations.yml` | 企業間の関係 | ネットワーク図、各企業ページ |
| `evaluations.yml` | 第三者評価（位置づけのみ） | 第三者評価との比較 |
| `adopters.yml` / `industries.yml` | 導入事例と業界 | 業界別の導入企業、業界×供給元の図、企業ページの導入先 |
| `facts.yml` | 市場の数字 | ダッシュボードの数字カード、全体像 |

- 導入事例は `vendors` に供給元の企業 id を入れます（企業ページの「導入先」に自動で出ます）。
- ダッシュボードに出す数字は `hooks/gen.py` の `FEATURED` で選びます。
