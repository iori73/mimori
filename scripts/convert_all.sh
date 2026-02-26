#!/bin/bash
# =============================================================================
# Convert All Transcripts to Audio
# =============================================================================
# This script converts all transcript markdown files to audio using Edge TTS.
#
# Usage:
#   ./convert_all.sh                    # Convert all transcripts
#   ./convert_all.sh moss               # Convert only the moss series
#   ./convert_all.sh tea oil            # Convert multiple series
#
# =============================================================================

set -e

# Get the directory of this script
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Paths
TRANSCRIPTS_DIR="$PROJECT_DIR/transcripts"
AUDIO_DIR="$PROJECT_DIR/audio"
PYTHON_SCRIPT="$SCRIPT_DIR/transcript_to_audio.py"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}"
echo "============================================================"
echo "  Transcript to Audio Converter"
echo "============================================================"
echo -e "${NC}"

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 is not installed${NC}"
    exit 1
fi

# Check if required packages are installed
echo -e "${YELLOW}Checking dependencies...${NC}"
python3 -c "import edge_tts" 2>/dev/null || {
    echo -e "${RED}Error: edge-tts is not installed${NC}"
    echo "Run: pip install edge-tts"
    exit 1
}
python3 -c "import pydub" 2>/dev/null || {
    echo -e "${RED}Error: pydub is not installed${NC}"
    echo "Run: pip install pydub"
    echo "Note: pydub also requires ffmpeg to be installed"
    exit 1
}

# Check if ffmpeg is available (required by pydub)
if ! command -v ffmpeg &> /dev/null; then
    echo -e "${RED}Error: ffmpeg is not installed${NC}"
    echo "Install with: brew install ffmpeg (macOS) or apt install ffmpeg (Linux)"
    exit 1
fi

echo -e "${GREEN}All dependencies OK${NC}"
echo ""

# Create output directory
mkdir -p "$AUDIO_DIR"

# Determine which series to convert
if [ $# -eq 0 ]; then
    # Convert all series
    SERIES=($(ls -d "$TRANSCRIPTS_DIR"/*/ 2>/dev/null | xargs -n1 basename))
else
    # Convert specified series
    SERIES=("$@")
fi

echo -e "${BLUE}Series to convert: ${SERIES[*]}${NC}"
echo ""

# Track results
TOTAL=0
SUCCESS=0
FAILED=0

# Convert each series
for series in "${SERIES[@]}"; do
    SERIES_DIR="$TRANSCRIPTS_DIR/$series"
    
    if [ ! -d "$SERIES_DIR" ]; then
        echo -e "${YELLOW}Warning: Series '$series' not found, skipping${NC}"
        continue
    fi
    
    echo -e "${BLUE}"
    echo "------------------------------------------------------------"
    echo "  Converting: $series"
    echo "------------------------------------------------------------"
    echo -e "${NC}"
    
    # Convert all markdown files in the series
    for md_file in "$SERIES_DIR"/*.md; do
        if [ ! -f "$md_file" ]; then
            continue
        fi
        
        TOTAL=$((TOTAL + 1))
        FILENAME=$(basename "$md_file" .md)
        OUTPUT_FILE="$AUDIO_DIR/$series/$FILENAME.mp3"
        
        echo -e "${YELLOW}Converting: $(basename "$md_file")${NC}"
        
        if python3 "$PYTHON_SCRIPT" "$md_file" -o "$AUDIO_DIR/$series" 2>&1; then
            SUCCESS=$((SUCCESS + 1))
            echo -e "${GREEN}✓ Completed: $OUTPUT_FILE${NC}"
        else
            FAILED=$((FAILED + 1))
            echo -e "${RED}✗ Failed: $(basename "$md_file")${NC}"
        fi
        
        echo ""
    done
done

# Summary
echo -e "${BLUE}"
echo "============================================================"
echo "  Conversion Summary"
echo "============================================================"
echo -e "${NC}"
echo -e "Total files: ${TOTAL}"
echo -e "${GREEN}Successful: ${SUCCESS}${NC}"
if [ $FAILED -gt 0 ]; then
    echo -e "${RED}Failed: ${FAILED}${NC}"
fi
echo ""
echo -e "Output directory: ${AUDIO_DIR}"
echo ""



