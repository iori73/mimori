# Transcript to Audio Converter

マークダウン形式のトランスクリプトを、複数の話者で音声化するスクリプトです。

## スクリプト一覧

| スクリプト | 用途 | 入力ディレクトリ |
|-----------|------|-----------------|
| `transcript_to_audio.py` | 日本語のみ | `transcripts/` |
| `transcript_to_audio_bilingual.py` | 日英バイリンガル | `transcripts_bilingual/` |

## 必要要件

### システム要件
- Python 3.8以上
- ffmpeg（音声ファイルの処理に必要）

### ffmpegのインストール

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install ffmpeg
```

**Windows:**
[ffmpeg公式サイト](https://ffmpeg.org/download.html)からダウンロード

### Pythonパッケージのインストール

```bash
# 仮想環境の作成（推奨）
python3 -m venv venv
source venv/bin/activate

# パッケージのインストール
pip install -r requirements.txt
```

または個別に:
```bash
pip install edge-tts
```

---

## 日本語スクリプト（transcript_to_audio.py）

日本語のみのトランスクリプト用スクリプトです。

### 使い方

```bash
source venv/bin/activate

# 単一ファイルの変換
python scripts/transcript_to_audio.py transcripts/moss/ep01_what_is_moss.md

# シリーズ全体の変換
python scripts/transcript_to_audio.py transcripts/moss/

# 全トランスクリプトの変換
python scripts/transcript_to_audio.py transcripts/
```

### 話者と音声

| 話者 | 音声 | 言語 |
|------|------|------|
| タク | `ja-JP-KeitaNeural` | 日本語（男性） |
| リオ | `ja-JP-NanamiNeural` | 日本語（女性） |

---

## バイリンガルスクリプト（transcript_to_audio_bilingual.py）

日本語と英語が混在するトランスクリプト用スクリプトです。話者名から言語を自動判別し、適切な音声を割り当てます。

### 使い方

```bash
source venv/bin/activate

# 単一ファイルの変換
python scripts/transcript_to_audio_bilingual.py transcripts_bilingual/hydrothermal_vent/ep01_discovery.md

# シリーズ全体の変換
python scripts/transcript_to_audio_bilingual.py transcripts_bilingual/hydrothermal_vent/

# 全バイリンガルトランスクリプトの変換
python scripts/transcript_to_audio_bilingual.py transcripts_bilingual/
```

### 話者と音声

| 話者 | 音声 | 言語 |
|------|------|------|
| タク | `ja-JP-KeitaNeural` | 日本語（男性） |
| リオ | `ja-JP-NanamiNeural` | 日本語（女性） |
| Taku | `en-US-GuyNeural` | 英語（男性） |
| Rio | `en-US-JennyNeural` | 英語（女性） |

### バイリンガルトランスクリプトの形式

```markdown
# Hydrothermal Vent Series Episode 1
## 4000 Meters Deep - Life Exists in a World Without Light

---

**Taku**: Welcome to Shinkai Radio.

**Rio**: I'm Rio from Shinkai Radio.

---

**タク**: 深海ラジオ。このポッドキャストは...

**リオ**: パーソナリティを務めます、深海ラジオのリオです。

---
```

---

## 共通オプション

両方のスクリプトで使用できるオプション:

| オプション | 説明 | デフォルト |
|-----------|------|----------|
| `-o, --output` | 出力ディレクトリ | `audio/` または `audio/bilingual/` |
| `--rate` | 話速調整（例: `+10%`, `-20%`） | `+0%` |
| `--pause` | セリフ間のポーズ（ミリ秒） | `300` |
| `--list-voices` | 利用可能な音声一覧を表示 | - |

### 利用可能な音声を確認

```bash
# 日本語音声
python scripts/transcript_to_audio.py --list-voices

# バイリンガル音声（日本語＋英語）
python scripts/transcript_to_audio_bilingual.py --list-voices
```

---

## 出力

変換された音声ファイルは以下の構造で保存されます:

```
audio/
├── moss/                           # 日本語のみ
│   └── ep01_what_is_moss/
│       └── ep01_what_is_moss.mp3
├── tea/
│   └── ...
└── bilingual/                      # バイリンガル
    └── hydrothermal_vent/
        └── ep01_discovery/
            └── ep01_discovery.mp3
```

---

## 利用可能な音声一覧

### 日本語音声

| 音声名 | 性別 | 特徴 |
|-------|------|------|
| `ja-JP-NanamiNeural` | 女性 | スタンダード |
| `ja-JP-KeitaNeural` | 男性 | スタンダード |
| `ja-JP-AoiNeural` | 女性 | 明るい |
| `ja-JP-DaichiNeural` | 男性 | 落ち着いた |
| `ja-JP-MayuNeural` | 女性 | 優しい |
| `ja-JP-NaokiNeural` | 男性 | プロフェッショナル |
| `ja-JP-ShioriNeural` | 女性 | フレンドリー |

### 英語音声

| 音声名 | 性別 | 特徴 |
|-------|------|------|
| `en-US-JennyNeural` | 女性 | スタンダード |
| `en-US-GuyNeural` | 男性 | スタンダード |
| `en-US-AriaNeural` | 女性 | プロフェッショナル |
| `en-US-DavisNeural` | 男性 | フレンドリー |
| `en-US-AmberNeural` | 女性 | 温かみ |
| `en-US-AndrewNeural` | 男性 | ナチュラル |

---

## トラブルシューティング

### "ffmpeg not found" エラー
ffmpegがインストールされていないか、PATHに含まれていません。
上記のインストール手順を確認してください。

### 音声が生成されない
- インターネット接続を確認してください（Edge TTSはオンラインサービスです）
- トランスクリプトの形式が正しいか確認してください

### 音声が途切れる
`--pause`オプションでセリフ間のポーズを調整してください:
```bash
python scripts/transcript_to_audio.py transcripts/moss/ --pause 500
```

---

## 技術的な詳細

- **TTS エンジン**: Microsoft Edge TTS（無料・制限なし）
- **音声結合**: ffmpegを使用
- **対応フォーマット**: MP3出力

## ライセンス

- Edge TTS: Microsoft Edge Read Aloudサービスを使用
- 生成された音声の利用については、Microsoftの利用規約に従ってください
