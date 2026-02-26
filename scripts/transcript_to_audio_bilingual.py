#!/usr/bin/env python3
"""
Bilingual Transcript to Audio Converter
========================================
Converts bilingual (Japanese + English) markdown transcripts with multiple 
speakers to audio files using Edge TTS.

This script handles transcripts where:
- Japanese dialogue uses speakers: アレックス, サラ
- English dialogue uses speakers: Alex, Sara

Each speaker is automatically assigned the appropriate language voice.

Usage:
    python transcript_to_audio_bilingual.py <input_file_or_directory> [output_directory]
    
Examples:
    # Convert a single file
    python transcript_to_audio_bilingual.py transcripts_bilingual/hydrothermal_vent/ep01_discovery.md
    
    # Convert all files in a directory
    python transcript_to_audio_bilingual.py transcripts_bilingual/hydrothermal_vent/
    
    # Convert all bilingual transcripts
    python transcript_to_audio_bilingual.py transcripts_bilingual/
"""

import asyncio
import re
import os
import sys
import tempfile
import argparse
import subprocess
import shutil
from pathlib import Path
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple

try:
    import edge_tts
except ImportError:
    print("Error: edge-tts is not installed. Please run:")
    print("  pip install edge-tts")
    sys.exit(1)


# ============================================================================
# Configuration
# ============================================================================

# Bilingual voice configuration
# Using Multilingual voices so the same character sounds consistent in both languages
VOICE_CONFIG = {
    # Both Japanese and English speakers use the same multilingual voice
    "アレックス": "en-US-BrianMultilingualNeural",  # Male (multilingual)
    "サラ": "en-US-EmmaMultilingualNeural",         # Female (multilingual)
    "Alex": "en-US-BrianMultilingualNeural",        # Male (same voice as アレックス)
    "Sara": "en-US-EmmaMultilingualNeural",         # Female (same voice as サラ)
    # Default voices
    "default_ja": "en-US-EmmaMultilingualNeural",
    "default_en": "en-US-EmmaMultilingualNeural",
    "default": "en-US-EmmaMultilingualNeural",
}

# Audio settings
PAUSE_BETWEEN_LINES_MS = 300  # Pause between dialogue lines (milliseconds)
PAUSE_BETWEEN_SECTIONS_MS = 800  # Pause for section breaks (---)

# Speaking rate adjustment (can be -50% to +100%)
SPEAKING_RATE = "+0%"


# ============================================================================
# Data Classes
# ============================================================================

@dataclass
class DialogueLine:
    """Represents a single line of dialogue."""
    speaker: str
    text: str
    line_number: int
    is_section_break: bool = False
    language: str = "unknown"  # "ja", "en", or "unknown"


@dataclass
class ParsedTranscript:
    """Represents a parsed transcript file."""
    title: str
    subtitle: str
    lines: List[DialogueLine]
    source_file: Path


# ============================================================================
# Markdown Parser
# ============================================================================

