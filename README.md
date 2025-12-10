# vid2sub

動画ファイルから字幕を抽出し、JSON形式で保存するツールです。  
OCR (PaddleOCR) を用いて動画フレーム内の字幕を認識し、タイムスタンプ付きのテキストデータを生成します。

## 特徴

- **動画ファイル入力**: 事前に用意した動画ファイルを対象に処理  
- **OCRによる字幕抽出**: PaddleOCRを利用して日本語字幕を認識  
- **タイムスタンプ付き**: 開始・終了時間を保持した字幕データを生成  
- **JSON出力**: 検索やRAGシステムに活用可能な構造化データを保存  

## ユースケース

- 講義動画やプレゼン動画の文字起こし  
- 社内研修動画の字幕生成  
- 個人制作動画の字幕抽出  
- RAG (Retrieval-Augmented Generation) のデータセット作成  

※ YouTubeなど外部サービスからの直接ダウンロードは行わず、**手元にある動画ファイルを対象**としています。

## プロジェクト構造

```
vid2sub/
├── Dockerfile
├── requirements.txt
├── README.md
└── app/
    ├── main.py
    ├── ocr.py
    ├── utils.py
    └── data/
        ├── video.mp4      # ← ここに動画ファイルを配置
        └── output.json    # ← 実行後に生成される
```

## セットアップ

### 1. リポジトリをクローン

```bash
git clone https://github.com/yourname/vid2sub.git
cd vid2sub
```

### 2. 動画ファイルを配置

処理対象の動画ファイルを以下の場所に配置してください:

```
app/data/video.mp4
```

### 3. Dockerイメージをビルド

```bash
docker build -t vid2sub .
```

### 4. コンテナを実行

```bash
docker run --rm -v $(pwd)/app/data:/app/data vid2sub
```

**オプション付きで実行する場合:**

```bash
docker run --rm -v $(pwd)/app/data:/app/data vid2sub \
  python main.py \
  --video-path data/video.mp4 \
  --output-json data/output.json \
  --frame-interval 30 \
  --score-threshold 0.7
```

## コマンドラインオプション

| オプション | デフォルト値 | 説明 |
|-----------|------------|------|
| `--video-path` | `data/video.mp4` | 入力動画ファイルのパス |
| `--output-json` | `data/output.json` | 出力JSONファイルのパス |
| `--frame-interval` | `30` | フレーム間隔（例: 30 → 約1秒ごとに処理 @30fps） |
| `--x-margin` | `20` | 左右に残す余白ピクセル数 |
| `--score-threshold` | `0.7` | OCR結果の信頼度スコア閾値 |
| `--ratio` | `0.8` | フレーム下側の切り出し割合（例: 0.8 → 下8割を切り出す） |

## 実行結果

字幕抽出後、以下のファイルが生成されます:

```
app/data/output.json
```

### 出力例

```json
[
  {
    "id": 1,
    "start": 0.0,
    "end": 2.5,
    "text": "こんにちは"
  },
  {
    "id": 2,
    "start": 3.0,
    "end": 5.0,
    "text": "今日は字幕抽出のデモです"
  }
]
```

## 技術スタック

- Python 3.10
- OpenCV
- PaddleOCR
- Docker

## 注意事項

- 本ツールは**ローカルにある動画ファイルのみ**を対象としています。
- YouTubeなど外部サービスからの動画ダウンロード機能は含まれていません。
- 利用する動画は著作権や利用規約に従ってください。

## ライセンス

MIT License