# CRITICAL DEPLOYMENT FIXES & CHECKLIST

## ⚠️ Issues Found & Fixed

### 1. ❌ Missing Chute Wrapper Script
**Problem:** Vocence requires a specific Python wrapper script (canonical template) for Chutes deployment  
**Solution:** Created `vocence_chute.py` with proper template rendering

### 2. ❌ chute_config.yml Format Mismatch  
**Problem:** Your `chute_config.yml` is missing required structure for vocence_chute.py to parse  
**Solution:** Fixed YAML structure with proper capitalization (Image, NodeSelector, Chute)

### 3. ⚠️ Sample Rate Return Format
**Problem:** OmniVoice returns list, but wrapper expects mono numpy array  
**Solution:** miner.py already handles this correctly (returns audio[0] as numpy array)

### 4. ⚠️  Audio Format Conversion
**Problem:** Wrapper expects int16 PCM, miner returns float32  
**Solution:** Wrapper handles conversion automatically (vocence_waveform_to_wav function)

### 5. ⚠️ Module Name for Chutes
**Problem:** Need proper Python module structure for `chutes build`  
**Solution:** vocence_chute.py is now a standalone module

---

## 📋 Pre-Deployment Checklist

### Files Ready ✅
- [x] miner.py (OmniVoice implementation)
- [x] chute_config.yml (corrected format)
- [x] vocence_config.yaml (runtime settings)
- [x] requirements.txt (dependencies)
- [x] README.md (documentation)
- [x] vocence_chute.py (deployment wrapper)

### Configuration Variables Needed
You must set these before deploying:

```bash
export VOCENCE_HF_REPO="YOUR_USERNAME/vocence-omnivoice-miner"  # Your HuggingFace repo
export VOCENCE_HF_REVISION="main"  # Or specific commit hash (recommended)
export VOCENCE_CHUTES_USER="YOUR_CHUTES_USERNAME"  # From chutes.ai account
export VOCENCE_CHUTE_NAME="vocence-omnivoice-001"  # MUST contain "vocence"
```

---

## 🚀 Deployment Steps

### Step 1: Upload to HuggingFace

```bash
# Navigate to your repo directory
cd /root/workspace/vocence/miner_sample/example_repo

# Login to HuggingFace (you said already logged in)
# hf auth login

# Upload files (will create repo if it doesn't exist)
hf upload YOUR_USERNAME/vocence-omnivoice-miner . \
    --include "miner.py" --include "chute_config.yml" --include "vocence_config.yaml" \
    --include "requirements.txt" --include "README.md"

# Get the commit hash for VOCENCE_HF_REVISION
# This is IMPORTANT - use commit hash, not "main"
git log -1 --format="%H"  # If using git
# Or check on HuggingFace UI: https://huggingface.co/YOUR_USERNAME/vocence-omnivoice-miner/commits/main
```

### Step 2: Render Deployment Wrapper

```bash
# Set your variables
export VOCENCE_HF_REPO="YOUR_USERNAME/vocence-omnivoice-miner"
export VOCENCE_HF_REVISION="abc123..."  # COMMIT HASH from step 1
export VOCENCE_CHUTES_USER="YOUR_CHUTES_USERNAME"
export VOCENCE_CHUTE_NAME="vocence-omnivoice-001"

# Render the wrapper (this creates the final vocence_chute.py)
python3 << 'EOF'
import os
from pathlib import Path

template = Path("vocence_chute.py").read_text()

# Replace template variables
template = template.replace("{{ huggingface_repository_name }}", os.environ["VOCENCE_HF_REPO"])
template = template.replace("{{ huggingface_repository_revision }}", os.environ["VOCENCE_HF_REVISION"])
template = template.replace("{{ chute_username }}", os.environ["VOCENCE_CHUTES_USER"])
template = template.replace("{{ chute_name }}", os.environ["VOCENCE_CHUTE_NAME"])

Path("vocence_chute_deployed.py").write_text(template)
print("✅ Deployment wrapper rendered → vocence_chute_deployed.py")
print(f"   HF Repo: {os.environ['VOCENCE_HF_REPO']}")
print(f"   Revision: {os.environ['VOCENCE_HF_REVISION']}")
print(f"   Chute: {os.environ['VOCENCE_CHUTE_NAME']}")
EOF
```

### Step 3: Build Chute

```bash
# Build the chute image
chutes build vocence_chute_deployed:chute --wait

# This will:
# - Download your HF repo
# - Parse chute_config.yml
# - Install torch 2.8.0+cu128
# - Install omnivoice, numpy<2, soundfile, pyyaml
# - Create Docker image
```

