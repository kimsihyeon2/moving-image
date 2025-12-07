#!/bin/bash
# RTX 3060 12GB Optimized Portrait Animation Pipeline - Setup Script

set -e

echo "=============================================="
echo "  RTX 3060 Portrait Animation Setup"
echo "=============================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo -e "${YELLOW}[1/6] Checking Python version...${NC}"
PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
if [[ "$PYTHON_VERSION" < "3.10" ]]; then
    echo -e "${RED}Error: Python 3.10+ required. Found: $PYTHON_VERSION${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python $PYTHON_VERSION${NC}"

# Check CUDA
echo -e "${YELLOW}[2/6] Checking CUDA...${NC}"
if command -v nvidia-smi &> /dev/null; then
    CUDA_VERSION=$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -n1)
    echo -e "${GREEN}✓ NVIDIA Driver: $CUDA_VERSION${NC}"
else
    echo -e "${RED}Warning: CUDA not found. GPU acceleration will not be available.${NC}"
fi

# Check FFmpeg
echo -e "${YELLOW}[3/6] Checking FFmpeg...${NC}"
if command -v ffmpeg &> /dev/null; then
    FFMPEG_VERSION=$(ffmpeg -version 2>&1 | head -n1 | cut -d' ' -f3)
    echo -e "${GREEN}✓ FFmpeg: $FFMPEG_VERSION${NC}"
else
    echo -e "${RED}FFmpeg not found. Installing...${NC}"
    if command -v apt-get &> /dev/null; then
        sudo apt-get update && sudo apt-get install -y ffmpeg
    elif command -v brew &> /dev/null; then
        brew install ffmpeg
    else
        echo -e "${RED}Please install FFmpeg manually${NC}"
        exit 1
    fi
fi

# Create virtual environment
echo -e "${YELLOW}[4/6] Creating virtual environment...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi

# Activate and install dependencies
echo -e "${YELLOW}[5/6] Installing dependencies...${NC}"
source venv/bin/activate

# Install PyTorch with CUDA 11.8
pip install --upgrade pip
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Install other requirements
pip install -r requirements.txt

echo -e "${GREEN}✓ Dependencies installed${NC}"

# Create directories
echo -e "${YELLOW}[6/6] Creating directories...${NC}"
mkdir -p inputs outputs models audio temp
echo -e "${GREEN}✓ Directories created${NC}"

echo ""
echo "=============================================="
echo -e "${GREEN}  Setup Complete!${NC}"
echo "=============================================="
echo ""
echo "Usage:"
echo "  1. Activate environment: source venv/bin/activate"
echo "  2. Place images in ./inputs/"
echo "  3. Run: python run.py --image inputs/photo.jpg --text '안녕하세요!'"
echo ""
echo "For more options: python run.py --help"
echo ""