class TranscriptParser:
    """Parses markdown transcripts into structured dialogue."""
    
    # Pattern to match speaker lines: **Speaker**: Text
    DIALOGUE_PATTERN = re.compile(r'^\*\*([^*]+)\*\*:\s*(.+)$')
    
    # Pattern to match title (# Title)
    TITLE_PATTERN = re.compile(r'^#\s+(.+)$')
    
    # Pattern to match subtitle (## Subtitle)
    SUBTITLE_PATTERN = re.compile(r'^##\s+(.+)$')
    
    # Pattern for section breaks
    SECTION_BREAK_PATTERN = re.compile(r'^---+$')
    
    # Japanese speakers (for language detection)
    JAPANESE_SPEAKERS = {"アレックス", "サラ"}
    ENGLISH_SPEAKERS = {"Alex", "Sara"}
    
    def _detect_language(self, speaker: str) -> str:
        """Detect language based on speaker name."""
        if speaker in self.JAPANESE_SPEAKERS:
            return "ja"
        elif speaker in self.ENGLISH_SPEAKERS:
            return "en"
        else:
            # Fallback: check if speaker name contains Japanese characters
            if any('\u3040' <= c <= '\u309f' or '\u30a0' <= c <= '\u30ff' or '\u4e00' <= c <= '\u9fff' for c in speaker):
                return "ja"
            return "en"
    
    def parse_file(self, file_path: Path) -> ParsedTranscript:
        """Parse a markdown file into a structured transcript."""
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.split('\n')
        dialogue_lines: List[DialogueLine] = []
        title = ""
        subtitle = ""
        
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            
            # Skip empty lines
            if not line:
                continue
            
            # Check for title
            title_match = self.TITLE_PATTERN.match(line)
            if title_match and not title:
                title = title_match.group(1)
                continue
            
            # Check for subtitle
            subtitle_match = self.SUBTITLE_PATTERN.match(line)
            if subtitle_match and not subtitle:
                subtitle = subtitle_match.group(1)
                continue
            
            # Check for section break
            if self.SECTION_BREAK_PATTERN.match(line):
                dialogue_lines.append(DialogueLine(
                    speaker="",
                    text="",
                    line_number=line_num,
                    is_section_break=True
                ))
                continue
            
            # Check for dialogue
            dialogue_match = self.DIALOGUE_PATTERN.match(line)
            if dialogue_match:
                speaker = dialogue_match.group(1).strip()
                text = dialogue_match.group(2).strip()
                
                # Skip lines that are just "..." or empty
                if text and text != "...":
                    language = self._detect_language(speaker)
                    dialogue_lines.append(DialogueLine(
                        speaker=speaker,
                        text=text,
                        line_number=line_num,
                        language=language
                    ))
        
        return ParsedTranscript(
            title=title,
            subtitle=subtitle,
            lines=dialogue_lines,
            source_file=file_path
        )
    
    def get_speakers(self, transcript: ParsedTranscript) -> List[str]:
        """Get unique speakers from the transcript."""
        speakers = set()
        for line in transcript.lines:
            if line.speaker and not line.is_section_break:
                speakers.add(line.speaker)
        return sorted(speakers)
    
    def get_language_stats(self, transcript: ParsedTranscript) -> Dict[str, int]:
        """Get statistics about languages in the transcript."""
        stats = {"ja": 0, "en": 0, "unknown": 0}
        for line in transcript.lines:
            if not line.is_section_break:
                stats[line.language] = stats.get(line.language, 0) + 1
        return stats


# ============================================================================
# Text-to-Speech Engine
# ============================================================================

class EdgeTTSEngine:
    """Handles text-to-speech conversion using Edge TTS."""
    
    def __init__(self, voice_config: Dict[str, str], rate: str = "+0%"):
        self.voice_config = voice_config
        self.rate = rate
    
    def get_voice(self, speaker: str) -> str:
        """Get the voice for a speaker."""
        return self.voice_config.get(speaker, self.voice_config.get("default", "en-US-JennyNeural"))
    
    async def synthesize(self, text: str, speaker: str, output_path: Path) -> bool:
        """Synthesize text to audio file."""
        voice = self.get_voice(speaker)
        
        try:
            communicate = edge_tts.Communicate(text, voice, rate=self.rate)
            await communicate.save(str(output_path))
            return True
        except Exception as e:
            print(f"  Error synthesizing text: {e}")
            return False
    
    async def synthesize_lines(
        self, 
        lines: List[DialogueLine], 
        temp_dir: Path,
        progress_callback: Optional[callable] = None
    ) -> List[Tuple[DialogueLine, Optional[Path]]]:
        """Synthesize multiple lines to temporary audio files."""
        results = []
        
        for i, line in enumerate(lines):
            if line.is_section_break:
                results.append((line, None))
                continue
            
            output_path = temp_dir / f"line_{i:04d}.mp3"
            success = await self.synthesize(line.text, line.speaker, output_path)
            
            if success:
                results.append((line, output_path))
            else:
                results.append((line, None))
            
            if progress_callback:
                progress_callback(i + 1, len(lines), line.speaker, line.language, line.text[:50])
        
        return results