### Step 4: Deploy to Chutes

```bash
# Deploy with fee acceptance
chutes deploy vocence_chute_deployed:chute --accept-fee

# Expected output:
# Deploying chute: vocence_chute_deployed:chute
# You are about to upload vocence_chute_deployed.py and deploy vocence-omnivoice-001, confirm? (y/n) y
# Successfully deployed chute vocence-omnivoice-001 chute_id=XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX version=1

# SAVE THE CHUTE_ID (UUID) - you'll need it for subnet registration!
```

### Step 5: Verify Deployment

```bash
# Check chute status
chutes chutes get vocence-omnivoice-001

# Warmup the chute
chutes warmup vocence-omnivoice-001

# Test health endpoint (get the URL from chutes UI)
curl https://your-chute-url/health

# Should return:
# {
#   "status": "healthy",
#   "hf_repo_id": "YOUR_USERNAME/vocence-omnivoice-miner",
#   "hf_revision": "abc123...",
#   "model_loaded": true,
#   "sample_rate": 24000,
#   "adapter": "omnivoice"
# }
```

### Step 6: Register on Bittensor Subnet 78

```bash
# Register hotkey (if not already registered)
btcli subnet register --netuid 78 --wallet.name YOUR_WALLET --wallet.hotkey YOUR_HOTKEY

# Commit your model (use the CHUTE_ID UUID from step 4)
vocence miner commit \
  --wallet.name YOUR_WALLET \
  --wallet.hotkey YOUR_HOTKEY \
  --model-name k2-fsa/OmniVoice \
  --model-revision main \
  --chute-uuid XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX
```

---

## 🐛 Troubleshooting

### Issue: "Image is not available to be used (yet)!"
```bash
# Check image status
chutes images list --name vocence-omnivoice-001
chutes images get vocence-omnivoice-001

# Wait until status shows "built and pushed"
# Then try deploying again
```

### Issue: "TTS engine may only use stdlib/site-packages"
```bash
# This means miner.py tried to import from repo files
# Ensure miner.py ONLY imports:
# - Standard library (pathlib, typing, etc.)
# - Installed packages (torch, omnivoice, numpy, etc.)
# - NO relative imports from other repo files
```

### Issue: 402 Payment Required
```bash
# Include --accept-fee flag
chutes deploy vocence_chute_deployed:chute --accept-fee
```

### Issue: 409 Conflict (chute already exists)
```bash
# Delete existing chute
chutes chutes delete vocence-omnivoice-001

# Or use a different VOCENCE_CHUTE_NAME
export VOCENCE_CHUTE_NAME="vocence-omnivoice-002"
# Re-render wrapper and deploy
```

### Issue: Wrapper hash mismatch (owner validation fails)
```bash
# DO NOT modify vocence_chute.py except for the 4 template variables:
# - {{ huggingface_repository_name }}
# - {{ huggingface_repository_revision }}
# - {{ chute_username }}
# - {{ chute_name }}

# If you modified anything else, restore from template
cp /root/workspace/vocence/miner_sample/chute_template/vocence_chute.py.jinja2 vocence_chute.py
# Then re-render with your variables
```

### Issue: Model fails to load
```bash
# Check chute logs
chutes logs vocence-omnivoice-001

# Common causes:
# 1. HF repo not found → Check VOCENCE_HF_REPO is correct
# 2. Revision not found → Check VOCENCE_HF_REVISION is valid commit hash
# 3. miner.py not found → Ensure miner.py is uploaded to HF repo
# 4. Import error → Ensure all dependencies in chute_config.yml
```

---

## 📊 Cost Estimate

Based on your chute_config.yml:
- **GPU**: 1x GPU with 12GB+ VRAM
- **Likely matched to**: RTX 3090 or similar (~$0.12/hr)
- **Deployment fee**: ~$0.36 (one-time)
- **Hourly cost**: $0.12/hr while running
- **Shutdown after**: 10000 seconds (~2.8 hours of idle)

Your chute will automatically shut down after 2.8 hours of no requests, avoiding unnecessary costs.

---

## ✅ Final Checks Before Deploying

- [ ] HuggingFace repo created and all files uploaded
- [ ] Commit hash noted (for VOCENCE_HF_REVISION)
- [ ] Chutes username confirmed (check https://chutes.ai/app)
- [ ] Chute name contains "vocence" (case-insensitive)
- [ ] All environment variables set
- [ ] Bittensor wallet and hotkey ready
- [ ] Deployment fee budget confirmed (~$0.36)

---

**Ready to deploy?** Start with Step 1!
