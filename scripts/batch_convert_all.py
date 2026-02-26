#!/usr/bin/env python3
"""
Batch Audio Conversion Orchestrator
====================================
Autonomously converts all transcripts to audio with progress tracking.

This script acts as a "manager agent" that:
1. Discovers all transcript files
2. Tracks progress in a JSON file
3. Processes files sequentially with detailed logging
4. Can be resumed if interrupted
5. Generates a final report

Usage:
    python batch_convert_all.py              # Process all
    python batch_convert_all.py --japanese   # Japanese only
    python batch_convert_all.py --bilingual  # Bilingual only
    python batch_convert_all.py --status     # Show progress status
    python batch_convert_all.py --resume     # Resume from last position
"""

import asyncio
import json
import sys
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
import importlib.util

# Get script directory
SCRIPT_DIR = Path(__file__).parent
PROJECT_DIR = SCRIPT_DIR.parent

# Progress tracking file
PROGRESS_FILE = PROJECT_DIR / "audio" / ".conversion_progress.json"

# Import the converter modules
def load_converter_module(module_name: str):
    """Dynamically load a converter module."""
    module_path = SCRIPT_DIR / f"{module_name}.py"
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ProgressTracker:
    """Tracks conversion progress across sessions."""
    
    def __init__(self, progress_file: Path):
        self.progress_file = progress_file
        self.progress_file.parent.mkdir(parents=True, exist_ok=True)
        self.data = self._load()
    
    def _load(self) -> Dict:
        """Load progress from file."""
        if self.progress_file.exists():
            with open(self.progress_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            "started_at": None,
            "last_updated": None,
            "tasks": {},
            "stats": {
                "total": 0,
                "completed": 0,
                "failed": 0,
                "pending": 0
            }
        }
    
    def _save(self):
        """Save progress to file."""
        self.data["last_updated"] = datetime.now().isoformat()
        with open(self.progress_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)
    
    def initialize_tasks(self, tasks: List[Dict]):
        """Initialize task list."""
        self.data["started_at"] = datetime.now().isoformat()
        self.data["tasks"] = {}
        
        for task in tasks:
            task_id = task["id"]
            self.data["tasks"][task_id] = {
                "type": task["type"],
                "input": str(task["input"]),
                "output": str(task["output"]),
                "series": task["series"],
                "episode": task["episode"],
                "status": "pending",
                "started_at": None,
                "completed_at": None,
                "error": None,
                "file_size_mb": None
            }
        
        self._update_stats()
        self._save()
    
    def _update_stats(self):
        """Update statistics."""
        stats = {"total": 0, "completed": 0, "failed": 0, "pending": 0, "in_progress": 0}
        for task in self.data["tasks"].values():
            stats["total"] += 1
            stats[task["status"]] = stats.get(task["status"], 0) + 1
        self.data["stats"] = stats
    
    def start_task(self, task_id: str):
        """Mark task as started."""
        if task_id in self.data["tasks"]:
            self.data["tasks"][task_id]["status"] = "in_progress"
            self.data["tasks"][task_id]["started_at"] = datetime.now().isoformat()
            self._update_stats()
            self._save()
    
    def complete_task(self, task_id: str, file_size_mb: float = None):
        """Mark task as completed."""
        if task_id in self.data["tasks"]:
            self.data["tasks"][task_id]["status"] = "completed"
            self.data["tasks"][task_id]["completed_at"] = datetime.now().isoformat()
            self.data["tasks"][task_id]["file_size_mb"] = file_size_mb
            self._update_stats()
            self._save()
    
    def fail_task(self, task_id: str, error: str):
        """Mark task as failed."""
        if task_id in self.data["tasks"]:
            self.data["tasks"][task_id]["status"] = "failed"
            self.data["tasks"][task_id]["completed_at"] = datetime.now().isoformat()
            self.data["tasks"][task_id]["error"] = error
            self._update_stats()
            self._save()
    
    def get_pending_tasks(self) -> List[str]:
        """Get list of pending task IDs."""
        return [
            task_id for task_id, task in self.data["tasks"].items()
            if task["status"] in ["pending", "in_progress"]
        ]
    
    def get_task(self, task_id: str) -> Optional[Dict]:
        """Get task details."""
        return self.data["tasks"].get(task_id)
    
    def print_status(self):
        """Print current status."""
        stats = self.data["stats"]
        print("\n" + "="*60)
        print("CONVERSION PROGRESS STATUS")
        print("="*60)
        
        if self.data["started_at"]:
            print(f"Started: {self.data['started_at']}")
        if self.data["last_updated"]:
            print(f"Last Updated: {self.data['last_updated']}")
        
        print(f"\nTotal Tasks: {stats['total']}")
        print(f"  Completed: {stats['completed']} ({100*stats['completed']/max(stats['total'],1):.1f}%)")
        print(f"  Failed: {stats['failed']}")
        print(f"  Pending: {stats['pending']}")
        print(f"  In Progress: {stats.get('in_progress', 0)}")
        
        # Group by series
        series_stats = {}
        for task_id, task in self.data["tasks"].items():
            series = task["series"]
            task_type = task["type"]
            key = f"{task_type}/{series}"
            
            if key not in series_stats:
                series_stats[key] = {"total": 0, "completed": 0}
            series_stats[key]["total"] += 1
            if task["status"] == "completed":
                series_stats[key]["completed"] += 1
        
        print("\nProgress by Series:")
        print("-" * 40)
        for key in sorted(series_stats.keys()):
            s = series_stats[key]
            pct = 100 * s["completed"] / s["total"]
            bar = "█" * int(pct / 5) + "░" * (20 - int(pct / 5))
            print(f"  {key:<30} [{bar}] {s['completed']}/{s['total']}")
        
        print("="*60)


