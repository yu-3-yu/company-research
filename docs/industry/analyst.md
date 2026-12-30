# 第三者評価との比較（Gartner など）

本サイトの企業・サービスを、調査会社の評価と並べて見るためのページです。**位置づけのラベル（Leader など）と出典リンクだけ**を記録し、レポートの本文や図表は転載しません。

!!! warning "Gartner 原本について"
    Gartner のレポートは有償で、著作権があります。下の表は、ベンダー自身の発表（例: 「Leader に選ばれた」というブログ）や解説記事から拾った情報で、**原本を確認できるまで確度は「二次」以下**にしています。原本をお持ちの方は、`data/evaluations.yml` の値を原本と突き合わせて直してください。

## 企業 × レポートの位置づけ

%%EVAL_MATRIX%%

読み方: 同じ企業でも、サービス単位で評価が異なります（例: クラウドは Leader でも、AI コーディングでは Challenger）。表は企業単位でまとめ、サービス名を小さく併記しています。

## レポート別の詳細

%%EVALS%%

## 本サイトの層と、第三者の市場区分の対応

本サイトは「バリューチェーンの層」で整理しているのに対し、Gartner などは「市場区分ごとのレポート」で評価します。両者は1対1では対応しません。下表は**私の見立て**による対応づけで、レポートの範囲は各原本で確認してください。

%%LAYER_MAP%%

## 比較するときの注意

- **評価の軸が違う**: Gartner の Magic Quadrant は「実行力」と「ビジョンの完全性」を見る。本サイトの数値（売上・受注残・設備投資）は規模を示すもので、優劣の評価ではない。
- **範囲が違う**: 同じ企業名でも、評価されているのは特定の製品に限る。
- **時期が違う**: レポートの発行時期と、本サイトの決算数値の時点が一致しない。
- **ベンダー発表のバイアス**: 評価が高かった企業ほど発表する。低い評価は発表されにくい。

## 追加するには

`data/evaluations.yml` に1行足します。

```yaml
- {source: Gartner, report: Magic Quadrant for ○○, year: 2026, target: <サービスidまたは企業id>, position: Leader, note: 補足, url: "出典URL", conf: 2}
```

Gartner 以外（IDC、Forrester、ITR など）も `source` を変えて同じ形式で足せます。層との対応は `data/layers.yml` の `analyst` に書きます。

## 未調査の区分

- Gartner の HYPE CYCLE や Market Guide（位置づけの形式が異なるため、別の欄が必要）
- 日本市場の調査（IDC Japan、ITR など）
- サーバー機器・半導体・SI 分野のレポート

## Gartner の区分（2026年・確認できた範囲）

Gartner は市場ごとに別々の Magic Quadrant を出しており、全体を1つの区分にまとめた一覧はありません。本サイトでは、層に対応しうる市場だけを登録しています（対応づけは本サイトの見立て）。

| Magic Quadrant | 公開時期 | 対応する層 | 登録した企業（本サイトの対象のみ） |
|---|---|---|---|
| Strategic Cloud Platform Services | 2026年 | クラウド・データセンター | AWS、Google Cloud、OCI、Azure |
| Cloud AI Infrastructure（初版。Google は「AI Infrastructure」と呼称） | 2026年7月 | クラウド・データセンター | Google、Amazon、Microsoft、Oracle、CoreWeave、Cloudflare |
| Enterprise AI Coding Agents | 2026年5月 | アプリ・サービス | Claude Code、Codex、GitHub Copilot ほか |
| Conversational AI Platforms | 2026年7月 | アプリ・サービス | Google |
| Customer Data Platforms | 2026年1月 | アプリ・サービス | Salesforce、Oracle、Adobe |
| AI Agent Management Platforms（初版） | 2026年 | プラットフォーム | Microsoft、Amazon |
| Observability Platforms | 2026年7月 | プラットフォーム | IBM、Cisco（Splunk）、Microsoft、Amazon、HPE |

- 上の表の位置づけは、ベンダーの発表または報道に基づきます。Gartner のレポート本文は確認していません。
- 日本企業は、いずれの市場でも掲載を確認できませんでした（未確認を含む）。
- 半導体・装置・材料・SI などの層には、対応する Magic Quadrant を確認できていません。これらは第三者評価で比較できない層です。
- Datadog・Dynatrace・Grafana Labs など、本サイトの対象外の企業の位置づけは登録していません。
