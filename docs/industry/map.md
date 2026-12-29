# 業界マップ: 生成 AI（基盤モデル）

!!! note "作成方針"
    関係線は公開情報で確認できた主なもののみです。出資額や条件は各社ページの出典を参照してください。

```mermaid
flowchart TB
    subgraph LAB[基盤モデル開発]
        ANT[Anthropic<br/>Claude]
        OAI[OpenAI<br/>GPT]
        GOO[Google DeepMind<br/>Gemini]
    end
    subgraph CLOUD[クラウド・計算基盤]
        AWS[Amazon / AWS]
        GCP[Google Cloud]
        AZ[Microsoft Azure]
    end
    subgraph CHIP[半導体]
        NV[NVIDIA]
        TPU[Google TPU]
        TRN[AWS Trainium]
    end
    AWS -- 出資・主要クラウド --> ANT
    GOO -- 出資 --> ANT
    ANT -- 計算資源 --> TRN
    ANT -- 計算資源 --> TPU
    OAI --- AZ
    AZ --- NV
    GOO --- GCP
```

## 見方

- 上段: モデルを開発する企業（今後も追加します）。
- 中段: 計算資源を提供するクラウド。出資と取引が重なる点が論点です。
- 下段: 学習・推論に使う半導体。

詳細は [企業一覧](../companies/index.md) から。
