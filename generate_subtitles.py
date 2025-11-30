import sys
import whisper
import srt
import datetime as dt
from pathlib import Path
import torch
import argparse


VIDEO_EXTS = {".mp4", ".mkv", ".avi", ".mov", ".flv"}


def scan_videos(folder: Path):
    videos = []
    for path in folder.rglob("*"):
        if path.is_file() and path.suffix.lower() in VIDEO_EXTS:
            videos.append(path)
    return videos


def transcribe_video(model, video_path: Path, target_lang: str = None):
    print(f"🎬 Transcribing: {video_path.name}")
    if target_lang and target_lang != "en":
        print(f"🔄 Translating to {target_lang}")
        result = model.transcribe(str(video_path), task="translate", language=target_lang)
    else:
        result = model.transcribe(str(video_path), language="en")
    return result["segments"]


def segments_to_srt(segments):
    subtitles = []
    for seg in segments:
        start = dt.timedelta(seconds=seg["start"])
        end = dt.timedelta(seconds=seg["end"])
        content = seg["text"].strip()
        subtitles.append(
            srt.Subtitle(
                index=seg["id"] + 1,
                start=start,
                end=end,
                content=content
            )
        )
    return srt.compose(subtitles)


def main():
    parser = argparse.ArgumentParser(description='Generate subtitles for videos')
    parser.add_argument('folder', type=str, help='Folder containing video files')
    parser.add_argument('--lang', '-l', type=str, default='en', 
                      help='Target language (e.g., en, es, fr, de, etc.)')
    args = parser.parse_args()

    folder = Path(args.folder)
    if not folder.exists() or not folder.is_dir():
        print(f"❌ Folder not found: {folder}")
        sys.exit(1)

    videos = scan_videos(folder)
    if not videos:
        print("⚠️ No video files found in the folder.")
        return

    print(f"CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"CUDA device count: {torch.cuda.device_count()}")
        print(f"CUDA device name: {torch.cuda.get_device_name(0)}")
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    model = whisper.load_model("medium").to(device)  # change to 'medium' or 'large' if you want
    print(f"Model device: {next(model.parameters()).device}")

    for video in videos:
        segments = transcribe_video(model, video, args.lang)
        srt_text = segments_to_srt(segments)
        out_path = video.with_suffix(".srt")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(srt_text)
        print(f"✅ Subtitles saved: {out_path}")


if __name__ == "__main__":
    main()
