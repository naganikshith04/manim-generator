"""
Voice generation module for creating AI narration
Supports ElevenLabs and OpenAI TTS
"""
import os
from pathlib import Path
from typing import Optional
import sys
sys.path.append(str(Path(__file__).parent.parent))

from config import settings

try:
    from elevenlabs import generate, set_api_key, Voice, VoiceSettings
    ELEVENLABS_AVAILABLE = True
except ImportError:
    ELEVENLABS_AVAILABLE = False

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


class VoiceGenerator:
    """Generate AI voice narration for math problems"""
    
    def __init__(self):
        self.service = settings.VOICE_SERVICE
        
        if self.service == "elevenlabs" and ELEVENLABS_AVAILABLE:
            if not settings.ELEVENLABS_API_KEY:
                raise ValueError("ElevenLabs API key not found in .env file")
            set_api_key(settings.ELEVENLABS_API_KEY)
            self.voice_id = settings.ELEVENLABS_VOICE_ID
            
        elif self.service == "openai" and OPENAI_AVAILABLE:
            if not settings.OPENAI_API_KEY:
                raise ValueError("OpenAI API key not found in .env file")
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
            self.voice = settings.OPENAI_VOICE
        else:
            raise ValueError(f"Voice service '{self.service}' not available or dependencies not installed")
    
    def generate_narration(self, text: str, output_path: Path, problem_id: str) -> Path:
        """
        Generate voice narration from text
        
        Args:
            text: The narration script
            output_path: Directory to save audio file
            problem_id: Unique identifier for the problem
            
        Returns:
            Path to the generated audio file
        """
        output_file = output_path / f"{problem_id}_narration.mp3"
        
        if self.service == "elevenlabs":
            return self._generate_elevenlabs(text, output_file)
        elif self.service == "openai":
            return self._generate_openai(text, output_file)
        else:
            raise ValueError(f"Unsupported voice service: {self.service}")
    
    def _generate_elevenlabs(self, text: str, output_file: Path) -> Path:
        """Generate audio using ElevenLabs API"""
        print(f"Generating ElevenLabs narration for: {output_file.stem}")
        
        audio = generate(
            text=text,
            voice=Voice(
                voice_id=self.voice_id,
                settings=VoiceSettings(
                    stability=0.5,
                    similarity_boost=0.75,
                    style=0.0,
                    use_speaker_boost=True
                )
            ),
            model="eleven_monolingual_v1"
        )
        
        # Save audio file
        with open(output_file, 'wb') as f:
            f.write(audio)
        
        print(f"✓ Saved audio to {output_file}")
        return output_file
    
    def _generate_openai(self, text: str, output_file: Path) -> Path:
        """Generate audio using OpenAI TTS API"""
        print(f"Generating OpenAI TTS narration for: {output_file.stem}")
        
        response = self.client.audio.speech.create(
            model="tts-1",  # or "tts-1-hd" for higher quality
            voice=self.voice,
            input=text
        )
        
        # Save audio file
        response.stream_to_file(str(output_file))
        
        print(f"✓ Saved audio to {output_file}")
        return output_file
    
    def estimate_duration(self, text: str) -> float:
        """
        Estimate audio duration in seconds
        Rough estimate: ~150 words per minute
        """
        word_count = len(text.split())
        duration = (word_count / 150) * 60  # Convert to seconds
        return duration


# Example usage
if __name__ == "__main__":
    # Test the voice generator
    generator = VoiceGenerator()
    
    test_text = """
    Imagine a square perfectly inscribed in a circle. The square has side length 4. 
    What's the area between them? Here's the trick: the diagonal of the square equals 
    the circle's diameter.
    """
    
    output_dir = settings.AUDIO_DIR
    output_dir.mkdir(parents=True, exist_ok=True)
    
    audio_file = generator.generate_narration(
        text=test_text,
        output_path=output_dir,
        problem_id="test_001"
    )
    
    print(f"Test audio generated: {audio_file}")
    print(f"Estimated duration: {generator.estimate_duration(test_text):.1f} seconds")
