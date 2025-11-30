# Subtitle Generator

This repository contains two small CLI utilities to work with video subtitles:

- `generate_subtitles.py` — transcribes (and optionally translates) video files to `.srt` subtitle files using Whisper.
- `merge_subtitles.py` — merges `.srt` files into videos (embedding subtitles using `ffmpeg`) or combines multiple `.srt`/`.docx` files into single files.

## Requirements

- Python 3.8+ (3.10 recommended)
- ffmpeg (system binary) — make sure `ffmpeg` is on your PATH.
- The Python dependencies listed in `requirements.txt`.

Note: For GPU/CUDA acceleration, you must install a CUDA-enabled build of PyTorch. See the PyTorch site for the appropriate command for your CUDA version.

## Quick setup (Windows PowerShell)

1. Open PowerShell and navigate to the project folder:

```powershell
cd C:\Users\amira\workspace\subtitle-generator
```

2. Create a virtual environment (regular venv) and activate it:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Install the requirements (CPU-only `torch` by default). If you want CUDA, follow the instructions on pytorch.org to install the correct `torch` wheel before running the next command.

```powershell
pip install -r requirements.txt
```

(If you need CUDA-enabled PyTorch, run the PyTorch installation command from https://pytorch.org/ for your CUDA version, e.g. the `pip` wheel URL.)

4. Ensure `ffmpeg` is installed and available from PowerShell (`ffmpeg -version`). If it is not installed, download it from https://ffmpeg.org/ or use a package manager.

## Usage

### 1) Generate subtitles for videos

This script scans the given folder (recursively) for video files and creates `.srt` files next to each video.

```powershell
python generate_subtitles.py C:\path\to\videos
```

Translate to a target language (default assumes English):

```powershell
python generate_subtitles.py C:\path\to\videos --lang he
```

Note: The code will automatically load `ivrit-ai/whisper-large-v3` when `--lang he` is specified to improve Hebrew results (make sure your environment has access to that model if necessary).

### 2) Merge `.srt` into video files

This script finds video files with matching `.srt` files and creates a new video with embedded subtitles (adds `_subbed` to the filename).

```powershell
python merge_subtitles.py C:\path\to\videos
```

Supported containers: `.mp4`, `.mkv`, `.avi`, `.mov`, `.flv`. For `.mkv` the script will keep SRT subtitles in the container; for `.mp4` it uses `mov_text` subtitles.

### 3) Merge all `.srt` files to a single text file

```powershell
python merge_subtitles.py C:\path\to\folder --to-txt merged.txt
```

The generated `merged.txt` will include a header with each `.srt` filename before its contents.

### 4) Merge `.docx` files into a single `.docx`

```powershell
python merge_subtitles.py C:\path\to\folder --to-docx merged.docx
```

This merges all `.docx` files found recursively into one document. Each file gets a filename header and a page break between documents.

## Git / GitHub

To initialize a git repository and push to GitHub:

```powershell
cd C:\Users\amira\workspace\subtitle-generator
git init
git add .
git commit -m "Initial import: subtitle-generator"
# create a GitHub repo (via the website or CLI) then add remote and push:
git remote add origin https://github.com/<your-username>/<repo-name>.git
git branch -M main
git push -u origin main
```

## Notes and troubleshooting

- If `torch.cuda.is_available()` returns `False` even though you have an NVIDIA GPU, ensure:
  - NVIDIA drivers are installed and `nvidia-smi` works.
  - You installed a CUDA-enabled `torch` build matching your CUDA/drivers.
  - Restart PowerShell after driver installation.

- `whisper` (OpenAI Whisper) requires `ffmpeg` in the PATH.

- If some `.docx` files fail to merge, the script will print a warning and insert an error note in the merged document. Complex documents (with advanced OOXML features) might not be copied perfectly.

## License

MIT
---
