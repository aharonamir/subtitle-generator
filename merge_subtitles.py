import sys
import argparse
from pathlib import Path
import subprocess
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_BREAK

VIDEO_EXTS = {".mp4", ".mkv", ".avi", ".mov", ".flv"}

# File patterns for different modes
SRT_PATTERN = "*.srt"
DOCX_PATTERN = "*.docx"

def find_video_srt_pairs(folder: Path):
    pairs = []
    for video_path in folder.rglob("*"):
        if video_path.is_file() and video_path.suffix.lower() in VIDEO_EXTS:
            srt_path = video_path.with_suffix(".srt")
            if srt_path.exists():
                print(f'found srt: {srt_path}')
                pairs.append((video_path, srt_path))
    return pairs

def merge_subtitles(video_path: Path, srt_path: Path):
    print(f"🎬 Processing: {video_path.name}")
    output_path = video_path.with_stem(f"{video_path.stem}_subbed")
    
    # Determine output format and subtitle codec based on container
    output_ext = video_path.suffix
    if output_ext.lower() == '.mkv':
        subtitle_codec = "srt"         # MKV can handle SRT subtitles directly
    else:
        subtitle_codec = "mov_text"    # For MP4 and other formats
    
    try:
        subprocess.run([
            "ffmpeg", "-i", str(video_path),
            "-i", str(srt_path),
            "-c:v", "copy",            # Copy video stream without re-encoding
            "-c:a", "copy",            # Copy audio stream without re-encoding
            "-c:s", subtitle_codec,    # Use appropriate subtitle codec
            "-y",                      # Overwrite output file if it exists
            str(output_path)
        ], check=True)
        print(f"✅ Created: {output_path}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error processing {video_path.name}: {e}")
        return False

def merge_srt_to_txt(folder: Path, output_file: Path):
    print("📝 Merging SRT files to text...")
    srt_files = list(folder.rglob(SRT_PATTERN))
    
    if not srt_files:
        print("⚠️ No .srt files found in the folder.")
        return False
    
    with open(output_file, "w", encoding="utf-8") as out:
        for srt_path in srt_files:
            # Write file name as header
            out.write(f"\n{'='*80}\n")
            out.write(f"📺 {srt_path.name}\n")
            out.write(f"{'='*80}\n\n")
            
            # Write SRT content
            with open(srt_path, "r", encoding="utf-8") as srt:
                out.write(srt.read())
            out.write("\n\n")
    
    print(f"✅ Merged {len(srt_files)} SRT files into: {output_file}")
    return True

def merge_docx_files(folder: Path, output_file: Path):
    print("📝 Merging DOCX files...")
    docx_files = list(folder.rglob(DOCX_PATTERN))
    
    if not docx_files:
        print("⚠️ No .docx files found in the folder.")
        return False
    
    # Create a new document for the merged content
    merged_doc = Document()
    
    for idx, docx_path in enumerate(docx_files):
        try:
            # Add a page break before each document (except the first one)
            if idx > 0:
                merged_doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            
            # Add document title
            title = merged_doc.add_paragraph()
            title.add_run(f"📄 {docx_path.name}").bold = True
            merged_doc.add_paragraph("=" * 80)
            
            try:
                # Add content from the source document
                source_doc = Document(docx_path)
                
                # Copy paragraphs with their formatting
                for para in source_doc.paragraphs:
                    # Create a new paragraph in the merged document
                    new_para = merged_doc.add_paragraph()
                    # Copy the paragraph's style if it exists
                    if para.style:
                        new_para.style = para.style
                    
                    # Copy runs (text and formatting)
                    for run in para.runs:
                        new_run = new_para.add_run(run.text)
                        # Copy run's formatting
                        new_run.bold = run.bold
                        new_run.italic = run.italic
                        new_run.underline = run.underline
                        new_run.font.size = run.font.size
                        if run.font.name:
                            new_run.font.name = run.font.name
                
                # Copy tables
                for table in source_doc.tables:
                    new_table = merged_doc.add_table(rows=len(table.rows), cols=len(table.columns))
                    for i, row in enumerate(table.rows):
                        for j, cell in enumerate(row.cells):
                            new_table.cell(i, j).text = cell.text
                
                print(f"✅ Added content from: {docx_path.name}")
            
            except Exception as e:
                print(f"⚠️ Error reading content from {docx_path.name}: {e}")
                # Add error message to the document
                merged_doc.add_paragraph(f"[Error reading content from this file: {e}]")
        
        except Exception as e:
            print(f"❌ Error processing {docx_path.name}: {e}")
            continue
    
    # Save the merged document
    try:
        merged_doc.save(output_file)
        print(f"✅ Merged {len(docx_files)} DOCX files into: {output_file}")
        return True
    except Exception as e:
        print(f"❌ Error saving merged document: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description='Merge subtitle files into videos or combine into a single file')
    parser.add_argument('folder', type=str, help='Folder containing files to process')
    parser.add_argument('--to-txt', type=str, help='Merge all SRT files into a single text file')
    parser.add_argument('--to-docx', type=str, help='Merge all DOCX files into a single document')
    args = parser.parse_args()

    folder = Path(args.folder)
    if not folder.exists() or not folder.is_dir():
        print(f"❌ Folder not found: {folder}")
        sys.exit(1)

    if args.to_txt:
        # Merge SRT files to text
        output_file = Path(args.to_txt)
        merge_srt_to_txt(folder, output_file)
    elif args.to_docx:
        # Merge DOCX files
        output_file = Path(args.to_docx)
        merge_docx_files(folder, output_file)
    else:
        # Merge subtitles into videos
        pairs = find_video_srt_pairs(folder)
        if not pairs:
            print("⚠️ No matching video/subtitle pairs found.")
            return
            
        print(f"🔍 Found {len(pairs)} video/subtitle pairs")
        for video_path, srt_path in pairs:
            merge_subtitles(video_path, srt_path)

if __name__ == "__main__":
    main()
