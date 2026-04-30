# Vocence Miner Deployment Checklist

## ✅ Pre-Deployment (COMPLETED)

- [x] Model selection (OmniVoice)
- [x] Implementation (miner.py)
- [x] Unit tests passing
- [x] Audio quality verified
- [x] HTTP endpoints tested (/health, /speak)
- [x] All test files sound good

## 📦 Step 1: HuggingFace Upload

### Create Repository
```bash
# Install HuggingFace CLI if needed
pip install huggingface_hub

# Login to HuggingFace
hf auth login
```

### Upload Files
You need to upload these files to your HuggingFace repo:

**Required Files:**
- `miner.py` - Your OmniVoice implementation
- `chute_config.yml` - Deployment configuration
- `vocence_config.yaml` - Runtime settings
- `README.md` - Documentation

**Optional but Recommended:**
- `requirements.txt` - Python dependencies
- `MODEL_COMPARISON.md` - Model research notes
- `TEST_RESULTS.md` - Test documentation

### Upload Command
```bash
# Option 1: Using git (recommended)
git clone https://huggingface.co/YOUR_USERNAME/vocence-omnivoice-miner
cd vocence-omnivoice-miner
cp /root/workspace/vocence/miner_sample/example_repo/miner.py .
cp /root/workspace/vocence/miner_sample/example_repo/chute_config.yml .
cp /root/workspace/vocence/miner_sample/example_repo/vocence_config.yaml .
cp /root/workspace/vocence/miner_sample/example_repo/README.md .
git add .
git commit -m "Initial OmniVoice miner implementation"
git push

# Option 2: Using web interface
# Go to https://huggingface.co/new
# Create new model repository
# Upload files through web UI
```

## 🚀 Step 2: Deploy to Chutes

### Prerequisites
- Chutes CLI installed
- API key from Vocence team (contact them on Discord)
- HuggingFace repo URL

### Build Chute
```bash
# Navigate to your HuggingFace repo directory
cd vocence-omnivoice-miner

# Build the chute
chutes build

# This will:
# - Read chute_config.yml
# - Install torch 2.8.0+cu128
# - Install omnivoice, soundfile, numpy<2
# - Set up GPU environment
```

### Deploy Chute
```bash
# Deploy with automatic fee acceptance
chutes deploy --accept-fee

# Note the output - you'll get a Chute UUID like:
# Chute UUID: 550e8400-e29b-41d4-a716-446655440000
```

**IMPORTANT:** Save your Chute UUID! You'll need it for registration.

## 🔗 Step 3: Register on Bittensor Subnet 78

### Register Hotkey (if not already registered)
```bash
# Register on subnet 78
btcli subnet register --netuid 78 --wallet.name YOUR_WALLET --wallet.hotkey YOUR_HOTKEY

# This costs ~0.1 TAO (check current recycling cost)
```

### Commit Your Model
```bash
# Use vocence CLI to register your miner
vocence miner commit \
  --wallet.name YOUR_WALLET \
  --wallet.hotkey YOUR_HOTKEY \
  --model-name k2-fsa/OmniVoice \
  --model-revision main \
  --chute-uuid YOUR_CHUTE_UUID_HERE

# Example:
# vocence miner commit \
#   --wallet.name mywallet \
#   --wallet.hotkey myhotkey \
#   --model-name k2-fsa/OmniVoice \
#   --model-revision main \
#   --chute-uuid 550e8400-e29b-41d4-a716-446655440000
```

## 📊 Step 4: Monitor Performance

### Check Your Status
```bash
# View your miner status
vocence miner status --wallet.name YOUR_WALLET --wallet.hotkey YOUR_HOTKEY

# Check validator evaluations
vocence miner evaluations --wallet.name YOUR_WALLET --wallet.hotkey YOUR_HOTKEY
```

### What to Look For

**Success Indicators:**
- ✅ Evaluations appearing in your bucket
- ✅ Win rate > 0% (beating base model some of the time)
- ✅ Appearing in multiple validator buckets (need ≥MIN_VALIDATOR_APPEARANCES_FOR_ELIGIBILITY)
- ✅ Enough evaluations (≥MIN_EVALS_TO_COMPETE)
- ✅ Win margin ≥5% above base model to be eligible for rewards

**Scoring Breakdown (Total 100%):**
- Script accuracy: 30%
- Naturalness: 15%
- Gender: 10%
- Speed: 10%
- Emotion: 10%
- Age group: 10%
- Pitch: 5%
- Accent: 5%
- Tone: 5%

**Win Threshold:** ≥0.90 (90%) for `generated_wins` flag

### Common Issues & Fixes

**Issue:** No evaluations showing up
- Check Chute is running: `chutes status YOUR_CHUTE_UUID`
- Verify /health endpoint: `curl http://YOUR_CHUTE_URL/health`
- Check logs: `chutes logs YOUR_CHUTE_UUID`

**Issue:** Low win rate (<5%)
- Review validator scoring feedback
- Check if specific traits score low (gender, accent, emotion)
- Consider prompt engineering or model alternatives

**Issue:** Timeout errors
- OmniVoice should be fast (RTF 0.025), but check inference time
- Validators allow 60s timeout per request
- Monitor Chute logs for slow requests

## 🎯 Optimization Strategy

### Week 1: Baseline
- Deploy OmniVoice as-is
- Collect 100-200 evaluations
- Analyze win rate and scoring patterns

### Week 2: Analysis
- Identify weak traits (which attributes score lowest?)
- Check if specific prompts cause issues
- Review validator feedback in detail

### Week 3+: Iterate
Based on results, consider:

**Option A: Win rate > 5%** → You're competitive! Monitor and maintain.

**Option B: Win rate 0-5%** → Needs improvement:
- Try different prompt engineering
- Test alternative models (Kokoro-82M, Qwen3-TTS)
- Fine-tune voice design attribute mapping

**Option C: Win rate = 0%** → Critical issues:
- Check audio format compliance (must be 24kHz mono float32)
- Verify instruction parsing is correct
- Test locally with validator scoring script

## 📝 After Deployment

Once deployed, you can:

1. **Monitor validator scores** daily
2. **Join Vocence Discord** for community insights
3. **Experiment with alternatives** if needed (we have Kokoro, Qwen3-TTS documented)
4. **Fine-tune prompts** based on scoring patterns
5. **Consider training** only if pre-trained models consistently underperform

## 🔄 Updating Your Miner

To update your implementation:

```bash
# Update code on HuggingFace
git pull
# ... make changes to miner.py ...
git add miner.py
git commit -m "Improved emotion mapping"
git push

# Rebuild and redeploy chute
chutes build
chutes deploy --accept-fee

# Update registration (if model changed)
vocence miner commit \
  --wallet.name YOUR_WALLET \
  --wallet.hotkey YOUR_HOTKEY \
  --model-name k2-fsa/OmniVoice \
  --model-revision main \
  --chute-uuid NEW_CHUTE_UUID
```

---

## 📞 Getting Help

- **Vocence Discord**: Community support, validator insights
- **Chutes Support**: API access, deployment issues
- **Bittensor Discord**: Subnet 78 channel
- **OmniVoice Issues**: https://github.com/k2-fsa/OmniVoice/issues

---

**Status:** 🟢 Ready to deploy!

Your OmniVoice miner has passed all local tests. Time to see how it performs against validators!
