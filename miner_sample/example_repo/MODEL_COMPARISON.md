# TTS Model Comparison for Vocence Subnet

## Vocence Requirements
- **Output Format**: 24kHz mono float32 WAV, max 30 seconds
- **Voice Control**: gender, pitch, speed, emotion, age_group, tone, accent
- **Scoring**: Script accuracy (30%), naturalness (15%), trait matching (55%)
- **License**: Open-source, commercially usable
- **GPU**: RTX 5090 with CUDA 12.8

## Top Models Evaluated

### 🏆 **OmniVoice (k2-fsa)** - RECOMMENDED
- **License**: ✅ Apache 2.0
- **Output**: ✅ **24kHz native** (no resampling needed!)
- **Voice Control**: ✅ **Perfect match** - supports gender, age, pitch, dialect/accent, whisper
- **Size**: 600M params (based on Qwen3-0.6B)
- **Speed**: RTF 0.025 (40x real-time)
- **Quality**: State-of-the-art voice cloning and design
- **Languages**: 600+ languages
- **Installation**: `pip install omnivoice`
- **API**: Clean Python API with voice design attributes
- **Downloads**: 1.74M/month
- **Why Best**: 
  - Native 24kHz matches Vocence exactly
  - Voice design attributes map directly to Vocence traits
  - Fast inference for real-time scoring
  - Apache 2.0 license for production deployment
  - Actively maintained (updated 8 days ago)

### Qwen3-TTS-12Hz-1.7B-VoiceDesign
- **License**: ✅ Apache 2.0
- **Output**: ⚠️ 12kHz (needs upsampling to 24kHz)
- **Voice Control**: ✅ Natural language instructions for emotion/prosody
- **Size**: 1.7B params
- **Speed**: 97ms streaming latency
- **Quality**: Low WER (0.77 en, 1.24 zh)
- **Languages**: 10 major languages
- **Installation**: `pip install qwen-tts`
- **Downloads**: 486K/month
- **Why Not Best**: 12kHz output requires upsampling (quality loss)

### Kokoro-82M (hexgrad)
- **License**: ✅ Apache 2.0
- **Output**: ✅ 24kHz native
- **Voice Control**: ❌ Preset voices only (no dynamic attribute control)
- **Size**: 82M params (very lightweight)
- **Speed**: Very fast
- **Quality**: Good for lightweight deployment
- **Languages**: Multiple
- **Installation**: `pip install kokoro`
- **Downloads**: 9.37M/month
- **Why Not Best**: Cannot control gender, pitch, emotion dynamically (uses fixed voice presets like 'af_heart')

### Fish Audio S2 Pro
- **License**: ❌ Fish Audio Research License (commercial license required)
- **Output**: Unknown sample rate
- **Voice Control**: ✅ Excellent inline control with 15,000+ tags
- **Size**: 5B params (large)
- **Speed**: RTF 0.195, ~100ms first-audio
- **Quality**: 10M+ hours training, 80+ languages
- **Installation**: Custom
- **Downloads**: 74K/month
- **Why Not Best**: License requires commercial agreement, not open-source

### Parler-TTS Large v1 (Previous Choice)
- **License**: ✅ Apache 2.0
- **Output**: ⚠️ 44.1kHz (needs downsampling to 24kHz)
- **Voice Control**: ⚠️ Natural language descriptions (indirect mapping)
- **Size**: 2.2B params
- **Speed**: Moderate
- **Quality**: 45K hours training
- **Issue**: ❌ **Audio quality problems with torch 2.8.0/CUDA 12.8** - produces garbled noise
- **Why Not Best**: Audio generation broken on RTX 5090 setup

## Recommendation

**Use OmniVoice** for Vocence mining because:

1. **Native 24kHz output** - No resampling artifacts
2. **Direct attribute mapping** - Voice design API matches Vocence traits exactly:
   - gender → gender
   - pitch → pitch
   - speed → speaking_rate
   - emotion → emotion
   - age_group → age
   - accent → dialect
   - tone → (can be expressed in style)
3. **Fast inference** - 40x real-time ensures validators can evaluate quickly
4. **Production-ready** - Apache 2.0 license, well-maintained, 1.74M downloads
5. **Proven quality** - State-of-the-art in voice cloning benchmarks

## Next Steps

1. Test OmniVoice with torch 2.8.0+cu128
2. Verify audio quality is clear (not garbled)
3. Implement trait mapping from Vocence format to OmniVoice API
4. Run full test suite
5. Deploy if quality is acceptable
