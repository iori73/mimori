# 🎨 Podcast Thumbnail Image Generation System

このドキュメントは、「Bilingual Nature」シリーズのサムネイル画像を Gemini で生成するためのプロンプトシステムです。

---

## 📋 Overview

### 使用ツール
- **Google Gemini** (Pro モード / 画像生成機能有効)
- **スタイル**: Impressionism（印象派絵画風）
- **アスペクト比**: 1:1（正方形 / Spotify推奨）

### 生成フロー
```
1. スタイルリファレンス画像をアップロード
2. シリーズ情報からプロンプトを生成
3. Gemini で画像生成
4. 必要に応じて修正プロンプトで調整
5. ダウンロードして images/[series]/ に保存
```

---

## 🖼️ Step 1: スタイルリファレンス画像

### 推奨する参照画像の特徴
新しいチャットを開始するたびに、以下の特徴を持つ画像を 2-4 枚アップロードしてください：

| 特徴 | 説明 |
|------|------|
| **スタイル** | 印象派風の油絵タッチ |
| **筆致** | 厚塗り、可視的なブラシストローク |
| **色彩** | 鮮やかで自然な色使い |
| **構図** | シンプルで主題が明確 |
| **背景** | 抽象的・ぼかし気味 |

### サンプルリファレンスの説明
```
既に生成済みの良い画像（スズメの絵など）を参照画像として再利用することで、
シリーズ全体のスタイルを統一できます。
```

---

## 🎯 Step 2: 基本プロンプトテンプレート

### Template A: シンプル版（単発画像用）

```
Draw [SUBJECT] painting with Impressionism style. abstract painting like attachments, aspect ratio 1:1
```

**例:**
```
Draw moss painting with Impressionism style. abstract painting like attachments, aspect ratio 1:1
```

### Template B: 詳細版（シリーズ用）

```
Draw [SUBJECT] painting with Impressionism style. abstract painting like attachments, aspect ratio 1:1.
this is "[EPISODE_NUMBER]. [EPISODE_TITLE_JP] ([EPISODE_TITLE_EN])" in "[SERIES_TITLE_JP]".

[EPISODE_NUMBER]. [EPISODE_TITLE_JP] ([EPISODE_TITLE_EN])
テーマ: [THEME_KEYWORDS]
プロンプト:
> [DETAILED_VISUAL_DESCRIPTION]
```

---

## 📝 Step 3: シリーズ別プロンプト生成

以下のテンプレートを使って、各シリーズのエピソードごとにプロンプトを生成します。

### 🔥 熱水噴出孔 (Hydrothermal Vent) シリーズ

```
Draw Hydrothermal Vent painting with Impressionism style. abstract painting like attachments, aspect ratio 1:1.
this is "[N]. [TITLE_JP] ([TITLE_EN])" in "熱水噴出孔シリーズ".

テーマ: [KEYWORDS]
プロンプト:
> [VISUAL_DESCRIPTION]
```

| EP | タイトル | テーマ | Visual Description |
|----|---------|--------|-------------------|
| 1 | 深海4000m、光のない世界に生命がいた | 深海、暗黒、発見 | Deep ocean abyss, 4000 meters depth, complete darkness with subtle bioluminescence, mysterious depths, single beam of light from submersible |
| 2 | 太陽に頼らない生き方〜化学合成細菌の驚異 | 化学合成、バクテリア | Microscopic view of chemosynthetic bacteria, glowing energy without sun, deep sea minerals, sulfur compounds |
| 3 | 巨大チューブワームの秘密 | チューブワーム、共生 | Giant red-tipped tube worms (Riftia), swaying in thermal currents, vibrant red against dark water, colony formation |
| 4 | 深海のオアシス〜熱水噴出孔の生物多様性 | 生態系、多様性 | Thriving ecosystem around vent, white crabs, shrimp, various creatures, abundance of life in darkness |
| 5 | 生命の起源への手がかり | 生命の起源、原始地球 | Primordial Earth scene, early ocean, volcanic activity, emergence of life, ancient chemistry |
| 6 | 宇宙生命探査への示唆 | 宇宙、エウロパ | Europa's ice surface with underwater vent visible beneath, space exploration, alien ocean worlds |

