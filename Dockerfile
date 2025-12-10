FROM python:3.10-slim

# 基本ツール
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libgl1 \
    && rm -rf /var/lib/apt/lists/*

# 作業ディレクトリ
WORKDIR /app

# 依存関係のみコピーしてインストール
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# アプリケーションコードをコピー
COPY app/ /app/

# print文などが即時出力されるようにバッファなし
ENV PYTHONUNBUFFERED=1

CMD ["python", "main.py"]