# ============================================================================
# Audio Merger (Using ffmpeg directly)
# ============================================================================

class AudioMerger:
    """Merges multiple audio files into a single file using ffmpeg."""
    
    def __init__(
        self, 
        pause_between_lines_ms: int = 300,
        pause_between_sections_ms: int = 800
    ):
        self.pause_between_lines = pause_between_lines_ms
        self.pause_between_sections = pause_between_sections_ms
        
        # Check if ffmpeg is available
        self.ffmpeg_path = shutil.which("ffmpeg")
        if not self.ffmpeg_path:
            print("Warning: ffmpeg not found. Audio merging may fail.")
    
    def _create_silence(self, duration_ms: int, output_path: Path) -> bool:
        """Create a silent audio file using ffmpeg."""
        try:
            duration_sec = duration_ms / 1000.0
            cmd = [
                self.ffmpeg_path,
                "-f", "lavfi",
                "-i", f"anullsrc=r=24000:cl=mono",
                "-t", str(duration_sec),
                "-acodec", "libmp3lame",
                "-y",
                str(output_path)
            ]
            subprocess.run(cmd, capture_output=True, check=True)
            return True
        except Exception as e:
            print(f"  Error creating silence: {e}")
            return False
    
    def merge(
        self, 
        audio_files: List[Tuple[DialogueLine, Optional[Path]]], 
        output_path: Path,
        temp_dir: Path
    ) -> bool:
        """Merge audio files into a single output file using ffmpeg concat."""
        if not self.ffmpeg_path:
            print("Error: ffmpeg is required for audio merging")
            return False
        
        try:
            # Create list of files to concat
            file_list_path = temp_dir / "files.txt"
            files_to_concat = []
            
            # Create silence files
            silence_short = temp_dir / "silence_short.mp3"
            silence_long = temp_dir / "silence_long.mp3"
            
            self._create_silence(self.pause_between_lines, silence_short)
            self._create_silence(self.pause_between_sections, silence_long)
            
            for line, audio_path in audio_files:
                if line.is_section_break:
                    # Add a longer pause for section breaks
                    if silence_long.exists():
                        files_to_concat.append(silence_long)
                elif audio_path and audio_path.exists():
                    # Add the audio segment
                    files_to_concat.append(audio_path)
                    # Add pause between lines
                    if silence_short.exists():
                        files_to_concat.append(silence_short)
            
            if not files_to_concat:
                print("No audio files to merge")
                return False
            
            # Write file list for ffmpeg concat
            with open(file_list_path, 'w', encoding='utf-8') as f:
                for file_path in files_to_concat:
                    # Escape single quotes in path
                    escaped_path = str(file_path).replace("'", "'\\''")
                    f.write(f"file '{escaped_path}'\n")
            
            # Run ffmpeg concat
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            cmd = [
                self.ffmpeg_path,
                "-f", "concat",
                "-safe", "0",
                "-i", str(file_list_path),
                "-acodec", "libmp3lame",
                "-b:a", "128k",
                "-y",
                str(output_path)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"  ffmpeg error: {result.stderr}")
                return False
            
            return True
            
        except Exception as e:
            print(f"Error merging audio: {e}")
            return False


# ============================================================================
# Main Converter
# ============================================================================

