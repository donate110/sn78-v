#!/usr/bin/env bash
#
# render_and_deploy.sh - Helper script for Vocence miner deployment
#
set -e

echo "=================================================="
echo "Vocence Miner Deployment Script"
echo "=================================================="
echo ""

# Check if environment variables are set
if [ -z "$VOCENCE_HF_REPO" ]; then
    echo "❌ Error: VOCENCE_HF_REPO not set"
    echo ""
    echo "Please set your deployment variables:"
    echo ""
    echo "export VOCENCE_HF_REPO=\"your-username/vocence-omnivoice-miner\""
    echo "export VOCENCE_HF_REVISION=\"main\"  # or commit hash"
    echo "export VOCENCE_CHUTES_USER=\"your-chutes-username\""
    echo "export VOCENCE_CHUTE_NAME=\"vocence-omnivoice-001\"  # MUST contain 'vocence'"
    echo ""
    exit 1
fi

if [ -z "$VOCENCE_HF_REVISION" ]; then
    echo "❌ Error: VOCENCE_HF_REVISION not set"
    exit 1
fi

if [ -z "$VOCENCE_CHUTES_USER" ]; then
    echo "❌ Error: VOCENCE_CHUTES_USER not set"
    exit 1
fi

if [ -z "$VOCENCE_CHUTE_NAME" ]; then
    echo "❌ Error: VOCENCE_CHUTE_NAME not set"
    exit 1
fi

# Validate chute name contains "vocence"
if ! echo "$VOCENCE_CHUTE_NAME" | grep -iq "vocence"; then
    echo "❌ Error: VOCENCE_CHUTE_NAME must contain 'vocence' (case-insensitive)"
    echo "   Current: $VOCENCE_CHUTE_NAME"
    exit 1
fi

echo "Configuration:"
echo "  HF Repo:     $VOCENCE_HF_REPO"
echo "  Revision:    $VOCENCE_HF_REVISION"
echo "  Chutes User: $VOCENCE_CHUTES_USER"
echo "  Chute Name:  $VOCENCE_CHUTE_NAME"
echo ""

# Render the template
echo "📝 Rendering deployment wrapper..."
python3 << 'EOF'
import os
from pathlib import Path

template_path = Path("vocence_chute.py")
if not template_path.exists():
    print("❌ Error: vocence_chute.py template not found!")
    print("   Please run this script from the miner repo directory")
    exit(1)

template = template_path.read_text()

# Replace template variables
template = template.replace("{{ huggingface_repository_name }}", os.environ["VOCENCE_HF_REPO"])
template = template.replace("{{ huggingface_repository_revision }}", os.environ["VOCENCE_HF_REVISION"])
template = template.replace("{{ chute_username }}", os.environ["VOCENCE_CHUTES_USER"])
template = template.replace("{{ chute_name }}", os.environ["VOCENCE_CHUTE_NAME"])

output_path = Path("vocence_chute_deployed.py")
output_path.write_text(template)
print(f"✅ Rendered → {output_path}")
EOF

if [ $? -ne 0 ]; then
    echo "❌ Failed to render template"
    exit 1
fi

echo ""
echo "=================================================="
echo "Next Steps:"
echo "=================================================="
echo ""
echo "1. Build the chute:"
echo "   chutes build vocence_chute_deployed:chute --wait"
echo ""
echo "2. Deploy the chute:"
echo "   chutes deploy vocence_chute_deployed:chute --accept-fee"
echo ""
echo "3. Note the chute_id (UUID) from deployment output"
echo ""
echo "4. Register on Bittensor subnet 78:"
echo "   vocence miner commit \\"
echo "     --wallet.name YOUR_WALLET \\"
echo "     --wallet.hotkey YOUR_HOTKEY \\"
echo "     --model-name k2-fsa/OmniVoice \\"
echo "     --model-revision main \\"
echo "     --chute-uuid YOUR_CHUTE_UUID"
echo ""
echo "=================================================="
echo ""

# Ask if user wants to build now
read -p "Build chute now? (y/n) " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🔨 Building chute..."
    chutes build vocence_chute_deployed:chute --wait
    
    if [ $? -eq 0 ]; then
        echo ""
        echo "✅ Build successful!"
        echo ""
        read -p "Deploy chute now? (y/n) " -n 1 -r
        echo ""
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            echo "🚀 Deploying chute..."
            chutes deploy vocence_chute_deployed:chute --accept-fee
            
            if [ $? -eq 0 ]; then
                echo ""
                echo "🎉 Deployment complete!"
                echo ""
                echo "Don't forget to:"
                echo "1. Note the chute_id (UUID) from output above"
                echo "2. Register on Bittensor subnet 78 with 'vocence miner commit'"
                echo ""
            else
                echo "❌ Deployment failed"
                exit 1
            fi
        fi
    else
        echo "❌ Build failed"
        exit 1
    fi
fi