### 🌿 苔 (Moss) シリーズ

```
Draw Moss painting with Impressionism style. abstract painting like attachments, aspect ratio 1:1.
this is "[N]. [TITLE_JP] ([TITLE_EN])" in "苔シリーズ".

テーマ: [KEYWORDS]
プロンプト:
> [VISUAL_DESCRIPTION]
```

| EP | タイトル | テーマ | Visual Description |
|----|---------|--------|-------------------|
| 1 | 足元の小宇宙〜コケってそもそも何？ | 苔の基本、小さな世界 | Macro view of moss forest, tiny green world, spore capsules, morning dew drops, miniature landscape |
| 2 | わびさびの緑〜日本人とコケの深い関係 | 日本文化、苔庭 | Japanese moss garden, stone lantern, temple atmosphere, peaceful green carpet, zen aesthetic |
| 3 | 極限環境のサバイバー | 乾燥耐性、復活 | Dried moss transforming to vibrant green, water droplet revival, resilience, survival |
| 4 | 環境の番人〜コケが教えてくれること | 環境指標、大気汚染 | Moss as environmental indicator, cityscape with clean/polluted contrast, monitoring nature |
| 5 | 小さな世界の大きな可能性 | 繁殖、利用 | Moss spores releasing into air, floating particles, reproduction cycle, future applications |

### 🌙 月 (Moon) シリーズ

```
Draw Moon painting with Impressionism style. abstract painting like attachments, aspect ratio 1:1.
this is "[N]. [TITLE_JP] ([TITLE_EN])" in "月シリーズ".

テーマ: [KEYWORDS]
プロンプト:
> [VISUAL_DESCRIPTION]
```

| EP | タイトル | テーマ | Visual Description |
|----|---------|--------|-------------------|
| 1 | 月とは何か〜私たちの最も近い隣人 | 月の基本 | Full moon in night sky, craters visible, Earth's companion, celestial beauty |
| 2 | 潮の満ち引き〜月が海を動かす | 潮汐、引力 | Ocean tides, moonrise over sea, gravitational pull visualized, water movement |
| 3 | 生命のリズム〜月と生き物たち | 生物リズム | Nocturnal creatures under moonlight, coral spawning, biological rhythms |
| 4 | 月と文化〜人類の想像力 | 文化、神話 | Moon in various cultural representations, mythology, human connection |
| 5 | 月探査〜人類の挑戦 | 探査、宇宙開発 | Lunar surface, astronaut footprint, Earth rising, exploration |

### 🍄 キノコ (Mushroom) シリーズ

```
Draw Mushroom painting with Impressionism style. abstract painting like attachments, aspect ratio 1:1.
this is "[N]. [TITLE_JP] ([TITLE_EN])" in "キノコシリーズ".

テーマ: [KEYWORDS]
プロンプト:
> [VISUAL_DESCRIPTION]
```

| EP | タイトル | テーマ | Visual Description |
|----|---------|--------|-------------------|
| 1 | キノコってそもそも何？ | 菌類の基本 | Various mushrooms in forest floor, fungal diversity, decomposer role |
| 2 | 森のインターネット〜菌糸ネットワーク | 菌根、ネットワーク | Underground mycelium network connecting trees, glowing connections, forest communication |
| 3 | 発酵の魔法〜キノコと食文化 | 発酵、食品 | Fermentation process, koji mold, sake brewing, culinary mushrooms |
| 4 | 薬としてのキノコ | 薬用キノコ | Medicinal mushrooms, reishi, shiitake, health and healing |
| 5 | キノコの未来 | 新素材、環境 | Futuristic applications, mycelium materials, sustainable packaging |

### 🫖 お茶 (Tea) シリーズ

```
Draw Tea painting with Impressionism style. abstract painting like attachments, aspect ratio 1:1.
this is "[N]. [TITLE_JP] ([TITLE_EN])" in "お茶シリーズ".

テーマ: [KEYWORDS]
プロンプト:
> [VISUAL_DESCRIPTION]
```

