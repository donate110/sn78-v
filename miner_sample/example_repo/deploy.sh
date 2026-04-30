#!/bin/bash
set -e

# Load environment
source .env

echo "=================================================="
echo "Vocence Miner Deployment"
echo "=================================================="
echo ""
echo "HuggingFace Repo: $VOCENCE_HF_REPO"
echo "Chutes User: $VOCENCE_CHUTES_USER"
echo "Chute Name: $VOCENCE_CHUTE_NAME"
echo ""

# Step 1: Create HuggingFace repo (if needed)
echo "📦 Step 1: Creating HuggingFace repository (if not exists)..."
echo "   Creating: $VOCENCE_HF_REPO"
# Note: hf upload will create repo automatically if it doesn't exist
echo ""

# Step 2: Upload files
echo "📤 Step 2: Uploading files to HuggingFace..."
hf upload $VOCENCE_HF_REPO . \
    --include "miner.py" --include "chute_config.yml" --include "vocence_config.yaml" \
    --include "requirements.txt" --include "README.md"
echo ""

# Step 3: Get commit hash (if using git in HF repo)
echo "📋 Step 3: Note the commit hash from HuggingFace"
echo "   Visit: https://huggingface.co/$VOCENCE_HF_REPO/commits/main"
echo "   (Optional: Update VOCENCE_HF_REVISION in .env with commit hash)"
echo ""

# Step 4: Render wrapper
echo "🔧 Step 4: Rendering deployment wrapper..."
./render_and_deploy.sh
