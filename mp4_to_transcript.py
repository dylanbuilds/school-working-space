#!/usr/bin/env python3
"""
MP4 to Transcript Converter

Extracts audio from MP4 files and generates a markdown transcript
using OpenAI's Whisper speech recognition model.
"""

import argparse
import os
import sys
import tempfile
import subprocess
from pathlib import Path
from datetime import datetime

try:
    import whisper
except ImportError:
    print("Error: whisper not installed. Run: pip install openai-whisper")
    sys.exit(1)


def check_ffmpeg():
    """Check if ffmpeg is available."""
    try:
        subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            check=True
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def extract_audio(mp4_path: str, audio_path: str) -> bool:
    """Extract audio from MP4 file using ffmpeg."""
    try:
        subprocess.run(
            [
                "ffmpeg", "-i", mp4_path,
                "-vn",  # No video
                "-acodec", "pcm_s16le",  # PCM format for best compatibility
                "-ar", "16000",  # 16kHz sample rate (optimal for Whisper)
                "-ac", "1",  # Mono
                "-y",  # Overwrite output
                audio_path
            ],
            capture_output=True,
            check=True
        )
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error extracting audio: {e.stderr.decode()}")
        return False


def transcribe_audio(audio_path: str, model_name: str = "base") -> dict:
    """Transcribe audio using Whisper."""
    print(f"Loading Whisper model '{model_name}'...")
    model = whisper.load_model(model_name)

    print("Transcribing audio (this may take a while)...")
    result = model.transcribe(audio_path, verbose=False)

    return result


def format_timestamp(seconds: float) -> str:
    """Format seconds as HH:MM:SS."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)

    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def generate_markdown(result: dict, source_file: str, include_timestamps: bool = True) -> str:
    """Generate markdown content from transcription result."""
    lines = []

    # Header
    lines.append(f"# Transcript: {Path(source_file).stem}")
    lines.append("")
    lines.append(f"**Source:** {Path(source_file).name}")
    lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    if result.get("language"):
        lines.append(f"**Detected Language:** {result['language']}")

    lines.append("")
    lines.append("---")
    lines.append("")

    # Full transcript
    lines.append("## Full Transcript")
    lines.append("")
    lines.append(result["text"].strip())
    lines.append("")

    # Timestamped segments
    if include_timestamps and result.get("segments"):
        lines.append("---")
        lines.append("")
        lines.append("## Timestamped Segments")
        lines.append("")

        for segment in result["segments"]:
            start = format_timestamp(segment["start"])
            text = segment["text"].strip()
            lines.append(f"**[{start}]** {text}")
            lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Convert MP4 video to transcript markdown file",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s video.mp4                    # Basic usage
  %(prog)s video.mp4 -o transcript.md   # Custom output file
  %(prog)s video.mp4 -m medium          # Use medium model (more accurate)
  %(prog)s video.mp4 --no-timestamps    # Skip timestamped segments

Models (accuracy vs speed):
  tiny    - Fastest, least accurate
  base    - Good balance (default)
  small   - Better accuracy
  medium  - High accuracy
  large   - Best accuracy, slowest
        """
    )

    parser.add_argument(
        "input",
        help="Path to MP4 file"
    )
    parser.add_argument(
        "-o", "--output",
        help="Output markdown file (default: <input>_transcript.md)"
    )
    parser.add_argument(
        "-m", "--model",
        default="base",
        choices=["tiny", "base", "small", "medium", "large"],
        help="Whisper model to use (default: base)"
    )
    parser.add_argument(
        "--no-timestamps",
        action="store_true",
        help="Don't include timestamped segments"
    )

    args = parser.parse_args()

    # Validate input file
    input_path = Path(args.input).resolve()
    if not input_path.exists():
        print(f"Error: File not found: {args.input}")
        sys.exit(1)

    if input_path.suffix.lower() != ".mp4":
        print(f"Warning: File doesn't have .mp4 extension: {args.input}")

    # Check ffmpeg
    if not check_ffmpeg():
        print("Error: ffmpeg not found. Please install ffmpeg:")
        print("  Ubuntu/Debian: sudo apt install ffmpeg")
        print("  macOS: brew install ffmpeg")
        print("  Windows: https://ffmpeg.org/download.html")
        sys.exit(1)

    # Determine output path
    if args.output:
        output_path = Path(args.output).resolve()
    else:
        output_path = input_path.parent / f"{input_path.stem}_transcript.md"

    print(f"Input: {input_path}")
    print(f"Output: {output_path}")
    print(f"Model: {args.model}")
    print()

    # Process in temp directory
    with tempfile.TemporaryDirectory() as temp_dir:
        audio_path = os.path.join(temp_dir, "audio.wav")

        # Extract audio
        print("Extracting audio from video...")
        if not extract_audio(str(input_path), audio_path):
            sys.exit(1)
        print("Audio extracted successfully.")
        print()

        # Transcribe
        result = transcribe_audio(audio_path, args.model)
        print()
        print("Transcription complete!")
        print()

        # Generate markdown
        markdown = generate_markdown(
            result,
            str(input_path),
            include_timestamps=not args.no_timestamps
        )

        # Write output
        output_path.write_text(markdown, encoding="utf-8")
        print(f"Transcript saved to: {output_path}")


if __name__ == "__main__":
    main()