| EP | タイトル | テーマ | Visual Description |
|----|---------|--------|-------------------|
| 1 | お茶ってそもそも何？ | 茶の基本 | Tea plant (Camellia sinensis), fresh leaves, morning mist in tea field |
| 2 | お茶の歴史〜葉から文化へ | 歴史、伝播 | Ancient tea trading routes, historical journey, East meets West |
| 3 | お茶と健康 | 健康効果 | Steaming tea cup, antioxidants visualization, wellness |
| 4 | 淹れ方の科学 | 抽出、温度 | Perfect brewing moment, water temperature, timing, tea ceremony elements |
| 5 | お茶の未来 | サステナビリティ | Sustainable tea farming, future of tea culture, innovation |

### 🌱 土 (Soil) シリーズ

```
Draw Soil painting with Impressionism style. abstract painting like attachments, aspect ratio 1:1.
this is "[N]. [TITLE_JP] ([TITLE_EN])" in "土シリーズ".

テーマ: [KEYWORDS]
プロンプト:
> [VISUAL_DESCRIPTION]
```

| EP | タイトル | テーマ | Visual Description |
|----|---------|--------|-------------------|
| 1 | 土ってそもそも何？ | 土の基本 | Cross-section of soil layers, rich dark earth, roots penetrating |
| 2 | 土と農業 | 農業、食糧 | Fertile farmland, crops growing, soil as foundation of agriculture |
| 3 | 土の中の生き物たち | 土壌生物 | Underground ecosystem, earthworms, microorganisms, busy soil life |
| 4 | 土と炭素〜気候変動との関係 | 炭素貯蔵 | Carbon cycle in soil, sequestration, climate connection |
| 5 | 土の未来 | 土壌保全 | Regenerative agriculture, healthy soil future, sustainability |

### 🛢️ 石油 (Oil) シリーズ

```
Draw Oil painting with Impressionism style. abstract painting like attachments, aspect ratio 1:1.
this is "[N]. [TITLE_JP] ([TITLE_EN])" in "石油シリーズ".

テーマ: [KEYWORDS]
プロンプト:
> [VISUAL_DESCRIPTION]
```

| EP | タイトル | テーマ | Visual Description |
|----|---------|--------|-------------------|
| 1 | 石油ってそもそも何？ | 石油の基本 | Ancient marine organisms becoming oil, geological time, formation process |
| 2 | 石油の歴史 | 歴史、産業革命 | Oil derricks, industrial revolution, historical transformation |
| 3 | 石油と環境 | 環境問題 | Contrast of oil industry and nature, environmental impact |
| 4 | 石油の代替 | 再生可能エネルギー | Transition energy sources, solar, wind, sustainable alternatives |
| 5 | 石油の未来 | 脱炭素 | Post-oil future, green technology, energy transformation |

### 🏯 日本庭園 (Japanese Garden) シリーズ

```
Draw Japanese Garden painting with Impressionism style. abstract painting like attachments, aspect ratio 1:1.
this is "[N]. [TITLE_JP] ([TITLE_EN])" in "日本庭園シリーズ".

テーマ: [KEYWORDS]
プロンプト:
> [VISUAL_DESCRIPTION]
```

| EP | タイトル | テーマ | Visual Description |
|----|---------|--------|-------------------|
| 1 | 日本庭園の哲学 | 哲学、自然観 | Zen garden overview, borrowed scenery (shakkei), harmony with nature |
| 2 | 松〜永遠の緑 | 松、象徴 | Majestic pine tree, trained branches, evergreen symbolism |
| 3 | 竹〜しなやかな強さ | 竹、成長 | Bamboo grove, swaying in wind, flexibility and strength |
| 4 | 梅〜春の訪れ | 梅、花見 | Plum blossoms, early spring, delicate pink flowers on gnarled branches |
| 5 | 苔と石〜静寂の美 | 苔、石組み | Moss-covered stones, karesansui (dry garden), tranquil beauty |

---

## 🔄 Step 4: 修正プロンプト

生成結果が期待と異なる場合、以下のテンプレートで修正を依頼します。

### 修正プロンプト Template

```
"[前回のプロンプト]"での出力についてですが、[問題点の説明]。
なので添付の画像を参照した上で、特徴を学習し先程の出力を修正してください。
```

### よくある修正パターン