class BatchConverter:
    """Orchestrates batch conversion of all transcripts."""
    
    def __init__(self, tracker: ProgressTracker):
        self.tracker = tracker
        self.japanese_converter = None
        self.bilingual_converter = None
    
    def discover_tasks(self, include_japanese: bool = True, include_bilingual: bool = True) -> List[Dict]:
        """Discover all conversion tasks."""
        tasks = []
        
        if include_japanese:
            japanese_dir = PROJECT_DIR / "transcripts"
            if japanese_dir.exists():
                for md_file in sorted(japanese_dir.rglob("*.md")):
                    relative = md_file.relative_to(japanese_dir)
                    series = relative.parent.name
                    episode = md_file.stem
                    output_path = PROJECT_DIR / "audio" / series / episode / f"{episode}.mp3"
                    
                    tasks.append({
                        "id": f"ja/{series}/{episode}",
                        "type": "japanese",
                        "input": md_file,
                        "output": output_path,
                        "series": series,
                        "episode": episode
                    })
        
        if include_bilingual:
            bilingual_dir = PROJECT_DIR / "transcripts_bilingual"
            if bilingual_dir.exists():
                for md_file in sorted(bilingual_dir.rglob("*.md")):
                    relative = md_file.relative_to(bilingual_dir)
                    series = relative.parent.name
                    episode = md_file.stem
                    output_path = PROJECT_DIR / "audio" / "bilingual" / series / episode / f"{episode}.mp3"
                    
                    tasks.append({
                        "id": f"bi/{series}/{episode}",
                        "type": "bilingual",
                        "input": md_file,
                        "output": output_path,
                        "series": series,
                        "episode": episode
                    })
        
        return tasks
    
    async def _get_japanese_converter(self):
        """Get or create Japanese converter."""
        if self.japanese_converter is None:
            module = load_converter_module("transcript_to_audio")
            self.japanese_converter = module.TranscriptToAudioConverter()
        return self.japanese_converter
    
    async def _get_bilingual_converter(self):
        """Get or create bilingual converter."""
        if self.bilingual_converter is None:
            module = load_converter_module("transcript_to_audio_bilingual")
            self.bilingual_converter = module.TranscriptToAudioConverter()
        return self.bilingual_converter
    
    async def process_task(self, task_id: str) -> bool:
        """Process a single task."""
        task = self.tracker.get_task(task_id)
        if not task:
            return False
        
        input_path = Path(task["input"])
        output_path = Path(task["output"])
        
        # Skip if output already exists
        if output_path.exists():
            size_mb = output_path.stat().st_size / (1024 * 1024)
            print(f"\n⏭️  Skipping (already exists): {task_id}")
            self.tracker.complete_task(task_id, size_mb)
            return True
        
        self.tracker.start_task(task_id)
        
        try:
            if task["type"] == "japanese":
                converter = await self._get_japanese_converter()
            else:
                converter = await self._get_bilingual_converter()
            
            success = await converter.convert_file(input_path, output_path)
            
            if success and output_path.exists():
                size_mb = output_path.stat().st_size / (1024 * 1024)
                self.tracker.complete_task(task_id, size_mb)
                return True
            else:
                self.tracker.fail_task(task_id, "Conversion failed - no output file")
                return False
                
        except Exception as e:
            self.tracker.fail_task(task_id, str(e))
            print(f"\n❌ Error processing {task_id}: {e}")
            return False
    
    async def run(self, include_japanese: bool = True, include_bilingual: bool = True, resume: bool = False):
        """Run batch conversion."""
        print("\n" + "="*60)
        print("🎙️  BATCH AUDIO CONVERSION ORCHESTRATOR")
        print("="*60)
        
        # Discover or resume tasks
        if resume and self.tracker.data["tasks"]:
            print("\n📋 Resuming from previous session...")
            pending = self.tracker.get_pending_tasks()
            print(f"   Found {len(pending)} pending tasks")
        else:
            print("\n📋 Discovering tasks...")
            tasks = self.discover_tasks(include_japanese, include_bilingual)
            print(f"   Found {len(tasks)} total tasks")
            self.tracker.initialize_tasks(tasks)
            pending = self.tracker.get_pending_tasks()
        
        if not pending:
            print("\n✅ All tasks already completed!")
            self.tracker.print_status()
            return
        
        # Process tasks
        print(f"\n🚀 Starting conversion of {len(pending)} tasks...")
        print("-" * 60)
        
        completed = 0
        failed = 0
        
        for i, task_id in enumerate(pending, 1):
            task = self.tracker.get_task(task_id)
            
            # Progress header
            print(f"\n[{i}/{len(pending)}] Processing: {task_id}")
            print(f"    Type: {task['type']}")
            print(f"    Series: {task['series']}")
            print(f"    Episode: {task['episode']}")
            
            success = await self.process_task(task_id)
            
            if success:
                completed += 1
                print(f"    ✅ Completed")
            else:
                failed += 1
                print(f"    ❌ Failed")
            
            # Show progress every 5 tasks
            if i % 5 == 0:
                stats = self.tracker.data["stats"]
                pct = 100 * stats["completed"] / stats["total"]
                print(f"\n📊 Progress: {stats['completed']}/{stats['total']} ({pct:.1f}%)")
        
        # Final report
        print("\n" + "="*60)
        print("🏁 BATCH CONVERSION COMPLETE")
        print("="*60)
        self.tracker.print_status()
        
        # Calculate total size
        total_size = sum(
            task.get("file_size_mb", 0) or 0 
            for task in self.tracker.data["tasks"].values()
            if task["status"] == "completed"
        )
        print(f"\n📦 Total Audio Size: {total_size:.2f} MB")


