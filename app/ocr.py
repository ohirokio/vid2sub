import cv2
from paddleocr import PaddleOCR
from tqdm import tqdm


def crop_frame(frame, ratio=0.8, x_margin=20):
    """
    フレームから下部分を切り出す関数

    Parameters
    ----------
    frame : np.ndarray
        OpenCVで読み込んだ動画フレーム (高さ×幅×3 の配列)
    ratio : float, default=0.8
        下側の割合を指定 (例: 0.8 → 下8割を切り出す)
    x_margin : int, default=20
        左右に残す余白ピクセル数 (端の文字が切れないようにする)

    Returns
    -------
    roi : np.ndarray
        切り出された領域 (Region of Interest)
    """
    h, w, _ = frame.shape
    y_start = int(h * (1 - ratio))  # 上側を除外
    x_start = max(0, x_margin)
    x_end = min(w, w - x_margin)
    return frame[y_start:h, x_start:x_end]


def reconstruct_text(result, score_threshold=0.7, line_threshold=30):
    """
    OCR結果からテキストを再構成する関数

    Parameters
    ----------
    result : list
        PaddleOCRの出力結果
    score_threshold : float, default=0.7
        信頼度スコアの閾値 (これ以上の文字だけ採用)
    line_threshold : int, default=30
        行クラスタリングの際のy座標差の許容値 (px)

    Returns
    -------
    sentence : str
        行ごとに並べ替えたテキスト
    """
    if not result or not result[0]:
        return ""
    res = result[0]
    rec_texts = res.get("rec_texts", [])
    rec_scores = res.get("rec_scores", [])
    rec_boxes = res.get("rec_boxes", [])

    items = []
    for text, score, box in zip(rec_texts, rec_scores, rec_boxes):
        if score >= score_threshold:
            x_min, y_min, x_max, y_max = box
            items.append((y_min, x_min, text))

    items.sort(key=lambda x: x[0])
    lines, current_line, prev_y = [], [], None

    for y, x, text in items:
        if prev_y is None or abs(y - prev_y) < line_threshold:
            current_line.append((x, text))
        else:
            current_line.sort(key=lambda t: t[0])
            lines.append("".join([t[1] for t in current_line]))
            current_line = [(x, text)]
        prev_y = y

    if current_line:
        current_line.sort(key=lambda t: t[0])
        lines.append("".join([t[1] for t in current_line]))

    return "\n".join(lines)


def extract_subtitles(video_path: str, frame_interval=30, x_margin=20, score_threshold=0.7, ratio=0.8):
    """
    動画から字幕を抽出する関数

    Parameters
    ----------
    video_path : str
        入力動画ファイルのパス
    frame_interval : int, default=30
        フレーム間隔 (例: 30 → 約1秒ごとに処理 @30fps)
    x_margin : int, default=20
        左右に残す余白ピクセル数 (crop_frame に渡す)
    score_threshold : float, default=0.7
        OCR結果の信頼度スコア閾値
    ratio : float, default=0.8
        フレーム下側の切り出し割合
    """
    ocr = PaddleOCR(use_textline_orientation=True, lang="japan")
    cap = cv2.VideoCapture(video_path)

    # 動画の総フレーム数とFPSを取得
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    duration = total_frames / fps if fps > 0 else 0

    # 処理対象フレーム数を計算
    process_frames = total_frames // frame_interval

    print(f"動画情報: {total_frames} フレーム, {fps:.2f} FPS, {duration:.2f} 秒")
    print(f"処理対象: {process_frames} フレーム (間隔: {frame_interval})")

    subtitles, idx = [], 1
    prev_start, prev_text, prev_end = None, None, None
    frame_idx = 0

    # tqdmでプログレスバーを表示
    with tqdm(total=total_frames, desc="字幕抽出中", unit="フレーム") as pbar:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if frame_idx % frame_interval == 0:
                ts = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
                roi = crop_frame(frame, ratio=ratio, x_margin=x_margin)
                result = ocr.predict(roi)
                text = reconstruct_text(result, score_threshold=score_threshold)

                if text:
                    if prev_text is None:
                        prev_text, prev_start, prev_end = text, ts, ts
                    elif text == prev_text:
                        prev_end = ts
                    else:
                        subtitles.append((idx, prev_start, prev_end, prev_text))
                        idx += 1
                        prev_text, prev_start, prev_end = text, ts, ts

                # プログレスバーの説明を更新（現在のタイムスタンプと検出された字幕数）
                pbar.set_postfix({"時刻": f"{ts:.1f}秒", "字幕数": len(subtitles)})

            frame_idx += 1
            pbar.update(1)

    if prev_text is not None:
        duration = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
        subtitles.append((idx, prev_start, duration, prev_text))

    cap.release()
    print(f"\n抽出完了: {len(subtitles)} 個の字幕を検出しました")
    return subtitles