class TranscriptToAudioConverter:
    """Main converter that orchestrates the conversion process."""
    
    def __init__(
        self,
        voice_config: Dict[str, str] = VOICE_CONFIG,
        speaking_rate: str = SPEAKING_RATE,
        pause_between_lines_ms: int = PAUSE_BETWEEN_LINES_MS,
        pause_between_sections_ms: int = PAUSE_BETWEEN_SECTIONS_MS
    ):
        self.parser = TranscriptParser()
        self.tts_engine = EdgeTTSEngine(voice_config, speaking_rate)
        self.merger = AudioMerger(pause_between_lines_ms, pause_between_sections_ms)
    
    def _progress_callback(self, current: int, total: int, speaker: str, language: str, text: str):
        """Display progress during conversion."""
        percent = (current / total) * 100
        lang_icon = "🇯🇵" if language == "ja" else "🇺🇸"
        print(f"  [{current}/{total}] ({percent:.0f}%) {lang_icon} {speaker}: {text}...")
    
    async def convert_file(self, input_path: Path, output_path: Path) -> bool:
        """Convert a single transcript file to audio."""
        print(f"\n{'='*60}")
        print(f"Converting: {input_path.name}")
        print(f"{'='*60}")
        
        # Parse the transcript
        print("\n[1/4] Parsing transcript...")
        transcript = self.parser.parse_file(input_path)
        speakers = self.parser.get_speakers(transcript)
        lang_stats = self.parser.get_language_stats(transcript)
        
        print(f"  Title: {transcript.title}")
        print(f"  Subtitle: {transcript.subtitle}")
        print(f"  Speakers: {', '.join(speakers)}")
        print(f"  Dialogue lines: {len([l for l in transcript.lines if not l.is_section_break])}")
        print(f"  Languages: Japanese={lang_stats['ja']}, English={lang_stats['en']}")
        
        # Create temporary directory for audio segments
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Synthesize audio for each line
            print(f"\n[2/4] Synthesizing audio...")
            audio_files = await self.tts_engine.synthesize_lines(
                transcript.lines,
                temp_path,
                self._progress_callback
            )
            
            # Count successful conversions
            successful = sum(1 for _, path in audio_files if path is not None)
            print(f"\n  Successfully synthesized: {successful}/{len(transcript.lines)} lines")
            
            # Merge audio files
            print(f"\n[3/4] Merging audio files...")
            success = self.merger.merge(audio_files, output_path, temp_path)
            
            if success:
                # Get file size
                size_mb = output_path.stat().st_size / (1024 * 1024)
                print(f"\n[4/4] Complete!")
                print(f"  Output: {output_path}")
                print(f"  Size: {size_mb:.2f} MB")
                return True
            else:
                print(f"\n[4/4] Failed to create output file")
                return False
    
    async def convert_directory(
        self, 
        input_dir: Path, 
        output_dir: Path,
        recursive: bool = True
    ) -> Dict[str, bool]:
        """Convert all transcript files in a directory."""
        results = {}
        
        # Find all markdown files
        if recursive:
            md_files = list(input_dir.rglob("*.md"))
        else:
            md_files = list(input_dir.glob("*.md"))
        
        if not md_files:
            print(f"No markdown files found in {input_dir}")
            return results
        
        print(f"\nFound {len(md_files)} transcript files to convert")
        
        for md_file in sorted(md_files):
            # Create output path preserving directory structure
            relative_path = md_file.relative_to(input_dir)
            output_path = output_dir / relative_path.with_suffix('.mp3')
            
            success = await self.convert_file(md_file, output_path)
            results[str(md_file)] = success
        
        # Print summary
        print(f"\n{'='*60}")
        print("CONVERSION SUMMARY")
        print(f"{'='*60}")
        successful = sum(1 for v in results.values() if v)
        print(f"  Total files: {len(results)}")
        print(f"  Successful: {successful}")
        print(f"  Failed: {len(results) - successful}")
        
        return results


# ============================================================================
# CLI
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Convert bilingual (Japanese + English) markdown transcripts to audio",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Convert a single bilingual file
  python transcript_to_audio_bilingual.py transcripts_bilingual/hydrothermal_vent/ep01_discovery.md
  
  # Convert all files in a directory
  python transcript_to_audio_bilingual.py transcripts_bilingual/hydrothermal_vent/
  
  # Convert with custom output directory
  python transcript_to_audio_bilingual.py transcripts_bilingual/ --output audio/bilingual/
  
  # List available voices
  python transcript_to_audio_bilingual.py --list-voices