def main():
    parser = argparse.ArgumentParser(
        description="Batch convert all transcripts to audio",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "--japanese", "-j",
        action="store_true",
        help="Convert only Japanese transcripts"
    )
    
    parser.add_argument(
        "--bilingual", "-b", 
        action="store_true",
        help="Convert only bilingual transcripts"
    )
    
    parser.add_argument(
        "--status", "-s",
        action="store_true",
        help="Show current progress status"
    )
    
    parser.add_argument(
        "--resume", "-r",
        action="store_true",
        help="Resume from previous session"
    )
    
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset progress and start fresh"
    )
    
    args = parser.parse_args()
    
    # Initialize tracker
    tracker = ProgressTracker(PROGRESS_FILE)
    
    # Handle reset
    if args.reset:
        if PROGRESS_FILE.exists():
            PROGRESS_FILE.unlink()
            print("✅ Progress reset")
        tracker = ProgressTracker(PROGRESS_FILE)
    
    # Status only
    if args.status:
        tracker.print_status()
        return
    
    # Determine what to convert
    if args.japanese and args.bilingual:
        include_japanese = True
        include_bilingual = True
    elif args.japanese:
        include_japanese = True
        include_bilingual = False
    elif args.bilingual:
        include_japanese = False
        include_bilingual = True
    else:
        include_japanese = True
        include_bilingual = True
    
    # Run converter
    converter = BatchConverter(tracker)
    asyncio.run(converter.run(
        include_japanese=include_japanese,
        include_bilingual=include_bilingual,
        resume=args.resume
    ))


if __name__ == "__main__":
    main()



