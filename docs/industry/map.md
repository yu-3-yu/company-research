# 業界マップ: 生成 AI（基盤モデル）

!!! note "作成方針"
    - 国別の枠で、**企業名**とその**サービス・モデル名**を併記しています（例: 企業 Anthropic ＝ サービス Claude）。
    - 関係線は公開情報で確認できた主なもののみです。日本企業の情報は二次情報が中心です。

## マップ

```mermaid
flowchart TB
    subgraph US[米国]
        ANT["企業: Anthropic<br/>サービス: Claude / Claude Code"]
        OAI["企業: OpenAI<br/>サービス: ChatGPT / GPT"]
        GOO["企業: Google DeepMind<br/>サービス: Gemini"]
        AWS["企業: Amazon<br/>サービス: AWS / Bedrock / Trainium"]
        MS["企業: Microsoft<br/>サービス: Azure / Copilot"]
        NV["企業: NVIDIA<br/>製品: GPU"]
    end
    subgraph JP[日本]
        SB["企業: ソフトバンク<br/>モデル: Sarashina"]
        NEC["企業: NEC<br/>モデル: cotomi"]
        NTT["企業: NTTデータ<br/>モデル: tsuzumi 2"]
        FJ["企業: 富士通<br/>モデル: Takane"]
        PFN["企業: Preferred Networks<br/>モデル: PLaMo"]
        JV["新会社: 日本AI基盤モデル開発<br/>目標: 1兆パラメーター級"]
        ANTJ["Anthropic 日本法人（東京）"]
        SBO["合弁: SB OAI Japan<br/>サービス: Crystal intelligence"]
    end
    AWS -- 出資・主要クラウド --> ANT
    GOO -- 出資 --> ANT
    MS -- 出資 --> ANT
    NV -- 出資 --> ANT
    MS -- 約27%出資 --> OAI
    NV -- 出資 --> OAI
    OAI --- SBO
    SB --- SBO
    ANT --- ANTJ
    SB --> JV
    NEC --> JV
    PFN -. 技術連携予定 .-> JV
```

## 企業・サービス一覧

| 国 | 企業名 | サービス・モデル名 | 業界での役割 | 確度 |
|---|---|---|---|---|
| 米国 | [Anthropic](../companies/anthropic.md) | Claude、Claude Code | 基盤モデル開発 | <span class="badge badge-2">二次</span> |
| 米国 | [OpenAI](../companies/openai.md) | ChatGPT、GPT、Codex | 基盤モデル開発 | <span class="badge badge-2">二次</span> |
| 米国 | Google DeepMind（Alphabet） | Gemini | 基盤モデル開発 | <span class="badge badge-2">二次</span> |
| 米国 | Amazon | AWS、Bedrock、Trainium | クラウド・半導体。Anthropic に出資 | <span class="badge badge-2">二次</span> |
| 米国 | Microsoft | Azure、Copilot | クラウド。Anthropic に出資、OpenAI に約 27% 出資 | <span class="badge badge-2">二次</span> |
| 米国 | NVIDIA | GPU | 半導体。Anthropic に出資 | <span class="badge badge-2">二次</span> |
| 日本 | ソフトバンク | Sarashina | 国産基盤モデル。新会社の中心 | <span class="badge badge-2">二次</span> |
| 日本 | NEC | cotomi（v3） | 国産基盤モデル。新会社の中心 | <span class="badge badge-2">二次</span> |
| 日本 | NTTデータ | tsuzumi 2 | 国産基盤モデル | <span class="badge badge-2">二次</span> |
| 日本 | 富士通 | Takane（32B） | 国産基盤モデル | <span class="badge badge-2">二次</span> |
| 日本 | Preferred Networks | PLaMo（3.0 Prime） | 国産基盤モデル。新会社と技術連携予定 | <span class="badge badge-2">二次</span> |
| 日本 | SB OAI Japan（ソフトバンクと OpenAI の合弁） | Crystal intelligence | OpenAI の企業向けサービスを日本で提供（2025年11月設立、50:50） | <span class="badge badge-2">二次</span> |
| 日本 | 日本AI基盤モデル開発（新会社） | （開発中） | 2026年4月設立。ソフトバンク・NEC・ホンダ・ソニーグループが参画 | <span class="badge badge-3">未確認</span> |

!!! warning "確度の注意"
    - 新会社の参加企業数・出資規模は記事によって食い違います（約10社、三メガバンク等を含む8社など）。**確認できたのはソフトバンク・NEC・ホンダ・ソニーグループの4社の設立**までです。
    - tsuzumi 2、Sarashina、cotomi v3、Takane 32B、PLaMo の5モデルは、政府の生成 AI 基盤「源内」で2026年度に評価・試用される対象と報じられています。
    - NEC と Anthropic の提携（2026年4月発表との記事）は、一次情報や主要報道で確認できていないため、図には載せていません。

## 日本と Anthropic

Anthropic は2025年10月に東京オフィスを開設し、アジア太平洋で最初の拠点としました。あわせて日本の AI セーフティ・インスティテュートと協力覚書を結んでいます（[公式発表](https://www.anthropic.com/news/opening-our-tokyo-office)）。日本の責任者は東條英俊氏と報じられています。

## 見方

- 国の枠: 本社所在国。米国企業が計算資源・半導体を握り、日本は国産モデルの育成を進める構図です。
- 米国側の上段は基盤モデル、下段はクラウドと半導体（Anthropic への出資者を兼ねる）。

詳細は [企業一覧](../companies/index.md)、横並びは [比較表](comparison.md) から。