#### パターン1: スタイルが違う場合
```
出力された画像が写真のようにリアルすぎます。
添付画像のような、筆のタッチが見える印象派風の油絵スタイルで再生成してください。
```

#### パターン2: 主題が違う場合
```
[不要な要素]が含まれていますが、これは[理由]により適切ではありません。
[正しい要素]に修正してください。
```

#### パターン3: 色彩の調整
```
全体的に[暗すぎ/明るすぎ]です。
[シリーズ名]シリーズは[明るめ/落ち着いた]トーンで統一したいので、調整してください。
```

#### パターン4: 構図の調整
```
主題が小さすぎて目立ちません。
サムネイル画像として使用するため、主題をもっと大きく中央に配置してください。
```

---

## 📦 Step 5: バッチ生成スクリプト

シリーズ全体のプロンプトを一括生成するためのテンプレートです。

### シリーズ一括生成プロンプト

```
以下のシリーズについて、各エピソードの画像生成プロンプトを作成してください。

【シリーズ情報】
- シリーズ名（日本語）: [シリーズ名]
- シリーズ名（英語）: [Series Name]
- エピソード数: [N]

【エピソード一覧】
1. [EP1タイトル]
2. [EP2タイトル]
3. [EP3タイトル]
...

【出力形式】
各エピソードについて以下の形式で出力:

---
## Episode [N]: [タイトル]

### プロンプト
```
Draw [Subject] painting with Impressionism style. abstract painting like attachments, aspect ratio 1:1.
this is "[N]. [タイトル_JP] ([タイトル_EN])" in "[シリーズ名]シリーズ".

テーマ: [キーワード3-5個]
プロンプト:
> [詳細なビジュアル説明 50-100 words]
```

### ビジュアルのポイント
- [ポイント1]
- [ポイント2]
- [ポイント3]
---
```

---

## 💾 Step 6: ファイル保存規則

生成した画像は以下のルールで保存します：

```
images/
└── [series_name]/
    ├── 01.png  # Episode 1
    ├── 02.png  # Episode 2
    ├── 03.png  # Episode 3
    ├── 04.png  # Episode 4
    ├── 05.png  # Episode 5
    └── 06.png  # Episode 6 (if exists)
```

### 画像仕様
| 項目 | 推奨値 |
|------|--------|
| 形式 | PNG |
| サイズ | 1400x1400px 以上 |
| アスペクト比 | 1:1 |
| カラーモード | RGB |

---

## ✅ チェックリスト

### 生成前
- [ ] スタイルリファレンス画像を準備した
- [ ] シリーズ全体のテーマを把握した
- [ ] 各エピソードのプロンプトを準備した

### 生成中
- [ ] Gemini に画像モードを選択した
- [ ] Pro モードを選択した
- [ ] リファレンス画像をアップロードした
- [ ] プロンプトを入力した

### 生成後
- [ ] スタイルの一貫性を確認した
- [ ] 主題が明確に表現されているか確認した
- [ ] 適切な解像度でダウンロードした
- [ ] 正しいファイル名で保存した
- [ ] images/[series]/ に配置した

---

## 💡 Tips

### 良い画像生成のコツ

1. **最初のリファレンスが重要**
   - 最初にアップロードする参照画像がスタイルを決定する
   - 同じチャット内なら一貫したスタイルが維持される

2. **具体的な描写**
   - 抽象的な概念も具体的なビジュアルに落とし込む
   - 「化学合成」→「暗い海底で光る細菌のコロニー」

3. **色彩の指定**
   - シリーズごとにカラーパレットを意識
   - 熱水噴出孔：暗い青、赤、オレンジ
   - 苔：緑、茶色、白
   - 月：銀、青、黒

4. **反復修正**
   - 1回で完璧な画像は難しい
   - 修正プロンプトで段階的に調整

5. **シリーズの統一感**
   - 同じチャット内で続けて生成することで統一感が出る
   - 別のチャットで生成する場合は、前の画像をリファレンスにする

---

## 📚 参考リンク

- [Google Gemini](https://gemini.google.com/)
- [Spotify Podcast Image Guidelines](https://podcasters.spotify.com/)

---

*Last Updated: 2026-01-09*

