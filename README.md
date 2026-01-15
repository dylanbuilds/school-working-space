# MP4 Transcript Converter

Convert MP4 videos to text transcripts automatically using OpenAI's Whisper speech recognition.

## Requirements

- Python 3.8+
- ffmpeg

## Installation

1. Install ffmpeg:
   ```bash
   # Ubuntu/Debian
   sudo apt install ffmpeg

   # macOS
   brew install ffmpeg

   # Windows: Download from https://ffmpeg.org/download.html
   ```

2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Basic usage:
```bash
python mp4_to_transcript.py video.mp4
```

This creates `video_transcript.md` in the same folder.

### Options

```bash
# Specify output file
python mp4_to_transcript.py video.mp4 -o my_transcript.md

# Use a more accurate model (slower)
python mp4_to_transcript.py video.mp4 -m medium

# Skip timestamped segments (just get full text)
python mp4_to_transcript.py video.mp4 --no-timestamps
```

### Models

| Model  | Speed   | Accuracy | RAM Required |
|--------|---------|----------|--------------|
| tiny   | Fastest | Lower    | ~1 GB        |
| base   | Fast    | Good     | ~1 GB        |
| small  | Medium  | Better   | ~2 GB        |
| medium | Slow    | High     | ~5 GB        |
| large  | Slowest | Best     | ~10 GB       |

## Output

The tool generates a Markdown file containing:
- Full transcript text
- Timestamped segments (optional)
- Metadata (source file, date, detected language)
