import os
import json


def format_timestamp(seconds: float) -> str:
    """秒数をSRT形式のタイムスタンプに変換"""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds - int(seconds)) * 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def save_json(subtitles, path: str):
    """SRT情報をJSON形式に変換して保存"""
    json_data = []
    for idx, start, end, text in subtitles:
        json_data.append({"id": idx, "start": start, "end": end, "text": text})
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(json_data, f, ensure_ascii=False, indent=2)
