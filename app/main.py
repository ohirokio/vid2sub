import os
import argparse
from utils import save_json
from ocr import extract_subtitles

VIDEO_PATH = "data/video.mp4"  # 事前に用意した動画ファイル
OUTPUT_JSON = "data/output.json"


def main():
    parser = argparse.ArgumentParser(description="動画から字幕を抽出してJSONに保存するツール")
    parser.add_argument(
        "--video-path", type=str, default=VIDEO_PATH, help="入力動画ファイルのパス (デフォルト: data/video.mp4)"
    )
    parser.add_argument(
        "--output-json", type=str, default=OUTPUT_JSON, help="出力JSONファイルのパス (デフォルト: data/output.json)"
    )
    parser.add_argument("--frame-interval", type=int, default=30, help="フレーム間隔 (例: 30 → 約1秒ごとに処理 @30fps)")
    parser.add_argument("--x-margin", type=int, default=20, help="左右に残す余白ピクセル数")
    parser.add_argument("--score-threshold", type=float, default=0.7, help="OCR結果の信頼度スコア閾値 (デフォルト: 0.7)")
    parser.add_argument("--ratio", type=float, default=0.8, help="フレーム下側の切り出し割合 (例: 0.8 → 下8割を切り出す)")

    args = parser.parse_args()

    if not os.path.exists(args.video_path):
        raise FileNotFoundError(
            f"動画ファイルが見つかりません: {args.video_path}\n事前に動画ファイルを data/ フォルダに配置してください。"
        )

    print("Extracting subtitles...")
    subs = extract_subtitles(
        video_path=args.video_path,
        frame_interval=args.frame_interval,
        x_margin=args.x_margin,
        score_threshold=args.score_threshold,
        ratio=args.ratio,
    )

    print("Saving JSON file...")
    save_json(subs, args.output_json)

    print(f"Done! Subtitles saved to {args.output_json}")


if __name__ == "__main__":
    main()
