#!/usr/bin/env python3
"""
Local test script for Parler-TTS miner before deployment.
Run this to verify your implementation works correctly.
"""
import sys
from pathlib import Path
import numpy as np
import soundfile as sf

# Add current directory to path to import miner
sys.path.insert(0, str(Path(__file__).parent))

from miner import Miner


def test_basic_generation():
    """Test basic generation with a simple instruction."""
    print("🧪 Test 1: Basic Generation")
    print("-" * 50)
    
    miner = Miner(Path.cwd())
    
    instruction = "gender: female | pitch: mid | speed: normal | age_group: adult | emotion: neutral | tone: casual | accent: us"
    text = "Hello, this is a test of the Parler TTS system."
    
    print(f"Instruction: {instruction}")
    print(f"Text: {text}")
    
    waveform, sample_rate = miner.generate_wav(instruction, text)
    
    # Validate output
    assert isinstance(waveform, np.ndarray), "Waveform must be numpy array"
    assert waveform.dtype == np.float32, f"Expected float32, got {waveform.dtype}"
    assert waveform.ndim == 1, f"Expected 1D array, got {waveform.ndim}D"
    assert sample_rate == 24000, f"Expected 24000 Hz, got {sample_rate}"
    assert np.all(np.abs(waveform) <= 1.0), "Waveform values must be in [-1.0, 1.0]"
    
    duration = len(waveform) / sample_rate
    assert 0.1 <= duration <= 30, f"Duration {duration:.2f}s outside valid range [0.1, 30]"
    
    print(f"✅ Output shape: {waveform.shape}")
    print(f"✅ Sample rate: {sample_rate} Hz")
    print(f"✅ Duration: {duration:.2f} seconds")
    print(f"✅ Range: [{waveform.min():.3f}, {waveform.max():.3f}]")
    
    # Save audio
    output_file = "test_output_basic.wav"
    sf.write(output_file, waveform, sample_rate)
    print(f"✅ Saved to: {output_file}\n")


def test_all_traits():
    """Test with all trait variations."""
    print("🧪 Test 2: All Traits")
    print("-" * 50)
    
    miner = Miner(Path.cwd())
    
    test_cases = [
        {
            "name": "Male, low pitch, slow",
            "instruction": "gender: male | pitch: low | speed: slow | age_group: adult | emotion: calm | tone: warm | accent: us",
            "text": "Speaking slowly with a deep voice.",
        },
        {
            "name": "Female, high pitch, fast",
            "instruction": "gender: female | pitch: high | speed: fast | age_group: young_adult | emotion: excited | tone: friendly | accent: uk",
            "text": "Speaking quickly with enthusiasm!",
        },
        {
            "name": "Neutral, serious",
            "instruction": "gender: neutral | pitch: mid | speed: normal | age_group: adult | emotion: serious | tone: formal | accent: neutral",
            "text": "This is a formal announcement.",
        },
    ]
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n  Test case {i}: {case['name']}")
        waveform, sample_rate = miner.generate_wav(case["instruction"], case["text"])
        
        duration = len(waveform) / sample_rate
        print(f"  ✅ Duration: {duration:.2f}s, Range: [{waveform.min():.3f}, {waveform.max():.3f}]")
        
        output_file = f"test_output_{i}.wav"
        sf.write(output_file, waveform, sample_rate)
        print(f"  ✅ Saved to: {output_file}")
    
    print()


def test_edge_cases():
    """Test edge cases and limits."""
    print("🧪 Test 3: Edge Cases")
    print("-" * 50)
    
    miner = Miner(Path.cwd())
    
    # Short text
    print("\n  Testing short text...")
    waveform, _ = miner.generate_wav(
        "gender: female | pitch: mid | speed: normal | age_group: adult | emotion: neutral | tone: casual | accent: us",
        "Hi."
    )
    assert len(waveform) > 0, "Should generate audio even for short text"
    print(f"  ✅ Short text: {len(waveform) / 24000:.2f}s")
    
    # Long text (near limit)
    print("\n  Testing long text...")
    long_text = "This is a test. " * 50  # ~800 characters
    waveform, _ = miner.generate_wav(
        "gender: male | pitch: mid | speed: normal | age_group: adult | emotion: neutral | tone: casual | accent: us",
        long_text
    )
    duration = len(waveform) / 24000
    assert duration <= 30, f"Duration {duration:.2f}s exceeds 30s limit"
    print(f"  ✅ Long text ({len(long_text)} chars): {duration:.2f}s")
    
    print()


def test_warmup():
    """Test warmup functionality."""
    print("🧪 Test 4: Warmup")
    print("-" * 50)
    
    miner = Miner(Path.cwd())
    print("  Running warmup...")
    miner.warmup()
    print("  ✅ Warmup completed successfully\n")


def main():
    print("=" * 50)
    print("Parler-TTS Miner Test Suite")
    print("=" * 50)
    print()
    
    try:
        # Run all tests
        test_warmup()
        test_basic_generation()
        test_all_traits()
        test_edge_cases()
        
        print("=" * 50)
        print("✅ ALL TESTS PASSED!")
        print("=" * 50)
        print()
        print("Next steps:")
        print("1. Listen to the generated test_output_*.wav files")
        print("2. Upload miner.py, chute_config.yml, vocence_config.yaml to HuggingFace")
        print("3. Deploy to Chutes")
        print("4. Register on Bittensor")
        
    except Exception as e:
        print()
        print("=" * 50)
        print(f"❌ TEST FAILED: {e}")
        print("=" * 50)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
