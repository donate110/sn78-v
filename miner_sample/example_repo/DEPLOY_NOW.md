# 🚀 Quick Deployment Guide

## Files Ready for Deployment

✅ **Core Files** (upload to HuggingFace):
1. `miner.py` - OmniVoice TTS engine
2. `chute_config.yml` - Deployment configuration
3. `vocence_config.yaml` - Runtime settings
4. `requirements.txt` - Python dependencies
5. `README.md` - Documentation

✅ **Deployment Files** (local only):
6. `vocence_chute.py` - Canonical wrapper template
7. `render_and_deploy.sh` - Automated deployment script

---

## 🎯 Deployment in 5 Steps

### 1. Set Environment Variables

```bash
cd /root/workspace/vocence/miner_sample/example_repo

export VOCENCE_HF_REPO="YOUR_USERNAME/vocence-omnivoice-miner"
export VOCENCE_HF_REVISION="main"  # or commit hash (recommended)
export VOCENCE_CHUTES_USER="YOUR_CHUTES_USERNAME"
export VOCENCE_CHUTE_NAME="vocence-omnivoice-001"
```

**Important:** 
- Get your Chutes username from https://chutes.ai/app
- Chute name MUST contain "vocence" (case-insensitive)
- Use commit hash for VOCENCE_HF_REVISION for production

### 2. Upload to HuggingFace

```bash
# Upload files (will create repo if it doesn't exist)
hf upload $VOCENCE_HF_REPO . \
    --include "miner.py" --include "chute_config.yml" --include "vocence_config.yaml" \
    --include "requirements.txt" --include "README.md"
```

### 3. Run Deployment Script

```bash
./render_and_deploy.sh
```

This will:
- Validate environment variables
- Render the deployment wrapper
- Prompt to build chute
- Prompt to deploy chute
- Display next steps

**OR** do it manually:

```bash
# Render wrapper
python3 -c "
import os
from pathlib import Path
template = Path('vocence_chute.py').read_text()
template = template.replace('{{ huggingface_repository_name }}', os.environ['VOCENCE_HF_REPO'])
template = template.replace('{{ huggingface_repository_revision }}', os.environ['VOCENCE_HF_REVISION'])
template = template.replace('{{ chute_username }}', os.environ['VOCENCE_CHUTES_USER'])
template = template.replace('{{ chute_name }}', os.environ['VOCENCE_CHUTE_NAME'])
Path('vocence_chute_deployed.py').write_text(template)
print('✅ Rendered')
"

# Build
chutes build vocence_chute_deployed:chute --wait

# Deploy
chutes deploy vocence_chute_deployed:chute --accept-fee
```

### 4. Save Chute UUID

From the deployment output, save the `chute_id`:

```
Successfully deployed chute vocence-omnivoice-001 chute_id=XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX version=1
```

### 5. Register on Subnet 78

```bash
vocence miner commit \
  --wallet.name YOUR_WALLET \
  --wallet.hotkey YOUR_HOTKEY \
  --model-name k2-fsa/OmniVoice \
  --model-revision main \
  --chute-uuid XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX
```

---

## 🧪 Testing After Deployment

### Test Health Endpoint

```bash
# Get chute URL from chutes.ai/app
curl https://your-chute-url/health

# Expected response:
# {
#   "status": "healthy",
#   "hf_repo_id": "YOUR_USERNAME/vocence-omnivoice-miner",
#   "hf_revision": "main",
#   "model_loaded": true,
#   "sample_rate": 24000,
#   "adapter": "omnivoice"
# }
```

### Test Speak Endpoint

```bash
curl -X POST https://your-chute-url/speak \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{
    "text": "Hello, this is a test of the Vocence miner.",
    "instruction": "gender: female | pitch: mid | speed: normal | age_group: adult | emotion: neutral | tone: casual | accent: us"
  }' \
  --output test.wav

# Should download test.wav file
file test.wav  # Should show: "RIFF (little-endian) data, WAVE audio"
```

---

## 💰 Cost Estimate

- **Deployment fee**: ~$0.36 (one-time)
- **Hourly cost**: ~$0.12/hr (while running)
- **Auto-shutdown**: After 10000 seconds (~2.8 hours) of idle

Your chute only costs money when:
1. Instances are running
2. Processing requests

It automatically shuts down after 2.8 hours of no activity.

---

## 📊 Monitoring Performance

```bash
# Check chute status
chutes chutes get vocence-omnivoice-001

# View logs
chutes logs vocence-omnivoice-001

# Check miner status on subnet
vocence miner status --wallet.name YOUR_WALLET --wallet.hotkey YOUR_HOTKEY

# View evaluations
vocence miner evaluations --wallet.name YOUR_WALLET --wallet.hotkey YOUR_HOTKEY
```

---

## 🐛 Common Issues

See [DEPLOYMENT_FIXES.md](DEPLOYMENT_FIXES.md) for detailed troubleshooting.

**Quick fixes:**

- **"Image not available yet"**: Wait for build to complete, check with `chutes images get`
- **402 Payment Required**: Add `--accept-fee` flag
- **409 Conflict**: Chute name already exists, use different name or delete old chute
- **Wrapper hash mismatch**: Don't modify vocence_chute.py except template variables

---

## ✅ Ready to Deploy!

Your OmniVoice miner is **production-ready**:
- ✅ All tests passed
- ✅ Audio quality confirmed
- ✅ Configuration validated
- ✅ Deployment scripts prepared

**Run this now:**

```bash
cd /root/workspace/vocence/miner_sample/example_repo

# Set your variables
export VOCENCE_HF_REPO="your-username/vocence-omnivoice-miner"
export VOCENCE_HF_REVISION="main"
export VOCENCE_CHUTES_USER="your-chutes-username"  
export VOCENCE_CHUTE_NAME="vocence-omnivoice-001"

# Deploy!
./render_and_deploy.sh
```

Good luck! 🚀