Speaker to Voice Mapping:
  - アレックス (Japanese) → ja-JP-KeitaNeural (Male)
  - サラ (Japanese) → ja-JP-NanamiNeural (Female)
  - Alex (English)  → en-US-GuyNeural (Male)
  - Sara (English)   → en-US-JennyNeural (Female)
        """
    )
    
    parser.add_argument(
        "input",
        nargs="?",
        help="Input file or directory containing bilingual markdown transcripts"
    )
    
    parser.add_argument(
        "-o", "--output",
        help="Output directory for audio files (default: audio/bilingual/)"
    )
    
    parser.add_argument(
        "--list-voices",
        action="store_true",
        help="List available voices for bilingual conversion"
    )
    
    parser.add_argument(
        "--rate",
        default="+0%",
        help="Speaking rate adjustment (e.g., '+10%%', '-20%%')"
    )
    
    parser.add_argument(
        "--pause",
        type=int,
        default=300,
        help="Pause between dialogue lines in milliseconds (default: 300)"
    )
    
    args = parser.parse_args()
    
    # List voices option
    if args.list_voices:
        print("\n" + "="*50)
        print("BILINGUAL VOICE CONFIGURATION")
        print("="*50)
        
        print("\nJapanese Voices:")
        print("-" * 40)
        ja_voices = [
            ("ja-JP-NanamiNeural", "Female", "Standard"),
            ("ja-JP-KeitaNeural", "Male", "Standard"),
            ("ja-JP-AoiNeural", "Female", "Cheerful"),
            ("ja-JP-DaichiNeural", "Male", "Calm"),
            ("ja-JP-MayuNeural", "Female", "Gentle"),
            ("ja-JP-NaokiNeural", "Male", "Professional"),
            ("ja-JP-ShioriNeural", "Female", "Friendly"),
        ]
        for voice, gender, style in ja_voices:
            print(f"  {voice:<25} ({gender}, {style})")
        
        print("\nEnglish Voices:")
        print("-" * 40)
        en_voices = [
            ("en-US-JennyNeural", "Female", "Standard"),
            ("en-US-GuyNeural", "Male", "Standard"),
            ("en-US-AriaNeural", "Female", "Professional"),
            ("en-US-DavisNeural", "Male", "Friendly"),
            ("en-US-AmberNeural", "Female", "Warm"),
            ("en-US-AndrewNeural", "Male", "Natural"),
        ]
        for voice, gender, style in en_voices:
            print(f"  {voice:<25} ({gender}, {style})")
        
        print("\nCurrent Speaker Configuration:")
        print("-" * 40)
        print("  Japanese:")
        print(f"    アレックス → {VOICE_CONFIG['アレックス']} (Male)")
        print(f"    サラ → {VOICE_CONFIG['サラ']} (Female)")
        print("  English:")
        print(f"    Alex → {VOICE_CONFIG['Alex']} (Male)")
        print(f"    Sara  → {VOICE_CONFIG['Sara']} (Female)")
        return
    
    # Check for ffmpeg
    if not shutil.which("ffmpeg"):
        print("Error: ffmpeg is not installed or not in PATH")
        print("Install with: brew install ffmpeg (macOS) or apt install ffmpeg (Linux)")
        sys.exit(1)
    
    # Check for input
    if not args.input:
        parser.print_help()
        return
    
    input_path = Path(args.input)
    
    if not input_path.exists():
        print(f"Error: Input path does not exist: {input_path}")
        sys.exit(1)
    
    # Determine output path
    if args.output:
        output_dir = Path(args.output)
    else:
        output_dir = input_path.parent.parent / "audio" / "bilingual"
    
    # Create converter
    converter = TranscriptToAudioConverter(
        speaking_rate=args.rate,
        pause_between_lines_ms=args.pause
    )
    
    # Run conversion
    if input_path.is_file():
        output_path = output_dir / input_path.stem / f"{input_path.stem}.mp3"
        asyncio.run(converter.convert_file(input_path, output_path))
    else:
        asyncio.run(converter.convert_directory(input_path, output_dir))


if __name__ == "__main__":
    main()

