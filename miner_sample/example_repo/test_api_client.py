"""
Test client for /health and /speak endpoints.

Tests the local miner server endpoints before deploying to Chutes.
"""
import asyncio
import sys
from pathlib import Path

import aiohttp
import soundfile as sf


# Server URL
SERVER_URL = "http://localhost:8000"


async def test_health():
    """Test the /health endpoint."""
    print("🧪 Testing /health endpoint...")
    print("-" * 60)
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"{SERVER_URL}/health") as resp:
                if resp.status == 200:
                    data = await resp.json()
                    print(f"✅ Status: {resp.status}")
                    print(f"   Response: {data}")
                    return True
                else:
                    print(f"❌ Status: {resp.status}")
                    text = await resp.text()
                    print(f"   Response: {text}")
                    return False
        except Exception as e:
            print(f"❌ Error: {e}")
            return False


async def test_speak(text: str, instruction: str, output_file: str):
    """Test the /speak endpoint.
    
    Args:
        text: Text to synthesize
        instruction: Voice instruction string
        output_file: Where to save the generated audio
    """
    print(f"\n🧪 Testing /speak endpoint...")
    print("-" * 60)
    print(f"Text: {text}")
    print(f"Instruction: {instruction}")
    
    async with aiohttp.ClientSession() as session:
        try:
            payload = {
                "text": text,
                "instruction": instruction
            }
            
            async with session.post(
                f"{SERVER_URL}/speak",
                json=payload,
                timeout=aiohttp.ClientTimeout(total=60)
            ) as resp:
                if resp.status == 200:
                    audio_bytes = await resp.read()
                    print(f"✅ Status: {resp.status}")
                    print(f"   Received: {len(audio_bytes):,} bytes")
                    
                    # Save to file
                    with open(output_file, "wb") as f:
                        f.write(audio_bytes)
                    print(f"   Saved to: {output_file}")
                    
                    # Check audio properties
                    import soundfile as sf
                    data, sr = sf.read(output_file)
                    print(f"   Audio: {len(data)} samples @ {sr} Hz ({len(data)/sr:.2f}s)")
                    print(f"   Range: [{data.min():.3f}, {data.max():.3f}]")
                    
                    return True
                else:
                    print(f"❌ Status: {resp.status}")
                    text = await resp.text()
                    print(f"   Response: {text[:500]}")
                    return False
        except asyncio.TimeoutError:
            print("❌ Request timed out after 60 seconds")
            return False
        except Exception as e:
            print(f"❌ Error: {e}")
            return False


async def run_tests():
    """Run all endpoint tests."""
    print("=" * 60)
    print("Vocence Miner Endpoint Tests")
    print("=" * 60)
    print()
    
    # Test 1: Health check
    health_ok = await test_health()
    
    # Test 2: Basic generation
    speak_ok_1 = await test_speak(
        text="Hello, this is a test of the Vocence miner API.",
        instruction="gender: female | pitch: mid | speed: normal | age_group: adult | emotion: neutral | tone: casual | accent: us",
        output_file="api_test_1.wav"
    )
    
    # Test 3: Male voice, different traits
    speak_ok_2 = await test_speak(
        text="This is a more expressive example with different voice characteristics.",
        instruction="gender: male | pitch: low | speed: slow | age_group: adult | emotion: serious | tone: formal | accent: uk",
        output_file="api_test_2.wav"
    )
    
    # Test 4: Fast excited speech
    speak_ok_3 = await test_speak(
        text="Quick brown fox jumps over the lazy dog!",
        instruction="gender: female | pitch: high | speed: fast | age_group: young_adult | emotion: excited | tone: casual | accent: us",
        output_file="api_test_3.wav"
    )
    
    # Summary
    print()
    print("=" * 60)
    print("Test Summary")
    print("=" * 60)
    print(f"Health endpoint:  {'✅ PASS' if health_ok else '❌ FAIL'}")
    print(f"Speak test 1:     {'✅ PASS' if speak_ok_1 else '❌ FAIL'}")
    print(f"Speak test 2:     {'✅ PASS' if speak_ok_2 else '❌ FAIL'}")
    print(f"Speak test 3:     {'✅ PASS' if speak_ok_3 else '❌ FAIL'}")
    print()
    
    all_passed = health_ok and speak_ok_1 and speak_ok_2 and speak_ok_3
    if all_passed:
        print("🎉 All tests passed!")
        print()
        print("Next steps:")
        print("1. Listen to api_test_*.wav files to verify quality")
        print("2. Upload miner code to HuggingFace")
        print("3. Deploy to Chutes")
        print("4. Register on Bittensor subnet 78")
    else:
        print("⚠️ Some tests failed - please check the errors above")
    
    print("=" * 60)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(run_tests()))
