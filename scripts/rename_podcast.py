#!/usr/bin/env python3
"""
Batch rename script for podcast branding.
Replaces:
- 深海ラジオ → バイリンガルネイチャー
- Shinkai Radio → Bilingual Nature
- タク → アレックス
- Taku → Alex
- リオ → サラ
- Rio → Sara
"""

import os
from pathlib import Path

# Define replacements
REPLACEMENTS = [
    # Program name
    ("深海ラジオ", "バイリンガルネイチャー"),
    ("Shinkai Radio", "Bilingual Nature"),
    # Speaker names (with markdown formatting)
    ("**タク**:", "**アレックス**:"),
    ("**Taku**:", "**Alex**:"),
    ("**リオ**:", "**サラ**:"),
    ("**Rio**:", "**Sara**:"),
    # Self-introduction lines (dialogue content)
    ("のリオです", "のサラです"),
    ("のタクです", "のアレックスです"),
    ("I'm Rio from", "I'm Sara from"),
    ("I'm Taku from", "I'm Alex from"),
]

def process_file(file_path: Path) -> tuple[int, int]:
    """Process a single file and return (files_changed, total_replacements)."""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    total_replacements = 0
    
    for old, new in REPLACEMENTS:
        count = content.count(old)
        if count > 0:
            content = content.replace(old, new)
            total_replacements += count
    
    if content != original_content:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return (1, total_replacements)
    
    return (0, 0)

def process_directory(directory: Path) -> dict:
    """Process all markdown files in a directory."""
    stats = {
        "files_processed": 0,
        "files_changed": 0,
        "total_replacements": 0,
    }
    
    for md_file in sorted(directory.rglob("*.md")):
        changed, replacements = process_file(md_file)
        stats["files_processed"] += 1
        stats["files_changed"] += changed
        stats["total_replacements"] += replacements
        
        if changed:
            print(f"  ✓ {md_file.relative_to(directory.parent)} ({replacements} replacements)")
    
    return stats

def main():
    # Get project root
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    
    print("=" * 60)
    print("Podcast Branding Update")
    print("=" * 60)
    print("\nReplacements:")
    for old, new in REPLACEMENTS:
        print(f"  {old} → {new}")
    print()
    
    # Process transcripts/
    print("\n[1/2] Processing transcripts/...")
    transcripts_dir = project_root / "transcripts"
    if transcripts_dir.exists():
        stats1 = process_directory(transcripts_dir)
        print(f"\n  Summary: {stats1['files_changed']}/{stats1['files_processed']} files changed, {stats1['total_replacements']} total replacements")
    else:
        print("  Directory not found!")
        stats1 = {"files_changed": 0, "files_processed": 0, "total_replacements": 0}
    
    # Process transcripts_bilingual/
    print("\n[2/2] Processing transcripts_bilingual/...")
    bilingual_dir = project_root / "transcripts_bilingual"
    if bilingual_dir.exists():
        stats2 = process_directory(bilingual_dir)
        print(f"\n  Summary: {stats2['files_changed']}/{stats2['files_processed']} files changed, {stats2['total_replacements']} total replacements")
    else:
        print("  Directory not found!")
        stats2 = {"files_changed": 0, "files_processed": 0, "total_replacements": 0}
    
    # Final summary
    print("\n" + "=" * 60)
    print("FINAL SUMMARY")
    print("=" * 60)
    total_files = stats1['files_changed'] + stats2['files_changed']
    total_replacements = stats1['total_replacements'] + stats2['total_replacements']
    print(f"  Files modified: {total_files}")
    print(f"  Total replacements: {total_replacements}")
    print("\nDone!")

if __name__ == "__main__":
    main()

