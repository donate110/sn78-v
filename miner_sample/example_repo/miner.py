"""
OmniVoice Vocence miner implementation.

Contract: this file must be named miner.py and define class Miner with
  - __init__(path_hf_repo: Path)
  - warmup() -> None
  - generate_wav(instruction: str, text: str) -> tuple[np.ndarray, int]
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

import numpy as np
import torch
from omnivoice import OmniVoice


class Miner:
    """OmniVoice engine for Vocence subnet."""

    def __init__(self, path_hf_repo: Path) -> None:
        """Initialize OmniVoice model.
        
        Args:
            path_hf_repo: Path to HuggingFace repo (not used, model loaded from HF Hub)
        """
        self._repo_path = Path(path_hf_repo).resolve()
        
        # Vocence target sample rate (24000 Hz - OmniVoice native!)
        self.sample_rate = 24000
        
        print(f"🚀 Loading OmniVoice...")
        
        # Load model
        self.model = OmniVoice.from_pretrained(
            "k2-fsa/OmniVoice",
            device_map="cuda:0" if torch.cuda.is_available() else "cpu",
            dtype=torch.float16 if torch.cuda.is_available() else torch.float32
        )
        
        print(f"✅ OmniVoice loaded (native {self.sample_rate} Hz)")


    def warmup(self) -> None:
        """Run a quick generation to load all components."""
        print("🔥 Warming up model...")
        _ = self.generate_wav(
            instruction="gender: female | pitch: mid | speed: normal | age_group: adult | emotion: neutral | tone: casual | accent: us",
            text="Hello, this is a warmup.",
        )
        print("✅ Warmup complete")

    def _parse_instruction(self, instruction: str) -> dict:
        """Convert Vocence pipe-separated format to OmniVoice voice_design dict.
        
        Input format: "gender: male | pitch: low | speed: slow | emotion: calm | tone: warm | accent: us"
        Output format: {"gender": "male", "pitch": "low", "speed": "slow", ...}
        
        Args:
            instruction: Vocence instruction string
            
        Returns:
            Dictionary of voice design attributes for OmniVoice
        """
        # Parse traits from pipe-separated format
        traits = {}
        for part in instruction.split('|'):
            part = part.strip()
            if ':' in part:
                key, value = part.split(':', 1)
                traits[key.strip()] = value.strip()
        
        # Extract individual traits with defaults
        gender = traits.get('gender', 'female')
        pitch = traits.get('pitch', 'medium')
        speed = traits.get('speed', 'normal')
        age_group = traits.get('age_group', 'adult')
        emotion = traits.get('emotion', 'neutral')
        tone = traits.get('tone', 'neutral')
        accent = traits.get('accent', 'neutral')
        
        # Map Vocence values to OmniVoice attributes
        # OmniVoice supports: gender, age, pitch, speed, emotion, dialect
        
        # Gender mapping (direct)
        gender_map = {
            'male': 'male',
            'female': 'female',
            'neutral': 'neutral',
        }
        
        # Pitch mapping (direct - OmniVoice supports low/medium/high)
        pitch_map = {
            'low': 'low',
            'mid': 'medium',
            'high': 'high',
        }
        
        # Speed mapping (direct - OmniVoice supports slow/normal/fast)
        speed_map = {
            'slow': 'slow',
            'normal': 'normal',
            'fast': 'fast',
        }
        
        # Age mapping (OmniVoice supports child/young/adult/elderly)
        age_map = {
            'child': 'child',
            'young_adult': 'young',
            'adult': 'adult',
            'senior': 'elderly',
        }
        
        # Emotion mapping (direct - OmniVoice supports wide range)
        emotion_map = {
            'neutral': 'neutral',
            'happy': 'happy',
            'sad': 'sad',
            'angry': 'angry',
            'calm': 'calm',
            'excited': 'excited',
            'serious': 'serious',
            'fearful': 'fearful',
        }
        
        # Accent/dialect mapping (OmniVoice uses dialect parameter)
        dialect_map = {
            'us': 'american',
            'uk': 'british',
            'au': 'australian',
            'in': 'indian',
            'neutral': 'neutral',
            'other': 'international',
        }
        
        # Build voice_design dictionary for OmniVoice
        voice_design = {
            'gender': gender_map.get(gender, 'female'),
            'age': age_map.get(age_group, 'adult'),
            'pitch': pitch_map.get(pitch, 'medium'),
            'speed': speed_map.get(speed, 'normal'),
            'emotion': emotion_map.get(emotion, 'neutral'),
            'dialect': dialect_map.get(accent, 'neutral'),
        }
        
        # Note: 'tone' is not a direct OmniVoice parameter, but emotion covers most tonal variations
        # OmniVoice's emotion parameter handles warm/cold/friendly/formal/casual implicitly
        
        return voice_design

    def generate_wav(self, instruction: str, text: str) -> tuple[np.ndarray, int]:
        """Generate speech from text and instruction.
        
        Args:
            instruction: Voice description in Vocence format (pipe-separated traits)
            text: Text to synthesize
            
        Returns:
            (waveform, sample_rate) where waveform is mono float32 numpy array at 24kHz
        """
        # Convert instruction to voice_design dictionary
        voice_design = self._parse_instruction(instruction)
        
        # Generate audio using OmniVoice
        # OmniVoice returns list of numpy arrays at 24kHz
        audio_list = self.model.generate(
            text=text,
            voice_design=voice_design
        )
        
        # Extract first audio segment
        audio = audio_list[0]
        
        # Ensure mono (1D array)
        if audio.ndim > 1:
            audio = audio.mean(axis=1)  # Convert to mono if stereo
        
        # Ensure float32 in range [-1.0, 1.0]
        audio = audio.astype(np.float32)
        audio = np.clip(audio, -1.0, 1.0)
        
        # Enforce 30-second maximum duration (Vocence requirement)
        max_samples = 30 * self.sample_rate  # 30 seconds
        if len(audio) > max_samples:
            audio = audio[:max_samples]
        
        return audio, self.sample_rate

