# 🚀 Parler-TTS Large v1 Deployment Guide

Complete step-by-step guide to deploy Parler-TTS Large v1 on Vocence subnet.

## ✅ Prerequisites

- [ ] GPU with 12+ GB VRAM (16 GB recommended)
- [ ] Hugging Face account
- [ ] Chutes account (contact Vocence team for API access)
- [ ] Bittensor wallet registered on netuid 78
- [ ] Python 3.12+

## 📦 Step 1: Install Dependencies

```bash
# Install required tools
pip install huggingface_hub chutes bittensor

# Login to Hugging Face
huggingface-cli login

# Login to Chutes
chutes login
```

## 🧪 Step 2: Test Locally (Optional but Recommended)

```bash
cd /root/workspace/vocence/miner_sample/example_repo

# Install dependencies
pip install torch parler-tts transformers soundfile numpy

# Run test suite
python test_miner.py

# Listen to test_output_*.wav files to verify quality
```

## ☁️ Step 3: Upload to Hugging Face

```bash
# Set your username
export HF_USERNAME="your_hf_username"

# Create repository
huggingface-cli repo create vocence-parler-tts-large --type model

# Upload files
cd /root/workspace/vocence/miner_sample/example_repo
huggingface-cli upload $HF_USERNAME/vocence-parler-tts-large . \
  --repo-type model \
  --include "miner.py" "chute_config.yml" "vocence_config.yaml" "README.md"

# Get the commit hash (needed later)
huggingface-cli repo info $HF_USERNAME/vocence-parler-tts-large
# Copy the "commit" value (e.g., "a1b2c3d4e5f6...")
```

## 🎯 Step 4: Render Canonical Wrapper

```bash
# Set deployment variables
export VOCENCE_REPO="$HF_USERNAME/vocence-parler-tts-large"
export VOCENCE_REVISION="a1b2c3d4e5f6..."  # Use commit hash from step 3
export VOCENCE_CHUTES_USER="your_chutes_username"
export VOCENCE_CHUTE_ID="vocence-parler-large-001"  # Must contain "vocence"

# Manual template rendering (replace placeholders):
cd /root/workspace/vocence/miner_sample/chute_template
cat vocence_chute.py.jinja2 | \
  sed "s|{{ huggingface_repository_name }}|$VOCENCE_REPO|g" | \
  sed "s|{{ huggingface_repository_revision }}|$VOCENCE_REVISION|g" | \
  sed "s|{{ chute_username }}|$VOCENCE_CHUTES_USER|g" | \
  sed "s|{{ chute_name }}|$VOCENCE_CHUTE_ID|g" \
  > vocence_chute.py

# Verify template was rendered correctly
head vocence_chute.py
```

## 🚢 Step 5: Deploy to Chutes

```bash
# Build the chute
chutes build vocence_chute:chute --wait

# Deploy (this will cost fees)
chutes deploy vocence_chute:chute --accept-fee

# Wait for deployment to complete and note the UUID
# Example output: "Chute deployed: 123e4567-e89b-12d3-a456-426614174000"
export CHUTE_UUID="123e4567-e89b-12d3-a456-426614174000"

# Test the deployment
curl https://$VOCENCE_CHUTES_USER-$VOCENCE_CHUTE_ID.chutes.ai/health
```

## ⛓️ Step 6: Register on Bittensor

```bash
# Set wallet info
export WALLET_NAME="your_coldkey"
export HOTKEY_NAME="your_hotkey"

# Check if already registered
btcli wallet overview --wallet.name $WALLET_NAME --wallet.hotkey $HOTKEY_NAME --netuid 78

# If not registered, register now
btcli subnet register --netuid 78 --wallet.name $WALLET_NAME --wallet.hotkey $HOTKEY_NAME

# Commit your miner to the chain
vocence miner commit \
  --model-name "$VOCENCE_REPO" \
  --model-revision "$VOCENCE_REVISION" \
  --chute-id "$CHUTE_UUID" \
  --wallet.name $WALLET_NAME \
  --wallet.hotkey $HOTKEY_NAME \
  --network finney \
  --netuid 78
```

## ✅ Step 7: Verify Deployment

```bash
# Test the /health endpoint
curl https://$VOCENCE_CHUTES_USER-$VOCENCE_CHUTE_ID.chutes.ai/health

# Expected response:
# {
#   "status": "healthy",
#   "hf_repo_id": "your_username/vocence-parler-tts-large",
#   "hf_revision": "a1b2c3d4e5f6...",
#   "model_loaded": true,
#   "sample_rate": 24000,
#   "adapter": "parler-tts-large-v1"
# }

# Test the /speak endpoint
curl -X POST https://$VOCENCE_CHUTES_USER-$VOCENCE_CHUTE_ID.chutes.ai/speak \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hello, this is a test of Parler TTS on Vocence.",
    "instruction": "gender: female | pitch: mid | speed: normal | age_group: adult | emotion: happy | tone: friendly | accent: us"
  }' \
  --output test_deployment.wav

# Listen to test_deployment.wav
```

## 📊 Step 8: Monitor Performance

```bash
# Check your miner status on the owner API
# (Contact Vocence team for API_URL)

# Check validator evaluations
# Your miner will start receiving evaluation requests from validators

# Monitor rewards
btcli wallet overview --wallet.name $WALLET_NAME --wallet.hotkey $HOTKEY_NAME --netuid 78
```

## 🐛 Troubleshooting

### Chute Build Fails
- Check GPU requirements in chute_config.yml
- Verify all dependencies are correct
- Check Chutes logs: `chutes logs <chute_id>`

### Model Not Loading
- Ensure HuggingFace repo is public or you have access
- Verify commit hash is correct
- Check VRAM availability (need 12+ GB)

### Low Scores
- Test locally with test_miner.py
- Verify instruction format conversion is working
- Check audio quality meets requirements (24kHz mono float32)
- Ensure duration < 30 seconds

### Wrapper Integrity Fails
- Only modify the 4 approved variables in the template
- Do not change any other wrapper code
- Re-render from canonical template if needed

## 📝 Checklist

- [ ] Tested locally with test_miner.py
- [ ] Uploaded to HuggingFace
- [ ] Got commit hash
- [ ] Rendered canonical wrapper
- [ ] Deployed to Chutes
- [ ] Got Chute UUID
- [ ] Registered on Bittensor
- [ ] Committed to chain
- [ ] Verified /health endpoint
- [ ] Verified /speak endpoint
- [ ] Monitoring evaluations

## 🎉 Success!

Your Parler-TTS Large v1 miner is now live on Vocence! Validators will start evaluating your outputs and you'll begin earning rewards based on your performance.

Expected timeline:
- **First evaluation:** Within 1-2 hours
- **Eligibility for rewards:** After 40+ evaluations across 3+ validators (~1-2 days)
- **Competitive rewards:** Once you consistently score ≥0.90

Good luck! 🚀
