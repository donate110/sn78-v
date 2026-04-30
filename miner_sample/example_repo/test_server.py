"""
Local test server for /health and /speak endpoints.

Mimics the Chutes deployment API to test miner locally before deploying.
"""
import io
from pathlib import Path
from typing import Dict, Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import soundfile as sf
import uvicorn

from miner import Miner


# Request/Response models
class SpeakRequest(BaseModel):
    text: str
    instruction: str


class HealthResponse(BaseModel):
    status: str
    model: str
    sample_rate: int


# Initialize miner
print("Initializing miner...")
miner = Miner(Path.cwd())
print("Miner initialized successfully!\n")

# Create FastAPI app
app = FastAPI(
    title="Vocence Miner Test Server",
    description="Local test server for OmniVoice miner",
    version="1.0.0"
)


@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint.
    
    Returns:
        Service status and model information
    """
    return HealthResponse(
        status="healthy",
        model="k2-fsa/OmniVoice",
        sample_rate=miner.sample_rate
    )


@app.post("/speak")
async def speak(request: SpeakRequest):
    """Generate TTS audio from text and voice instruction.
    
    Args:
        request: SpeakRequest with text and instruction
        
    Returns:
        WAV audio file (binary)
    """
    try:
        # Generate audio
        audio, sample_rate = miner.generate_wav(
            instruction=request.instruction,
            text=request.text
        )
        
        # Convert numpy array to WAV bytes
        buffer = io.BytesIO()
        sf.write(buffer, audio, sample_rate, format='WAV')
        buffer.seek(0)
        
        # Return as binary response
        from fastapi.responses import Response
        return Response(
            content=buffer.read(),
            media_type="audio/wav",
            headers={
                "Content-Disposition": "attachment; filename=output.wav"
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    print("=" * 60)
    print("🚀 Starting Vocence Miner Test Server")
    print("=" * 60)
    print("\nEndpoints:")
    print("  GET  http://localhost:8000/health")
    print("  POST http://localhost:8000/speak")
    print("\nOpenAPI docs: http://localhost:8000/docs")
    print("\nPress Ctrl+C to stop\n")
    print("=" * 60)
    print()
    
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
